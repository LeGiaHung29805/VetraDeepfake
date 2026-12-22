"""TEST_R8 composes advice after policy and checks revocations on every response."""

import pytest

from backend.app.jobs.runner import run_once
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Problem
from backend.app.vee import sample_knowledge

from .conftest import person
from .test_analysis_lifecycle import upload
from .test_identity_consent import client, signup
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session


@pytest.fixture
def enable(monkeypatch):
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")


def answer(web, user, path, session, selection):
    body = cmd_payload(
        session, "answer", issue=session["question"]["issue"], selections=[selection]
    )
    response = web.post(path + "/commands", json=body, headers=auth_headers(user))
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize(
    "kind,target",
    [
        ("CARD", "K35"),
        ("SOURCE", "D02"),
        ("RELEASE", "TEST_R8"),
    ],
)
def test_q15_owner_finalize_retry_after_revocation(env, enable, kind, target):
    web, user, rid, path = new_uploaded_case(env)
    initial = open_session(web, user, path, "SCREEN")
    assert initial["question"]["question_id"] == "Q15"
    assert initial["knowledge"] is None
    assert run_once(env.worker)
    confirmed = answer(web, user, path, initial, "YES")
    assert (confirmed["decision"]["rule"], confirmed["decision"]["action"]) == ("R08", "VERIFY")
    knowledge = confirmed["knowledge"]
    assert knowledge["release"] == "TEST_R8" and knowledge["simulated"] is True
    (card,) = knowledge["cards"]
    assert card["id"] == "K35" and card["version"] == 1
    assert "hoãn chia sẻ màn hình" in card["guidance"]
    assert set(card) == {"id", "version", "title", "guidance", "references"}
    assert {ref["id"] for ref in card["references"]} == {"D02", "D03", "US06"}
    fca = next(ref for ref in card["references"] if ref["id"] == "D02")
    assert fca["url"] == "https://www.fca.org.uk/consumers/screen-sharing-scams"
    assert all(set(ref) == {"id", "publisher", "title", "url"} for ref in card["references"])
    payload = cmd_payload(confirmed, "finalize")
    headers = auth_headers(user, "finalize")
    final_response = web.post(path + "/commands", json=payload, headers=headers)
    assert final_response.status_code == 200
    final = final_response.json()
    assert final["state"] == "FINALIZED" and final["knowledge"] == knowledge
    assert web.get(path).headers["cache-control"] == "private, no-store"
    other = client(env)
    stranger = signup(other, "other-owner")
    unauthorized = other.get(path)
    assert unauthorized.status_code == 404 and "K35" not in unauthorized.text
    assert fca["url"] not in unauthorized.text
    assert (
        other.post(path + "/commands", json=payload, headers=auth_headers(stranger)).status_code
        == 404
    )
    assert client(env).get(path).status_code == 401

    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('other-kb') RETURNING org_id"
        ).scalar_one()
        outsider = person(c, "publisher", org)
    with env.app.begin() as c, pytest.raises(Problem, match="ROLE_REQUIRED"):
        sample_knowledge.revoke(c, env.a, kind, target, "EXPIRED")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, outsider, kind, target, "EXPIRED")
    assert web.get(path).json()["knowledge"] == knowledge
    with env.app.begin() as c:
        sample_knowledge.revoke(c, publisher, kind, target, "EXPIRED")
    restarted = client(env)
    restarted.cookies.update(web.cookies)
    replayed = restarted.post(path + "/commands", json=payload, headers=headers).json()
    assert replayed["accepted_version"] == final["version"]
    for updated in (replayed, restarted.get(path).json()):
        assert updated["knowledge"] is None
        for key in ("state", "decision", "technical", "answers", "asked_count", "version"):
            assert updated[key] == final[key]
    with env.app.begin() as c:
        row = one(
            c, "SELECT state FROM vee_session_versions WHERE request_id=:r AND version=2", r=rid
        )
        assert row.state["sample_kb_digest"] == sample_knowledge.load_sample_kb("TEST_R8").digest
        assert "K35" not in str(row.state)


def test_q15_no_keeps_card_absent_and_rollback_disables_kb(env, enable, monkeypatch):
    web, user, _, path = new_uploaded_case(env)
    initial = open_session(web, user, path, "SCREEN")
    refused = answer(web, user, path, initial, "NO")
    assert refused["knowledge"] is None
    # A different eligible scope must use its own evidence and cannot choose K35.
    response = upload(web, user, "02-voice.mp4", key="install-case")
    assert response.status_code == 202, response.text
    install = path.rsplit("/", 1)[0] + "/" + response.json()["request_id"]
    started = open_session(web, user, install, "INSTALL")
    assert started["question"]["question_id"] == "Q14"
    selected = answer(web, user, install, started, "YES")
    assert selected["knowledge"]["cards"][0]["id"] == "K07"
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "0")
    rolled_back = client(env)
    rolled_back.cookies.update(web.cookies)
    assert rolled_back.get(install).json()["knowledge"] is None
    assert rolled_back.get(install).json()["decision"] == selected["decision"]


def test_older_session_keeps_original_no_kb_pin(env, monkeypatch):
    web, user, _, path = new_uploaded_case(env)
    initial = open_session(web, user, path, "SCREEN")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    upgraded = client(env)
    upgraded.cookies.update(web.cookies)
    assert answer(upgraded, user, path, initial, "YES")["knowledge"] is None


def test_non_fixture_keeps_knowledge_disabled(env, enable, tmp_path):
    from backend.app.storage.transactions import Actor

    from .test_inference_worker import setup
    from .test_vee_session_api import API

    web = client(env)
    user = signup(web, "non-fixture")
    s = setup(env, tmp_path)
    rid = s.new(Actor(user["id"], env.a.org, test=True))
    path = "/web" + API + str(rid)
    initial = open_session(web, user, path, "SCREEN")
    assert answer(web, user, path, initial, "YES")["knowledge"] is None
