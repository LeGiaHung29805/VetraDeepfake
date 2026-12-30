"""Opt-in CI-05 worker. Invoke through scripts/vee_auto_stability.py only."""

import asyncio
import json
import os
import re
from contextlib import ExitStack
from time import perf_counter_ns

from fastapi.testclient import TestClient
from scripts.vee_auto_stability import CONTEXT_MODES, FIXTURES, MODES, OUT, WARMUP

from backend.app.main import create_app
from backend.app.storage.db import execute, one
from backend.app.vee import (
    auto_inputs,
    explain_response,
    flex,
    retrieval,
    risk,
    sample_knowledge,
    service,
)
from backend.app.vee.bundle import load_bundle

from .test_analysis_lifecycle import upload
from .test_identity_consent import client, signup
from .test_vee_explain_benchmark import ResponseTimer
from .test_vee_risk_benchmark import use_local_pools
from .test_vee_risk_shadow import FLAG
from .test_vee_session_api import API, open_session


class FirstBodyTimer(ResponseTimer):
    async def __call__(self, scope, receive, send_message):
        if scope["type"] != "http":
            return await self.app(scope, receive, send_message)
        if self.reuse_client:
            loop = asyncio.get_running_loop()
            if self.loop is None:
                self.loop = loop
            assert loop is self.loop
        self.received_ns = perf_counter_ns()
        await super().__call__(scope, receive, send_message)


def verify_saved(env, rid, mode, fixture):
    with env.app.begin() as c:
        state = service._decode(service._latest(c, rid), load_bundle())
        assert state.base == (auto_inputs.FIXTURES[fixture].scope(),)
        assert state.version == 0 and not state.explain_profile
        assert bool(state.memory) == (mode == "CONTEXT_V2")
        if mode == "V2":
            assert state.auto is None
            assert state.sample_kb_digest == sample_knowledge.SAMPLE_DIGEST
        else:
            assert state.auto["mode"] == "AUTO_MISS" and state.auto["source"] == fixture
            assert state.auto["format"] == "FLEX_V1" and state.auto["pin"] == flex.BUNDLE
            assert state.sample_kb_digest == retrieval.pin("TEST_R8")
        assert one(
            c,
            """SELECT 1 WHERE
                (SELECT count(*) FROM vee_risk_shadow WHERE request_id=:r)=1
                AND EXISTS (SELECT 1 FROM vee_monitoring_steps WHERE request_id=:r)
                AND NOT EXISTS (SELECT 1 FROM vee_explain_attempts WHERE request_id=:r)""",
            r=rid,
        )


