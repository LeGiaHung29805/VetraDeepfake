import json
from datetime import timedelta
from pathlib import Path
from uuid import uuid4

from jsonschema import Draft202012Validator, FormatChecker

from backend.app.knowledge_sources.scanner import run_once
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import now

from .test_case_investigation import staff
from .test_verification_history import Case

W = "/web/api/v1/admin"
SPEC = json.loads(
    (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(encoding="utf-8")
)


def write(web, path, body, status=200, key=None, method="post"):
    res = getattr(web, method)(
        W + path,
        json=body,
        headers={"Origin": "https://testserver", "Idempotency-Key": key or uuid4().hex},
    )
    assert res.status_code == status, res.text
    legacy = path.removeprefix("/web")
    operation = SPEC["paths"].get("/api/v1/admin" + legacy, {}).get(method)
    if operation and status < 300:
        body_schema = operation["responses"][str(status)]["content"]["application/json"]["schema"]
        Draft202012Validator(
            body_schema | {"components": SPEC["components"]}, format_checker=FormatChecker()
        ).validate(res.json())
    return res.json()


def workspace(web):
    res = web.get(W + "/knowledge/workspace")
    assert res.status_code == 200, res.text
    return res.json()


def source_body():
    return {
        "source_id": "S03",
        "rights_ref": "synthetic-fixture-v1",
        "scope": "INTERNAL",
        "provider_allowed": False,
        "expires_at": (now() + timedelta(days=2)).isoformat(),
        "feed_id": "fixture-guidance-v1",
    }


def setup_flow(env):
    editor, e = staff(env, "editor")
    reviewer, r = staff(env, "reviewer")
    publisher, p = staff(env, "publisher")
    write(editor, "/knowledge/sources", source_body())
    scan = write(editor, "/knowledge/scan", {"source_id": "S03"}, 202)
    assert scan["state"] == "QUEUED"
    assert run_once(env.worker)
    [card] = workspace(editor)["cards"]
    return editor, reviewer, publisher, card, (e, r, p)


def approve(reviewer, card):
    card = write(
        reviewer,
        "/knowledge/review",
        {
            "card_id": card["card_id"],
            "expected_version": card["version"],
            "decision": "PRIVACY_PASS",
            "reason": "PRIVACY_CHECKED",
        },
    )
    report = write(
        reviewer,
        "/knowledge/test",
        {
            "card_id": card["card_id"],
            "expected_version": card["version"],
            "positive_case": "FIRST,PRESS",
            "negative_case": "FIRST",
        },
    )
    assert report["passed"]
    card = write(
        reviewer,
        "/knowledge/review",
        {
            "card_id": card["card_id"],
            "expected_version": card["version"],
            "decision": "APPROVE",
            "reason": "TESTS_PASSED",
            "test_ref": report["test_ref"],
        },
    )
    return card


def build(publisher, card, expected="NONE"):
    return write(
        publisher, "/knowledge/build", {"card_ids": [card["card_id"]], "expected_current": expected}
    )


def publish(publisher, built, key=None, status=200):
    return write(
        publisher,
        "/knowledge/publish",
        {
            k: built[k]
            for k in (
                "expected_current",
                "card_ids",
                "manifest_hash",
                "question_bank_hash",
                "index_hash",
                "test_ref",
            )
        },
        key=key,
        status=status,
    )


def test_sc01_scan_dedup_cursor_and_roles(env):
    editor, reviewer, _publisher, _card, _ = setup_flow(env)
    operator, _ = staff(env)
    assert workspace(operator)["cards"][0]["draft"] is None
    assert not workspace(operator)["documents"]
    job = write(editor, "/knowledge/scan", {"source_id": "S03"}, 202)
    assert run_once(env.worker)
    result = editor.get(W + "/knowledge/scan/" + job["job_id"]).json()
    assert result["state"] == "COMPLETED" and result["duplicate"] == 1
    assert len(workspace(editor)["cards"]) == 1
    write(reviewer, "/knowledge/sources", source_body(), 403)
    bad = source_body() | {"source_id": "S04", "rights_ref": " "}
    write(editor, "/knowledge/sources", bad, 422)
    bad = source_body() | {"source_id": "S04", "feed_id": "https://127.0.0.1/private"}
    write(editor, "/knowledge/sources", bad, 422)
    with env.app.begin() as c:
        assert one(c, "SELECT checkpoint FROM ku_cursors").checkpoint == "catalog-v1"


def test_sc02_full_review_build_publish_pin_and_replay(env):
    editor, reviewer, publisher, card, _ = setup_flow(env)
    write(
        publisher,
        "/knowledge/build",
        {"expected_current": "NONE", "card_ids": [card["card_id"]]},
        409,
    )
    card = approve(reviewer, card)
    built = build(publisher, card)
    key = uuid4().hex
    r1 = publish(publisher, built, key)
    assert publish(publisher, built, key) == r1
    x = Case(env, "14-voice.mp4")
    x.quick(0)
    x.quick(1)
    out = x.cmd(2, "finalize", share_codes=False, include_explanation=True)
    assert out["technical"]["p1"] == 0.62
    assert (
        card["card_id"] in x.web.get("/web/api/v1/deepfake/assessments/" + x.r + "/knowledge").text
    )
    with env.app.begin() as c:
        assert (
            str(one(c, "SELECT release_id FROM ku_pins WHERE request_id=:r", r=x.r).release_id)
            == r1["release_id"]
        )
    write(
        editor,
        "/knowledge/publish",
        {
            k: built[k]
            for k in (
                "expected_current",
                "card_ids",
                "manifest_hash",
                "question_bank_hash",
                "index_hash",
                "test_ref",
            )
        },
        403,
    )


def test_sc04_independent_review_edit_invalidates_tests(env):
    editor, reviewer, publisher, card, people = setup_flow(env)
    # Granting both roles does not let the editor approve their own work.
    with env.migrate.begin() as c:
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:p,:o,'reviewer')",
            p=people[0].id,
            o=people[0].org,
        )
    write(
        editor,
        "/knowledge/review",
        {
            "card_id": card["card_id"],
            "expected_version": 0,
            "decision": "PRIVACY_PASS",
            "reason": "PRIVACY_CHECKED",
        },
        403,
    )
    card = approve(reviewer, card)
    current = next(x for x in workspace(editor)["cards"] if x["card_id"] == card["card_id"])
    edited = write(
        editor,
        "/knowledge/proposals/" + card["card_id"],
        {"expected_version": card["version"], "draft": current["draft"] | {"title": "Đã sửa"}},
        method="put",
    )
    assert edited["state"] == "PENDING_PRIVACY"
    write(
        publisher,
        "/knowledge/build",
        {"expected_current": "NONE", "card_ids": [card["card_id"]]},
        409,
    )
    write(
        reviewer,
        "/knowledge/review",
        {
            "card_id": card["card_id"],
            "expected_version": card["version"],
            "decision": "APPROVE",
            "reason": "TESTS_PASSED",
        },
        409,
    )


