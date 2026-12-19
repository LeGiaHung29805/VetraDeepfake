"""006 US2: a bounded search set, live permissions and allowlisted exports."""

import base64
from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy.exc import DBAPIError, IntegrityError

from backend.app.analysis.store import accept
from backend.app.storage.db import execute, one, rows
from backend.app.storage.purge import purge, remove, sweep
from backend.app.storage.transactions import now

from .conftest import person
from .test_case_investigation import FIELDS, read, staff
from .test_identity_consent import A
from .test_verification_history import Case


def seed(env, count=7, *, at=None):
    stamp = at or now() - timedelta(seconds=1)
    with env.app.begin() as c:
        ids = [
            accept(c, env.a, uuid4().hex, bytes(32), at=stamp, capacity=100) for _ in range(count)
        ]
        return rows(
            c,
            """SELECT request_id,case_ref FROM analysis_requests
            WHERE request_id=ANY(:ids) ORDER BY created_at DESC,request_id DESC""",
            ids=ids,
        )


def test_op02_ct05_same_timestamp_and_backdated_insert(env):
    original = seed(env)
    web, _ = staff(env)
    first = read(web, "/cases", limit=2)
    assert first["next_cursor"] and first["page_cursor"] and first["truncated"]
    assert all(
        str(x.request_id).encode() not in base64.urlsafe_b64decode(first["next_cursor"])
        for x in original
    )
    with env.app.begin() as c:
        stamp = one(c, "SELECT created_at FROM analysis_requests LIMIT 1").created_at
    late = seed(env, 1, at=stamp) + seed(env, 1, at=stamp - timedelta(days=1))
    found = first["items"][:]
    page = first
    while page["next_cursor"]:
        page = read(web, "/cases", limit=2, cursor=page["next_cursor"])
        assert page["as_of"] == first["as_of"]
        found.extend(page["items"])
    assert [x["case_ref"] for x in found] == [str(x.case_ref) for x in original]
    assert not {str(x.case_ref) for x in late} & {x["case_ref"] for x in found}
    assert read(web, "/cases", limit=2, cursor=first["page_cursor"])["items"] == first["items"]
    assert len(read(web, "/cases", limit=100)["items"]) == 9


def test_cursor_bound_to_filters_actor_org_roles_and_expiry(env):
    seed(env, 3)
    web, op = staff(env)
    first = read(web, "/cases", limit=1)
    cursor = first["next_cursor"]
    for query in ({"limit": 2}, {"q": "a"}, {"risk": "PAUSE"}, {"state": "FAILED"}):
        assert (
            web.get(A + "/cases", params={"limit": 1, "cursor": cursor, **query}).status_code == 400
        )
    changed = ("A" if cursor[0] != "A" else "B") + cursor[1:]
    assert web.get(A + "/cases", params={"limit": 1, "cursor": changed}).status_code == 400
    other, _ = staff(env, handle="second-operator")
    assert other.get(A + "/cases", params={"limit": 1, "cursor": cursor}).status_code == 400
    with env.migrate.begin() as c:
        org = execute(
            c, "INSERT INTO organizations(code) VALUES('outside006') RETURNING org_id"
        ).scalar_one()
        outside = person(c, "operator", org)
    from backend.app.monitoring.cases import CaseFilters, cases
    from backend.app.storage.transactions import Problem

    with pytest.raises(Problem, match="CURSOR"), env.app.begin() as c:
        cases(c, outside, CaseFilters(limit=1, cursor=cursor))
    with env.migrate.begin() as c:
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:p,:o,'case_reviewer')",
            p=op.id,
            o=op.org,
        )
    assert web.get(A + "/cases", params={"limit": 1, "cursor": cursor}).status_code == 400
    fresh = read(web, "/cases", limit=1)
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE investigation_snapshots SET expires_at=created_at WHERE principal_id=:p",
            p=op.id,
        )
    response = web.get(A + "/cases", params={"limit": 1, "cursor": fresh["page_cursor"]})
    assert response.status_code == 400 and response.json()["code"] == "CURSOR"
    with env.migrate.begin() as c:
        execute(c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:p", p=op.id)
    assert web.get(A + "/cases", params={"limit": 1, "cursor": cursor}).status_code == 403


def test_a21_ct09_live_delete_expiry_and_owner_change(env):
    original = seed(env, 6)
    web, _ = staff(env)
    first = read(web, "/cases", limit=2)
    with env.app.begin() as c:
        remove(c, env.a, original[2].request_id, uuid4().hex)
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE analysis_requests SET owner_id=:p WHERE request_id=:r",
            p=env.b.id,
            r=original[0].request_id,
        )
        execute(
            c,
            "UPDATE analysis_requests SET created_at=now()-interval '2 days',deadline=now()-interval '1 day',expires_at=now()-interval '1 second' WHERE request_id=:r",
            r=original[3].request_id,
        )
    replay = read(web, "/cases", limit=2, cursor=first["page_cursor"])
    assert str(original[0].case_ref) not in str(replay)
    rest = read(web, "/cases", limit=2, cursor=first["next_cursor"])
    assert [x["case_ref"] for x in rest["items"]] == [str(x.case_ref) for x in original[4:]]
    assert rest["next_cursor"] is None and not rest["truncated"]
    for target in original[2:4]:
        for suffix in ("", "/summary"):
            assert web.get(A + f"/cases/{target.case_ref}" + suffix).status_code == 404
    assert purge(env.purge, original[2].request_id, lambda _: None)
    with env.app.begin() as c:
        assert not execute(
            c,
            "SELECT count(*) FROM investigation_snapshot_items WHERE request_id=:r",
            r=original[2].request_id,
        ).scalar_one()


