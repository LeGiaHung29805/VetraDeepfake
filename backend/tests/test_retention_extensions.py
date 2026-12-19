from datetime import timedelta
from types import SimpleNamespace

import pytest

from backend.app.analysis.service import SAMPLES
from backend.app.analysis.store import accept
from backend.app.storage.db import execute
from backend.app.storage.purge import purge, receipt, receipts, remove
from backend.app.storage.transactions import Problem, now

from .test_analysis_lifecycle import W, upload
from .test_identity_consent import client, signup
from .test_retention import asset


def switch_policy(env):
    with env.migrate.begin() as c:
        execute(
            c,
            """INSERT INTO retention_policies(retention_policy_id,case_ttl,session_ttl,media_ttl,synthetic_only,notice_version)
            VALUES('fixture-v2','6 days','12 hours','30 minutes',true,'retention-notice-v2')""",
        )
        execute(
            c,
            "UPDATE retention_policy_heads SET retention_policy_id='fixture-v2',version=version+1 WHERE environment='fixture'",
        )


def test_policy_change_requires_review_and_retry_keeps_original_deadlines(env):
    web = client(env)
    user = signup(web, "policy-owner")
    original = web.get(W + "/retention").json()
    accepted = upload(web, user, key="original").json()
    rid = accepted["request_id"]
    deadline = web.get(W + "/assessments/" + rid + "/retention").json()
    switch_policy(env)
    headers = {
        "Origin": "https://testserver",
        "X-CSRF-Token": user["csrf_token"],
        "Idempotency-Key": "new-intent",
        "Retention-Policy": original["policy_version"],
        "Retention-Notice": original["notice_version"],
    }
    rejected = web.post(W + "/analyze", content=b"not-parsed", headers=headers)
    assert rejected.status_code == 409 and rejected.json()["code"] == "RETENTION_POLICY_CHANGED"
    replay = web.post(
        W + "/analyze",
        files={"media": ("sample.mp4", (SAMPLES / "01-voice.mp4").read_bytes())},
        headers=headers | {"Idempotency-Key": "original"},
    )
    assert replay.status_code == 202 and replay.json() == accepted
    assert web.get(W + "/assessments/" + rid + "/retention").json() == deadline
    fresh = upload(web, user, key="new-intent")
    assert fresh.status_code == 202 and fresh.json()["request_id"] != rid
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM analysis_requests").scalar_one() == 2


def test_policy_changed_during_upload_requires_new_confirmation(env, monkeypatch):
    from backend.app.analysis import service

    web = client(env)
    user = signup(web, "policy-race-owner")
    original = service.parse

    async def parse_then_change_policy(request):
        fields = await original(request)
        switch_policy(env)
        return fields

    monkeypatch.setattr(service, "parse", parse_then_change_policy)
    rejected = upload(web, user, key="policy-race")
    assert rejected.status_code == 409
    assert rejected.json()["code"] == "RETENTION_POLICY_CHANGED"
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM analysis_requests").scalar_one() == 0
    monkeypatch.setattr(service, "parse", original)
    accepted = upload(web, user, key="policy-race")
    assert accepted.status_code == 202
    value = web.get(W + "/assessments/" + accepted.json()["request_id"] + "/retention").json()
    assert value["policy_id"] == "fixture-v2"


def test_receipt_blocked_deadline_expiry_and_cursor_scope(env):
    current = now()
    with env.app.begin() as c:
        r = accept(c, env.a, "blocked", bytes(32))
    asset(env, r, SimpleNamespace(time=current))
    with env.app.begin() as c:
        event = remove(c, env.a, r, "erase")

    def offline(_):
        raise OSError("private-path")

    for attempt in range(5):
        assert not purge(env.purge, r, offline, at=current + timedelta(seconds=attempt * 60 + 1))
    with env.app.begin() as c:
        result = receipt(c, env.a, event, at=current + timedelta(hours=2))
        assert result["status"] == "BLOCKED" and result["attempts"] == 5 and result["overdue"]
        with pytest.raises(Problem, match="NOT_FOUND"):
            receipt(c, env.a, event, at=result["receipt_expires_at"])
        for i in range(3):
            other = accept(c, env.a, "page-" + str(i), bytes(32))
            remove(c, env.a, other, "delete-" + str(i))
        first = receipts(c, env.a, limit=2)
        second = receipts(c, env.a, limit=2, cursor=first["next_cursor"])
        assert len({row["event_id"] for row in first["items"] + second["items"]}) == 4
        with pytest.raises(Problem, match="CURSOR"):
            receipts(c, env.b, limit=2, cursor=first["next_cursor"])