def test_sc05_rights_withdrawn_after_build_no_partial_release(env):
    editor, reviewer, publisher, card, _ = setup_flow(env)
    card = approve(reviewer, card)
    built = build(publisher, card)
    source = workspace(editor)["sources"][0]
    write(
        editor,
        "/knowledge/sources/S03",
        {
            "expected_version": source["version"],
            "rights_ref": source["rights_ref"],
            "scope": source["scope"],
            "expires_at": source["expires_at"],
            "enabled": False,
        },
        method="put",
    )
    publish(publisher, built, status=409)
    with env.app.begin() as c:
        assert one(c, "SELECT count(*) n FROM ku_releases").n == 0
        assert one(c, "SELECT count(*) n FROM manual_release_heads").n == 0


def test_sc03_revoke_rollback_all_versions_and_hints(env):
    editor, reviewer, publisher, card, _ = setup_flow(env)
    card = approve(reviewer, card)
    r1 = publish(publisher, build(publisher, card))
    x = Case(env, "14-voice.mp4")
    x.quick(0)
    x.quick(1)
    x.cmd(2, "finalize", share_codes=False, include_explanation=True)
    current = workspace(editor)["cards"][0]
    edited = write(
        editor,
        "/knowledge/proposals/" + card["card_id"],
        {
            "expected_version": current["version"],
            "draft": current["draft"] | {"redacted_text": "Bản mới: Gọi lại qua kênh độc lập."},
        },
        method="put",
    )
    edited = approve(reviewer, edited)
    r2 = publish(publisher, build(publisher, edited, r1["release_id"]))
    y = Case(env, "14-voice.mp4", handle="bobby")
    with env.app.begin() as c:
        assert (
            str(one(c, "SELECT release_id FROM ku_pins WHERE request_id=:r", r=y.r).release_id)
            == r2["release_id"]
        )
    current = workspace(editor)["cards"][0]
    write(
        publisher,
        "/knowledge/revoke",
        {
            "target_kind": "CARD",
            "target_id": card["card_id"],
            "expected_version": current["version"],
            "reason": "INCORRECT_CONTENT",
        },
    )
    write(
        publisher,
        "/knowledge/rollback",
        {
            "target_release_id": r1["release_id"],
            "expected_current": r2["release_id"],
            "reason": "NEEDS_CHANGES",
        },
    )
    data = x.web.get("/web/api/v1/deepfake/assessments/" + x.r + "/knowledge").json()
    assert data["matched_card"] is None and "FIRST" not in data["aliases"]
    assert any(f["label"] == "FIRST" for f in x.web.get(x.job).json()["facts"])