@pytest.mark.parametrize("constraint", ["count", "members"])
def test_concurrent_search_limit_is_atomic(env, monkeypatch, constraint):
    from concurrent.futures import ThreadPoolExecutor

    from backend.app.monitoring import pagination
    from backend.app.monitoring.cases import CaseFilters, cases
    from backend.app.storage.transactions import Problem

    seed(env, 4)
    _, op = staff(env)
    if constraint == "count":
        monkeypatch.setattr(pagination, "MAX_ACTIVE", 1)
    else:
        monkeypatch.setattr(pagination, "MAX_MEMBERS", 4)

    def request():
        try:
            with env.app.begin() as c:
                return len(cases(c, op, CaseFilters())["items"])
        except Problem as error:
            assert error.code == "SEARCH_LIMIT"
            return error.status

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: request(), range(2))) == [4, 429]
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM investigation_snapshots").scalar_one() == 1
        assert execute(c, "SELECT count(*) FROM investigation_snapshot_items").scalar_one() == 4


def test_filters_apply_before_snapshot_and_live_recheck(env):
    seed(env, 8)
    with env.worker.begin() as c:
        execute(
            c,
            "UPDATE analysis_requests SET state='FAILED',reason_code='TIMEOUT' WHERE request_id IN (SELECT request_id FROM analysis_requests ORDER BY request_id LIMIT 3)",
        )
    web, _ = staff(env)
    first = read(web, "/cases", limit=2, has_timeout=True, state="FAILED")
    assert len(first["items"]) == 2 and first["next_cursor"]
    second = read(
        web, "/cases", limit=2, has_timeout=True, state="FAILED", cursor=first["next_cursor"]
    )
    assert len(second["items"]) == 1 and not second["truncated"]
    ref = second["items"][0]["case_ref"]
    with env.migrate.begin() as c:
        execute(c, "UPDATE analysis_requests SET reason_code='OTHER' WHERE case_ref=:r", r=ref)
    assert not read(
        web, "/cases", limit=2, has_timeout=True, state="FAILED", cursor=first["next_cursor"]
    )["items"]


def test_bounded_snapshots_cleanup_and_database_grants(env, monkeypatch):
    from backend.app.monitoring import pagination

    seed(env, 4)
    web, op = staff(env)
    monkeypatch.setattr(pagination, "MAX_ITEMS", 3)
    response = web.get(A + "/cases")
    assert response.status_code == 422 and response.json()["code"] == "SEARCH_TOO_BROAD"
    with env.app.begin() as c:
        assert not execute(c, "SELECT count(*) FROM investigation_snapshots").scalar_one()
    monkeypatch.setattr(pagination, "MAX_ITEMS", 10)
    monkeypatch.setattr(pagination, "MAX_ACTIVE", 2)
    read(web, "/cases")
    read(web, "/cases")
    limited = web.get(A + "/cases")
    assert limited.status_code == 429
    assert 1 <= limited.json()["retry_after_s"] <= 600
    assert int(limited.headers["Retry-After"]) == limited.json()["retry_after_s"]
    for engine in (env.worker, env.app):
        with pytest.raises(DBAPIError), engine.begin() as c:
            execute(
                c,
                "UPDATE investigation_snapshots SET expires_at=now() WHERE principal_id=:p",
                p=op.id,
            )
    with pytest.raises(DBAPIError), env.worker.begin() as c:
        execute(c, "SELECT * FROM investigation_snapshots")
    with pytest.raises(IntegrityError), env.migrate.begin() as c:
        execute(c, "UPDATE investigation_snapshots SET expires_at=created_at+interval '11 minutes'")
    with pytest.raises(IntegrityError), env.app.begin() as c:
        execute(
            c,
            """INSERT INTO investigation_snapshot_items
            SELECT snapshot_id,request_id,owner_id,opened_at+interval '1 second'
            FROM investigation_snapshot_items LIMIT 1""",
        )
    with env.migrate.begin() as c:
        execute(c, "UPDATE investigation_snapshots SET expires_at=created_at")
    sweep(env, lambda _: None, test=True)
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM investigation_snapshot_items").scalar_one() == 0
    assert read(web, "/cases")["items"]


