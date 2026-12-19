from unittest.mock import patch
from uuid import uuid4

import pyotp

from backend.app.access.consent import NOTICE
from backend.app.analysis.store import accept
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import now

from .conftest import person
from .fakes.operator import provision
from .test_identity_consent import A, U, client, post
from .test_verification_history import Case

FIELDS = {
    "case_ref",
    "synthetic",
    "scenario_code",
    "model_id",
    "release_id",
    "p1",
    "revision",
    "decision",
    "review_state",
}


def staff(env, role="operator", **options):
    actor, login, secret = provision(env, role, **options)
    web = client(env)
    at = now()
    # Keep generation and verification in the same TOTP step, even at its boundary.
    with patch("backend.app.access.auth.now", return_value=at):
        res = post(web, A + "/auth/login", login | {"otp": pyotp.TOTP(secret).at(at)})
    assert res.status_code == 200, res.text
    web.headers.update({"X-CSRF-Token": res.json()["csrf_token"]})
    return web, actor


def read(web, path, **filters):
    res = web.get(A + path, params=filters)
    assert res.status_code == 200, res.text
    assert "no-store" in res.headers["cache-control"]
    return res.json()


def test_op01_ct09_investigation(env):
    case = Case(env)
    case.quick(0)
    options = {"share_codes": False, "include_explanation": True}
    case.cmd(1, "finalize", **options)
    case.cmd(2, "reopen", revision=2)
    case.cmd(3, "retract", fact_id=case.ctx()["facts"][0]["fact_id"])
    case.cmd(4, "finalize", **options)
    web, _ = staff(env)
    marker = "private-marker-006"
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE analysis_requests SET client_case_ref=:m WHERE request_id=:r",
            m=marker,
            r=case.r,
        )
        execute(c, "UPDATE principals SET display_name=:m WHERE realm='USER'", m=marker)
        execute(c, "UPDATE evidence_items SET label=:m", m=marker)
        row = one(
            c,
            """SELECT subject_ref,case_ref FROM analysis_requests a JOIN principals p
          ON a.owner_id=p.principal_id WHERE request_id=:r""",
            r=case.r,
        )
    [u] = read(web, "/users", q=str(row.subject_ref)[:8])["items"]
    assert u["opened_count"] == 1 and u["finalized_count"] == 2
    [item] = read(
        web,
        "/cases",
        subject_ref=u["subject_ref"],
        risk="VERIFY",
        scenario_code="01",
        state="COMPLETED",
    )["items"]
    assert item["case_ref"] == str(row.case_ref) and item["has_timeout"] is False
    opened = item["opened_at"]
    assert not read(web, "/cases", opened_before=opened)["items"]
    assert read(web, "/cases", opened_from=opened)["items"] == [item]
    for query in (
        {"risk": "PAUSE"},
        {"scenario_code": "03"},
        {"q": "deadbeefdeadbeef"},
        {"has_timeout": True},
    ):
        assert not read(web, "/cases", **query)["items"]
    path = "/cases/" + item["case_ref"]
    detail = read(web, path)
    assert detail["p1"] == 0.79 and detail["answer_count"] == 1
    assert [r["revision"] for r in detail["revisions"] if r["finalized_at"]] == [4, 2]
    assert detail["policy_id"] == "policy-4.4" and detail["calibration_id"] == "c1"
    assert all(t["calls"] == 0 and t["trace_id"] for t in detail["revisions"])
    res = web.get(A + path + "/summary")
    assert "attachment" in res.headers["content-disposition"]
    report = res.json()
    assert set(report) == FIELDS and report["revision"] == 4 and report["decision"] == "VERIFY"
    for private in [
        marker,
        case.r,
        case.sid,
        "alice",
        "object_ref",
        "source_sha256",
        "transcript",
        "password",
        "csrf_token",
    ]:
        assert private not in str([u, item, detail, report])
    rights = U + "/assessments/" + case.r + "/consents"
    for enabled in (True, False):
        version = case.web.get(rights).json()["version"]
        change = case.web.put(
            rights + "/media",
            json={"enabled": enabled, "expected_version": version, "notice_version": NOTICE},
            headers=case.headers | {"Idempotency-Key": uuid4().hex},
        )
        assert change.status_code == 200
        assert read(web, path + "/summary") == report
    assert web.get(A + "/cases/" + case.r).status_code == 404
    assert case.web.get(A + path).status_code == 401
    assert case.web.delete(
        case.job, headers=case.headers | {"Idempotency-Key": uuid4().hex}
    ).is_success
    assert not read(web, "/cases")["items"]
    assert read(web, "/users", subject_ref=u["subject_ref"])["items"][0]["opened_count"] == 0
    assert web.get(A + path).status_code == web.get(A + path + "/summary").status_code == 404