def test_foreign_org_idempotency_conflicts_and_failures(env):
    _editor, reviewer, _publisher, card, people = setup_flow(env)
    write(
        reviewer,
        "/knowledge/test",
        {
            "card_id": card["card_id"],
            "expected_version": 0,
            "positive_case": "FIRST",
            "negative_case": "FIRST",
        },
        409,
    )
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('knowledge-other') RETURNING org_id"
        ).scalar_one()
        execute(c, "DELETE FROM role_grants WHERE principal_id=:p", p=people[1].id)
        execute(c, "UPDATE principals SET org_id=:o WHERE principal_id=:p", o=org, p=people[1].id)
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:p,:o,'reviewer')",
            o=org,
            p=people[1].id,
        )
    assert not workspace(reviewer)["cards"]
    write(
        reviewer,
        "/knowledge/review",
        {
            "card_id": card["card_id"],
            "expected_version": 0,
            "decision": "PRIVACY_PASS",
            "reason": "PRIVACY_CHECKED",
        },
        404,
    )


def test_scan_quarantines_private_and_near_duplicate_documents(env, monkeypatch):
    from backend.app.knowledge_sources import catalog

    class Feed:
        host = "fixtures.vetra.invalid"
        calls = 0

        def fetch(self, cursor):
            self.calls += 1
            base = catalog.Document("d1", "Nguồn nghiên cứu", "Hãy gọi lại qua kênh đã xác minh.")
            if self.calls == 1:
                return [base], "catalog-v1"
            return [
                base,
                catalog.Document("d2", "Gần trùng", "Hãy gọi lại qua kênh đã xác minh!"),
                catalog.Document(
                    "d3", "Cần lược", "Liên hệ private@example.invalid hoặc 0901234567."
                ),
            ], "catalog-v1"

    monkeypatch.setitem(catalog.FEEDS, "fixture-guidance-v1", Feed())
    editor, _, _, _, _ = setup_flow(env)
    j = write(editor, "/knowledge/scan", {"source_id": "S03"}, 202)
    assert run_once(env.worker)
    result = editor.get(W + "/knowledge/scan/" + j["job_id"]).json()
    assert result["duplicate"] == 1 and result["quarantined"] == 2
    data = workspace(editor)
    assert len(data["cards"]) == 1
    assert "private@example.invalid" not in str(data) and "0901234567" not in str(data)
    assert any("[ĐÃ LƯỢC]" in d["redacted_text"] for d in data["documents"])


def test_scan_rechecks_rights_and_lease_generation(env, monkeypatch):
    from backend.app.knowledge_sources import catalog

    editor, _ = staff(env, "editor")
    write(editor, "/knowledge/sources", source_body())
    j = write(editor, "/knowledge/scan", {"source_id": "S03"}, 202)

    class Stale(catalog.FixtureFeed):
        def fetch(self, cursor):
            with env.migrate.begin() as c:
                execute(
                    c,
                    "UPDATE knowledge_scan_jobs SET generation=generation+1,state='QUEUED' WHERE job_id=:j",
                    j=j["job_id"],
                )
            return super().fetch(cursor)

    monkeypatch.setitem(catalog.FEEDS, "fixture-guidance-v1", Stale())
    assert run_once(env.worker)
    assert not workspace(editor)["cards"]
    monkeypatch.setitem(catalog.FEEDS, "fixture-guidance-v1", catalog.FixtureFeed())
    assert run_once(env.worker)
    assert len(workspace(editor)["cards"]) == 1
    blocked = write(editor, "/knowledge/scan", {"source_id": "S03"}, 202)
    src = workspace(editor)["sources"][0]
    write(
        editor,
        "/knowledge/sources/S03",
        {
            "expected_version": src["version"],
            "rights_ref": src["rights_ref"],
            "scope": src["scope"],
            "expires_at": src["expires_at"],
            "enabled": False,
        },
        method="put",
    )
    assert run_once(env.worker)
    assert editor.get(W + "/knowledge/scan/" + blocked["job_id"]).json()["state"] == "FAILED"
    assert workspace(editor)["cards"][0]["draft"] is None


