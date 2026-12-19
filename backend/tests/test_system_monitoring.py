from datetime import timedelta, timezone
from uuid import uuid4

from backend.app.monitoring import telemetry
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import now

from .test_case_investigation import staff
from .test_human_review import finalized
from .test_identity_consent import A

MEDIA = "application/vnd.vetra.ops-v2+json"
PATH = "/web" + A + "/monitoring"


def read(web, path="/overview", status=200, **filters):
    res = web.get(PATH + path, params=filters, headers={"Accept": MEDIA})
    assert res.status_code == status, res.text
    if status == 200:
        assert res.headers["content-type"].startswith(MEDIA)
        assert res.headers["vary"] == "Accept"
        assert "no-store" in res.headers["cache-control"]
    return res.json()


def beats(env, org, at=None):
    with env.app.begin() as c:
        for source in ("api", "worker"):
            telemetry.beat(c, org, source, at=at)


def test_mo01_mo02_overview_and_safe_trace(env, monkeypatch):
    cases = [finalized(env, handle=h) for h in ("alice", "bobby", "carol")]
    first = cases[0]
    first.cmd(2, "reopen", revision=2)
    first.cmd(3, "finalize", share_codes=False, include_explanation=True)
    with env.migrate.begin() as c:
        row = one(
            c,
            "SELECT org_id,trace_id,expires_at FROM analysis_requests WHERE request_id=:r",
            r=first.r,
        )
        for x, ms in zip(cases, (100, 200, 600), strict=True):
            execute(
                c,
                "UPDATE monitoring_events SET total_ms=:ms WHERE request_id=:r AND kind='COMPLETE'",
                r=x.r,
                ms=ms,
            )
    with env.app.begin() as c:
        kw = {
            "org": row.org_id,
            "request_id": first.r,
            "trace_id": row.trace_id,
            "kind": "TIMEOUT",
            "synthetic": True,
            "event_id": uuid4(),
            "observed_at": now(),
            "expires_at": row.expires_at,
        }
        telemetry.record(c, **kw)
        telemetry.record(
            c, **(kw | {"observed_at": kw["observed_at"].astimezone(timezone(timedelta(hours=7)))})
        )
        telemetry.record(c, **(kw | {"event_id": uuid4()}))
    web, _ = staff(env)
    beats(env, row.org_id)
    data = read(web, synthetic=True)
    assert data["counts"]["cases"] == 3
    assert data["counts"]["finalizations"] == 4
    assert data["counts"]["timeout_events"] == 2
    assert data["counts"]["affected_cases"] == 1
    assert data["counts"]["duplicate_deliveries"] == 1
    assert data["latency"]["total"]["n"] == 3
    assert data["latency"]["total"]["p95_ms"] == 600
    assert data["coverage"]["audio"]["observed"] == 3
    assert data["coverage"]["sync"]["ratio"] is None
    assert data["groups"][0]["ram_peak_bytes"] > 0
    with env.app.begin() as c:
        opened = one(c, "SELECT min(created_at) at FROM analysis_requests").at.isoformat()
        assert not one(
            c,
            "SELECT has_column_privilege(current_user,'monitoring_events','total_ms','UPDATE') ok",
        ).ok
        assert not one(
            c, "SELECT has_table_privilege(current_user,'monitoring_events','DELETE') ok"
        ).ok
    assert read(web, synthetic=True, before=opened)["counts"]["cases"] == 0
    assert read(web, synthetic=True, **{"from": opened})["counts"]["cases"] == 3
    trace = read(web, "/traces/" + str(row.trace_id))
    assert trace["pins"]["model_id"] == data["current_model"]["model_id"]
    assert len([e for e in trace["events"] if e["kind"] == "FINALIZE"]) == 2
    assert trace["case_ref"] != first.r
    for private in (
        "source_sha256",
        "password",
        "transcript",
        "owner_id",
        "object_ref",
        "PRESS",
        "question_id",
    ):
        assert private not in str(trace)
    legacy = web.get(PATH + "/overview")
    assert legacy.status_code == 200
    assert set(legacy.json()) == {
        "as_of",
        "partial",
        "attempts",
        "assessments",
        "explain_calls",
        "kb_matches",
        "dups",
        "revoked",
    }
    assert legacy.json()["assessments"] == 0  # legacy default excludes synthetic examples
    assert first.web.get(PATH + "/overview").status_code == 401
    from backend.app.monitoring import overview

    monkeypatch.setattr(overview, "MAX_CASES", 1)
    limited = read(web, synthetic=True)
    assert limited["partial"] and limited["truncated"]
    assert limited["counts"]["cases"] is None
    assert limited["counts"]["completed"] is None
    assert limited["latency"]["total"]["p95_ms"] is None
    assert "cohort_limit" in limited["missing_sources"]


