from datetime import timedelta
from uuid import uuid4

import pytest

from backend.app.knowledge_releases import service
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Problem, now
from backend.app.verification.vocabulary import QUESTIONS

from .conftest import person
from .test_case_investigation import staff
from .test_identity_consent import A
from .test_verification_history import Case


def pack(env, label="R1", *, people=None):
    with env.migrate.begin() as c:
        editor, reviewer, publisher = people or (
            person(c, "editor"),
            person(c, "reviewer"),
            person(c, "publisher"),
        )
    expiry = (now() + timedelta(days=2)).isoformat()
    body = {
        "format_version": "manual-v1",
        "label": label,
        "environment": "fixture",
        "locale": "vi",
        "editor_id": str(editor.id),
        "reviewer_id": str(reviewer.id),
        "expires_at": expiry,
        "sources": [
            {
                "id": "S01",
                "host": "example.invalid",
                "rights_ref": "synthetic-test-only",
                "rights_scope": "INTERNAL",
                "expires_at": expiry,
                "excerpt": "Nguồn tổng hợp để kiểm phần mềm.",
            }
        ],
        "cards": [
            {
                "id": "K05",
                "version": 1 if label == "R1" else 2,
                "source_id": "S01",
                "reason_code": "FIRST",
                "action": "PAUSE",
                "text": label + " · Gọi lại qua kênh đã xác minh.",
                "required_codes": ["FIRST"],
                "excluded_codes": ["DISCLOSE"],
                "aliases": ["FIRST"],
                "positive_codes": ["FIRST"],
                "negative_codes": [],
            }
        ],
        "questions": [
            {
                "code": code,
                "prompt": label + " · " + prompt,
                "source_id": "S01",
                "card_id": "K05" if code == "FIRST" else None,
            }
            for code, prompt in QUESTIONS.items()
        ],
    }
    return body, (editor, reviewer, publisher)


def install(env, label="R1", *, expected=None, people=None):
    body, people = pack(env, label, people=people)
    with env.migrate.begin() as c:
        result = service.install(c, people[2], body, expected)
    return result, body, people


def test_a09_a12_pins_questions_matches_and_p1(env):
    r1, body, people = install(env)
    x = Case(env, "14-voice.mp4")
    assert x.first["question"].startswith("R1")
    r2, _, _ = install(env, "R2", expected=r1, people=people)
    y = Case(env, "14-voice.mp4", handle="bobby")
    assert y.first["question"].startswith("R2")
    assert x.web.get("/web/api/v1/deepfake" + x.path).json()["question"].startswith("R1")
    assert x.web.get(x.job).json()["knowledge_update_available"] is True
    assert "knowledge_update_available" not in y.web.get(y.job).json()
    assert x.ctx()["vee_state"] == "ASK_CONTEXT"
    x.quick(0)
    x.quick(1)
    result = x.cmd(2, "finalize", share_codes=False, include_explanation=True)
    report = x.web.get(x.job).json()
    assert report["knowledge_update_available"] is True
    assert report["vee_result_state"] == result["vee_result_state"] == result["decision"]["action"]
    assert result["technical"]["p1"] == 0.62
    assert "R1 · Gọi lại" in result["explanation"]["text_vi"]
    with env.app.begin() as c:
        pins = [
            one(c, "SELECT release_id FROM ku_pins WHERE request_id=:r", r=z.r).release_id
            for z in (x, y)
        ]
    assert list(map(str, pins)) == [str(r1), str(r2)]
    # Import replay is idempotent; an unrelated expected head must never move it.
    with env.migrate.begin() as c:
        assert service.install(c, people[2], body, r2) == r1
    with pytest.raises(Problem), env.migrate.begin() as c:
        service.activate(c, people[2], r1, uuid4())