def test_feedback_versions_consent_and_no_automatic_publication(env):
    from backend.app.access import consent

    from .test_context_store import opened, turn

    editor, _ = staff(env, "editor")
    publisher, _ = staff(env, "publisher")
    reviewer, _ = staff(env, "reviewer")
    for _ in range(100):
        r = opened(env)
        turn(
            env,
            r,
            0,
            "finalize",
            share_codes=True,
            topic="PAY",
            notice=consent.NOTICE,
            consent_version=0,
        )
    assert workspace(editor)["topics"][0]["count"] == 100
    with env.app.begin() as c:
        candidate = one(c, "SELECT candidate_id FROM kb_candidates").candidate_id
    write(
        publisher,
        "/knowledge/build",
        {"card_ids": [str(candidate)], "expected_current": "NONE"},
        404,
    )
    x = Case(env)
    feedback = x.post(
        "/feedback", {"request_id": x.r, "revision": 1, "target": "ADVICE", "reason": "MISSING"}
    )
    payload = {"event_id": feedback["event_id"], "expected_version": 0, "outcome": "NEEDS_RESEARCH"}
    key = uuid4().hex
    result = write(reviewer, "/feedback/review", payload, key=key)
    assert write(reviewer, "/feedback/review", payload, key=key) == result
    write(reviewer, "/feedback/review", payload, 409)
    write(reviewer, "/feedback/review", payload | {"expected_version": 1, "outcome": "REVIEWED"})
    assert not workspace(editor)["cards"]
    with env.app.begin() as c:
        assert one(c, "SELECT count(*) n FROM ku_releases").n == 0


def test_concurrent_publish_and_manifest_tampering(env):
    from concurrent.futures import ThreadPoolExecutor

    from backend.app.knowledge_review import workflow
    from backend.app.knowledge_review.models import WorkflowPublish
    from backend.app.storage.transactions import Problem

    _, reviewer, publisher, card, people = setup_flow(env)
    card = approve(reviewer, card)
    built = [build(publisher, card), build(publisher, card)]

    def commit(value):
        try:
            with env.app.begin() as c:
                a = people[2]
                workflow.locks(c, a)
                return workflow.publish(
                    c,
                    a,
                    WorkflowPublish.model_validate(
                        {
                            k: value[k]
                            for k in (
                                "expected_current",
                                "card_ids",
                                "manifest_hash",
                                "question_bank_hash",
                                "index_hash",
                                "test_ref",
                            )
                        }
                    ),
                )["release_id"]
        except Problem as e:
            return e.status

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(commit, built))
    assert sum(x == 409 for x in results) == 1
    head = workspace(publisher)["current"]
    changed = build(publisher, workspace(publisher)["cards"][0], head)
    write(
        publisher,
        "/knowledge/publish",
        {
            k: changed[k]
            for k in (
                "expected_current",
                "card_ids",
                "manifest_hash",
                "question_bank_hash",
                "index_hash",
                "test_ref",
            )
        }
        | {"index_hash": "0" * 64},
        409,
    )


def test_multiple_documents_same_source_and_atomic_manifest(env, monkeypatch):
    from backend.app.knowledge_sources import catalog

    class Feed(catalog.FixtureFeed):
        def fetch(self, cursor):
            return [
                catalog.Document("A", "Mẫu A", "Hãy gọi lại người nhận qua số đã lưu."),
                catalog.Document(
                    "B", "Mẫu B", "Dừng thao tác và xác minh danh tính qua kênh độc lập."
                ),
            ], "catalog-v1"

    monkeypatch.setitem(catalog.FEEDS, "fixture-guidance-v1", Feed())
    editor, _ = staff(env, "editor")
    reviewer, _ = staff(env, "reviewer")
    publisher, _ = staff(env, "publisher")
    write(editor, "/knowledge/sources", source_body())
    write(editor, "/knowledge/scan", {"source_id": "S03"}, 202)
    assert run_once(env.worker)
    approved = [approve(reviewer, c) for c in workspace(editor)["cards"]]
    b = write(
        publisher,
        "/knowledge/build",
        {"expected_current": "NONE", "card_ids": [c["card_id"] for c in approved]},
    )
    result = publish(publisher, b)
    x = Case(env, "14-voice.mp4")
    x.quick(0)
    x.quick(1)
    assert (
        x.cmd(2, "finalize", share_codes=False, include_explanation=True)["technical"]["p1"] == 0.62
    )
    with env.app.begin() as c:
        manifest = one(
            c,
            "SELECT payload FROM manual_release_manifests WHERE release_id=:r",
            r=result["release_id"],
        ).payload
        assert (
            manifest["format_version"] == "workflow-v1"
            and len(manifest["sources"][0]["documents"]) == 2
        )
