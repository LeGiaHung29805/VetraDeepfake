"""Owner, transaction and monitoring boundaries. No external credentials or AI in CI."""

from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import perf_counter

import pytest
from fastapi.testclient import TestClient

from backend.app.jobs.runner import run_once
from backend.app.main import create_app
from backend.app.storage.db import one
from backend.app.vee import rag_lookup
from backend.app.vee.api_models import VeeRagOffer, VeeRagSource

from .test_analysis_lifecycle import upload
from .test_identity_consent import signup
from .test_system_monitoring import staff
from .test_vee_local_context import send
from .test_vee_memory import enable, write
from .test_vee_monitoring import flags, ops
from .test_vee_revision import progress
from .test_vee_session_api import API, auth_headers, open_session


class Local:
    mode = "TEST"

    def __init__(self):
        self.count = 0
        self.active = True
        self.entered, self.proceed = Event(), Event()
        self.proceed.set()

    def available(self):
        return self.active

    def offer(self, stage):
        return VeeRagOffer(
            release="a" * 64,
            stage=stage,
            interface="Phòng thử",
            questions=[{"code": "SAMPLE", "text": "Tìm tên người mời thực hành tại đâu?"}],
        )

    def lookup(self, stage, code, live, trace, deadline):
        assert live()
        self.count += 1
        self.entered.set()
        assert self.proceed.wait(6)
        if not live():
            return rag_lookup.Evidence("STALE")
        started = perf_counter()
        for phase in ("EMBED", "SELECT"):
            trace.record(phase, "RESERVED", "PENDING")
            trace.record(phase, "DISPATCHED", "PENDING")
            trace.record(phase, "RECORDED", start=started)
        trace.record("EVIDENCE", "RAG_GROUNDED", sources=1)
        return rag_lookup.Evidence(
            "SUPPORTED",
            (
                VeeRagSource(
                    reference="ab" * 6, title="Tên người mời thực hành", excerpt="Tên ở cột Gốm."
                ),
            ),
        )


def setup(env, monkeypatch, *, stage="DONE", provider=None, enabled=True):
    flags(monkeypatch)
    enable(monkeypatch)
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "0")
    monkeypatch.setenv("VETRA_VEE_RAG", "1" if enabled else "0")
    local = provider or Local()
    app = create_app(env.app, test=True, vee_rag=local)
    web = TestClient(app, base_url="https://testserver")
    user = signup(web, "rag-case")
    receipt = upload(web, user, "01-voice.mp4")
    assert receipt.status_code == 202
    rid = receipt.json()["request_id"]
    path = "/web" + API + rid
    opened = open_session(web, user, path, "SCREEN")
    assert "rag" not in opened
    assert run_once(env.worker)
    live = web.get(path).json()
    first = write(web, user, path, live, "answer", live["question"]["issue"], "YES")
    assert "rag" not in first
    child = progress(web, user, path, first)
    assert "rag" not in child
    stable = write(web, user, path, child, "answer", child["question"]["issue"], stage)
    return web, user, rid, path, stable, local


def lookup_body(view):
    return {
        "expected_version": view["version"],
        "binding": view["context"]["binding"],
        "bundle_digest": view["bundle_digest"],
        "release": "a" * 64,
        "code": "SAMPLE",
    }


def submit(web, user, path, view, *, key=None, **changes):
    return web.post(
        path + "/rag-lookup", json=lookup_body(view) | changes, headers=auth_headers(user, key)
    )


