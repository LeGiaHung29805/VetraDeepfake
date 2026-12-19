from datetime import timedelta

from backend.app.storage.purge import purge, receipt
from backend.app.storage.transactions import Actor, now

from .test_analysis_lifecycle import W, upload
from .test_identity_consent import client, signup


def test_notice_before_upload_and_receipt_after_deletion(env):
    web = client(env)
    user = signup(web, "retention-owner")
    notice = web.get(W + "/retention")
    assert notice.status_code == 200
    assert notice.json()["synthetic_only"] is True
    raw = web.post(
        W + "/analyze",
        content=b"must-not-parse",
        headers={
            "Origin": "https://testserver",
            "Idempotency-Key": "missing-notice",
            "X-CSRF-Token": user["csrf_token"],
            "Content-Type": "multipart/form-data",
        },
    )
    assert raw.status_code == 409 and raw.json()["code"] == "RETENTION_NOTICE_REQUIRED"
    result = upload(web, user)
    assert result.status_code == 202
    rid = result.json()["request_id"]
    policy = web.get(W + "/assessments/" + rid + "/retention")
    assert policy.status_code == 200
    deadlines = policy.json()
    assert deadlines["notice_version"] == notice.json()["notice_version"]
    assert deadlines["policy_version"] == notice.json()["policy_version"]
    from types import SimpleNamespace

    from .test_retention import asset

    asset(env, rid, SimpleNamespace(time=now()))
    response = web.delete(
        W + "/jobs/" + rid,
        headers={
            "Origin": "https://testserver",
            "Idempotency-Key": "erase",
            "X-CSRF-Token": user["csrf_token"],
        },
    )
    assert response.status_code == 202
    event = response.json()["event_id"]
    assert web.get(W + "/jobs/" + rid).status_code == 404
    current = web.get(W + "/deletions/" + event)
    assert current.status_code == 200
    assert current.json()["status"] == "REQUESTED"
    assert current.json()["online_verified_at"] is None
    assert current.json()["backup_expires_at"] > current.json()["deadline"]
    other = client(env)
    signup(other, "retention-other")
    assert other.get(W + "/deletions/" + event).status_code == 404
    assert web.get(W + "/deletions").json()["items"][0]["event_id"] == event

    def unavailable(_):
        raise OSError("private-path-must-not-leak")

    # A real object reference makes the first adapter call fail.
    assert not purge(env.purge, rid, unavailable)
    pending = web.get(W + "/deletions/" + event).json()
    assert pending["status"] == "RETRY_WAIT"
    assert pending["error_code"] == "OBJECT_UNAVAILABLE"
    assert "private-path" not in str(pending)
    assert purge(env.purge, rid, lambda _: None, at=now() + timedelta(minutes=10))
    done = web.get(W + "/deletions/" + event).json()
    assert done["status"] == "VERIFIED" and done["online_verified_at"]
    actor = Actor(user["id"], env.a.org, test=True)
    with env.app.begin() as c:
        import pytest

        from backend.app.storage.transactions import Problem

        with pytest.raises(Problem):
            receipt(c, actor, event, at=now() + timedelta(days=9))