def test_paired_first_action(env, monkeypatch, request):
    assert os.environ["VETRA_AUTO_BENCH"] == "1"
    label, tag = os.environ["VETRA_AUTO_RUN"], os.environ["VETRA_AUTO_SAMPLE"]
    assert re.fullmatch("[a-zA-Z0-9-]+", label) and re.fullmatch("[1-9][0-9]*-[01]{2}", tag)
    fixture = FIXTURES[tag[-2]]
    pooled = tag[-1] == "1"
    pairs = int(os.environ["VETRA_AUTO_PAIRS"])
    assert pairs > 0

    fresh = env.app
    use_local_pools(env, monkeypatch, request)
    db = env.app if pooled else fresh
    for flag in ("V2_SAMPLES", "V2_SAMPLE_KB", "EXPLAIN_SIMULATION", "MONITORING"):
        monkeypatch.setenv("VETRA_VEE_" + flag, "1")
    monkeypatch.setenv(FLAG, "1")
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_PROVIDER", "local")
    monkeypatch.setenv("VETRA_VEE_PROFILE", "STANDARD")
    monkeypatch.setenv("VETRA_VEE_PUBLISHED_KB", "0")
    monkeypatch.setenv("VETRA_VEE_AUTO_FIXTURE", fixture)
    # No public API supplies these labels. The AUTO branch also has to bind its
    # own fixture from the synthetic upload, verified via the persisted pin.
    scope = auto_inputs.FIXTURES[fixture].scope()
    assert auto_inputs.FIXTURES[fixture].release == "TEST_R8"
    monkeypatch.setattr(service, "initial_scopes", lambda _: (scope,))
    enrollment = client(env)
    user = signup(enrollment, "auto-timing")
    context = os.getenv("VETRA_CONTEXT_BENCH") == "1"
    modes = CONTEXT_MODES if context else MODES
    # The context profile is chosen at app construction. Pin both apps outside
    # measured intervals, with identical database, holder and feature switches.
    reuse_client = os.getenv("VETRA_AUTO_REUSE_CLIENT") == "1"
    lifespans = ExitStack()
    request.addfinalizer(lifespans.close)
    clients = {}
    for mode in modes:
        monkeypatch.setenv("VETRA_VEE_CONTEXT_V2", str(int(mode == "CONTEXT_V2")))
        timer = FirstBodyTimer(create_app(db, test=True))
        timer.reuse_client = reuse_client
        timer.loop = None
        web = TestClient(timer, base_url="https://testserver")
        if reuse_client:
            lifespans.enter_context(web)
        web.cookies.update(enrollment.cookies)
        clients[mode] = (timer, web)
    connect = db.connect
    score = risk.score
    costs, scores, forbidden = [], [], []

    def measured_connect(*args, **kwargs):
        start = perf_counter_ns()
        connection = connect(*args, **kwargs)
        if timer.last_ms is None:
            costs.append((perf_counter_ns() - start) / 1_000_000)
        return connection

    def measured_score(snapshot):
        start = perf_counter_ns()
        result = score(snapshot)
        scores.append((perf_counter_ns() - start) / 1_000_000)
        return result

    def unexpected(*args, **kwargs):
        forbidden.append(True)
        raise AssertionError("Unexpected adapter or PAUSE catalog read")

    monkeypatch.setattr(db, "connect", measured_connect)
    monkeypatch.setattr(risk, "score", measured_score)
    monkeypatch.setattr(explain_response, "generate", unexpected)
    monkeypatch.setattr(flex, "simulate", unexpected)
    if fixture == "OTP":
        monkeypatch.setattr(sample_knowledge, "load_sample_kb", unexpected)
        monkeypatch.setattr(sample_knowledge, "projection", unexpected)
        monkeypatch.setattr(retrieval.Reader, "lookup", unexpected)
    samples = {mode: [] for mode in modes}
    for i in range(-WARMUP, pairs):
        pair = []
        for mode in reversed(modes) if i % 2 else modes:
            timer, web = clients[mode]
            monkeypatch.setenv("VETRA_VEE_AUTO_MISS", str(int(mode != "V2")))
            costs.clear()
            scores.clear()
            timer.last_ms = 0  # provisioning is outside both ASGI measurements
            result = upload(enrollment, user, "01-voice.mp4", key=f"auto-{mode}-{i + WARMUP}")
            uploaded_ns = perf_counter_ns()
            assert result.status_code == 202, result.status_code
            rid = result.json()["request_id"]
            timer.last_ms = None
            data = open_session(web, user, "/web" + API + rid)
            assert not forbidden and len(scores) == 1 and len(costs) == 1
            assert timer.last_ms is not None
            assert data["technical"]["attachment"] == "PENDING"
            assert data["knowledge"] is None and data["explanation"] is None
            decision = data["decision"]
            if fixture == "OTP":
                assert (decision["rule"], decision["action"]) == ("R01", "PAUSE")
                assert data["knowledge_deferred"] and data["question"] is None
            else:
                assert (decision["rule"], decision["action"]) == ("R06", "VERIFY")
                assert data["question"]["question_id"] == "Q09"
            if i >= 0:
                samples[mode].append(
                    {
                        "pair": i + 1,
                        "position": len(pair) + 1,
                        "response": timer.last_ms,
                        "after_upload": (timer.received_ns - uploaded_ns) / 1e6 + timer.last_ms,
                        "connections": len(costs),
                        "checkout": costs[0],
                        "other": timer.last_ms - costs[0],
                        "shadow": scores[0],
                    }
                )
            assert data.pop("request_id") == rid
            if mode == "CONTEXT_V2":
                memory = data.pop("context")
                assert (
                    memory["profile"] == "CONTEXT_V2"
                    and memory["revision"] == 0
                    and memory["binding"]
                )
            else:
                assert "context" not in data
            pair.append(data)
            verify_saved(env, rid, mode, fixture)
            with env.purge.begin() as c:
                execute(c, "DELETE FROM analysis_requests WHERE request_id=:r", r=rid)
        assert pair[0] == pair[1]
    with env.app.begin() as c:
        version = c.exec_driver_sql("SHOW server_version_num").scalar_one()
    metadata = {
        "fixture": fixture,
        "context_comparison": context,
        "reuse_client": reuse_client,
        "pooled": pooled,
        "postgres": version,
        "p1": "PENDING",
        "shadow": True,
        "observations": True,
        "rule_bundle": load_bundle().digest,
        "v2_release": sample_knowledge.SAMPLE_DIGEST,
        "auto_release": retrieval.pin("TEST_R8"),
        "flex": flex.BUNDLE,
        "samples": samples,
    }
    with (OUT / label / f"{tag}.samples.json").open("x", encoding="utf8") as stream:
        json.dump(metadata, stream, indent=2)
