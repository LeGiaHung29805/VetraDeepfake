"""EX-01 through EX-14. Inject faults only at the lookup, clock and adapter boundaries."""

import asyncio
import json
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from socket import socket
from uuid import UUID

import pytest

from backend.app.access import scope
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Problem, lock
from backend.app.vee import explain, explain_response, service

from .conftest import person
from .test_identity_consent import U, client
from .test_vee_explain import confirmed, view
from .test_vee_local_context import option, send
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session

pytestmark = pytest.mark.usefixtures("simulation")
VALID = {
    "sentences": [
        {"variant_id": "PAY_IN_VIDEO", "refs": ["E1"]},
        {"variant_id": "USER_CONTACT_CONFIRMED", "refs": ["U1"]},
    ]
}
VARIANTS = [line["variant_id"] for line in VALID["sentences"]]


@pytest.fixture
def simulation(monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "1")


@pytest.fixture
def queue(monkeypatch):
    pending = []
    original = service.dispatch_explain
    monkeypatch.setattr(service, "dispatch_explain", lambda *args: pending.append(args))
    return pending, original


def saved(env, rid):
    with env.app.begin() as c:
        return one(c, "SELECT * FROM vee_explain_attempts WHERE request_id=:r", r=rid)


def attempt_view(web, path, reason):
    shown = view(web, path)
    assert shown["explanation"] == {"status": "FALLBACK", "reason": reason}
    assert "sentences" not in shown["explanation"]
    return shown


def revoke_fixture(env):
    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
    with env.app.begin() as c:
        prefix = f"vee-explain:{publisher.org}:"
        lock(c, prefix)
        execute(
            c,
            """INSERT INTO ku_revocations(target_kind,target_id,reason,effective_at,actor_id)
            VALUES('SOURCE',:target,'SOURCE_WITHDRAWN',clock_timestamp(),:a)""",
            target=prefix + explain.SOURCE,
            a=publisher.id,
        )


def claim_pending(args):
    db, *scope = args
    with db.begin() as c:
        return explain.claim(c, *service._dispatch_context(c, *scope))


def complete_pending(args):
    db, *scope = args
    with db.begin() as c:
        explain.finish(c, *service._dispatch_context(c, *scope), VARIANTS, None)


def test_ex02_match_q11_supersedes_q15_without_explain(env):
    web, user, rid, path = new_uploaded_case(env)
    active = open_session(web, user, path, "SCREEN")
    before = send(web, user, path, active, "answer", issue=0, selections=["YES"])
    assert before["knowledge"]["cards"][0]["id"] == "K35"
    context = send(web, user, path, before, "open_context", **option(before, "Q11"))
    after = send(
        web, user, path, context, "answer", issue=context["question"]["issue"], selections=["DONE"]
    )
    assert after["knowledge"]["cards"][0]["id"] == "K39"
    result = send(web, user, path, after, "finalize", explain="SUCCESS")
    assert result["explanation"] is None and result["knowledge"] == after["knowledge"]
    assert saved(env, rid) is None


@pytest.mark.parametrize("lookup", ["HINT", "ERROR", "QUARANTINE", "REVOKED", "UNAVAILABLE"])
def test_ex03_only_miss_accepts_a_lookup_result(env, monkeypatch, lookup):
    web, user, rid, path, current = confirmed(env)
    monkeypatch.setattr(explain, "lookup", lambda *_: lookup)
    closed = send(web, user, path, current, "finalize", explain="SUCCESS")
    assert closed["explanation"] is None and closed["question"] is None
    assert closed["decision"] == current["decision"] and closed["technical"] == current["technical"]
    assert saved(env, rid) is None


@pytest.mark.parametrize(
    "direct,negated,action",
    [
        ({"PAY", "PRESS"}, set(), "PAUSE"),
        (set(), set(), "INSUFFICIENT"),
        (set(), {"PAY"}, "NO_MATCH"),
        ({"PAY"}, {"PAY"}, "VERIFY"),
    ],
)
def test_ex04_policy_and_conflict_gate(env, monkeypatch, direct, negated, action):
    web, user, rid, path, current = confirmed(env)
    load = service.with_current_evidence

    def inject(c, case, state):
        stub = load(c, case, state)
        scope = replace(stub.base[0], direct=frozenset(direct), negated=frozenset(negated))
        return replace(stub, base=(scope,))

    monkeypatch.setattr(service, "with_current_evidence", inject)
    current = view(web, path)
    assert current["decision"]["action"] == action
    closed = send(web, user, path, current, "finalize", explain="SUCCESS")
    assert closed["explanation"] is None and closed["decision"] == current["decision"]
    assert saved(env, rid) is None


@pytest.mark.parametrize("mode", ["PENDING", "STOP"])
def test_ex04_unanswered_or_stopped(env, mode):
    web, user, rid, path = new_uploaded_case(env)
    active = open_session(web, user, path, "PAYMENT")
    assert active["question"]["question_id"] == "Q10"
    if mode == "STOP":
        active = send(web, user, path, active, "stop")
    closed = send(web, user, path, active, "finalize", explain="SUCCESS")
    assert closed["explanation"] is None
    assert saved(env, rid) is None