def test_a13_a14_revocation_fallback_keeps_independent_fact(env):
    release, _, people = install(env)
    x = Case(env, "14-voice.mp4")
    x.quick(0)
    x.quick(1)
    x.cmd(2, "finalize", share_codes=False, include_explanation=True)
    newer, _, _ = install(env, "R2", expected=release, people=people)
    with env.migrate.begin() as c:
        service.revoke(c, people[2], "CARD", "K05", "SOURCE_WITHDRAWN")
    out = x.web.get(x.job).json()
    assert "R1 · Gọi lại" not in out["explanation"]["text_vi"]
    assert any(f["label"] == "FIRST" for f in out["facts"])
    x.cmd(3, "reopen", revision=3)
    with env.migrate.begin() as c:
        service.activate(c, people[2], release, newer)
        assert one(c, "SELECT release_id FROM manual_release_heads").release_id == release
    with env.app.begin() as c:
        view = service.owner_view(c, env_actor(x, env), x.r)
        assert view["matched_card"] is None and view["status"] != "AVAILABLE"
        assert "FIRST" not in view["aliases"]


def env_actor(x, env):
    from backend.app.storage.transactions import Actor

    return Actor(x.user["id"], env.a.org, test=True)


@pytest.mark.parametrize("bad", ["self_review", "rights", "expiry", "negative", "role"])
def test_sc06_rejects_invalid_manual_manifest_atomically(env, bad):
    body, people = pack(env)
    if bad == "self_review":
        body["reviewer_id"] = body["editor_id"]
    if bad == "rights":
        body["sources"][0]["rights_ref"] = " "
    if bad == "expiry":
        body["sources"][0]["expires_at"] = (now() - timedelta(seconds=1)).isoformat()
    if bad == "negative":
        body["cards"][0]["negative_codes"] = ["FIRST"]
    if bad == "role":
        with env.migrate.begin() as c:
            execute(
                c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:id", id=people[1].id
            )
    with pytest.raises((Problem, ValueError)), env.migrate.begin() as c:
        service.install(c, people[2], body, None)
    with env.migrate.begin() as c:
        assert one(c, "SELECT count(*) n FROM manual_release_manifests").n == 0
        assert one(c, "SELECT count(*) n FROM ku_sources").n == 0


