"""007: real cookie/MFA requests against isolated PostgreSQL schemas."""

from uuid import uuid4

import pytest

from backend.app.access.consent import NOTICE
from backend.app.feedback_review import cases
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Problem

from .conftest import person
from .test_case_investigation import staff
from .test_identity_consent import A, U, client, signup
from .test_verification_history import Case


def finalized(env, **kw):
    x = Case(env, **kw)
    x.quick(0)
    x.cmd(1, "finalize", share_codes=False, include_explanation=True)
    return x


def grant(x, scope="chat", enabled=True):
    path = U + f"/assessments/{x.r}/consents"
    version = x.web.get(path).json()["version"]
    res = x.web.put(
        path + "/" + scope,
        json={"enabled": enabled, "expected_version": version, "notice_version": NOTICE},
        headers=x.headers | {"Idempotency-Key": uuid4().hex},
    )
    assert res.status_code == 200, res.text


def history(x):
    res = x.web.get(U + f"/assessments/{x.r}/reviews", headers=x.headers)
    assert res.status_code == 200, res.text
    return res.json()


def request_review(x, key=None, status=201, **extra):
    res = x.web.post(
        U + f"/assessments/{x.r}/reviews",
        json={"revision": 2, "expected_version": 2, **extra},
        headers=x.headers | {"Idempotency-Key": key or uuid4().hex},
    )
    assert res.status_code == status, res.text
    return res.json()


def command(web, rid, op="claim", version=0, key=None, status=200, **extra):
    res = web.post(
        A + f"/reviews/{rid}/{op}",
        json={"expected_version": version, **extra},
        headers={"Origin": "https://testserver", "Idempotency-Key": key or uuid4().hex},
    )
    assert res.status_code == status, res.text
    return res.json()


def test_owner_review_lifecycle_and_receipts(env):
    x = finalized(env)
    assert history(x)["eligibility"]["reason"] == "NO_VIEWABLE_SOURCE"
    grant(x, "training")
    grant(x, "media")
    request_review(x, status=409)
    grant(x)
    assert history(x)["eligibility"]["can_request"]
    first = request_review(x, key="create")
    assert request_review(x, key="create") == first
    request_review(x, status=409)
    request_review(x, key="create", status=409, expected_version=1)
    rid = first["review_id"]
    web, actor = staff(env, "case_reviewer")
    assert set(web.get(A + "/reviews").json()["items"][0]) == {
        "review_id",
        "revision",
        "state",
        "version",
        "created_at",
    }
    path = A + f"/reviews/{rid}/conversation"
    assert web.get(path).status_code == 404
    command(web, rid, key="claim")
    assert command(web, rid, key="claim")["state"] == "ASSIGNED"
    chat = web.get(path)
    assert chat.status_code == 200
    assert chat.json()["revision"] == 2
    assert chat.json()["question_bank_version"] == "default-v1"
    assert chat.json()["items"][0] == {
        "question_id": "q-press",
        "question": "Người gửi có thúc giục bạn làm ngay không?",
        "fact_code": "PRESS",
        "value": "YES",
    }
    assert "no-store" in chat.headers["cache-control"]
    with env.migrate.begin() as c:
        for bank, prompt in [
            ("other-bank", "Wrong bank"),
            ("default-v1", "Câu hỏi của bản đã ghim"),
        ]:
            execute(
                c,
                """INSERT INTO question_bank(question_id,version,rule_id,prerequisites,prompt,answer_map)
                VALUES('q-press',:v,'PRESS','{}',:p,'{}')""",
                v=bank,
                p=prompt,
            )
    assert web.get(path).json()["items"][0]["question"] == "Câu hỏi của bản đã ghim"
    command(web, rid, "resolve", 1, status=422, outcome="AGREE", reason="OTHER")
    command(
        web, rid, "resolve", 1, status=422, outcome="AGREE", reason="VERIFY_SOURCE", text="private"
    )
    result = command(
        web, rid, "resolve", 1, key="resolve", outcome="FLAG_ERROR", reason="WRONG_CONTEXT"
    )
    assert result == command(
        web, rid, "resolve", 1, key="resolve", outcome="FLAG_ERROR", reason="WRONG_CONTEXT"
    )
    assert result["state"] == "CLOSED"
    assert web.get(path).status_code == 404
    assert history(x)["items"][0]["outcome"]["reason"] == "WRONG_CONTEXT"
    request_review(x, status=409)
    with env.app.begin() as c:
        assert one(c, "SELECT count(*) n FROM review_outcomes").n == 1
        assert one(c, "SELECT count(*) n FROM outbox_events WHERE type='REVIEW_CLOSED'").n == 1
        assert one(c, "SELECT score FROM p1_assessments WHERE request_id=:r", r=x.r).score == 0.79
        assert (
            one(c, "SELECT reviewer_id FROM case_reviews WHERE review_id=:id", id=rid).reviewer_id
            == actor.id
        )


