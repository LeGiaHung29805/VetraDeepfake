import argparse
import ssl

import pytest
from fastapi.testclient import TestClient

from backend.dev import (
    api_application,
    development_settings,
    existing_certificate,
    loopback_origin,
    options,
)
from backend.serve import certificate


@pytest.mark.parametrize(
    "origin",
    [
        "http://localhost:5173",
        "https://0.0.0.0:5173",
        "https://example.com",
        "https://localhost.evil.test",
        "https://user:password@localhost:5173",
        "https://localhost:5173/path",
        "https://localhost:5173/?debug=true",
        "https://localhost:5173/#fragment",
        "https://localhost:65536",
        "https://localhost:0",
    ],
)
def test_reject_non_origin_or_non_loopback(origin):
    with pytest.raises(argparse.ArgumentTypeError):
        loopback_origin(origin)


def test_shared_configuration_precedence(tmp_path, monkeypatch):
    for index, name in enumerate(
        (".env", ".env.local", ".env.local-backend", ".env.local-backend.local")
    ):
        (tmp_path / name).write_text(
            f"VETRA_DEV_WEB_ORIGIN=https://localhost:{5173 + index}\nUNRELATED=private\n"
        )
    monkeypatch.delenv("VETRA_DEV_WEB_ORIGIN", raising=False)
    assert development_settings(tmp_path)["VETRA_DEV_WEB_ORIGIN"] == "https://localhost:5176"
    assert "UNRELATED" not in development_settings(tmp_path)
    monkeypatch.setenv("VETRA_DEV_WEB_ORIGIN", "https://localhost:5190")
    assert development_settings(tmp_path)["VETRA_DEV_WEB_ORIGIN"] == "https://localhost:5190"


def test_configuration_uses_existing_files_only(tmp_path):
    cert, key = certificate(tmp_path)
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    config = options(["--cert", cert, "--key", key, "--check"])
    assert config.frontend_origin == "https://localhost:5173"
    assert config.api_origin == "https://localhost:8445"
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before
    with pytest.raises(SystemExit):
        options(["--cert", str(tmp_path / "missing.crt"), "--key", key])
    assert not (tmp_path / "missing.crt").exists()
    with pytest.raises(SystemExit):
        options(["--cert", cert, "--key", key, "--api-origin", config.frontend_origin])
    other = tmp_path / "other"
    other.mkdir()
    wrong_cert, wrong_key = certificate(other)
    with pytest.raises(ssl.SSLError):
        existing_certificate(cert, wrong_key, [config.frontend_origin])
    with pytest.raises(ValueError):
        existing_certificate(wrong_cert, wrong_key, ["https://[::1]:5173"])


def test_api_only_profile_preserves_origin_and_sessions(env):
    origin = "https://localhost:5173"
    app = api_application(env, test=True, origin=origin)
    web = TestClient(app, base_url=origin)
    assert web.get("/").status_code == 404
    base = "/api/v1/deepfake/auth"
    login = {"handle": "splitdev", "password": "only-a-test-password"}
    headers = {"Origin": origin, "Idempotency-Key": "register"}
    assert (
        web.post(
            base + "/register", json={**login, "display_name": "Test"}, headers=headers
        ).status_code
        == 201
    )
    headers["Idempotency-Key"] = "login"
    response = web.post(base + "/login", json=login, headers=headers)
    assert response.status_code == 200
    cookie = response.headers["set-cookie"]
    assert "__Host-vetra-user=" in cookie
    assert "Secure" in cookie and "HttpOnly" in cookie and "SameSite=strict" in cookie
    assert "Domain=" not in cookie
    assert web.get(base + "/me").status_code == 200
    csrf = response.json()["csrf_token"]
    headers.update(
        {"Idempotency-Key": "logout", "Origin": "https://localhost:8445", "X-CSRF-Token": csrf}
    )
    assert web.post(base + "/logout", json={}, headers=headers).status_code == 403
    headers["Origin"] = origin
    headers.pop("X-CSRF-Token")
    assert web.post(base + "/logout", json={}, headers=headers).status_code == 403
    headers["X-CSRF-Token"] = csrf
    old_cookie = dict(web.cookies)
    assert web.post(base + "/logout", json={}, headers=headers).status_code == 204
    web.cookies.update(old_cookie)
    assert web.get(base + "/me").status_code == 401
