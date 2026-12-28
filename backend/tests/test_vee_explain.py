"""End-to-end local EXPLAIN with the real owner routes and disposable PostgreSQL."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute, one
from backend.app.vee import explain
from backend.app.vee.explain_response import payload, validate

from .conftest import person
from .test_identity_consent import client, signup
from .test_vee_local_context import send
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session


@pytest.fixture(autouse=True)
def simulation(monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    monkeypatch.setenv("VETRA_VEE_EXPLAIN_SIMULATION", "1")


def confirmed(env, choice="CONFIRMED"):
    web, user, rid, path = new_uploaded_case(env)
    assert run_once(env.worker)
    started = open_session(web, user, path, "PAYMENT")
    assert started["decision"]["rule"] == "R06"
    assert started["question"]["question_id"] == "Q10"
    assert started["explanation"] is None
    result = send(
        web,
        user,
        path,
        started,
        "answer",
        issue=started["question"]["issue"],
        selections=[choice],
    )
    return web, user, rid, path, result


def view(web, path):
    response = web.get(path)
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize(
    "scenario,reason",
    [("SUCCESS", None), ("BAD_GROUNDING", "INVALID_GROUNDING"), ("TIMEOUT", "TIMEOUT")],
)
def test_one_simulated_attempt_and_current_result(env, scenario, reason):
    web, user, rid, path, checked = confirmed(env)
    assert checked["explanation"] == {"status": "AVAILABLE"}
    body = cmd_payload(checked, "finalize", explain=scenario)
    headers = auth_headers(user)
    response = web.post(path + "/commands", json=body, headers=headers)
    assert response.status_code == 200, response.text
    first = response.json()
    assert first["state"] == "FINALIZED" and first["explanation"] == {"status": "PENDING"}
    final = view(web, path)
    if reason:
        assert final["explanation"] == {"status": "FALLBACK", "reason": reason}
    else:
        assert final["explanation"] == {
            "status": "READY",
            "sentences": [
                "Trong video có lời nhờ thanh toán.",
                "Bạn cho biết đã liên hệ qua kênh quen thuộc và nhận được xác nhận.",
            ],
        }
    assert final["decision"] == checked["decision"]
    assert final["technical"] == checked["technical"]
    assert final["asked_count"] == checked["asked_count"]
    assert (
        web.post(path + "/commands", json=body, headers=headers).json()["explanation"]
        == final["explanation"]
    )
    with env.app.begin() as c:
        row = one(c, "SELECT * FROM vee_explain_attempts WHERE request_id=:r", r=rid)
        assert row.dispatched_at and row.completed_at
        assert (row.reason, row.used_at is None) == (reason, reason is not None)
        assert row.completed_at - row.reserved_at <= explain.TOTAL


def test_revoke_source_for_closed_session_and_deny_foreign_read(env):
    web, user, rid, path, checked = confirmed(env)
    final = send(web, user, path, checked, "finalize", explain="SUCCESS")
    assert view(web, path)["explanation"]["status"] == "READY"
    foreign = client(env)
    stranger = signup(foreign, "another-owner")
    assert foreign.get(path).status_code == 404
    endpoint = path + "/explanation/withdraw"
    assert foreign.post(endpoint, headers=auth_headers(stranger)).status_code == 404
    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
        execute(
            c,
            """INSERT INTO ku_revocations(target_kind,target_id,reason,effective_at,actor_id)
                  VALUES('SOURCE',:target,'SOURCE_WITHDRAWN',clock_timestamp(),:a)""",
            target=f"vee-explain:{publisher.org}:{explain.SOURCE}",
            a=publisher.id,
        )
    after = view(web, path)
    assert after["explanation"] == {"status": "FALLBACK", "reason": "SOURCE_REVOKED"}
    assert (after["state"], after["technical"], after["decision"]) == (
        "FINALIZED",
        final["technical"],
        final["decision"],
    )
    with env.app.begin() as c:
        assert (
            one(c, "SELECT variants FROM vee_explain_attempts WHERE request_id=:r", r=rid).variants
            is None
        )


def test_concurrent_finalize_and_owner_withdraw(env):
    web, user, rid, path, checked = confirmed(env)
    # Initialize FastAPI routes serially. Only the two requests should race.
    tabs = (client(env), client(env))
    sync = Barrier(2)

    def finish(tab):
        tab.cookies.update(web.cookies)
        sync.wait(timeout=8)
        return tab.post(
            path + "/commands",
            headers=auth_headers(user),
            json=cmd_payload(checked, "finalize", explain="SUCCESS"),
        ).status_code

    with ThreadPoolExecutor(max_workers=2) as threads:
        results = list(threads.map(finish, tabs))
    assert sorted(results) == [200, 409]
    accepted = view(web, path)
    assert accepted["explanation"]["status"] == "READY"
    endpoint = path + "/explanation/withdraw"
    for _ in range(2):
        response = web.post(endpoint, headers=auth_headers(user))
        assert response.json()["explanation"] == {"status": "FALLBACK", "reason": "SOURCE_REVOKED"}
    reopened = send(web, user, path, accepted, "reopen")
    send(web, user, path, reopened, "finalize", explain="SUCCESS")
    with env.app.begin() as c:
        assert (
            execute(
                c,
                "SELECT count(*) FROM vee_explain_attempts WHERE request_id=:r",
                r=rid,
            ).scalar_one()
            == 1
        )


@pytest.mark.parametrize("choice,opt_in", [("NOT_YET", True), ("CONFIRMED", False)])
def test_finalize_keeps_v2_when_gate_or_opt_in_is_missing(env, choice, opt_in):
    web, user, rid, path, before = confirmed(env, choice)
    options = {"explain": "SUCCESS"} if opt_in else {}
    final = send(web, user, path, before, "finalize", **options)
    assert final["explanation"] is None
    reopened = send(web, user, path, final, "reopen")
    assert send(web, user, path, reopened, "finalize", explain="SUCCESS")["explanation"] is None
    with env.app.begin() as c:
        assert (
            execute(
                c, "SELECT count(*) FROM vee_explain_attempts WHERE request_id=:r", r=rid
            ).scalar_one()
            == 0
        )


def test_match_stays_sample_knowledge_without_extracting_explanation(env):
    web, user, rid, path = new_uploaded_case(env)
    started = open_session(web, user, path, "SCREEN")
    confirmed = send(web, user, path, started, "answer", issue=0, selections=["YES"])
    assert confirmed["knowledge"]["cards"][0]["id"] == "K35"
    final = send(web, user, path, confirmed, "finalize", explain="SUCCESS")
    assert final["explanation"] is None
    assert final["knowledge"] == confirmed["knowledge"]
    with env.app.begin() as c:
        assert (
            execute(
                c, "SELECT count(*) FROM vee_explain_attempts WHERE request_id=:r", r=rid
            ).scalar_one()
            == 0
        )


def test_closed_output_rejects_extra_text_duplicates_and_wrong_refs():
    examples = [
        '{"sentences":[],"text":"nội dung tự do"}',
        '{"sentences":[],"sentences":[]}',
        '{"sentences":[{"variant_id":"PAY_IN_VIDEO","refs":["U1"]}]}',
        '{"sentences":[{"variant_id":"PAY_IN_VIDEO","refs":["E1"]}]}',
        '{"sentences":[{"variant_id":"PAY_IN_VIDEO","refs":["E9"]}]}',
    ]
    assert all(validate(payload(), raw)[0] is None for raw in examples)