@pytest.mark.parametrize("stage", ["NOT_STARTED", "PREPARING", "DONE"])
def test_followup_is_read_only_and_observable(env, monkeypatch, stage):
    web, user, rid, path, view, lab = setup(env, monkeypatch, stage=stage)
    assert view["rag"]["stage"] == stage
    before = web.get(path).json()
    operator, _ = staff(env)
    base = ops(operator)
    trace_id = base["case_traces"][0]["trace_id"]
    result = submit(web, user, path, view)
    assert result.status_code == 200, result.text[:256]
    assert result.json()["status"] == "GROUNDED"
    latest = web.get(path).json()
    assert latest["rag"]["questions"] == [] and latest["rag"]["mode"] == "TEST"
    for k in ("context", "asked_count", "technical", "version", "answers", "decision", "knowledge"):
        assert latest[k] == before[k]
    assert submit(web, user, path, view).status_code == 409
    closed = send(web, user, path, latest, "finalize")
    assert closed["state"] == "FINALIZED" and "rag" not in closed
    assert submit(web, user, path, closed).status_code == 409
    summary = ops(operator)["vee"]
    agg = summary["rag"]
    assert agg["attempts"] == agg["grounded"] == agg["citations"] == 1
    assert agg["provider_calls"] == 0 and agg["test_calls"] == 2
    assert agg["blocked"] == 2 and agg["reserved"] == 2
    assert summary["finalizations"] == 1 and summary["explain"]["provider_calls"] == 0
    trace = ops(operator, trace_id)
    assert trace["vee"]["digest"]["cards"] == ["K39" if stage == "DONE" else "K35"]
    steps = [x for x in trace["events"] if (x.get("context") or {}).get("rag")]
    assert sum(x.get("reason") == "RAG_RETURNED" for x in steps) == 1
    assert all(x["revision"] == view["context"]["revision"] for x in steps)
    assert ops(operator)["vee"]["rag"] == agg and lab.count == 1
    with env.app.begin() as c:
        saved = one(
            c, "SELECT jsonb_agg(state) AS log FROM vee_session_versions WHERE request_id=:r", r=rid
        )
    for private in ("người mời thực hành", "cột Gốm", view["context"]["binding"], "SAMPLE"):
        assert private not in str(trace) + str(saved.log)


def test_rejected_queries_never_reach_provider(env, monkeypatch):
    web, user, _, path, view, lab = setup(env, monkeypatch)
    for changes, status in [
        ({"text": "lời khai riêng"}, 422),
        ({"code": "invalid?!"}, 422),
        ({"binding": "f" * 64}, 409),
        ({"release": "f" * 64}, 409),
        ({"bundle_digest": "0" * 64}, 409),
        ({"code": "UNLISTED"}, 409),
        ({"expected_version": view["version"] - 1}, 409),
    ]:
        assert submit(web, user, path, view, **changes).status_code == status
    other = TestClient(web.app, base_url="https://testserver")
    stranger = signup(other, "rag-stranger")
    assert submit(other, stranger, path, view).status_code == 404
    assert (
        web.post(
            path + "/rag-lookup",
            json=lookup_body(view),
            headers=auth_headers(user) | {"X-CSRF-Token": "bad"},
        ).status_code
        == 403
    )
    lab.active = False
    assert "rag" not in web.get(path).json()
    assert submit(web, user, path, view).status_code == 409
    assert not lab.count


def test_disabled_and_production_are_closed(env, monkeypatch):
    web, user, _, path, view, lab = setup(env, monkeypatch, enabled=False)
    assert not lab.count and "rag" not in view
    assert submit(web, user, path, view).status_code == 404
    monkeypatch.setenv("VETRA_VEE_RAG", "1")
    config = {"published_kb": False, "sample_kb": True, "context_enabled": True}
    assert rag_lookup.configure(lab, config, "https://localhost", False) is None
    assert rag_lookup.configure(lab, config, "https://localhost.example.org", True) is None
    for change in ({"published_kb": True}, {"context_enabled": False}, {"sample_kb": False}):
        assert rag_lookup.configure(lab, config | change, "https://localhost", True) is None
    lab.mode = "GEMINI"
    monkeypatch.setenv("CI", "true")
    assert rag_lookup.configure(lab, config, "https://localhost", True) is None


