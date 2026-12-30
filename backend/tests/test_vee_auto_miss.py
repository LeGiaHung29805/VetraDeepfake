"""OR-A13–22, OR-A27. Real synthetic uploads, transactional reservations and owner routes."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from time import perf_counter
from uuid import UUID

import pytest

from backend.app.access.auth import bearer as authenticate
from backend.app.jobs.runner import run_once
from backend.app.vee import auto_miss, explain, flex, sample_knowledge, service

from .conftest import person
from .test_identity_consent import U, client, signup
from .test_model_contract_gate import bearer
from .test_system_monitoring import staff
from .test_vee_explain_acceptance import saved
from .test_vee_local_context import option, send
from .test_vee_monitoring import ops
from .test_vee_or24 import answer, setup_auto
from .test_vee_session_api import API, auth_headers, cmd_payload, new_uploaded_case, open_session


@pytest.fixture
def queue(monkeypatch):
    pending = []
    original = service.dispatch_explain
    monkeypatch.setattr(service, "dispatch_explain", lambda *args: pending.append(args))
    return pending, original


def test_auto_before_finalize_and_race(env, monkeypatch, queue):
    pending, dispatch = queue
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    assert start["question"]["question_id"] == "Q15"
    body = cmd_payload(start, "answer", issue=0, selections=["YES"])
    cmd = path + "/commands"
    response = web.post(cmd, json=body, headers=auth_headers(user)).json()
    assert response["explanation"] == {"status": "PENDING"}
    send(web, user, path, start, "finalize", expected=409)
    final = send(web, user, path, response, "finalize", explain="BAD_GROUNDING")
    assert final["explanation"] == {"status": "PENDING"} and len(pending) == 1
    calls = []
    simulate = flex.simulate

    def counted(data):
        calls.append(data)
        return simulate(data)

    monkeypatch.setattr(flex, "simulate", counted)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda _: dispatch(*pending[0]), range(2)))
    replay = web.post(cmd, json=body, headers=auth_headers(user)).json()
    assert replay["accepted_version"] == 1 and replay["version"] == 2
    assert len(calls) == 1 and replay["explanation"]["status"] == "READY"
    assert replay["technical"] == start["technical"]
    assert saved(env, rid).used_at is not None
    assert (
        client(env)
        .get(API + rid, headers={"Authorization": "Bearer " + bearer(env, web, realm="USER")})
        .json()["explanation"]
        == replay["explanation"]
    )
    stranger = client(env)
    signup(stranger, "unrelated")
    assert stranger.get(path).status_code == 404
    reopened = send(web, user, path, replay, "reopen")
    assert reopened["explanation"]["status"] == "FALLBACK"
    retracted = send(web, user, path, reopened, "retract", issue=0)
    assert not retracted["answers"] and retracted["technical"] == start["technical"]
    assert saved(env, rid).variants is None and len(calls) == 1


def test_auto_finalize_first(env, monkeypatch):
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    send(web, user, path, start, "finalize", explain="SUCCESS")
    send(web, user, path, start, "answer", issue=0, selections=["YES"], expected=409)
    assert saved(env, rid) is None


@pytest.mark.parametrize("selection", ["UNKNOWN", "NO", "SKIP"])
def test_auto_skip_or_replace(env, monkeypatch, selection):
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    state = answer(web, user, path, start, selection)
    assert saved(env, rid) is None and state["explanation"] is None
    if selection == "UNKNOWN":
        replaced = send(web, user, path, state, "replace", issue=0, selections=["YES"])
        assert replaced["explanation"]["status"] == "PENDING"
        assert web.get(path).json()["explanation"]["status"] == "READY"
    else:
        assert state["question"] is None


def test_evidence_arrival_and_pause(env, monkeypatch, queue):
    pending, dispatch = queue
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_ONLY")
    state = answer(web, user, path, start, "YES")
    assert state["decision"]["rule"] == "R08" and not pending
    token = bearer(env, web, realm="USER")

    def update(seq, **facts):
        with env.app.begin() as c:
            return service.update_evidence(
                c,
                authenticate(c, token, True),
                UUID(rid),
                seq,
                defer=lambda: pending.append((env.app, token, True, UUID(rid))),
                **facts,
            )

    assert update(1, support=True).explanation.status == "PENDING"
    assert update(1, support=True) is None
    assert len(pending) == 1
    with env.app.begin() as c:
        claim = auto_miss.claim(c, *service._dispatch_context(c, token, True, UUID(rid)))
    assert claim
    paused = update(2, pressure=True)
    assert paused.decision.rule == "R04" and paused.knowledge_deferred
    assert paused.explanation.status == "FALLBACK"
    with env.app.begin() as c:
        auto_miss.finish(
            c, *service._dispatch_context(c, token, True, UUID(rid)), claim[1], ["stale"], None
        )
    dispatch(*pending.pop())
    assert saved(env, rid).variants is None
    assert web.get(path).json()["decision"]["action"] == "PAUSE"


@pytest.mark.parametrize("reason", ["SOURCE_WITHDRAWN", "EXPIRED", "INCORRECT_CONTENT"])
def test_auto_blocked_card_never_opens_gate(env, monkeypatch, reason):
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    with env.migrate.begin() as c:
        actor = person(c, "publisher")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, actor, "CARD", "K35", reason)
    result = answer(web, user, path, start, "YES")
    assert result["explanation"] is None and not result["knowledge"]
    assert saved(env, rid) is None


@pytest.mark.parametrize(
    "change", ["withdraw", "stop", "retract", "disabled", "wrong_bundle", "timeout"]
)
def test_auto_invalidate_before_dispatch(env, monkeypatch, queue, change):
    pending, dispatch = queue
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    state = answer(web, user, path, start, "YES")
    assert len(pending) == 1
    if change == "withdraw":
        assert (
            web.post(path + "/explanation/withdraw", headers=auth_headers(user)).status_code == 200
        )
    elif change in ("stop", "retract"):
        send(web, user, path, state, change, **({"issue": 0} if change == "retract" else {}))
    elif change == "disabled":
        monkeypatch.setenv("VETRA_VEE_AUTO_MISS", "0")
    elif change == "wrong_bundle":
        monkeypatch.setattr(flex, "BUNDLE", "0" * 64)
    else:
        deadline = saved(env, rid).expires_at
        monkeypatch.setattr(auto_miss, "now", lambda: deadline)
        assert web.get(path).json()["explanation"]["reason"] == "TIMEOUT"
        assert saved(env, rid).status == "RESERVED"
    dispatch(*pending[0])
    record = saved(env, rid)
    assert record.status == "FALLBACK" and record.received_at is None
    assert web.get(path).json()["explanation"]["status"] == "FALLBACK"


def test_auto_trace_and_read_rights(env, monkeypatch):
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    answer(web, user, path, start, "YES")
    preview = saved(env, rid)
    assert preview.status == "ACCEPTED" and not preview.used_at
    operator, _ = staff(env)
    summary = ops(operator)
    tid = summary["case_traces"][0]["trace_id"]
    for _ in range(2):
        trace = ops(operator, tid)
        assert trace["vee"]["explain"] == "ACCEPTED"
        assert trace["vee"]["digest"]["latest_rule"] == "R08"
        assert "SUPPORT_INTRO" not in str(trace)
        assert preview.variants[0] not in str(trace)
    assert not saved(env, rid).used_at
    monkeypatch.setattr(auto_miss, "now", lambda: preview.expires_at + timedelta(seconds=1))
    assert web.get(path).json()["explanation"]["status"] == "READY"
    assert saved(env, rid).used_at


def test_auto_rollback_and_hard_limit(env, monkeypatch, queue):
    pending, dispatch = queue
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    with monkeypatch.context() as local:

        def broken(*args, **kwargs):
            raise service.Problem(503, "RESPONSE_UNAVAILABLE")

        local.setattr(service, "_view", broken)
        send(web, user, path, start, "answer", issue=0, selections=["YES"], expected=503)
    assert not pending and saved(env, rid) is None
    answer(web, user, path, start, "YES")
    with env.app.begin() as c:
        claim = auto_miss.claim(c, *service._dispatch_context(c, *pending[0][1:]))
    row, payload = claim
    monkeypatch.setattr(auto_miss, "now", lambda: explain._deadline(row))
    with env.app.begin() as c:
        auto_miss.finish(
            c, *service._dispatch_context(c, *pending[0][1:]), payload, ["stale"], None
        )
    dispatch(*pending[0])
    assert saved(env, rid).reason == "TIMEOUT"


@pytest.mark.parametrize("mode", ["V2", "PILOT", "AUTO_MISS", "MFI-01", "PILOT_DECLINED"])
def test_q10_controls(env, monkeypatch, mode):
    """OR-A22/28. One fresh case per arm, same PAY observation and answer."""
    for flag in ("V2_SAMPLES", "V2_SAMPLE_KB", "EXPLAIN_SIMULATION"):
        monkeypatch.setenv("VETRA_VEE_" + flag, "1")
    auto = mode in ("AUTO_MISS", "MFI-01")
    monkeypatch.setenv("VETRA_VEE_AUTO_MISS", str(int(auto)))
    monkeypatch.setenv("VETRA_VEE_AUTO_FIXTURE", "CHECK")
    if mode == "MFI-01":
        monkeypatch.setenv("VETRA_VEE_PROFILE", "MFI-01")
    if mode in ("V2", "MFI-01"):
        from backend.app.vee.auto_inputs import FIXTURES

        monkeypatch.setattr(service, "initial_scopes", lambda _: (FIXTURES["CHECK"].scope(),))
        if mode == "V2":
            monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "0")
    web, user, rid, path = new_uploaded_case(env)
    assert run_once(env.worker)
    state = open_session(web, user, path, "PAYMENT")
    assert state["question"]["question_id"] == "Q10"
    t0 = perf_counter()
    result = answer(web, user, path, state, "CONFIRMED")
    assert result["decision"]["rule"] == "R06" and result["technical"] == state["technical"]
    assert bool(saved(env, rid)) == (mode == "AUTO_MISS")
    final = send(
        web,
        user,
        path,
        result,
        "finalize",
        **({"explain": "SUCCESS"} if mode in {"PILOT", "MFI-01"} else {}),
    )
    loaded = web.get(path).json()
    assert final["decision"] == loaded["decision"] == result["decision"]
    row = saved(env, rid)
    assert bool(row) == (mode in {"PILOT", "AUTO_MISS"})
    if row:
        assert row.status == "ACCEPTED" and row.used_at and row.dispatched_at
        assert row.fixture == ("AUTO_MISS" if auto else explain.PROFILE)
        assert loaded["explanation"]["status"] == "READY"
    else:
        assert loaded["explanation"] is None
    print(
        mode,
        "answer_finalize_read_ms",
        round((perf_counter() - t0) * 1000, 3),
        "reservation_ms",
        round((row.completed_at - row.reserved_at).total_seconds() * 1000, 3) if row else None,
    )


def test_two_tabs_pending_progress(env, monkeypatch, queue):
    pending, dispatch = queue
    web, user, rid, path, state = setup_auto(env, monkeypatch, "SCREEN_GAP")
    # Initialize FastAPI routes serially. Only the two requests should race.
    tabs = (client(env), client(env))
    barrier = Barrier(2)

    def compete(tab):
        tab.cookies.update(web.cookies)
        barrier.wait(timeout=10)
        return tab.post(
            path + "/commands",
            json=cmd_payload(state, "answer", issue=0, selections=["YES"]),
            headers=auth_headers(user),
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(compete, tabs))
    assert sorted(x.status_code for x in results) == [200, 409]
    assert len(pending) == 1
    current = web.get(path).json()
    opened = send(web, user, path, current, "open_context", **option(current, "Q11"))
    done = answer(web, user, path, opened, "DONE")
    assert done["knowledge"]["cards"][0]["id"] == "K39"
    dispatch(*pending[0])
    assert saved(env, rid).variants is None and saved(env, rid).received_at is None
    assert done["explanation"]["status"] == "FALLBACK" and len(pending) == 1


def test_auto_logout_after_claim(env, monkeypatch, queue):
    pending, _ = queue
    web, user, rid, path, state = setup_auto(env, monkeypatch, "SCREEN_GAP")
    answer(web, user, path, state, "YES")

    def context(c):
        return service._dispatch_context(c, *pending[0][1:])

    with env.app.begin() as c:
        claim = auto_miss.claim(c, *context(c))
    assert claim
    assert web.post(U + "/auth/logout", json={}, headers=auth_headers(user)).status_code == 204
    auto_miss.dispatch(env.app, context, claim)
    assert web.get(path).status_code == 401
    row = saved(env, rid)
    assert not row.received_at and not row.variants


def test_p1_gate_then_withdraw_before_attempt(env, monkeypatch):
    for name in ("V2_SAMPLES", "V2_SAMPLE_KB", "EXPLAIN_SIMULATION", "AUTO_MISS"):
        monkeypatch.setenv("VETRA_VEE_" + name, "1")
    monkeypatch.setenv("VETRA_VEE_AUTO_FIXTURE", "SCREEN_GAP")
    web, user, rid, path = new_uploaded_case(env)
    state = open_session(web, user, path)
    assert state["technical"]["attachment"] == "PENDING"
    send(web, user, path, state, "answer", issue=0, selections=["YES"], expected=409)
    assert run_once(env.worker)
    ready = web.get(path).json()
    assert ready["version"] == state["version"] and ready["decision"] == state["decision"]
    assert ready["technical"]["attachment"] == "ATTACHED"
    assert web.post(path + "/explanation/withdraw", headers=auth_headers(user)).status_code == 200
    checked = answer(web, user, path, ready, "YES")
    assert not checked["explanation"] and saved(env, rid) is None


@pytest.mark.parametrize("ready", [True, False])
def test_q07_is_independent(env, monkeypatch, ready):
    web, user, rid, path, first = setup_auto(env, monkeypatch, "SCREEN_GAP")
    with monkeypatch.context() as flags:
        if not ready:
            flags.setenv("VETRA_VEE_AUTO_MISS", "0")
        result = answer(web, user, path, first, "YES")
    assert bool(saved(env, rid)) == ready
    known = web.get(path).json()
    question = send(web, user, path, result, "open_context", **option(result, "Q07"))
    last = answer(web, user, path, question, "POST" if ready else "UNKNOWN")
    assert last["explanation"] == known["explanation"] and bool(saved(env, rid)) == ready
    assert last["decision"] == known["decision"]
    with env.app.begin() as c:
        row = service._latest(c, UUID(rid))
        assert row.state["auto"]["evidence_revision"] == 1
        assert (
            service.one(
                c,
                "SELECT COUNT(*) AS n FROM vee_monitoring_steps WHERE request_id=:r AND reason='NO_CARD'",
                r=rid,
            ).n
            == 1
        )
    if ready:
        assert last["explanation"]["status"] == "READY"
        with monkeypatch.context() as flags:
            flags.setenv("VETRA_VEE_AUTO_MISS", "0")
            assert web.get(path).json()["explanation"]["reason"] == "DISABLED"
            assert saved(env, rid).status == "ACCEPTED"
        assert web.get(path).json()["explanation"] == last["explanation"]


def test_invalid_empty_adapter_output_consumes_attempt(env, monkeypatch):
    web, user, rid, path, start = setup_auto(env, monkeypatch, "SCREEN_GAP")
    monkeypatch.setattr(flex, "simulate", lambda _: None)
    answer(web, user, path, start, "YES")
    row = saved(env, rid)
    assert row.received_at and row.reason == "SCHEMA_INVALID" and row.variants is None
    assert web.get(path).json()["explanation"]["status"] == "FALLBACK"