def test_missing_heartbeat_and_telemetry_remain_partial(env):
    x = finalized(env)
    web, actor = staff(env)
    old = now() - timedelta(minutes=2)
    beats(env, actor.org, at=old)
    data = read(web, synthetic=True)
    assert data["partial"]
    assert data["as_of"] == old.isoformat().replace("+00:00", "Z")
    assert set(data["missing_sources"]) >= {"api", "worker"}
    with env.migrate.begin() as c:
        execute(c, "ALTER TABLE monitoring_events RENAME TO hidden_events")
    try:
        data = read(web, synthetic=True)
        assert data["counts"]["cases"] == 1
        assert data["counts"]["attempts"] is None
        assert "telemetry" in data["missing_sources"]
        assert data["latency"]["total"]["p95_ms"] is None
        filtered = read(web, synthetic=True, device="cpu")
        assert filtered["partial"] and filtered["counts"]["cases"] is None
        assert "case_attribution" in filtered["missing_sources"]
    finally:
        with env.migrate.begin() as c:
            execute(c, "ALTER TABLE hidden_events RENAME TO monitoring_events")
    with env.app.begin() as c:
        assert one(c, "SELECT score FROM p1_assessments WHERE request_id=:r", r=x.r).score == 0.79


def test_attempts_rejections_filters_and_revocation(env):
    x = finalized(env)
    web, actor = staff(env)
    beats(env, actor.org)
    notice = x.web.get("/web/api/v1/deepfake/retention").json()
    result = x.web.post(
        "/web/api/v1/deepfake/analyze",
        files={"media": ("bad.txt", b"bad", "text/plain")},
        headers=x.headers
        | {
            "Idempotency-Key": uuid4().hex,
            "Retention-Policy": notice["policy_version"],
            "Retention-Notice": notice["notice_version"],
        },
    )
    assert result.status_code == 415
    rejected = read(web, "/traces/" + result.json()["trace_id"])
    assert rejected["case_ref"] is None and rejected["pins"] is None
    assert len(rejected["events"]) == 1 and rejected["events"][0]["kind"] == "REJECTED"
    data = read(web, synthetic=True)
    assert (
        data["counts"]["cases"] == 1
        and data["counts"]["rejected"] == 1
        and data["counts"]["attempts"] == 2
    )
    assert read(web, synthetic=False)["counts"]["cases"] == 0
    from .test_analysis_lifecycle import upload

    duplicate = upload(x.web, x.user)
    assert duplicate.status_code == 202 and duplicate.json()["request_id"] == x.r
    repeated = read(web, synthetic=True)
    assert repeated["counts"]["cases"] == 1 and repeated["counts"]["attempts"] == 3
    assert repeated["counts"]["duplicate_commands"] == 1
    assert read(web, model_id=str(uuid4()), synthetic=True)["counts"]["cases"] == 0
    for query in (
        {"org_id": str(uuid4())},
        {"device": "my-laptop"},
        {"from": "2026-01-01"},
        {"from": "2026-02-01T00:00:00Z", "before": "2026-01-01T00:00:00Z"},
    ):
        read(web, status=422, **query)
    assert web.get(PATH + "/overview", headers={"Accept": "application/xml"}).status_code == 406
    with env.migrate.begin() as c:
        execute(c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:id", id=actor.id)
    read(web, status=403)


def test_operator_organization_roles_deletion_and_bearer(env):
    from starlette.requests import Request

    from backend.app.access import auth

    x = finalized(env)
    web, _actor = staff(env)
    with env.app.begin() as c:
        trace = one(c, "SELECT trace_id FROM analysis_requests WHERE request_id=:r", r=x.r).trace_id
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('monitoring-outside') RETURNING org_id"
        ).scalar_one()
    foreign, foreign_actor = staff(env, handle="operator-outside")
    # Change membership after a real MFA login; the next read must use current identity.
    with env.migrate.begin() as c:
        execute(c, "DELETE FROM role_grants WHERE principal_id=:id", id=foreign_actor.id)
        execute(
            c,
            "UPDATE principals SET org_id=:org WHERE principal_id=:id",
            org=org,
            id=foreign_actor.id,
        )
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:id,:org,'operator')",
            org=org,
            id=foreign_actor.id,
        )
    assert read(foreign, synthetic=True)["counts"]["cases"] == 0
    read(foreign, "/traces/" + str(trace), status=404)
    for role in ("case_reviewer", "reviewer"):
        other, _ = staff(env, role)
        read(other, status=403)
        read(other, "/traces/" + str(trace), status=403)
    request = Request(
        {
            "type": "http",
            "method": "GET",
            "headers": [
                (b"cookie", ("; ".join(k + "=" + v for k, v in web.cookies.items())).encode())
            ],
        }
    )
    with env.app.begin() as c:
        credential = auth.web_bearer(c, request, True, "STAFF")
    legacy = web.get(A + "/monitoring/overview", headers={"Authorization": "Bearer " + credential})
    assert legacy.status_code == 200
    # USER tickets and cookies cannot become a staff bearer.
    with env.app.begin() as c:
        user_request = Request(
            {
                "type": "http",
                "method": "GET",
                "headers": [
                    (b"cookie", ("; ".join(k + "=" + v for k, v in x.web.cookies.items())).encode())
                ],
            }
        )
        user_token = auth.web_bearer(c, user_request, True)
    assert (
        web.get(
            A + "/monitoring/overview", headers={"Authorization": "Bearer " + user_token}
        ).status_code
        == 401
    )
    assert x.web.delete(x.job, headers=x.headers | {"Idempotency-Key": uuid4().hex}).is_success
    read(web, "/traces/" + str(trace), status=404)
    assert read(web, synthetic=True)["counts"]["cases"] == 0