def test_cancel_reopen_revoke_and_owner_isolation(env):
    x = finalized(env)
    grant(x)
    first = request_review(x)
    rid = first["review_id"]
    other = client(env)
    b = signup(other, "bobby")
    path = U + f"/assessments/{x.r}/reviews"
    assert other.get(path).status_code == 404
    assert (
        other.post(
            path,
            json={"revision": 2, "expected_version": 2},
            headers={
                "Origin": "https://testserver",
                "X-CSRF-Token": b["csrf_token"],
                "Idempotency-Key": "b",
            },
        ).status_code
        == 404
    )
    headers = x.headers | {"Idempotency-Key": "cancel", "If-Match": '"0"'}
    assert x.web.delete(path + "/" + rid, headers=headers).json()["state"] == "CANCELLED"
    assert x.web.delete(path + "/" + rid, headers=headers).status_code == 200
    second = request_review(x)
    assert second["review_id"] != rid
    web, _ = staff(env, "case_reviewer")
    command(web, second["review_id"])
    grant(x, "chat", False)
    assert history(x)["items"][0]["state"] == "CANCELLED"
    assert web.get(A + f"/reviews/{second['review_id']}/conversation").status_code == 404
    grant(x)
    third = request_review(x)
    command(web, third["review_id"])
    x.cmd(2, "reopen", revision=2)
    command(
        web, third["review_id"], "resolve", 1, status=404, outcome="AGREE", reason="VERIFY_SOURCE"
    )
    assert history(x)["items"][0]["state"] == "CANCELLED"
    x.cmd(3, "finalize", share_codes=False, include_explanation=True)
    new = request_review(x, revision=3, expected_version=4)
    assert new["revision"] == 3
    assert all(i["outcome"] is None for i in history(x)["items"])


def test_missing_confirmed_chat_and_staff_revocation(env):
    empty = Case(env)
    empty.cmd(0, "finalize", share_codes=False, include_explanation=True)
    grant(empty)
    request_review(empty, revision=1, expected_version=1, status=409)
    x = finalized(env, handle="second-owner")
    grant(x)
    rid = request_review(x)["review_id"]
    web, actor = staff(env, "case_reviewer")
    command(web, rid)
    with env.migrate.begin() as c:
        execute(c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:u", u=actor.id)
    assert web.get(A + f"/reviews/{rid}/conversation").status_code == 403
    assert history(x)["items"][0]["state"] == "CANCELLED"
    assert history(x)["eligibility"]["can_request"]
    assert request_review(x)["review_id"] != rid


def test_rv02_roles_organization_and_private_drafts(env):
    x = Case(env)
    marker = "private-canary-007"
    proposal = x.cmd(0, "propose", text="Họ giục chuyển ngay " + marker)
    x.cmd(1, "confirm", proposal_id=proposal["proposal_id"])
    x.cmd(2, "finalize", share_codes=False, include_explanation=True)
    grant(x)
    item = request_review(x, expected_version=3)
    rid = item["review_id"]
    web, _ = staff(env, "case_reviewer")
    command(web, rid)
    projection = web.get(A + f"/reviews/{rid}/conversation")
    assert projection.status_code == 200
    assert marker not in projection.text
    assert all(f["question_id"] is None for f in projection.json()["items"])
    for role in ("operator", "reviewer"):
        forbidden, _ = staff(env, role)
        assert forbidden.get(A + "/reviews").status_code == 403
        assert forbidden.get(A + f"/reviews/{rid}/conversation").status_code == 403
        command(forbidden, rid, status=403)
        command(forbidden, rid, "resolve", 1, status=403, outcome="AGREE", reason="VERIFY_SOURCE")
    assert x.web.get(A + "/reviews").status_code == 401
    for query in (
        {"reviewer_id": str(uuid4())},
        {"org_id": str(uuid4())},
        {"limit": 101},
        {"cursor": "x"},
    ):
        assert web.get(A + "/reviews", params=query).status_code == 422
    command(web, rid, status=422, reviewer_id=str(uuid4()))
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('outside-review') RETURNING org_id"
        ).scalar_one()
        foreign = person(c, "case_reviewer", org=org)
    with env.app.begin() as c:
        assert not cases.queue(c, foreign, 20)["items"]
    with pytest.raises(Problem, match="NOT_FOUND"), env.app.begin() as c:
        cases.conversation(c, foreign, rid)
    path = U + f"/assessments/{x.r}/reviews/{rid}"
    for value in ('W/"1"', '"1', "-1", "*", "9223372036854775808"):
        res = x.web.delete(
            path, headers=x.headers | {"Idempotency-Key": uuid4().hex, "If-Match": value}
        )
        assert res.status_code == 422
    res = x.web.delete(
        path, headers=x.headers | {"Idempotency-Key": uuid4().hex, "If-Match": '"0"'}
    )
    assert res.status_code == 409
    assert history(x)["items"][0]["state"] == "ASSIGNED"
