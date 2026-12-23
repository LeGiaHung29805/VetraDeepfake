"""The pilot uses fictitious permission receipts in disposable test schemas."""

from datetime import timedelta

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Problem, now
from backend.app.vee import published_knowledge
from backend.app.vee.published_models import VeeGrantReview

from .conftest import person
from .test_analysis_lifecycle import upload
from .test_case_investigation import staff
from .test_identity_consent import client, signup
from .test_knowledge_workflow import write
from .test_vee_local_context import option, send
from .test_vee_sample_knowledge import answer
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session

ADMIN = "/knowledge/vee"
SOURCES = {"K35": {"D02", "D03", "US06"}, "K39": {"D02", "US02", "US06"}}
DEMO_IDS = set().union(*SOURCES.values())


@pytest.fixture
def enable(monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    monkeypatch.setenv("VETRA_VEE_PUBLISHED_KB", "1")


@pytest.fixture
def crew(env):
    return tuple(staff(env, role)[0] for role in ("editor", "reviewer", "publisher"))


def manifest(version=1, cards=("K35", "K39")):
    at = now()
    return {
        "environment": "fixture",
        "cards": list(cards),
        "source_rights": [
            {
                "source_id": sid,
                "version": version,
                "receipt_ref": f"TEST-ONLY-{sid}-v{version}",
                "starts_at": (at - timedelta(hours=1)).isoformat(),
                "expires_at": (at + timedelta(hours=1)).isoformat(),
                "display": True,
            }
            for sid in sorted(set().union(*(SOURCES[card] for card in cards)))
        ],
    }


def identity(release):
    return {key: release[key] for key in ("release_id", "digest")}


def review_body(release):
    return identity(release) | {"review_ref": "TEST-ONLY-independent-review", "confirmed": True}


def command(web, operation, body, status=200, *, key=None):
    return write(web, ADMIN + "/" + operation, body, status, key)


def stage_review(crew, manifest):
    editor, reviewer, _ = crew
    release = command(editor, "stage", manifest)
    assert command(reviewer, "review", review_body(release)) == release
    return release


def activate(publisher, release, version, status=200):
    return command(publisher, "activate", identity(release) | {"expected_version": version}, status)


def new_case(web, user, path, key):
    received = upload(web, user, "01-voice.mp4", key=key)
    assert received.status_code == 202, received.text
    return path.rsplit("/", 1)[0] + "/" + received.json()["request_id"]


def confirmed(web, user, path, selection="YES"):
    start = open_session(web, user, path, "SCREEN")
    assert start["question"]["question_id"] == "Q15"
    assert start["knowledge"] is None
    return answer(web, user, path, start, selection)


def assert_card(session, expected, release, version=1):
    knowledge = session["knowledge"]
    assert knowledge["simulated"] is False
    assert knowledge["release"] == release["release_id"]
    (card,) = knowledge["cards"]
    assert card["id"] == expected
    assert {x["id"] for x in card["citations"]} == SOURCES[expected]
    assert {x["version"] for x in card["citations"]} == {version}
    assert all(x["publisher"] and x["locator"] for x in card["citations"])
    assert "TEST-ONLY" not in str(knowledge)


def test_publication_gates_and_org_scope(env, enable, crew):
    editor, reviewer, publisher = crew
    web, user, _, path = new_uploaded_case(env)
    data = manifest()
    assert command(web, "stage", data, 401)["code"] != "VEE_KB_SOURCE_SET"
    command(reviewer, "stage", data, 403)
    command(editor, "stage", data | {"source_rights": data["source_rights"][:-1]}, 422)
    expired = manifest()
    expired["source_rights"][0]["expires_at"] = (now() - timedelta(minutes=1)).isoformat()
    denied = manifest()
    denied["source_rights"][0]["display"] = False
    for candidate in (expired, denied):
        release = command(editor, "stage", candidate)
        assert command(reviewer, "review", review_body(release), 409)["code"] == (
            "VEE_KB_RIGHTS_UNAVAILABLE"
        )

    release = command(editor, "stage", data, key="draft")
    assert command(editor, "stage", data, key="draft") == release
    assert command(editor, "stage", data, 409)["code"] == "VEE_KB_RELEASE_EXISTS"
    assert activate(publisher, release, 0, 409)["code"] == "VEE_KB_REVIEW_REQUIRED"
    assert confirmed(web, user, path)["knowledge"] is None
    reviewer_path = "/web/api/v1/admin" + ADMIN + "/releases/" + release["release_id"]
    snapshot = reviewer.get(reviewer_path)
    assert snapshot.status_code == 200, snapshot.text
    assert snapshot.headers["cache-control"] == "private, no-store"
    assert snapshot.json()["digest"] == release["digest"]
    grants = [source["rights"] for source in snapshot.json()["payload"]["sources"]]
    assert {grant["source_id"] for grant in grants} == DEMO_IDS
    assert all(
        grant["display"] and not grant["research"] and not grant["provider"] for grant in grants
    )
    assert editor.get(reviewer_path).status_code == 403
    bad_digest = review_body(release) | {"digest": "0" * 64}
    assert command(reviewer, "review", bad_digest, 409)["code"] == "VEE_KB_DIGEST_MISMATCH"
    command(reviewer, "review", review_body(release) | {"confirmed": False}, 422)

    with env.migrate.begin() as c:
        other_org = execute(
            c, "INSERT INTO organizations(code) VALUES('other-vee-kb') RETURNING org_id"
        ).scalar_one()
        outsider = person(c, "reviewer", other_org)
    with env.app.begin() as c, pytest.raises(Problem, match="NOT_FOUND"):
        published_knowledge.for_review(c, outsider, release["release_id"])
    with env.app.begin() as c, pytest.raises(Problem, match="NOT_FOUND"):
        published_knowledge.review(c, outsider, VeeGrantReview.model_validate(review_body(release)))
    assert command(reviewer, "review", review_body(release)) == release
    command(reviewer, "activate", identity(release) | {"expected_version": 0}, 403)
    assert activate(publisher, release, 0)["version"] == 1
    assert activate(publisher, release, 0, 409)["code"] == "VEE_KB_STALE_HEAD"
    assert web.get(path).json()["knowledge"] is None
    assert confirmed(web, user, new_case(web, user, path, "refused"), "NO")["knowledge"] is None


@pytest.mark.parametrize("kind,target", [("CARD", "K35"), ("SOURCE", "D02"), ("RELEASE", None)])
def test_q15_and_q11_pins_and_revocation(env, enable, crew, kind, target):
    _, reviewer, publisher = crew
    first = stage_review(crew, manifest())
    assert activate(publisher, first, 0)["version"] == 1
    web, user, rid, path = new_uploaded_case(env)
    assert run_once(env.worker)
    before = confirmed(web, user, path)
    assert (before["decision"]["rule"], before["decision"]["action"]) == ("R08", "VERIFY")
    assert before["technical"]["result"]["p1"] is not None
    assert_card(before, "K35", first)
    after_path = new_case(web, user, path, "after-sharing")
    shared_before = confirmed(web, user, after_path)
    opened = send(
        web, user, after_path, shared_before, "open_context", **option(shared_before, "Q11")
    )
    after = answer(web, user, after_path, opened, "DONE")
    assert_card(after, "K39", first)
    assert after["decision"] == shared_before["decision"]
    payload = cmd_payload(before, "finalize")
    headers = auth_headers(user, "finalize")
    response = web.post(path + "/commands", json=payload, headers=headers)
    assert response.status_code == 200, response.text
    final = response.json()
    assert final["state"] == "FINALIZED"
    assert_card(final, "K35", first)
    other = client(env)
    signup(other, "stranger-owner")
    unauthorized = other.get(path)
    assert unauthorized.status_code == 404 and "K35" not in unauthorized.text
    assert client(env).get(path).status_code == 401

    second = stage_review(crew, manifest(2))
    assert activate(publisher, second, 1)["version"] == 2
    new_path = new_case(web, user, path, "after-activation")
    assert_card(confirmed(web, user, new_path), "K35", second, version=2)
    assert_card(web.get(path).json(), "K35", first)
    assert activate(publisher, first, 2)["version"] == 3
    rollback = new_case(web, user, path, "after-rollback")
    assert_card(confirmed(web, user, rollback), "K35", first)

    body = {"kind": kind, "target": target or first["release_id"], "reason": "SOURCE_WITHDRAWN"}
    command(reviewer, "revoke", body, 403)
    receipt = command(publisher, "revoke", body, key="withdraw")
    assert command(publisher, "revoke", body, key="withdraw") == receipt
    assert activate(publisher, first, 3, 409)["code"] == "VEE_KB_RIGHTS_UNAVAILABLE"
    new = web.get(new_path).json()
    if kind == "RELEASE":
        assert_card(new, "K35", second, version=2)
    else:
        assert new["knowledge"] is None
    after_current = web.get(after_path).json()
    if kind == "CARD":
        assert_card(after_current, "K39", first)
    else:
        assert after_current["knowledge"] is None

    restarted = client(env)
    restarted.cookies.update(web.cookies)
    replay = restarted.post(path + "/commands", json=payload, headers=headers)
    assert replay.status_code == 200, replay.text
    get = restarted.get(path)
    assert get.headers["cache-control"] == "private, no-store"
    for result in (get.json(), replay.json()):
        assert result["knowledge"] is None
        for field in ("decision", "technical", "answers", "version", "state", "asked_count"):
            assert result[field] == final[field]
    assert replay.json()["accepted_version"] == final["version"]
    with env.app.begin() as c:
        state = one(
            c, "SELECT state FROM vee_session_versions WHERE request_id=:r AND version=2", r=rid
        ).state
        assert state["published_kb_id"] == first["release_id"]
        assert "sample_kb_digest" not in state and "TEST-ONLY" not in str(state)


def test_source_expiry_on_next_read(env, enable, crew, monkeypatch):
    _, _, publisher = crew
    data = manifest()
    soon = now() + timedelta(minutes=2)
    data["source_rights"][0]["expires_at"] = soon.isoformat()
    release = stage_review(crew, data)
    assert activate(publisher, release, 0)["version"] == 1
    web, user, _, path = new_uploaded_case(env)
    initial = confirmed(web, user, path)
    assert_card(initial, "K35", release)
    query = published_knowledge.one

    def read(c, sql, **args):
        if sql == "SELECT clock_timestamp() AS value":
            return one(c, "SELECT CAST(:t AS timestamptz) AS value", t=soon)
        return query(c, sql, **args)

    monkeypatch.setattr(published_knowledge, "one", read)
    expired = web.get(path).json()
    assert expired["knowledge"] is None
    assert expired["decision"] == initial["decision"]


def test_context_changes_while_published_cards_rotate(env, enable, crew):
    _, _, publisher = crew
    first = stage_review(crew, manifest())
    assert activate(publisher, first, 0)["version"] == 1
    web, user, _, path = new_uploaded_case(env)
    assert run_once(env.worker)
    before = confirmed(web, user, path)
    assert_card(before, "K35", first)

    source = send(web, user, path, before, "open_context", **option(before, "Q07"))
    source = answer(web, user, path, source, "FILE")
    assert source["knowledge"] == before["knowledge"]
    assert source["source_hint"].startswith("Tìm bản gốc")
    q11 = send(web, user, path, source, "open_context", **option(source, "Q11"))
    issue = q11["question"]["issue"]

    second = stage_review(crew, manifest(2))
    assert activate(publisher, second, 1)["version"] == 2
    new_path = new_case(web, user, path, "new-release-context")
    assert_card(confirmed(web, user, new_path), "K35", second, version=2)
    assert_card(web.get(path).json(), "K35", first)

    # D03 belongs to the pre-action card only. A pending answer may still
    # make the post-action card eligible, but cannot bring K35 back.
    command(publisher, "revoke", {"kind": "SOURCE", "target": "D03", "reason": "SOURCE_WITHDRAWN"})
    current = web.get(path).json()
    assert current["knowledge"] is None
    assert current["question"] == q11["question"]
    assert web.get(new_path).json()["knowledge"] is None
    payload = cmd_payload(current, "answer", issue=issue, selections=["DONE"])
    headers = auth_headers(user)
    command_url = path + "/commands"
    response = web.post(command_url, json=payload, headers=headers)
    assert response.status_code == 200, response.text
    done = response.json()
    assert_card(done, "K39", first)
    replay = web.post(command_url, json=payload, headers=headers)
    assert replay.status_code == 200
    assert replay.json() == done

    edited = send(web, user, path, done, "replace", issue=issue, selections=["NOT_STARTED"])
    assert edited["knowledge"] is None
    retracted = send(web, user, path, edited, "retract", issue=issue)
    assert retracted["knowledge"] is None
    assert [item["question_id"] for item in retracted["answers"]] == ["Q15", "Q07"]
    assert retracted["source_hint"] == source["source_hint"]
    assert activate(publisher, first, 2, 409)["code"] == "VEE_KB_RIGHTS_UNAVAILABLE"

    final_path = new_case(web, user, path, "finalized-context")
    assert run_once(env.worker)
    assert run_once(env.worker)
    confirmed_latest = confirmed(web, user, final_path)
    opened = send(
        web, user, final_path, confirmed_latest, "open_context", **option(confirmed_latest, "Q11")
    )
    shared = answer(web, user, final_path, opened, "DONE")
    assert_card(shared, "K39", second, version=2)
    final = send(web, user, final_path, shared, "finalize")
    command(publisher, "revoke", {"kind": "SOURCE", "target": "D02", "reason": "SOURCE_WITHDRAWN"})
    after = web.get(final_path).json()
    assert after["knowledge"] is None
    for field in ("decision", "technical", "answers", "version", "state", "asked_count"):
        assert after[field] == final[field]
    for state in (source, q11, current, done, replay.json(), edited, retracted):
        assert state["technical"] == before["technical"]
        assert state["decision"] == before["decision"]
        assert state["asked_count"] == before["asked_count"] == 1


def test_pause_reads_only_pinned_published_cards_after_warning(env, enable, crew, monkeypatch):
    from backend.app.storage.transactions import lock
    from backend.app.vee import service
    from backend.app.vee.engine import Scope

    scope = Scope("ACT_A", direct=frozenset({"SCREEN_REQUEST", "PRESS"}))
    monkeypatch.setattr(service, "initial_scopes", lambda _: (scope,))
    release = stage_review(crew, manifest())
    activate(crew[2], release, 0)
    web, user, _, path = new_uploaded_case(env)
    with env.app.begin() as c:
        # A publisher can be busy. Read only the committed release ID now.
        lock(c, published_knowledge.namespace(env.a.org))
        with monkeypatch.context() as patch:
            def unexpected(*args):
                pytest.fail("synchronous PAUSE lookup")

            patch.setattr(published_knowledge, "projection", unexpected)
            first = open_session(web, user, path)
            assert first["decision"]["action"] == "PAUSE"
            assert first["knowledge"] is None and first["knowledge_deferred"]
            assert web.get(path).json()["knowledge_deferred"]
    newer = stage_review(crew, manifest(2))
    activate(crew[2], newer, 1)
    extra = path + "?include_pause_knowledge=true"
    assert_card(web.get(extra).json(), "K35", release)
    command(crew[2], "revoke", {"kind": "SOURCE", "target": "D03", "reason": "SOURCE_WITHDRAWN"})
    after = web.get(extra).json()
    assert after["knowledge"] is None and after["decision"] == first["decision"]
    assert after["version"] == first["version"]
    stranger = client(env)
    signup(stranger, "other-pause-owner")
    assert stranger.get(extra).status_code == 404
