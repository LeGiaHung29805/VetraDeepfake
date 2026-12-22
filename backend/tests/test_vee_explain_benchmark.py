"""Opt-in, paired ASGI/PostgreSQL benchmark of the fixture with V2 and EXPLAIN."""

import json
import math
import os
from pathlib import Path
from time import perf_counter_ns

import pytest
from fastapi.testclient import TestClient

from backend.app.jobs.runner import run_once
from backend.app.main import create_app

from .test_analysis_lifecycle import upload
from .test_identity_consent import client, signup
from .test_vee_explain_acceptance import saved
from .test_vee_local_context import send
from .test_vee_session_api import API, auth_headers, cmd_payload, open_session


class ResponseTimer:
    def __init__(self, app):
        self.app = app
        self.last_ms = None

    async def __call__(self, scope, receive, send_message):
        began = perf_counter_ns()
        sent_body = False

        async def observe(message):
            nonlocal sent_body
            if message["type"] == "http.response.body" and message.get("body") and not sent_body:
                self.last_ms = (perf_counter_ns() - began) / 1_000_000
                sent_body = True
            await send_message(message)

        await self.app(scope, receive, observe)


def summary(values):
    values = sorted(values)
    return {
        "n": len(values),
        "p50_ms": round(values[math.ceil(0.50 * len(values)) - 1], 3),
        "p95_ms": round(values[math.ceil(0.95 * len(values)) - 1], 3),
        "max_ms": round(values[-1], 3),
    }


@pytest.mark.skipif(os.getenv("VETRA_EXPLAIN_BENCH") != "1", reason="opt-in timing experiment")
def test_paired_v2_and_explain_latency(env, monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "1")
    monkeypatch.setenv("VETRA_VEE_PUBLISHED_KB", "0")
    enrollment = client(env)
    user = signup(enrollment, "explain-timing")
    timers = {}
    readers = {}
    for mode, flag in (("V2", "0"), ("EXPLAIN", "1")):
        monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", flag)
        timers[mode] = ResponseTimer(create_app(env.app, test=True))
        readers[mode] = TestClient(timers[mode], base_url="https://testserver")
        readers[mode].cookies.update(enrollment.cookies)

    def key_case():
        r = upload(enrollment, user, key=auth_headers(user)["Idempotency-Key"])
        assert r.status_code == 202, r.text
        rid = r.json()["request_id"]
        assert run_once(env.worker)
        path = "/web" + API + rid
        active = open_session(enrollment, user, path, "PAYMENT")
        assert active["decision"]["rule"] == "R06"
        return rid, path, active

    _, prompt_path, active = key_case()
    first = {"V2": [], "EXPLAIN": []}
    for pair in range(105):
        order = ("V2", "EXPLAIN") if pair % 2 == 0 else ("EXPLAIN", "V2")
        for mode in order:
            response = readers[mode].get(prompt_path)
            assert response.status_code == 200, response.text
            assert response.json()["decision"] == active["decision"]
            if pair >= 5:
                first[mode].append(timers[mode].last_ms)

    finalize = {"V2": [], "EXPLAIN": []}
    completion = {"SUCCESS": [], "BAD_GROUNDING": [], "TIMEOUT": []}
    expected = {
        "SUCCESS": ("ACCEPTED", None),
        "BAD_GROUNDING": ("FALLBACK", "INVALID_GROUNDING"),
        "TIMEOUT": ("FALLBACK", "TIMEOUT"),
    }
    for pair in range(19):
        order = ("V2", "EXPLAIN") if pair % 2 == 0 else ("EXPLAIN", "V2")
        scenario = tuple(expected)[(pair - 1) % 3]
        for mode in order:
            rid, path, active = key_case()
            current = send(
                enrollment,
                user,
                path,
                active,
                "answer",
                issue=active["question"]["issue"],
                selections=["CONFIRMED"],
            )
            body = cmd_payload(
                current, "finalize", **({"explain": scenario} if mode == "EXPLAIN" else {})
            )
            response = readers[mode].post(path + "/commands", json=body, headers=auth_headers(user))
            assert response.status_code == 200, response.text
            reply = response.json()
            assert reply["state"] == "FINALIZED"
            assert (
                reply["decision"] == current["decision"]
                and reply["technical"] == current["technical"]
            )
            if pair:
                finalize[mode].append(timers[mode].last_ms)
            row = saved(env, rid)
            if mode == "V2":
                assert row is None
                continue
            assert reply["explanation"] == {"status": "PENDING"}
            assert (row.status, row.reason) == expected[scenario]
            assert row.dispatched_at is not None
            if pair:
                completion[scenario].append(
                    (row.completed_at - row.reserved_at).total_seconds() * 1000
                )

    result = {
        "fixture": "EXPLAIN_PAY_V1",
        "first_action_api": {mode: summary(data) for mode, data in first.items()},
        "finalize_v2_api": {mode: summary(data) for mode, data in finalize.items()},
        "background_ms_from_reservation": {
            **{scenario: summary(data) for scenario, data in completion.items()},
            "all": summary([value for values in completion.values() for value in values]),
        },
        "external_calls": 0,
    }
    path = Path(__file__).parents[2] / "artifacts/vee-explain-acceptance/timing.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


@pytest.mark.skipif(os.getenv("VETRA_EXPLAIN_BENCH") != "1", reason="opt-in timing experiment")
def test_pause_first_action_with_p1_still_pending(env, monkeypatch):
    from backend.app.content_events.fixtures import evidence
    from backend.app.storage.db import one

    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "1")
    enrollment = client(env)
    user = signup(enrollment, "explain-pause-timing")
    received = upload(enrollment, user, "03-voice.mp4")
    assert received.status_code == 202
    rid = received.json()["request_id"]
    with env.worker.begin() as c:
        digest = one(c, "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r", r=rid)
        evidence(c, rid, digest.source_sha256)
    path = "/web" + API + rid
    start = open_session(enrollment, user, path)
    assert start["decision"]["action"] == "PAUSE"
    assert start["technical"]["attachment"] == "PENDING"
    captures = {}
    clients = {}
    results = {"V2": [], "EXPLAIN": []}
    for mode, flag in (("V2", "0"), ("EXPLAIN", "1")):
        monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", flag)
        captures[mode] = ResponseTimer(create_app(env.app, test=True))
        clients[mode] = TestClient(captures[mode], base_url="https://testserver")
        clients[mode].cookies.update(enrollment.cookies)
    for pair in range(105):
        order = ("V2", "EXPLAIN") if pair % 2 == 0 else ("EXPLAIN", "V2")
        for mode in order:
            response = clients[mode].get(path)
            assert response.status_code == 200
            body = response.json()
            assert body["decision"] == start["decision"] and body["explanation"] is None
            assert body["technical"]["attachment"] == "PENDING"
            if pair >= 5:
                results[mode].append(captures[mode].last_ms)
    assert saved(env, rid) is None
    data = {mode: summary(values) for mode, values in results.items()}
    target = Path(__file__).parents[2] / "artifacts/vee-explain-acceptance/timing-pause.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data))
