from copy import deepcopy

import pytest
from jsonschema import Draft202012Validator, ValidationError

from backend.app.main import create_app

from .test_identity_consent import U, client, signup


def validator(document, path, method, code=200):
    schema = document["paths"][path][method]["responses"][str(code)]["content"]["application/json"][
        "schema"
    ]
    return Draft202012Validator({**schema, "components": document["components"]})


def test_http01_03_no_empty_success_schemas(env):
    document = create_app(env.app, test=True).openapi()
    for path, operations in document["paths"].items():
        for method, operation in operations.items():
            for code, response in operation["responses"].items():
                if code.startswith("2"):
                    for content in response.get("content", {}).values():
                        assert content.get("schema"), (method, path, code)
            response = operation["responses"].get("422", {})
            while "$ref" in response:
                value = document
                for key in response["$ref"].removeprefix("#/").split("/"):
                    value = value[key]
                response = value
            assert response["content"]["application/json"]["schema"] == {
                "$ref": "#/components/schemas/Error"
            }


def test_response_model_rejects_bad_payload_without_echo(env, monkeypatch):
    from backend.app.access import auth

    web = client(env)
    profile = signup(web, "response-model")
    malformed = {**profile, "id": 7, "display_name": "PRIVATE_RESPONSE_MARKER"}
    monkeypatch.setattr(auth, "authenticate", lambda *args, **kwargs: (None, malformed))
    response = web.get(U + "/auth/me")
    assert response.status_code == 503
    assert response.json()["code"] == "RESPONSE_UNAVAILABLE"
    assert "PRIVATE_RESPONSE_MARKER" not in response.text


def test_exported_contracts_match_application(env):
    import json
    from pathlib import Path

    app = create_app(env.app, test=True)
    folder = Path(__file__).parents[2] / "specs/backend/009-backend-foundation/contracts"
    for name, document in (
        ("backend.openapi.json", app.openapi()),
        ("web.openapi.json", app.state.web_openapi),
    ):
        assert json.loads((folder / name).read_text(encoding="utf8")) == document


def test_http02_actual_identity_and_web_contract(env):
    web = client(env)
    profile = signup(web, "contract-user")
    document = web.get("/openapi.json").json()
    check = validator(document, U + "/auth/me", "get")
    check.validate(profile)
    malformed = deepcopy(profile)
    malformed["id"] = 7
    with pytest.raises(ValidationError):
        check.validate(malformed)
    web_contract = web.get("/web/openapi.json").json()
    operation = web_contract["paths"]["/web" + U + "/analyze"]["post"]
    headers = {p["name"].lower(): p for p in operation["parameters"] if p["in"] == "header"}
    assert all(
        headers[name]["required"]
        for name in (
            "origin",
            "idempotency-key",
            "x-csrf-token",
            "retention-policy",
            "retention-notice",
        )
    )
    assert operation["security"] == [{"userSession": []}]
    assert (
        web_contract["components"]["securitySchemes"]["userSession"]["name"] == "__Host-vetra-user"
    )
    assert web.get(U + "/health").status_code == 401
    reviews = web_contract["paths"][U + "/assessments/{id}/reviews"]["post"]
    review_headers = {p["name"].lower(): p for p in reviews["parameters"] if p["in"] == "header"}
    assert all(
        review_headers[name]["required"] for name in ("origin", "idempotency-key", "x-csrf-token")
    )


def test_http03_context_commands_revisions_and_wrong_inputs(env):
    from uuid import uuid4

    from .test_model_contract_gate import bearer
    from .test_verification_history import Case

    x = Case(env)
    api = client(env)
    api.headers.update({"Authorization": "Bearer " + bearer(env, x.web, "USER")})
    document = api.get("/openapi.json").json()
    path = U + "/verify/sessions/" + x.sid
    template = U + "/verify/sessions/{session_id}"
    context_schema = validator(document, template + "/context", "get")
    old = api.get(path + "/context").json()
    context_schema.validate(old)
    malformed = deepcopy(old)
    malformed["version"] = "0"
    with pytest.raises(ValidationError):
        context_schema.validate(malformed)
    stopped = api.post(
        path + "/stop",
        json={"expected_version": 0, "client_event_id": "stop"},
        headers={"Idempotency-Key": uuid4().hex},
    )
    assert stopped.status_code == 200
    validator(document, template + "/stop", "post").validate(stopped.json())
    fresh = api.get(path + "/context").json()
    assert fresh["version"] != old["version"] and fresh["stopped"]
    assert (
        api.post(
            path + "/stop",
            json={"expected_version": 0, "client_event_id": "stale"},
            headers={"Idempotency-Key": uuid4().hex},
        ).status_code
        == 409
    )
    assert (
        api.post(
            path + "/stop", json={"expected_version": 1, "client_event_id": "missing-key"}
        ).status_code
        == 400
    )
    assert (
        api.post(
            path + "/stop",
            json={"expected_version": "1", "client_event_id": "type"},
            headers={"Idempotency-Key": uuid4().hex},
        ).status_code
        == 422
    )
    finalized = api.post(
        U + "/verify/finalize",
        json={
            "session_id": x.sid,
            "expected_version": fresh["version"],
            "client_event_id": "finalize",
            "share_codes": False,
            "include_explanation": True,
        },
        headers={"Idempotency-Key": uuid4().hex},
    )
    assert finalized.status_code == 200
    sealed = api.get(path + "/context").json()
    reopened = api.post(
        path + "/reopen",
        json={
            "expected_version": sealed["version"],
            "revision": sealed["revision"],
            "client_event_id": "reopen",
        },
        headers={"Idempotency-Key": uuid4().hex},
    )
    assert reopened.status_code == 200
    validator(document, template + "/reopen", "post").validate(reopened.json())
    result = api.get(U + "/assessments/" + x.r + "/revisions").json()
    validator(document, U + "/assessments/{request_id}/revisions", "get").validate(result)
    other = client(env)
    signup(other, "foreign-context")
    other.headers.update({"Authorization": "Bearer " + bearer(env, other, "USER")})
    assert other.get(path + "/context").status_code == 404