def test_manual_api_roles_scope_default_and_schema(env):
    release, _, _ = install(env)
    web, actor = staff(env)
    res = web.get("/web" + A + "/knowledge/manual/releases")
    assert res.status_code == 200 and res.json()["items"][0]["release_id"] == str(release)
    assert "reviewer_id" not in res.text and "excerpt" not in res.text
    assert (
        web.get(
            "/web" + A + "/knowledge/manual/releases", params={"org_id": str(uuid4())}
        ).status_code
        == 422
    )
    with pytest.raises(Problem) as denied, env.migrate.begin() as c:
        service.activate(c, actor, release, release)
    assert denied.value.status == 403
    with env.app.begin() as c:
        assert not one(
            c, "SELECT has_table_privilege(current_user,'manual_release_heads','UPDATE') allowed"
        ).allowed
        assert not one(
            c,
            "SELECT has_table_privilege(current_user,'manual_release_manifests','UPDATE') allowed",
        ).allowed
    x = Case(env)
    assert x.web.get("/web" + A + "/knowledge/manual/releases").status_code == 401
    outsider = Case(env, handle="outsider")
    path = "/web/api/v1/deepfake/assessments/" + x.r + "/knowledge"
    assert outsider.web.get(path).status_code == 404
    assert x.web.get(path).status_code == 200
    with env.migrate.begin() as c:
        execute(c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:p", p=actor.id)
    assert web.get("/web" + A + "/knowledge/manual/releases").status_code == 403


@pytest.mark.parametrize("clip", ["01-voice.mp4", "03-voice.mp4", "10-voice.mp4", "14-voice.mp4"])
def test_manual_bank_compatible_with_existing_fixture_scenarios(env, clip):
    install(env)
    x = Case(env, clip)
    assert x.first["p1"] is not None
    if x.first["question"]:
        assert x.first["question"].startswith("R1")
    x.cmd(0, "finalize", share_codes=False, include_explanation=True)


def test_revoked_card_closes_pending_derived_question(env):
    _release, _, people = install(env)
    x = Case(env, "14-voice.mp4")
    x.quick(0)
    old_question = x.ctx()["current_question"]["question_id"]
    with env.migrate.begin() as c:
        service.revoke(c, people[2], "CARD", "K05", "SOURCE_WITHDRAWN")
    ctx = x.ctx()
    assert "current_question" not in ctx
    assert ctx["vee_state"] == "EXPLAIN_EVIDENCE"
    assert x.web.get("/web/api/v1/deepfake" + x.path).json()["question"] is None
    x.cmd(1, "quick", question_id=old_question, value="YES", status=409)
    # A rejected stale answer may roll back the closure, but every read still hides it.
    assert "current_question" not in x.ctx()
    x.cmd(1, "finalize", share_codes=False, include_explanation=True)
    with env.app.begin() as c:
        assert not one(
            c, "SELECT 1 FROM fact_versions WHERE request_id=:r AND fact_code='FIRST'", r=x.r
        )
        assert (
            one(
                c, "SELECT asked_count FROM verification_sessions WHERE request_id=:r", r=x.r
            ).asked_count
            == 2
        )


def test_source_withdrawal_blocks_install_and_keeps_head(env):
    release, _, people = install(env)
    body, _ = pack(env, "R2", people=people)
    with env.migrate.begin() as c:
        service.revoke(c, people[2], "SOURCE", "S01", "SOURCE_WITHDRAWN")
    with pytest.raises(Problem), env.migrate.begin() as c:
        service.install(c, people[2], body, release)
    with env.migrate.begin() as c:
        assert one(c, "SELECT release_id FROM manual_release_heads").release_id == release
        assert one(c, "SELECT count(*) n FROM manual_release_manifests").n == 1
        execute(c, "UPDATE ku_sources SET expires_at=now()-interval '1 second'")
    x = Case(env, "14-voice.mp4")
    assert not x.first["question"].startswith("R1")


def test_tampered_manifest_and_unavailable_storage_fail_to_basic(env):
    _release, body, _ = install(env)
    x = Case(env)
    with env.migrate.begin() as c:
        execute(c, "UPDATE question_bank SET prompt='untrusted prompt' WHERE question_id='q-press'")
    assert x.web.get("/web/api/v1/deepfake" + x.path).json()["question"].startswith("Người gửi")
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE question_bank SET prompt=:p WHERE question_id='q-press'",
            p=next(q["prompt"] for q in body["questions"] if q["code"] == "PRESS"),
        )
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE manual_release_manifests SET payload=jsonb_set(payload,'{label}','\"forged\"'::jsonb)",
        )
    with env.app.begin() as c:
        assert service.pinned(c, x.r) is None
        assert service.owner_view(c, env_actor(x, env), x.r)["status"] == "FALLBACK"
    with env.migrate.begin() as c:
        execute(c, "ALTER TABLE manual_release_manifests RENAME TO unavailable_manifests")
    try:
        assert x.web.get("/web/api/v1/deepfake" + x.path).status_code == 200
        assert x.web.get("/web/api/v1/deepfake" + x.path).json()["question"].startswith("Người gửi")
    finally:
        with env.migrate.begin() as c:
            execute(c, "ALTER TABLE unavailable_manifests RENAME TO manual_release_manifests")


def test_organization_isolation_and_concurrent_heads(env):
    from concurrent.futures import ThreadPoolExecutor

    release, _, people = install(env)
    bodies = [pack(env, label, people=people)[0] for label in ("R2", "R3")]
    bodies[1]["cards"][0]["version"] = 3

    def publish(body):
        try:
            with env.migrate.begin() as c:
                return service.install(c, people[2], body, release)
        except Problem as e:
            return e.status

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(publish, bodies))
    assert sum(isinstance(x, int) and x == 409 for x in results) == 1
    active = next(x for x in results if not isinstance(x, int))
    new_body, _ = pack(env, "R4", people=people)
    new_body["cards"][0]["version"] = 4

    def race(operation):
        try:
            with env.migrate.begin() as c:
                if operation == "install":
                    return service.install(c, people[2], new_body, active)
                service.revoke(c, people[2], "SOURCE", "S01", "SOURCE_WITHDRAWN")
                return "REVOKED"
        except Problem as e:
            return e.status

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcome = list(pool.map(race, ("install", "revoke")))
    assert "REVOKED" in outcome
    web, operator = staff(env)
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('manual-foreign') RETURNING org_id"
        ).scalar_one()
        execute(c, "DELETE FROM role_grants WHERE principal_id=:p", p=operator.id)
        execute(c, "UPDATE principals SET org_id=:o WHERE principal_id=:p", p=operator.id, o=org)
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:p,:o,'operator')",
            p=operator.id,
            o=org,
        )
    assert web.get("/web" + A + "/knowledge/manual/releases").json()["items"] == []
