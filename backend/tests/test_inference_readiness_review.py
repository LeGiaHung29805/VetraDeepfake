"""Readiness is evidence about separate gates, never permission to run real media."""

import json

import pyotp
import pytest
from fastapi.testclient import TestClient

from backend.app.inference import registry
from backend.app.inference.config import InferenceConfig
from backend.app.inference.readiness import inspect
from backend.app.main import create_app
from backend.app.storage.db import execute
from backend.app.storage.transactions import Problem

from .fakes.inference_bundles import fixture
from .fakes.operator import provision
from .test_analysis_lifecycle import W, upload
from .test_identity_consent import A, post, signup


def installed(env, tmp_path):
    path, manifests, catalog = fixture(tmp_path)
    config = InferenceConfig.load(path, test=True)
    with env.migrate.begin() as c:
        bid = registry.install(c, config, manifests[0])
        registry.activate(c, config, bid, expected_version=None)
    return config, manifests, catalog


@pytest.mark.parametrize("code", ["INFERENCE_RESOURCES_UNAVAILABLE", "BUNDLE_STORAGE_UNAVAILABLE"])
def test_resource_failure_does_not_erase_registered_bundle(env, tmp_path, monkeypatch, code):
    config, _, _ = installed(env, tmp_path)

    def unavailable(_self):
        raise Problem(503, code)

    monkeypatch.setattr(InferenceConfig, "check_resources", unavailable)
    monkeypatch.setattr(
        registry, "resolve", lambda *_: pytest.fail("Do not probe unavailable storage")
    )
    with env.app.connect() as c:
        result = inspect(c, test=True, config=config, deep=True)
    assert result.bundle_state == "REGISTERED"
    assert result.config_state == "VALID" and result.handoff_state == "PRESENT"
    assert code in result.reasons and "MISSING_BUNDLE" not in result.reasons
    assert not result.runtime_ready and not result.private_media_enabled


def test_user_and_operator_realms_and_live_role_revocation(env, tmp_path):
    config, _, _ = installed(env, tmp_path)
    app = create_app(env.app, test=True, inference_config=config)
    owner = TestClient(app, base_url="https://testserver")
    signup(owner, "readiness-owner")
    assert owner.get(W + "/inference/readiness").status_code == 200
    assert owner.get("/web" + A + "/inference/readiness").status_code == 401
    actor, login, secret = provision(env)
    operator = TestClient(app, base_url="https://testserver")
    assert (
        post(operator, A + "/auth/login", login | {"otp": pyotp.TOTP(secret).now()}).status_code
        == 200
    )
    assert operator.get("/web" + A + "/inference/readiness").status_code == 200
    assert operator.get(W + "/inference/readiness").status_code == 401
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE role_grants SET revoked_at=now() WHERE principal_id=:p AND role='operator'",
            p=actor.id,
        )
    denied = operator.get("/web" + A + "/inference/readiness")
    assert denied.status_code == 403
    assert "bundle_state" not in denied.json()


@pytest.mark.parametrize("mutation", ["revoked", "expired", "weights"])
def test_invalid_research_test_bundle_does_not_disable_fixture_submission(env, tmp_path, mutation):
    config, manifests, catalog = installed(env, tmp_path)
    if mutation == "weights":
        (manifests[0].parent / "M1.bin").write_bytes(b"changed")
    else:
        data = json.loads(catalog.read_bytes())
        data["approvals"][0]["revoked" if mutation == "revoked" else "valid_until"] = (
            True if mutation == "revoked" else "2000-01-01T00:00:00Z"
        )
        catalog.write_text(json.dumps(data))
    with env.app.connect() as c:
        state = inspect(c, test=True, config=config, deep=True)
    assert state.bundle_state == "INVALID" and not state.runtime_ready
    assert (
        "BUNDLE_ARTIFACT_INVALID" if mutation == "weights" else "BUNDLE_REVOKED"
    ) in state.reasons
    web = TestClient(
        create_app(env.app, test=True, inference_config=config), base_url="https://testserver"
    )
    user = signup(web, "sample-isolated")
    assert web.get(W + "/ready").status_code == 200
    assert upload(web, user).status_code == 202
