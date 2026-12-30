"""Pin the opt-in memory profile at creation, never on a later request."""

import pytest

from backend.app.storage.db import one
from backend.app.vee import service
from backend.app.vee.bundle import load_bundle

from .test_identity_consent import client
from .test_vee_local_context import send
from .test_vee_session_api import new_uploaded_case, open_session


@pytest.mark.parametrize("enabled", [False, True])
def test_profile_is_per_session_and_legacy_payload_survives(env, monkeypatch, enabled):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_CONTEXT_V2", str(int(enabled)))
    web, user, rid, path = new_uploaded_case(env)
    session = open_session(web, user, path, "AUTH")
    assert session["profile"] == "ENG03_44" and session["asked_count"] == 1
    assert session["question"]["question_id"] == "Q01"
    assert session["technical"]["attachment"] == "PENDING"
    assert session["explanation"] is None
    assert "risk_revision" not in session
    if enabled:
        assert session["context"]["profile"] == "CONTEXT_V2"
        assert session["context"]["revision"] == 0
        assert session["context"]["facts"] == []
    else:
        assert "context" not in session
    monkeypatch.setenv("VETRA_VEE_CONTEXT_V2", str(int(not enabled)))
    reopened = client(env)
    reopened.cookies.update(web.cookies)
    view = reopened.get(path).json()
    assert view.get("context") == session.get("context")
    extra = {"binding": view["context"]["binding"]} if enabled else {}
    urgent = send(reopened, user, path, view, "answer", issue=0, selections=["READ"], **extra)
    assert urgent["decision"]["rule"] == "R01"
    assert urgent["decision"]["action"] == "PAUSE"
    assert urgent["question"] is None
    assert urgent["technical"] == session["technical"]
    assert urgent["explanation"] is None
    assert urgent["asked_count"] == 1
    with env.app.begin() as c:
        row = one(c, "SELECT * FROM vee_session_versions WHERE request_id=:r AND version=1", r=rid)
        state = service._decode(row, load_bundle())
        assert state.risk_revision in (None, 1)
        assert state.auto is None and state.explain_profile is None
        assert ("memory" in row.state) == enabled
        assert state.version == 1


def test_m17_unchanged_and_shadow_ignores_preview(env, monkeypatch):
    from backend.app.jobs.runner import run_once

    from .test_vee_context_preview import preview
    from .test_vee_memory import enable, write

    enable(monkeypatch)
    for flag in ("EXPLAIN_SIMULATION", "MONITORING", "RISK_SHADOW"):
        monkeypatch.setenv("VETRA_VEE_" + flag, "1")
    monkeypatch.setenv("VETRA_VEE_AUTO_MISS", "0")
    web, user, rid, path = new_uploaded_case(env)
    assert run_once(env.worker)
    start = open_session(web, user, path, "PAYMENT")
    assert start["question"]["question_id"] == "Q10"
    assert start["context"]["facts"][0]["source"] == "DIRECT"

    def counts():
        with env.app.begin() as c:
            return tuple(
                one(
                    c,
                    """SELECT
            (SELECT count(*) FROM vee_session_versions WHERE request_id=:r),
            (SELECT count(*) FROM vee_explain_attempts WHERE request_id=:r),
            (SELECT count(*) FROM vee_monitoring_steps WHERE request_id=:r),
            (SELECT count(*) FROM vee_risk_shadow WHERE request_id=:r),
            (SELECT count(*) FROM idempotency_records WHERE request_id=:r)
            """,
                    r=rid,
                ).values()
            )

    initial = counts()
    assert initial[0] == 1 and initial[1] == 0 and min(initial[2:]) > 0
    draft = preview(web, user, path, start, text="Gọi số quen rồi, họ xác nhận")
    assert draft["selections"] == ["CONFIRMED"] and counts() == initial
    answer = write(web, user, path, start, "answer", 0, "CONFIRMED")
    assert answer["explanation"] == {"status": "AVAILABLE"}
    saved = counts()
    assert saved[1] == 0 and saved[3] > initial[3]
    preview(web, user, path, answer, text="Rút lời tôi đã kiểm tra")
    assert counts() == saved
    final = send(web, user, path, answer, "finalize", explain="SUCCESS")
    assert final["explanation"]["status"] == "PENDING"
    ready = web.get(path).json()
    assert ready["explanation"]["status"] == "READY" and ready["technical"] == start["technical"]
    assert counts()[1] == 1
    with env.app.begin() as c:
        saved_state = service._latest(c, rid).state
        assert saved_state["explain_profile"] and "auto" not in saved_state
        trace = one(
            c,
            "SELECT json_agg(s) AS evidence_rows FROM vee_monitoring_steps s WHERE request_id=:r",
            r=rid,
        ).evidence_rows
        assert all(
            value not in str(trace)
            for value in (
                saved_state["memory"]["facts"][0]["event"],
                draft["binding"],
                "Gọi số quen",
                "Rút lời tôi",
            )
        )
