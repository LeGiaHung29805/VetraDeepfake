"""Agent 001 through actual HTTP, isolated Alembic schema, and the fixture worker."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from sqlalchemy.exc import ProgrammingError

from backend.app.inference.records import recorded
from backend.app.jobs.inference_worker import commit
from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Actor, Problem

from .test_analysis_lifecycle import W, upload
from .test_identity_consent import U, client, signup
from .test_inference_worker import setup, start
from .test_model_contract_gate import bearer

API = U + "/vee/v2/sessions/"


def auth_headers(user, key=None):
    return {
        "Origin": "https://testserver",
        "X-CSRF-Token": user["csrf_token"],
        "Idempotency-Key": key or uuid4().hex,
    }


def new_uploaded_case(env, *, name="01-voice.mp4"):
    web = client(env)
    user = signup(web, "vee-owner")
    job = upload(web, user, name)
    assert job.status_code == 202, job.text
    request_id = job.json()["request_id"]
    return web, user, request_id, "/web" + API + request_id


def cmd_payload(session, op, **values):
    return dict(
        bundle_digest=session["bundle_digest"],
        expected_version=session["version"],
        client_event_id=str(uuid4()),
        op=op,
        **values,
    )


def open_session(web, user, path, topic=None, *, key=None):
    result = web.post(path, json={"topic": topic}, headers=auth_headers(user, key))
    assert result.status_code == 200, result.text
    return result.json()


def test_persists_after_restart_and_keeps_technical_snapshot(env):
    web, user, rid, path = new_uploaded_case(env)
    body = open_session(web, user, path, "SCREEN", key="start-vee")
    assert body["technical"]["attachment"] == "PENDING"
    assert body["technical"]["result"] is None
    assert body["decision"]["action"] == "INSUFFICIENT"
    assert body["question"]["question_id"] == "Q15"
    payload = cmd_payload(body, "answer", issue=body["question"]["issue"], selections=["YES"])
    result = web.post(path + "/commands", json=payload, headers=auth_headers(user, "screen-answer"))
    assert result.status_code == 200, result.text
    assert result.json()["decision"]["action"] == "VERIFY"
    assert result.json()["accepted_version"] == 1
    assert run_once(env.worker)
    restarted = client(env)
    restarted.cookies.update(web.cookies)
    response = restarted.get(path)
    assert response.status_code == 200, response.text
    saved = response.json()
    assert saved["version"] == 1 and saved["accepted_version"] is None
    assert saved["answers"][0]["selections"] == ["YES"]
    frozen = saved["technical"]
    assert frozen["attachment"] == "ATTACHED" and frozen["result"]["p1"] == 0.79
    assert frozen["detail"] == "LEGACY" and frozen["committed_at"]
    finalized = cmd_payload(saved, "finalize")
    final = restarted.post(path + "/commands", json=finalized, headers=auth_headers(user))
    assert final.status_code == 200 and final.json()["state"] == "FINALIZED"
    reopen = cmd_payload(final.json(), "reopen")
    edited = restarted.post(path + "/commands", json=reopen, headers=auth_headers(user))
    assert edited.status_code == 200 and edited.json()["question"] is None
    retract = cmd_payload(edited.json(), "retract", issue=body["question"]["issue"])
    undone = restarted.post(path + "/commands", json=retract, headers=auth_headers(user))
    assert undone.status_code == 200 and undone.json()["decision"]["action"] == "INSUFFICIENT"
    assert undone.json()["technical"] == frozen and undone.json()["asked_count"] == 1
    retry = restarted.post(
        path + "/commands", json=payload, headers=auth_headers(user, "retry-new-key")
    )
    assert retry.status_code == 200 and retry.json()["accepted_version"] == 1
    assert retry.json()["version"] == 4 and retry.json()["answers"] == []
    assert retry.json()["technical"] == frozen
    start_retry = open_session(restarted, user, path, "SCREEN", key="start-vee")
    assert (start_retry["accepted_version"], start_retry["version"]) == (0, 4)

    with env.app.begin() as c:
        assert one(c, "SELECT score FROM p1_assessments WHERE request_id=:r", r=rid).score == 0.79
        assert (
            one(c, "SELECT COUNT(*) AS n FROM vee_session_versions WHERE request_id=:r", r=rid).n
            == 5
        )


def test_owner_org_csrf_and_deleted_case_block_even_retries(env):
    web, user, rid, path = new_uploaded_case(env)
    other = client(env)
    stranger = signup(other, "vee-stranger")
    assert other.post(path, json={}, headers=auth_headers(stranger)).status_code == 404
    denied = web.post(
        path, json={}, headers={"Origin": "https://testserver", "Idempotency-Key": "x"}
    )
    assert denied.status_code == 403
    body = open_session(web, user, path)
    stop = cmd_payload(body, "stop")
    headers = auth_headers(user, "stop")
    assert web.post(path + "/commands", json=stop, headers=headers).status_code == 200
    assert other.get(path).status_code == 404
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('vee-other') RETURNING org_id"
        ).scalar_one()
        execute(
            c, "UPDATE principals SET org_id=:org WHERE principal_id=:u", org=org, u=stranger["id"]
        )
    assert other.get(path).status_code == 404
    assert (
        other.post(path + "/commands", json=stop, headers=auth_headers(stranger)).status_code == 404
    )
    assert client(env).get(API + rid).status_code == 401
    good_bearer = bearer(env, web, realm="USER")
    machine = client(env)
    assert (
        machine.get(API + rid, headers={"Authorization": "Bearer " + good_bearer}).status_code
        == 200
    )
    logout = web.post(U + "/auth/logout", json={}, headers=auth_headers(user))
    assert logout.status_code == 204
    assert (
        machine.get(API + rid, headers={"Authorization": "Bearer " + good_bearer}).status_code
        == 401
    )
    login = web.post(
        U + "/auth/login",
        json={"handle": "vee-owner", "password": "only-a-test-password"},
        headers={"Origin": "https://testserver", "Idempotency-Key": "new-login"},
    )
    assert login.status_code == 200
    gone = web.delete(W + "/jobs/" + rid, headers=auth_headers(login.json()))
    assert gone.status_code == 202, gone.text
    assert web.get(path).status_code == 404
    assert (
        web.post(
            path + "/commands", json=stop, headers=auth_headers(login.json(), "stop")
        ).status_code
        == 404
    )


def test_two_tabs_only_one_command_and_duplicate_receipt(env):
    web, user, _, path = new_uploaded_case(env)
    current = open_session(web, user, path, "PAYMENT")
    a = cmd_payload(current, "stop")
    b = cmd_payload(current, "finalize")
    barrier = Barrier(2)

    first, second = client(env), client(env)
    for tab in (first, second):
        tab.cookies.update(web.cookies)

    def send(tab, payload):
        barrier.wait(timeout=10)
        return tab.post(path + "/commands", json=payload, headers=auth_headers(user))

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(send, (first, second), (a, b)))
    assert sorted(res.status_code for res in results) == [200, 409]
    winner = a if results[0].status_code == 200 else b
    conflict = results[1] if results[0].status_code == 200 else results[0]
    assert conflict.json()["code"] == "VEE_STALE_VERSION"
    duplicate = web.post(path + "/commands", json=winner, headers=auth_headers(user, "repeat"))
    assert duplicate.status_code == 200 and duplicate.json()["version"] == 1
    assert (
        web.post(
            path + "/commands", json=winner | {"op": "reopen"}, headers=auth_headers(user, "repeat")
        ).json()["code"]
        == "KEY_CONFLICT"
    )
    assert (
        web.post(
            path + "/commands", json=winner | {"op": "reopen"}, headers=auth_headers(user)
        ).json()["code"]
        == "VEE_EVENT_CONFLICT"
    )


def test_canonical_auth_when_analysis_finishes_closes_pending_question(env):
    web, user, _, path = new_uploaded_case(env, name="03-voice.mp4")
    before = open_session(web, user, path, "SCREEN")
    assert before["question"]["question_id"] == "Q15"
    assert run_once(env.worker)
    current = web.get(path).json()
    assert current["decision"]["action"] == "PAUSE" and current["question"] is None
    assert current["version"] == 0 and current["asked_count"] == 1
    answer = cmd_payload(before, "answer", issue=0, selections=["YES"])
    response = web.post(path + "/commands", json=answer, headers=auth_headers(user))
    assert response.status_code == 409 and response.json()["code"] == "VEE_ISSUE_CLOSED"


@pytest.mark.parametrize("mode", ["B3", "B2", "NONE"])
def test_attaches_measured_wire_and_preserves_missing_states(env, tmp_path, mode):
    from backend.app.inference.execution import Task

    from .fakes.inference_runtime import measured

    web = client(env)
    user = signup(web, "vee-measured")
    s = setup(env, tmp_path)
    rid = s.new(Actor(user["id"], env.a.org, test=True))
    path = "/web" + API + str(rid)
    open_session(web, user, path)
    job, ctx, _ = start(env, s, rid)
    channels = measured(
        Task(ctx, s.bundle, s.config, s.source, s.config.workspace_root), mode=mode
    )["channels"]
    with env.worker.begin() as c:
        commit(c, job, ctx, s.bundle, channels)
    with env.app.begin() as c:
        original = recorded(c, rid)
    out = web.get(path)
    assert out.status_code == 200, out.text
    tech = out.json()["technical"]
    assert tech["attachment"] == "ATTACHED" and tech["detail"] == "SNAPSHOT"
    assert tech["result"] == original.model_dump(mode="json")
    assert (tech["result"]["p1"] is None) == (mode != "B3")
    assert out.json()["decision"]["action"] == "INSUFFICIENT"


def test_state_is_append_only_and_erased_with_case(env):
    web, user, rid, path = new_uploaded_case(env)
    open_session(web, user, path)
    with pytest.raises(ProgrammingError), env.app.begin() as c:
        execute(c, "UPDATE vee_session_versions SET state='{}' WHERE request_id=:r", r=rid)
    with env.purge.begin() as c:
        execute(c, "DELETE FROM analysis_requests WHERE request_id=:r", r=rid)
    with env.app.begin() as c:
        assert one(c, "SELECT 1 FROM vee_session_versions WHERE request_id=:r", r=rid) is None


def test_invalid_bundle_choice_and_rollback_do_not_advance_version(env, monkeypatch):
    from backend.app.vee import service

    web, user, _, path = new_uploaded_case(env)
    current = open_session(web, user, path, "INSTALL")
    assert current["question"]["question_id"] == "Q14"
    payload = cmd_payload(current, "answer", issue=0, selections=["YES"])

    def send(body, key=None):
        return web.post(path + "/commands", json=body, headers=auth_headers(user, key))

    assert send(payload | {"bundle_digest": "0" * 64}).json()["code"] == "VEE_BUNDLE_MISMATCH"
    assert send(payload | {"issue": 1}).json()["code"] == "VEE_ISSUE_CLOSED"
    assert send(payload | {"selections": ["YES", "YES"]}).status_code == 422
    assert send(payload | {"p1": 0.1}).status_code == 422

    def unavailable(*args, **kwargs):
        raise Problem(503, "STORAGE")

    with monkeypatch.context() as patch:
        patch.setattr(service, "_view", unavailable)
        assert send(payload, "keep-key").status_code == 503
    still = web.get(path).json()
    assert still["version"] == 0 and still["answers"] == []
    response = send(payload, "keep-key")
    assert response.status_code == 200 and response.json()["version"] == 1


def test_expired_case_cannot_read_or_reuse_receipt(env, monkeypatch):
    from backend.app.access import scope

    web, user, rid, path = new_uploaded_case(env)
    state = open_session(web, user, path)
    stop = cmd_payload(state, "stop")
    headers = auth_headers(user, "once")
    assert web.post(path + "/commands", json=stop, headers=headers).status_code == 200
    with env.app.begin() as c:
        expires = one(
            c, "SELECT expires_at FROM analysis_requests WHERE request_id=:r", r=rid
        ).expires_at
    monkeypatch.setattr(scope, "now", lambda: expires + timedelta(seconds=1))
    assert web.get(path).status_code == 404
    assert web.post(path + "/commands", json=stop, headers=headers).status_code == 404


def test_failed_job_has_no_p1(env):
    web, user, rid, path = new_uploaded_case(env)
    open_session(web, user, path)
    with env.worker.begin() as c:
        execute(
            c,
            "UPDATE analysis_requests SET state='FAILED',reason_code='DECODE_FAILED' WHERE request_id=:r",
            r=rid,
        )
    result = web.get(path)
    assert result.status_code == 200, result.text
    technical = result.json()["technical"]
    assert technical["attachment"] == "UNAVAILABLE"
    assert technical["result"] is None and technical["reason"] == "DECODE_FAILED"


def test_trusted_urgent_evidence_can_show_before_p1(env):
    from backend.app.content_events.fixtures import evidence

    web, user, rid, path = new_uploaded_case(env, name="03-voice.mp4")
    with env.worker.begin() as c:
        row = one(c, "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r", r=rid)
        evidence(c, rid, row.source_sha256)
    session = open_session(web, user, path, "SCREEN")
    assert session["technical"]["attachment"] == "PENDING"
    assert session["technical"]["result"] is None
    assert session["decision"]["rule"] == "R01"
    assert session["question"] is None and session["asked_count"] == 0


def test_only_vee_requires_m15(db):
    from backend.app.analysis.service import seed

    db.upgrade("m14")
    with db.migrate.begin() as c:
        seed(c)
    web = client(db)
    user = signup(web, "vee-migration")
    job = upload(web, user)
    assert job.status_code == 202
    rid = job.json()["request_id"]
    path = "/web" + API + rid
    interrupted = web.post(path, json={}, headers=auth_headers(user, "m15"))
    assert interrupted.status_code == 503
    assert interrupted.json()["code"] == "VEE_SCHEMA_UPGRADE_REQUIRED"
    assert web.get(W + "/jobs/" + rid).status_code == 200
    db.upgrade()
    assert open_session(web, user, path, key="m15")["version"] == 0
