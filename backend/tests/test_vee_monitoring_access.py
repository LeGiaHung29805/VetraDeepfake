from uuid import uuid4

import pytest

from backend.app.storage.db import execute, one
from backend.app.vee import explain, sample_knowledge

from .conftest import person
from .test_system_monitoring import staff
from .test_vee_explain import confirmed
from .test_vee_local_context import send
from .test_vee_monitoring import (
    flags,
    m01_case,  # noqa: F401
    ops,
)


def test_m07_read_is_pure(env, monkeypatch):
    flags(monkeypatch)
    web, user, rid, path, s = confirmed(env)
    send(web, user, path, s, "finalize", explain="SUCCESS")
    op, _ = staff(env)

    def snapshot():
        with env.app.begin() as c:
            return one(
                c,
                """SELECT status,used_at,dispatched_at,completed_at,
            (SELECT count(*) FROM vee_monitoring_steps) n FROM vee_explain_attempts
            WHERE request_id=:r""",
                r=rid,
            )

    before = snapshot()
    assert before.status == "ACCEPTED" and before.used_at is None
    with monkeypatch.context() as patch:
        patch.setattr(explain, "project", lambda *_: pytest.fail("project called"))
        patch.setattr(explain, "lookup", lambda *_: pytest.fail("lookup called"))
        for _ in range(10):
            overview = ops(op)
            e = overview["vee"]["explain"]
            assert overview["vee"]["latency"]["EXPLAIN"]["n"] == 1
            assert overview["vee"]["latency"]["EXPLAIN_GATE"]["n"] >= 1
            assert e["reserved"] == e["dispatched"] == e["accepted_now"] == 1
            assert e["returned"] == e["provider_calls"] == 0
            tid = overview["case_traces"][0]["trace_id"]
            assert ops(op, tid)["vee"]["explain"] == "ACCEPTED"
    assert before == snapshot()
    assert web.get(path).json()["explanation"]["status"] == "READY"
    assert ops(op)["vee"]["explain"]["returned"] == 1
    with env.app.begin() as c:
        case = one(c, "SELECT * FROM analysis_requests WHERE request_id=:r", r=rid)
        explain.withdraw(c, case)
    assert ops(op)["vee"]["explain"]["SOURCE_REVOKED"] == 1
    trace = ops(op, tid)
    assert trace["vee"]["explain"] == "FALLBACK"
    lifecycle = [e["reason"] for e in trace["events"] if e["kind"] == "EXPLAIN"]
    assert (
        lifecycle.index("ACCEPTED")
        < lifecycle.index("RETURNED")
        < lifecycle.index("SOURCE_REVOKED")
    )


def test_m08_access(env, sample, monkeypatch):
    op, actor = staff(env)
    tid = ops(op)["case_traces"][0]["trace_id"]
    reviewer, _ = staff(env, "reviewer")
    ops(reviewer, tid, status=403)
    ops(reviewer, status=403)
    ops(op, str(uuid4()), status=404)
    from datetime import timedelta

    from backend.app.monitoring import vee_trace

    with monkeypatch.context() as patch:
        at = vee_trace.now() + timedelta(days=3650)
        patch.setattr(vee_trace, "now", lambda: at)
        ops(op, tid, status=404)
    foreign, other = staff(env, handle="outside")
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('other') RETURNING org_id"
        ).scalar_one()
        execute(c, "DELETE FROM role_grants WHERE principal_id=:id", id=other.id)
        execute(c, "UPDATE principals SET org_id=:o WHERE principal_id=:id", o=org, id=other.id)
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:id,:o,'operator')",
            id=other.id,
            o=org,
        )
    ops(foreign, tid, status=404)
    assert ops(foreign)["vee"]["sessions"] == 0
    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, publisher, "CARD", "K06", "SOURCE_WITHDRAWN")
    assert "K06" not in str(ops(op, tid))
    with env.purge.begin() as c:
        execute(
            c,
            "UPDATE analysis_requests SET deleted_at=clock_timestamp() WHERE request_id=:r",
            r=sample[2],
        )
    ops(op, tid, status=404)
    assert ops(op)["vee"]["sessions"] == 0
    with env.migrate.begin() as c:
        execute(c, "DELETE FROM role_grants WHERE principal_id=:id", id=actor.id)
    ops(op, status=403)


def test_reserved_no_dispatch(env, monkeypatch):
    from backend.app.vee import service

    flags(monkeypatch)
    owner, u, _rid, path, s = confirmed(env)
    monkeypatch.setattr(service, "dispatch_explain", lambda *args: None)
    send(owner, u, path, s, "finalize", explain="SUCCESS")
    web, _ = staff(env)
    e = ops(web)["vee"]["explain"]
    assert e["reserved"] == 1 and e["dispatched"] == 0 and e["provider_calls"] == 0
    assert e["reserved_now"] == 1
    from datetime import timedelta

    from backend.app.monitoring import vee_trace

    later = vee_trace.now() + timedelta(minutes=10)
    with monkeypatch.context() as clock:
        clock.setattr(vee_trace, "now", lambda: later)
        tid = ops(web)["case_traces"][0]["trace_id"]
        assert ops(web, tid)["vee"]["explain"] == "OVERDUE"
    assert ops(web)["vee"]["explain"]["reserved_now"] == 1


@pytest.mark.parametrize("lookup", ["HINT", "ERROR", "QUARANTINE", "REVOKED", "UNAVAILABLE"])
def test_m05_m07_explain_gate_trace(env, monkeypatch, lookup):
    flags(monkeypatch)
    owner, user, _, path, session = confirmed(env)
    monkeypatch.setattr(explain, "lookup", lambda *_: lookup)
    send(owner, user, path, session, "finalize", explain="SUCCESS")
    op, _ = staff(env)
    report = ops(op)
    v = report["vee"]
    assert v["explain"]["reserved"] == v["explain"]["provider_calls"] == 0
    reason = "QUESTION_ONLY" if lookup == "HINT" else lookup
    assert v["knowledge"]["EXPLAIN_GATE_" + reason] >= 1
    trace = ops(op, report["case_traces"][0]["trace_id"])
    assert any(
        e.get("context", {}).get("lookup") == lookup and e["reason"] == reason
        for e in trace["events"]
    )


def test_m09_db_disconnected_then_recovers(env, sample, monkeypatch):
    from sqlalchemy.exc import OperationalError

    web, _ = staff(env)
    before = ops(web)
    tid = before["case_traces"][0]["trace_id"]

    def disconnected():
        raise OperationalError(None, None, ConnectionError())

    with monkeypatch.context() as patch:
        patch.setattr(env.app, "connect", disconnected)
        for key in (None, tid):
            assert ops(web, key, status=503)["code"] == "STORAGE"
    assert ops(web)["vee"] == before["vee"]
    assert ops(web, tid)["vee"]["finalizations"] == 1
