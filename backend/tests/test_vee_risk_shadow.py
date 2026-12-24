"""HTTP, background delivery and PostgreSQL isolation for OR-A26."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute, rows
from backend.app.storage.transactions import Problem
from backend.app.vee import risk, risk_shadow, sample_knowledge

from .conftest import person
from .test_identity_consent import client, signup
from .test_model_contract_gate import bearer
from .test_vee_explain import confirmed, view
from .test_vee_local_context import option, send
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session

FLAG = "VETRA_VEE_RISK_SHADOW"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    for flag in (FLAG, "VETRA_VEE_V2_SAMPLES", "VETRA_VEE_V2_SAMPLE_KB"):
        monkeypatch.setenv(flag, "1")


def history(env, rid):
    with env.app.begin() as c:
        return rows(
            c,
            """SELECT snapshot,result FROM vee_risk_shadow
                WHERE request_id=:r ORDER BY evidence_revision,operation""",
            r=rid,
        )


def report(env, web, rid):
    token = bearer(env, web, realm="USER")
    with env.app.begin() as c:
        return risk_shadow.current_report(c, token, True, rid)


def bounds(env, web, rid):
    (item,) = report(env, web, rid)
    return item.result["low"], item.result["high"]


def test_h07_screen_replay_kb_withdrawal_and_purge(env):
    web, user, rid, path = new_uploaded_case(env)
    started = open_session(web, user, path, "SCREEN")
    assert started["technical"]["attachment"] == "PENDING"
    assert history(env, rid)[0].result["reason"] == "INSUFFICIENT"
    assert run_once(env.worker)
    active = view(web, path)
    assert active["technical"]["attachment"] == "ATTACHED"
    assert len(history(env, rid)) == 1
    body = cmd_payload(active, "answer", issue=0, selections=["YES"])
    sync = Barrier(2)

    def post(_):
        sync.wait()
        return web.post(path + "/commands", json=body, headers=auth_headers(user))

    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.map(post, range(2))
    assert a.status_code == b.status_code == 200
    before = a.json()
    replay = web.post(path + "/commands", json=body, headers=auth_headers(user))
    assert replay.status_code == 200 and replay.json() == before
    assert before == b.json()
    assert before["knowledge"]["cards"][0]["id"] == "K35"
    assert bounds(env, web, rid) == (45, 55)
    assert len(history(env, rid)) == 2
    prior = report(env, web, rid)
    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, publisher, "CARD", "K35", "EXPIRED")
    assert view(web, path)["knowledge"] is None
    assert report(env, web, rid) == prior
    assert bounds(env, web, rid) == (45, 55)
    opened = send(web, user, path, before, "open_context", **option(before, "Q11"))
    q = opened["question"]
    assert "PARTIAL" not in {o["code"] for o in q["options"]}
    send(web, user, path, opened, "answer", expected=422, issue=q["issue"], selections=["PARTIAL"])
    done = send(web, user, path, opened, "answer", issue=q["issue"], selections=["DONE"])
    assert bounds(env, web, rid) == (55, 55)
    assert done["knowledge"]["cards"][0]["id"] == "K39"
    edited = send(web, user, path, done, "replace", issue=q["issue"], selections=["PREPARING"])
    assert bounds(env, web, rid) == (48, 48)
    undone = send(web, user, path, edited, "retract", issue=q["issue"])
    assert bounds(env, web, rid) == (45, 55)
    lost = send(web, user, path, undone, "retract", issue=0)
    assert report(env, web, rid)[0].result["status"] == "NA"
    assert len(history(env, rid)) == 6
    for response in (before, opened, done, edited, undone, lost):
        assert response["technical"] == active["technical"]
        assert "risk" not in str(response).lower()
    stranger = client(env)
    signup(stranger, "shadow-stranger")
    with pytest.raises(Problem, match="NOT_FOUND"):
        report(env, stranger, rid)
    with env.purge.begin() as c:
        execute(c, "DELETE FROM analysis_requests WHERE request_id=:r", r=rid)
    assert not history(env, rid)


def test_h01_h02_and_failure_preserve_pause(env, monkeypatch):
    web, user, rid, path = new_uploaded_case(env, name="03-voice.mp4")
    assert run_once(env.worker)
    started = open_session(web, user, path)
    assert started["decision"]["action"] == "PAUSE"
    assert bounds(env, web, rid) == (90, 100)
    assert "risk" not in str(started).lower()
    q11 = send(web, user, path, started, "open_context", **option(started, "Q11"))
    issue = q11["question"]["issue"]
    done = send(web, user, path, q11, "answer", issue=issue, selections=["DONE"])
    assert bounds(env, web, rid) == (100, 100)

    def broken(_):
        raise RuntimeError("simulated")

    monkeypatch.setattr(risk, "score", broken)
    updated = send(web, user, path, done, "retract", issue=issue)
    assert updated["decision"] == started["decision"]
    assert updated["technical"] == started["technical"] == done["technical"] == q11["technical"]
    assert not report(env, web, rid)
    assert len(history(env, rid)) == 2


def test_old_session_is_not_retrofitted(env, monkeypatch):
    monkeypatch.delenv(FLAG)
    web, user, rid, path = new_uploaded_case(env)
    initial = open_session(web, user, path, "SCREEN")
    monkeypatch.setenv(FLAG, "1")
    open_session(web, user, path, "SCREEN")
    send(web, user, path, initial, "answer", issue=0, selections=["YES"])
    assert history(env, rid) == []


def test_late_disabled_and_duplicate_callbacks(env, monkeypatch):
    original = risk_shadow.dispatch
    queue = []
    monkeypatch.setattr(risk_shadow, "dispatch", lambda *args: queue.append(args))
    web, user, rid, path = new_uploaded_case(env)
    initial = open_session(web, user, path, "SCREEN")
    send(web, user, path, initial, "answer", issue=0, selections=["YES"])
    assert len(queue) == 2
    original(*queue[0])
    assert history(env, rid) == []
    monkeypatch.setenv(FLAG, "0")
    original(*queue[1])
    assert history(env, rid) == []
    monkeypatch.setenv(FLAG, "1")
    original(*queue[1])
    original(*queue[1])
    assert len(history(env, rid)) == 1
    monkeypatch.setenv(FLAG, "0")
    assert report(env, web, rid) == []


def test_explain_result_and_withdraw_do_not_rescore(env, monkeypatch):
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "1")
    web, user, rid, path, checked = confirmed(env)
    before = report(env, web, rid)
    assert before and before[0].result["low"] == 55
    send(web, user, path, checked, "finalize", explain="SUCCESS")
    assert view(web, path)["explanation"]["status"] == "READY"
    assert report(env, web, rid) == before
    assert (
        web.post(path + "/explanation/withdraw", json={}, headers=auth_headers(user)).status_code
        == 200
    )
    assert report(env, web, rid) == before


def test_failed_first_snapshot_with_pending_p1(env, monkeypatch, caplog):
    from backend.app.content_events.fixtures import evidence
    from backend.app.storage.db import one

    web, user, rid, path = new_uploaded_case(env, name="03-voice.mp4")
    with env.worker.begin() as c:
        row = one(c, "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r", r=rid)
        evidence(c, rid, row.source_sha256)

    def fail(_):
        raise RuntimeError("private-debug-value")

    monkeypatch.setattr(risk, "score", fail)
    before = open_session(web, user, path)
    assert before["decision"]["action"] == "PAUSE"
    assert before["technical"]["attachment"] == "PENDING"
    assert before["question"] is None and before["asked_count"] == 0
    assert not history(env, rid)
    assert "VEE_RISK_FAILED" in caplog.text and "private-debug-value" not in caplog.text


def test_reversed_p1_and_source_hint_do_not_recompute(env, monkeypatch):
    from backend.app.vee import service

    web, user, rid, path = new_uploaded_case(env, name="03-voice.mp4")
    assert run_once(env.worker)
    original = service.technical
    value = 0.01

    def technical(*args):
        result = original(*args)
        result["result"]["p1"] = value
        return result

    monkeypatch.setattr(service, "technical", technical)
    before = open_session(web, user, path)
    saved = report(env, web, rid)
    assert saved and before["technical"]["result"]["p1"] == 0.01
    value = 0.99
    after = view(web, path)
    assert after["technical"]["result"]["p1"] == 0.99
    q07 = send(web, user, path, after, "open_context", **option(after, "Q07"))
    final = send(
        web, user, path, q07, "answer", issue=q07["question"]["issue"], selections=["POST"]
    )
    assert before["decision"] == after["decision"] == final["decision"]
    assert history(env, rid) == report(env, web, rid) == saved


def test_no_late_delivery_after_logout(env, monkeypatch):
    from .test_identity_consent import U

    original = risk_shadow.dispatch
    pending = []
    monkeypatch.setattr(risk_shadow, "dispatch", lambda *args: pending.append(args))
    web, user, rid, path = new_uploaded_case(env)
    open_session(web, user, path, "SCREEN")
    assert web.post(U + "/auth/logout", json={}, headers=auth_headers(user)).status_code == 204
    assert len(pending) == 1
    original(*pending[0])
    assert history(env, rid) == []


def test_no_shadow_table_keeps_v2_available(env):
    with env.migrate.begin() as c:
        execute(c, "ALTER TABLE vee_risk_shadow RENAME TO hidden_risk_shadow")
    web, user, _, path = new_uploaded_case(env)
    started = open_session(web, user, path, "AUTH")
    assert started["question"]["question_id"] == "Q01"
    updated = send(web, user, path, started, "answer", issue=0, selections=["READ"])
    assert updated["decision"]["action"] == "PAUSE"


def test_web_transaction_is_released_before_shadow(env, monkeypatch):
    from backend.app.access import auth
    from backend.app.vee import service

    web, user, rid, path = new_uploaded_case(env)
    headers = auth_headers(user)
    mixed = web.post(path, json={}, headers=headers | {"Authorization": "Bearer invalid"})
    assert mixed.status_code == 403 and mixed.json()["code"] == "WEB_AUTH"
    bad = web.post(path, json={}, headers=headers | {"X-CSRF-Token": "invalid"})
    assert bad.status_code == 403 and bad.json()["code"] == "CSRF"

    opened = []
    connect = env.app.connect
    identity = auth.web_identity
    start = service.start
    dispatch = risk_shadow.dispatch

    def checkout(*args, **kwargs):
        connection = connect(*args, **kwargs)
        opened.append(connection)
        return connection

    def authenticate(c, *args):
        assert len(opened) == 1 and c is opened[0]
        return identity(c, *args)

    def apply(c, *args, **kwargs):
        assert c is opened[0] and c.in_transaction()
        return start(c, *args, **kwargs)

    def background(*args):
        from backend.app.storage import db

        assert db._command_settings.get() is None
        assert len(opened) == 1 and opened[0].closed
        dispatch(*args)

    with monkeypatch.context() as patch:
        patch.setattr(env.app, "connect", checkout)
        patch.setattr(auth, "web_identity", authenticate)
        patch.setattr(service, "start", apply)
        patch.setattr(risk_shadow, "dispatch", background)
        open_session(web, user, path, "SCREEN")

    # Optional observations get a separate connection after response and Shadow.
    from backend.app.monitoring.vee_steps import enabled

    assert len(opened) == 2 + int(enabled()) and all(c.closed for c in opened)
    assert len(history(env, rid)) == 1


def test_commit_failure_never_publishes_success_or_schedules_shadow(env, monkeypatch):
    from sqlalchemy import event
    from sqlalchemy.exc import SQLAlchemyError

    web, user, rid, path = new_uploaded_case(env)
    dispatched = []
    monkeypatch.setattr(risk_shadow, "dispatch", lambda *args: dispatched.append(True))

    def fail_commit(connection):
        raise SQLAlchemyError("simulated failure")

    event.listen(env.app, "commit", fail_commit)
    try:
        failed = web.post(path, json={"topic": "SCREEN"}, headers=auth_headers(user, "retry"))
    finally:
        event.remove(env.app, "commit", fail_commit)
    assert failed.status_code == 503
    assert not dispatched and not history(env, rid)
    assert web.get(path).status_code == 404
    assert open_session(web, user, path, "SCREEN", key="retry")["version"] == 0
    assert dispatched == [True]


def test_live_recovery_gate_precedes_both_vee_transports(env, monkeypatch):
    from backend.app.access import auth

    web, user, rid, path = new_uploaded_case(env)
    direct = path.removeprefix("/web")
    headers = auth_headers(user, "gate-retry")

    def forbidden(*args, **kwargs):
        pytest.fail("auth ran before the live recovery check")

    with monkeypatch.context() as patch:
        patch.setattr(auth, "web_identity", forbidden)
        patch.setattr(auth, "bearer", forbidden)
        with env.migrate.begin() as c:
            execute(c, "UPDATE recovery_state SET state='LOCKED'")
        for route in (path, direct):
            for method, suffix in (
                ("POST", ""),
                ("GET", ""),
                ("POST", "/commands"),
                ("POST", "/explanation/withdraw"),
            ):
                response = web.request(method, route + suffix, headers=headers, json={})
                assert response.status_code == 503
                assert response.json()["code"] == "RECOVERY_PENDING"
        assert web.get(path + "/unknown").status_code == 503
        assert web.get("/api/v1/deepfake/assessments").status_code == 503
        with env.migrate.begin() as c:
            execute(c, "UPDATE recovery_state SET state='READY'")
            execute(c, "ALTER TABLE inference_results RENAME TO missing_inference")
        for route in (path, direct):
            response = web.post(route, json={}, headers=headers)
            assert response.status_code == 503
            assert response.json()["code"] == "SCHEMA_UPGRADE_REQUIRED"
        with env.migrate.begin() as c:
            execute(c, "ALTER TABLE missing_inference RENAME TO inference_results")
    assert not history(env, rid)
    assert open_session(web, user, path, "SCREEN", key="gate-retry")["version"] == 0


def test_settings_not_retained_across_commands_or_errors(monkeypatch):
    from backend.app.storage import db

    monkeypatch.setenv("LOCALAPPDATA", "unused")
    monkeypatch.delenv("VETRA_TEST_EXAMPLE", raising=False)
    values = iter(["first", "second", "third"])
    monkeypatch.setattr(db, "dotenv_values", lambda _: {"VETRA_TEST_EXAMPLE": next(values)})
    with pytest.raises(Problem), db.command_settings():
        assert db.setting("EXAMPLE", True) == db.setting("EXAMPLE", True) == "first"
        raise Problem(409, "CONFLICT")
    with db.command_settings():
        assert db.setting("EXAMPLE", True) == "second"
    assert db.setting("EXAMPLE", True) == "third"