def test_ex05_disabled_first_finalize_cannot_reopen_budget(env, monkeypatch):
    web, user, rid, path, current = confirmed(env)
    with monkeypatch.context() as flags:
        flags.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "0")
        disabled = client(env)
    disabled.cookies.update(web.cookies)
    closed = send(disabled, user, path, current, "finalize", explain="SUCCESS")
    assert closed["explanation"] is None
    reopened = send(web, user, path, closed, "reopen")
    assert send(web, user, path, reopened, "finalize", explain="SUCCESS")["explanation"] is None
    assert saved(env, rid) is None


def test_ex06_after_first_finalize_another_device_reads_the_same_result(env):
    web, user, rid, path, current = confirmed(env)
    original = cmd_payload(current, "finalize", explain="SUCCESS")
    assert (
        web.post(path + "/commands", json=original, headers=auth_headers(user)).status_code == 200
    )
    device = client(env)
    assert (
        device.post(
            U + "/auth/login",
            json={"handle": "vee-owner", "password": "only-a-test-password"},
            headers={"Origin": "https://testserver", "Idempotency-Key": "new-device"},
        ).status_code
        == 200
    )
    assert view(device, path)["explanation"] == view(web, path)["explanation"]
    dispatched = saved(env, rid).dispatched_at
    assert (
        web.post(path + "/commands", json=original, headers=auth_headers(user)).status_code == 200
    )
    assert saved(env, rid).dispatched_at == dispatched


@pytest.mark.parametrize("late", [timedelta(0), timedelta(milliseconds=1)])
def test_ex07_valid_result_at_or_after_deadline_is_discarded(env, queue, monkeypatch, late):
    web, user, rid, path, current = confirmed(env)
    send(web, user, path, current, "finalize", explain="SUCCESS")
    (args,), _ = queue
    claimed = claim_pending(args)
    assert claimed.status == "DISPATCHED"
    if late:
        monkeypatch.setattr(explain, "now", lambda: explain._deadline(claimed) + late)
        attempt_view(web, path, "TIMEOUT")
    else:
        monkeypatch.setattr(explain, "now", lambda: explain._deadline(claimed))
    complete_pending(args)
    attempt_view(web, path, "TIMEOUT")
    assert saved(env, rid).used_at is None


@pytest.mark.parametrize("dispatched", [False, True])
def test_ex08_orphaned_reserved_or_dispatched_attempt_expires(env, queue, monkeypatch, dispatched):
    web, user, rid, path, current = confirmed(env)
    body = cmd_payload(current, "finalize", explain="SUCCESS")
    assert web.post(path + "/commands", json=body, headers=auth_headers(user)).status_code == 200
    (args,), resume = queue
    if dispatched:
        assert claim_pending(args).status == "DISPATCHED"
    row = saved(env, rid)
    monkeypatch.setattr(explain, "now", lambda: row.expires_at + timedelta(milliseconds=1))
    attempt_view(web, path, "TIMEOUT")
    resume(*args)
    assert web.post(path + "/commands", json=body, headers=auth_headers(user)).status_code == 200
    assert len(queue[0]) == 1
    saved_row = saved(env, rid)
    assert saved_row.dispatched_at == row.dispatched_at and saved_row.used_at is None


@pytest.mark.parametrize(
    "variant,reason",
    [
        ("different_subject", "SCHEMA_INVALID"),
        ("completed_payment", "SCHEMA_INVALID"),
        ("omitted_clause", "INVALID_GROUNDING"),
        ("non_json", "SCHEMA_INVALID"),
        ("unknown_alias", "SCHEMA_INVALID"),
        ("url", "SCHEMA_INVALID"),
        ("action", "SCHEMA_INVALID"),
        ("duplicate_clause", "INVALID_GROUNDING"),
        ("extra_advice", "SCHEMA_INVALID"),
    ],
)
def test_ex09_ex10_fault_at_adapter_cannot_replace_v2(env, monkeypatch, variant, reason):
    web, user, rid, path, current = confirmed(env)

    async def reject(data, _scenario):
        assert data == explain_response.payload()
        output = {"sentences": [line.copy() for line in VALID["sentences"]]}
        first = output["sentences"][0]
        if variant == "different_subject":
            first["variant_id"] = "VETRA_CERTIFIES_SENDER"
        if variant == "completed_payment":
            first["variant_id"] = "PAYMENT_ALREADY_DONE"
        if variant == "omitted_clause":
            output["sentences"].pop()
        if variant == "unknown_alias":
            first["refs"] = ["E9"]
        if variant == "url":
            first["url"] = "https://example.invalid"
        if variant == "action":
            output["action"] = "NO_MATCH"
        if variant == "duplicate_clause":
            output["sentences"].append(first)
        if variant == "extra_advice":
            first["text"] = "Thêm bước mới"
        return "[" if variant == "non_json" else json.dumps(output)

    monkeypatch.setattr(explain_response, "generate", reject)
    send(web, user, path, current, "finalize", explain="SUCCESS")
    done = attempt_view(web, path, reason)
    assert (done["decision"], done["technical"]) == (current["decision"], current["technical"])
    attempt = saved(env, rid)
    assert attempt.dispatched_at and attempt.used_at is None and attempt.variants is None