def test_scope_same_clip_and_revocation(env):
    one_case = Case(env, "08.mp4")
    two = Case(env, "08.mp4", handle="bobby")
    web, op = staff(env)
    with env.migrate.begin() as c:
        foreign = person(
            c,
            org=execute(
                c, "INSERT INTO organizations(code) VALUES ('outside') RETURNING org_id"
            ).scalar_one(),
        )
    with env.app.begin() as c:
        r = accept(c, foreign, "other", bytes(32))
        outside = one(c, "SELECT case_ref FROM analysis_requests WHERE request_id=:r", r=r).case_ref
    result = read(web, "/cases")
    assert len(result["items"]) == 2 and not result["truncated"]
    assert len({i["case_ref"] for i in result["items"]}) == 2
    assert read(web, "/cases", limit=1)["truncated"] and read(web, "/users", limit=1)["truncated"]
    assert web.get(A + f"/cases/{outside}").status_code == 404
    assert web.get(A + f"/cases/{outside}/summary").status_code == 404
    assert all(c.r not in str(result) for c in (one_case, two))
    path = "/cases/" + result["items"][0]["case_ref"]
    assert read(web, path)["p1"] is None and read(web, path + "/summary")["p1"] is None
    reviewer, _ = staff(env, "case_reviewer")
    for bad in [
        {"org_id": str(foreign.org)},
        {"limit": 101},
        {"cursor": "x"},
        {"opened_from": "2026-12-18"},
        {"opened_from": "2026-12-18T00:00:00Z", "opened_before": "2026-12-17T00:00:00Z"},
    ]:
        assert web.get(A + "/cases", params=bad).status_code == 422
    with env.migrate.begin() as c:
        execute(c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:id", id=op.id)
    for route in ("/users", "/cases", path, path + "/summary"):
        assert web.get(A + route).status_code == reviewer.get(A + route).status_code == 403


def test_multiple_timeouts_and_expiry(env):
    web, _ = staff(env)
    with env.app.begin() as c:
        r = accept(c, env.a, "queued", bytes(32))
        execute(
            c,
            """INSERT INTO audit_and_orchestration_logs(trace_id,request_ref,stage,event_type,result,synthetic,expires_at)
         SELECT gen_random_uuid(),:r,'WORKER','TIMEOUT','ERR',true,now()+interval '1 day' FROM generate_series(1,2)""",
            r=r,
        )
    [item] = read(web, "/cases", has_timeout=True)["items"]
    path = "/cases/" + item["case_ref"]
    assert read(web, path + "/summary")["revision"] is None
    with env.migrate.begin() as c:
        execute(
            c,
            """UPDATE analysis_requests SET created_at=now()-interval '10 days',
          deadline=now()-interval '9 days',expires_at=now()-interval '3 days' WHERE request_id=:r""",
            r=r,
        )
    assert not read(web, "/cases")["items"]
    assert web.get(A + path).status_code == web.get(A + path + "/summary").status_code == 404


def test_timeout_without_decision(env):
    web, _ = staff(env)
    with env.app.begin() as c:
        r = accept(c, env.a, "queued", bytes(32))
    with env.worker.begin() as c:
        execute(
            c,
            "UPDATE analysis_requests SET state='FAILED',reason_code='TIMEOUT' WHERE request_id=:r",
            r=r,
        )
    [item] = read(web, "/cases", has_timeout=True, state="FAILED")["items"]
    assert item["action_risk"] is None and item["scenario_code"] is None
    detail = read(web, "/cases/" + item["case_ref"])
    assert detail["p1"] is None and not detail["revisions"]