def test_op01_sc04_export_allowlist_even_with_reviewer_role(env):
    x = Case(env)
    x.quick(0)
    x.cmd(1, "finalize", share_codes=False, include_explanation=True)
    x.cmd(2, "reopen", revision=2)
    x.cmd(3, "finalize", share_codes=False, include_explanation=True)
    marker = "PRIVATE-006-EXPORT-CANARY"
    web, op = staff(env)
    with env.migrate.begin() as c:
        execute(
            c,
            "INSERT INTO role_grants(principal_id,org_id,role) VALUES(:p,:o,'case_reviewer')",
            p=op.id,
            o=op.org,
        )
        execute(c, "UPDATE principals SET display_name=:m WHERE realm='USER'", m=marker)
        execute(c, "UPDATE analysis_requests SET client_case_ref=:m", m=marker + ".mp4")
        execute(c, "UPDATE evidence_items SET label=:m", m="https://private.invalid/" + marker)
    [subject] = [u for u in read(web, "/users")["items"] if u["opened_count"]]
    assert (subject["opened_count"], subject["finalized_count"]) == (1, 2)
    [item] = read(web, "/cases", q=subject["subject_ref"][:8])["items"]
    path = "/cases/" + item["case_ref"]
    before = read(web, path + "/summary")
    assert set(before) == FIELDS and before["revision"] == 3 and before["p1"] == 0.79
    from .test_foundation_http import validator

    validator(web.get("/openapi.json").json(), A + "/cases/{id}/summary", "get").validate(before)
    assert marker not in str([subject, item, read(web, path), before])
    from .test_human_review import command, grant
    from .test_identity_consent import U

    grant(x)
    review = x.web.post(
        U + f"/assessments/{x.r}/reviews",
        json={"revision": before["revision"], "expected_version": x.ctx()["version"]},
        headers=x.headers | {"Idempotency-Key": uuid4().hex},
    )
    assert review.status_code == 201, review.text
    rid = review.json()["review_id"]
    command(web, rid)
    assert web.get(A + f"/reviews/{rid}/conversation").status_code == 200
    assigned = read(web, path + "/summary")
    assert set(assigned) == FIELDS and marker not in str(assigned)
    assert assigned["review_state"] == "ASSIGNED"
    grant(x, enabled=False)
    assert web.get(A + f"/reviews/{rid}/conversation").status_code == 404
    after = read(web, path + "/summary")
    assert set(after) == FIELDS and marker not in str(after)
    assert after["p1"] == before["p1"] and after["revision"] == before["revision"]
    with env.app.begin() as c:
        remove(c, person_actor(c, x.r), x.r, uuid4().hex)
    assert web.get(A + path + "/summary").status_code == 404


def test_interactive_search_does_not_hit_quota_after_twelve_filters(env):
    seed(env, 3)
    web, _ = staff(env)
    # Applying and clearing several filters during one review must remain usable.
    for index in range(13):
        read(web, "/cases", q=f"{index:08x}")
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM investigation_snapshots").scalar_one() == 13


def test_snapshot_member_budget_rolls_back_but_allows_existing_pages(env, monkeypatch):
    from backend.app.monitoring import pagination

    seed(env, 4)
    web, _ = staff(env)
    monkeypatch.setattr(pagination, "MAX_MEMBERS", 8)
    first = read(web, "/cases", limit=1)
    read(web, "/cases", limit=1)
    response = web.get(A + "/cases", params={"limit": 1})
    assert response.status_code == 429 and response.json()["code"] == "SEARCH_LIMIT"
    assert int(response.headers["Retry-After"]) > 0
    assert read(web, "/cases", limit=1, cursor=first["next_cursor"])["items"]
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM investigation_snapshots").scalar_one() == 2
        assert execute(c, "SELECT count(*) FROM investigation_snapshot_items").scalar_one() == 8


def person_actor(c, request_id):
    from backend.app.storage.transactions import Actor

    row = one(c, "SELECT owner_id,org_id FROM analysis_requests WHERE request_id=:r", r=request_id)
    return Actor(row.owner_id, row.org_id, test=True)