@pytest.mark.parametrize(
    "change", ["revoked", "replace", "retract", "finalize", "timeout", "disabled"]
)
def test_inflight_rag_cannot_block_or_overwrite_newer_evidence(env, monkeypatch, change):
    web, user, _, path, view, lab = setup(env, monkeypatch)
    if change == "timeout":
        monkeypatch.setattr(rag_lookup, "LIMIT", 0.65)
    lab.proceed.clear()
    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(submit, web, user, path, view, key="first")
        try:
            assert lab.entered.wait(4)
            if change == "timeout":
                assert task.result(3).json()["reason"] == "TIMEOUT"
            else:
                assert submit(web, user, path, view, key="first").status_code == 409
                assert submit(web, user, path, view, key="other").status_code == 409
                if change == "revoked":
                    lab.active = False
                elif change == "disabled":
                    monkeypatch.setenv("VETRA_VEE_RAG", "0")
                elif change == "finalize":
                    assert send(web, user, path, view, "finalize")["state"] == "FINALIZED"
                else:
                    issue = next(a["issue"] for a in view["answers"] if a["question_id"] == "Q11")
                    current = write(
                        web,
                        user,
                        path,
                        view,
                        change,
                        issue,
                        *(["PREPARING"] if change == "replace" else []),
                    )
                    assert current["version"] > view["version"]
                    assert current["technical"] == view["technical"]
        finally:
            lab.proceed.set()
        response = task.result(5)
    assert response.status_code == 200
    assert response.json()["status"] == "FALLBACK"
    assert not response.json()["sources"] and lab.count == 1


def test_unavailable_monitoring_does_not_block_local_decisions(env, monkeypatch):
    web, user, _, path, view, lab = setup(env, monkeypatch)
    monkeypatch.setenv("VETRA_VEE_MONITORING", "0")
    result = submit(web, user, path, view)
    assert result.json()["status"] == "GROUNDED"
    closed = send(web, user, path, view, "finalize")
    assert closed["state"] == "FINALIZED"
    assert closed["technical"] == view["technical"] and lab.count == 1


def test_redacted_observation_meter_and_missing_receipts():
    from types import SimpleNamespace
    from uuid import uuid4

    from pydantic import ValidationError

    from backend.app.monitoring.models import VeeStep
    from backend.app.monitoring.vee_rag import summarize

    turn = str(uuid4())

    def step(phase, reason, **kw):
        payload = {
            "kind": "KNOWLEDGE",
            "status": "OK",
            "reason": reason,
            "duration_ms": 2,
            "context": {
                "purpose": "RAG",
                "rag": {"turn": turn, "mode": "GEMINI", "phase": phase, **kw},
            },
        }
        VeeStep.model_validate(payload)
        return SimpleNamespace(request_id="case", **payload)

    rows = [
        step("EMBED", "RESERVED"),
        step("EMBED", "DISPATCHED"),
        step("EMBED", "RECORDED", input_tokens=20, output_tokens=0, tenths_micro_usd=40),
        step("SELECT", "DISPATCHED"),
        step("RESPONSE", "TIMEOUT", sources=0),
    ]
    agg = summarize(rows)
    assert agg["provider_calls"] == 2 and agg["unmetered"] == 1 and agg["test_calls"] == 0
    assert agg["tenths_micro_usd"] == 40 and agg["input_tokens"] == 20
    assert agg["fallback"] == 1 and agg["abstained"] == 0
    assert agg["latency"]["EMBED"]["n"] == 1
    assert agg["latency"]["SELECT"]["missing"] == 1
    assert agg["latency"]["SELECT"]["n"] == 0
    assert not agg["abstention_reasons"]
    rows.append(step("SELECT", "RECORDED", input_tokens=50, output_tokens=6, tenths_micro_usd=300))
    agg = summarize(rows)
    assert agg["provider_calls"] == 2 and not agg["unmetered"]
    assert agg["tenths_micro_usd"] == 340 and agg["input_tokens"] == 70
    assert agg["latency"]["SELECT"]["missing"] == 0
    assert agg["latency"]["SELECT"]["n"] == 1
    assert summarize(rows * 2) == agg == summarize(reversed(rows))
    skipped = step("GATE", "RAG_REPLAY")
    skipped.status = "SKIPPED"
    abstain = step("RESPONSE", "RAG_ABSTAIN", sources=0)
    assert summarize([skipped] * 2)["blocked_reasons"] == {"RAG_REPLAY": 1}
    assert summarize([abstain])["abstention_reasons"] == {"NOT_MEASURED": 1}
    check = step("EVIDENCE", "RAG_PARTIAL")
    partial = summarize([abstain, check] * 2)
    assert partial["abstention_reasons"] == {"RAG_PARTIAL": 1}
    assert partial["abstained"] == 1 and partial["blocked"] == 0
    for bad in (
        {"input_tokens": 1},
        {"title": "A"},
        {"query": "probe"},
        {"actor": "unknown"},
        {"vector": [0.5]},
    ):
        with pytest.raises(ValidationError):
            step("DENSE", "RECORDED", **bad)


