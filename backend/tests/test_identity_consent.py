from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.access.consent import NOTICE
from backend.app.analysis.store import accept
from backend.app.main import create_app
from backend.app.storage.db import execute
from backend.app.storage.transactions import Actor

U = "/api/v1/deepfake"
A = "/api/v1/admin"


def client(env):
    return TestClient(create_app(env.app, test=True), base_url="https://testserver")


def post(web, path, body, csrf=None):
    headers = {"Idempotency-Key": uuid4().hex, "Origin": "https://testserver"}
    if csrf:
        headers["X-CSRF-Token"] = csrf
    return web.post(path, json=body, headers=headers)


def signup(web, name):
    login = {"handle": name, "password": "only-a-test-password"}
    res = post(web, U + "/auth/register", {**login, "display_name": "A"})
    assert res.status_code == 201, res.text
    res = post(web, U + "/auth/login", login)
    assert res.status_code == 200, res.text
    return res.json()


def test_id01_id02(env):
    web = client(env)
    user = signup(web, "Alice")
    registration = {"handle": " alice ", "display_name": "B", "password": "only-a-test-password"}
    assert post(web, U + "/auth/register", registration).status_code == 409
    assert post(web, U + "/auth/register", {**registration, "role": "operator"}).status_code == 422
    assert web.get(A + "/auth/me").status_code == 401
    assert web.get(U + "/auth/me").json()["capabilities"] == ["user"]
    old = dict(web.cookies)
    assert post(web, U + "/auth/logout", {}).status_code == 403
    assert post(web, U + "/auth/logout", {}, user["csrf_token"]).status_code == 204
    web.cookies.update(old)
    assert web.get(U + "/auth/me").status_code == 401


def test_id03_to_05(env):
    web = client(env)
    user = signup(web, "Alice")
    with env.app.begin() as c:
        r = accept(c, Actor(user["id"], env.a.org, test=True), "test", bytes(32))
    base = U + f"/assessments/{r}/consents"
    assert not any(web.get(base).json()["scopes"].values())

    def put(scope, version, key):
        return web.put(
            base + "/" + scope,
            json={"enabled": True, "expected_version": version, "notice_version": NOTICE},
            headers={
                "Idempotency-Key": key,
                "X-CSRF-Token": user["csrf_token"],
                "Origin": "https://testserver",
            },
        )

    assert put("training", 0, "t").status_code == 200
    assert not web.get(base).json()["scopes"]["media"]
    response = put("media", 1, "m")
    assert response.status_code == 200 and put("media", 1, "m").json() == response.json()
    assert put("chat", 1, "c").status_code == 409
    assert len(web.get(base).json()["history"]) == 2
    cookie = dict(web.cookies)
    user = signup(web, "Bobby")
    assert web.get(base).status_code == 404
    assert put("media", 1, "m").status_code == 404
    other = client(env)
    other.cookies.update(cookie)
    assert other.get(U + "/auth/me").status_code == 401


def test_staff_mfa_revoke_and_csrf(env):
    import pyotp
    from cryptography.fernet import Fernet

    from backend.app.access.auth import HASHER
    from backend.app.storage.db import setting

    from .conftest import person

    web = client(env)
    login = {"handle": "staff1", "password": "only-a-test-password"}
    secret = pyotp.random_base32()
    with env.migrate.begin() as c:
        staff = person(c, "operator")
        execute(
            c,
            "UPDATE principals SET handle_norm=:h,password_hash=:pw,mfa_cipher=:m WHERE principal_id=:id",
            id=staff.id,
            h=login["handle"],
            pw=HASHER.hash(login["password"]),
            m=Fernet(setting("KEY", True)).encrypt(secret.encode()),
        )
    assert post(web, A + "/auth/login", login).status_code == 401
    current = pyotp.TOTP(secret).now()
    assert post(web, A + "/auth/login", dict(**login, otp=current)).status_code == 200
    assert post(web, A + "/auth/login", dict(**login, otp=current)).status_code == 401
    assert web.get(U + "/auth/me").status_code == 401
    assert web.get(A + "/auth/me").status_code == 200
    with env.migrate.begin() as c:
        execute(c, "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:id", id=staff.id)
    assert web.get(A + "/auth/me").status_code == 403
    assert web.post(U + "/auth/login", json=login).status_code == 403


def test_invalid_input_and_rate_limit(env):
    web = client(env)
    marker = "private-body-never-return"
    bad = post(web, U + "/auth/login", {"handle": "foo", "password": marker, "extra": marker})
    assert bad.status_code == 422 and marker not in bad.text
    with env.migrate.begin() as c:
        from backend.app.storage.transactions import mac

        execute(
            c,
            "INSERT INTO auth_limits VALUES(:b,12,now()+interval '1 minute')",
            b=mac(["USER", ("name", "foo")], True),
        )
    blocked = post(web, U + "/auth/login", {"handle": "foo", "password": marker})
    assert blocked.status_code == 429 and marker not in blocked.text
    assert blocked.json()["retry_after_s"] == 60


def test_staff_role_not_insertable_by_application(env):
    from sqlalchemy.exc import DBAPIError

    with pytest.raises(DBAPIError), env.app.begin() as c:
        execute(
            c,
            """INSERT INTO principals(org_id,realm,handle_norm,display_name,password_hash)
                     VALUES(:o,'STAFF','nobody','test','disabled')""",
            o=env.a.org,
        )


def test_registration_retry(env):
    web = client(env)
    headers = {"Idempotency-Key": "sample", "Origin": "https://testserver"}
    body = {"handle": "Repeat", "display_name": "a", "password": "once-only-example"}
    first = web.post(U + "/auth/register", headers=headers, json=body)
    second = web.post(U + "/auth/register", headers=headers, json=body)
    assert first.status_code == second.status_code == 201 and first.json() == second.json()
    assert (
        web.post(
            U + "/auth/register", headers=headers, json=body | {"display_name": "changed"}
        ).status_code
        == 409
    )


def test_t003_analysis_consent_ownership(env):
    from backend.app.jobs.runner import run_once

    from .test_analysis_lifecycle import W, upload

    web = client(env)
    user = signup(web, "owner")
    result = upload(web, user)
    assert result.status_code == 202
    assert run_once(env.worker)
    rid = result.json()["request_id"]
    url = U + f"/assessments/{rid}/consents"
    job = W + "/jobs/" + rid

    def update(enabled, version):
        return web.put(
            url + "/media",
            json={"enabled": enabled, "expected_version": version, "notice_version": NOTICE},
            headers={
                "Origin": "https://testserver",
                "Idempotency-Key": uuid4().hex,
                "X-CSRF-Token": user["csrf_token"],
            },
        )

    assert update(True, 0).status_code == 200
    assert web.get(job).json()["reason_code"] == "MEDIA_EXPIRED"
    assert update(False, 1).status_code == 200
    assert update(True, 1).status_code == 409
    projection = web.get(url).json()
    assert not any(projection["scopes"].values())
    assert [row["enabled"] for row in projection["history"]] == [False, True]
    old = user
    user = signup(web, "other")
    assert (
        web.get(job).status_code == web.get(url).status_code == update(True, 2).status_code == 404
    )
    assert web.get(W + "/assessments").json() == {"items": []}
    assert post(web, U + "/auth/logout", {}, old["csrf_token"]).status_code == 403
