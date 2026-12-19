"""Opt-in, payload-validating HTTP coverage of all 26 frozen operations.

Run pytest with -p backend.tests.contract_probe. Artifacts contain only templates,
status codes and counts, never headers, payloads, IDs or personal data.
"""

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
BASE = json.loads((ROOT / "contracts/ENG03_OpenAPI_v4.4.json").read_text(encoding="utf8"))
COVERAGE = {
    (method, path): {"role": operation["x-required-role"], "statuses": {}, "validated": 0}
    for path, operations in BASE["paths"].items()
    for method, operation in operations.items()
}
PATTERNS = {
    path: re.compile("^" + re.sub(r"\{[^}]+\}", "[^/]+", path) + "$") for _, path in COVERAGE
}


def response_schema(document, path, method, response):
    operation = document["paths"][path][method]
    body = operation["responses"].get(str(response.status_code))
    assert body, (method, path, response.status_code, "undocumented status")
    while "$ref" in body:
        value = document
        for key in body["$ref"].removeprefix("#/").split("/"):
            value = value[key]
        body = value
    media = response.headers.get("content-type", "").split(";")[0]
    return body["content"][media]["schema"]


@pytest.fixture(autouse=True)
def observe_wire_contract(monkeypatch):
    original = TestClient.send
    validators = {}

    def send(client, request, *args, **kwargs):
        response = original(client, request, *args, **kwargs)
        method, path = request.method.lower(), request.url.path.removeprefix("/web")
        template = next((p for p, pattern in PATTERNS.items() if pattern.fullmatch(path)), None)
        key = (method, template)
        if key not in COVERAGE:
            return response
        if request.url.path.startswith("/web/"):
            document = client.app.state.web_openapi
            lookup = "/web" + template
        else:
            document, lookup = client.app.openapi(), template
        cache_key = (
            client.app,
            lookup,
            method,
            response.status_code,
            response.headers.get("content-type"),
        )
        if cache_key not in validators:
            schema = response_schema(document, lookup, method, response)
            validators[cache_key] = Draft202012Validator(
                {**schema, "components": document["components"]}, format_checker=FormatChecker()
            )
        validators[cache_key].validate(response.json())
        row = COVERAGE[key]
        status = str(response.status_code)
        row["statuses"][status] = row["statuses"].get(status, 0) + 1
        row["validated"] += 1
        return response

    monkeypatch.setattr(TestClient, "send", send)


def pytest_sessionfinish(session, exitstatus):
    target = ROOT / "artifacts/backend-009/contract-coverage.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "exitstatus": int(exitstatus),
        "operations": [
            {"method": method.upper(), "path": path, **value}
            for (method, path), value in COVERAGE.items()
        ],
    }
    target.write_text(json.dumps(report, indent=2), encoding="utf8")