def test_pause_and_unconfirmed_progress_cannot_dispatch(env, monkeypatch):
    flags(monkeypatch)
    enable(monkeypatch)
    monkeypatch.setenv("VETRA_VEE_RAG", "1")
    lab = Local()
    web = TestClient(create_app(env.app, test=True, vee_rag=lab), base_url="https://testserver")
    user = signup(web, "test-rag-pause")
    rid = upload(web, user).json()["request_id"]
    path = "/web" + API + rid
    initial = open_session(web, user, path, "AUTH")
    assert initial["question"]["question_id"] == "Q01"
    assert submit(web, user, path, initial).status_code == 409
    paused = write(web, user, path, initial, "answer", 0, "READ")
    assert paused["technical"]["attachment"] == "PENDING"
    assert paused["decision"]["action"] == "PAUSE" and paused["knowledge_deferred"]
    assert "rag" not in paused
    assert submit(web, user, path, paused).status_code == 409
    assert run_once(env.worker)
    latest = web.get(path + "?include_pause_knowledge=true").json()
    assert latest["knowledge"]["cards"][0]["id"] == "K06"
    assert latest["technical"]["attachment"] == "ATTACHED" and "rag" not in latest
    assert send(web, user, path, latest, "finalize")["state"] == "FINALIZED"
    operator, _ = staff(env)
    v = ops(operator)["vee"]
    assert v["rag"]["blocked"] == 2 and not v["rag"]["attempts"]
    assert not v["rag"]["test_calls"] and not v["rag"]["provider_calls"] and not lab.count
    assert v["finalizations"] == 1


@pytest.mark.parametrize("bad", ["empty", "duplicate", "wrong_type", "leaky", "unknown"])
def test_inconsistent_evidence_fails_closed(env, monkeypatch, bad):
    class Broken(Local):
        def lookup(self, stage, code, live, trace, deadline):
            one = VeeRagSource(reference="ab" * 6, title="Ví dụ", excerpt="Câu thử ẩn")
            sources = {
                "empty": (),
                "duplicate": (one, one),
                "wrong_type": ("invalid",),
                "leaky": (one,),
                "unknown": (),
            }
            reason = {"leaky": "NO_SUPPORT", "unknown": "INVALID"}.get(bad, "SUPPORTED")
            return rag_lookup.Evidence(reason, sources[bad])

    web, user, _, path, view, _ = setup(env, monkeypatch, provider=Broken())
    response = submit(web, user, path, view)
    assert response.status_code == 200
    assert response.json()["status"] == "FALLBACK"
    assert not response.json()["sources"] and "Câu thử ẩn" not in response.text
    assert send(web, user, path, view, "finalize")["state"] == "FINALIZED"