@pytest.mark.parametrize("dispatched", [False, True])
def test_ex11_source_revocation_before_or_during_dispatch(env, queue, dispatched):
    web, user, rid, path, current = confirmed(env)
    send(web, user, path, current, "finalize", explain="SUCCESS")
    (args,), dispatch = queue
    if dispatched:
        assert claim_pending(args).status == "DISPATCHED"
    revoke_fixture(env)
    if dispatched:
        complete_pending(args)
    else:
        dispatch(*args)
    closed = attempt_view(web, path, "SOURCE_REVOKED")
    assert closed["technical"] == current["technical"] and closed["decision"] == current["decision"]
    row = saved(env, rid)
    assert (row.dispatched_at is not None) is dispatched
    assert row.variants is None and row.used_at is None


@pytest.mark.parametrize("change", ["REOPEN", "RETRACT_Q10", "EVIDENCE_CHANGED"])
def test_ex12_late_result_cannot_replace_current_revision(env, queue, monkeypatch, change):
    web, user, rid, path, current = confirmed(env)
    closed = send(web, user, path, current, "finalize", explain="SUCCESS")
    (args,), _ = queue
    assert claim_pending(args).status == "DISPATCHED"
    if change == "EVIDENCE_CHANGED":
        load = service.with_current_evidence

        def new_evidence(c, case, state):
            session = load(c, case, state)
            return replace(
                session, base=(replace(session.base[0], direct=frozenset({"PAY", "PRESS"})),)
            )

        monkeypatch.setattr(service, "with_current_evidence", new_evidence)
    else:
        opened = send(web, user, path, closed, "reopen")
        if change == "RETRACT_Q10":
            send(web, user, path, opened, "retract", issue=current["answers"][0]["issue"])
    complete_pending(args)
    after = attempt_view(web, path, "STALE_REVISION")
    assert after["technical"] == current["technical"]
    if change == "EVIDENCE_CHANGED":
        assert after["decision"]["action"] == "PAUSE"
    else:
        refinalized = send(web, user, path, after, "finalize", explain="SUCCESS")
        assert refinalized["explanation"]["reason"] == "STALE_REVISION"
    assert len(queue[0]) == 1 and saved(env, rid).used_at is None


@pytest.mark.parametrize("deny", ["AUTH", "EXPIRED", "DELETED"])
def test_ex13_ownership_is_rechecked_after_dispatch(env, queue, deny, monkeypatch):
    web, user, rid, path, current = confirmed(env)
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('outsider-qa') RETURNING org_id"
        ).scalar_one()
        outsider = person(c, org=org)
    with env.app.begin() as c, pytest.raises(Problem, match="NOT_FOUND"):
        service.read(c, outsider, UUID(rid), explain_enabled=True)
    send(web, user, path, current, "finalize", explain="SUCCESS")
    (args,), _ = queue
    assert claim_pending(args).status == "DISPATCHED"
    if deny == "AUTH":
        logout = web.post(U + "/auth/logout", json={}, headers=auth_headers(user))
        assert logout.status_code == 204
    if deny == "EXPIRED":
        with env.app.begin() as c:
            expires = one(
                c, "SELECT expires_at FROM analysis_requests WHERE request_id=:r", r=rid
            ).expires_at
        monkeypatch.setattr(scope, "now", lambda: expires + timedelta(seconds=1))
    if deny == "DELETED":
        deleted = web.delete("/web" + U + "/jobs/" + rid, headers=auth_headers(user))
        assert deleted.status_code == 202, deleted.text
    with pytest.raises(Problem):
        complete_pending(args)
    response = web.get(path)
    assert response.status_code == (401 if deny == "AUTH" else 404)
    assert "decision" not in response.json() and "explanation" not in response.json()
    assert saved(env, rid).used_at is None and saved(env, rid).variants is None


def test_ex14_adapter_needs_no_socket_even_with_fake_real_provider_flag(monkeypatch):
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_PROVIDER", "external")

    def denied(*_args):
        raise AssertionError("fixture attempted a socket connection")

    async def run():
        monkeypatch.setattr(socket, "connect", denied)
        return await explain_response.generate(explain_response.payload(), "SUCCESS")

    body = asyncio.run(run())
    assert explain_response.validate(explain_response.payload(), body) == (VARIANTS, None)


def test_spec_only_modes_have_zero_dispatches():
    path = (
        Path(__file__).parents[2] / "specs/agent/001-agent-orchestration/samples/eligibility.json"
    )
    rows = json.loads(path.read_text(encoding="utf-8"))["items"]
    blocked = [
        row
        for row in rows
        if row["flow"] != "STANDARD" or not row["within_cost"] or not row["no_pending"]
    ]
    assert blocked and all(
        row["simulated_dispatches"] == row["external_calls"] == 0 for row in blocked
    )
