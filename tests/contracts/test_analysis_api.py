import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from starlette.requests import Request

from backend.app.access.auth import COOKIE, web_bearer
from backend.app.jobs.runner import run_once
from backend.tests.test_analysis_lifecycle import SAMPLES
from backend.tests.test_identity_consent import U, client, post, signup

SPEC = json.loads(
    (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
        encoding="utf8"
    )
)


def check(response, status, schema):
    assert response.status_code == status, response.text
    Draft202012Validator(
        {"$ref": "#/components/schemas/" + schema, "components": SPEC["components"]},
        format_checker=FormatChecker(),
    ).validate(response.json())
    assert "no-store" in response.headers["cache-control"]


def test_analysis_contract(env):
    web = client(env)
    u = signup(web, "tester")
    cookie = COOKIE["USER"]
    req = Request(
        {
            "type": "http",
            "method": "GET",
            "headers": [(b"cookie", f"{cookie}={web.cookies[cookie]}".encode())],
        }
    )
    with env.app.begin() as c:
        token = web_bearer(c, req, True)
    api = client(env)
    api.headers.update({"Authorization": "Bearer " + token, "Idempotency-Key": "test"})
    for path in ("/health", "/ready"):
        check(web.get(U + path), 401, "Error")
        check(api.get(U + path), 200, "Health")
    check(api.post(U + "/analyze", files={"media": b"fake"}), 415, "Error")
    res = api.post(
        U + "/analyze",
        files={"media": ("fixture.mp4", (SAMPLES / "01-voice.mp4").read_bytes())},
    )
    check(res, 202, "Accepted")
    path = res.headers["location"]
    assert path == U + "/jobs/" + res.json()["request_id"]
    check(api.get(path), 200, "Assessment")
    assert web.get("/web" + path).json()["vee_state"] == "QUEUED"
    assert run_once(env.worker)
    check(api.get(path), 200, "Assessment")
    check(api.get(U + "/assessments"), 200, "Page")
    check(api.get(U + "/assessments?cursor=bad"), 400, "Error")
    rid = res.json()["request_id"]
    begin = api.post(U + "/verify/start", json={"request_id": rid})
    check(begin, 200, "Session")
    sid = begin.json()["session_id"]
    base = U + "/verify/sessions/" + sid
    check(api.get(base), 200, "Session")
    schema = json.loads(
        next(
            Path(__file__)
            .parents[2]
            .glob("specs/backend/009-*/contracts/context.schema.json")
        ).read_text(encoding="utf8")
    )
    ctx = api.get(base + "/context").json()
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(ctx)
    assert web.get("/web" + base + "/context").json()["vee_state"] == "ASK_CONTEXT"
    command = {
        "session_id": sid,
        "expected_version": 0,
        "client_event_id": "one",
        "op": "quick",
        "question_id": ctx["current_question"]["question_id"],
        "value": "YES",
    }
    check(
        api.post(U + "/verify/answer", json=command | {"action": "NO_MATCH"}),
        422,
        "Error",
    )
    check(api.post(U + "/verify/answer", json=command), 200, "Session")
    api.headers["Idempotency-Key"] = "two"
    check(
        api.post(
            base + "/stop", json={"client_event_id": "two", "expected_version": 1}
        ),
        200,
        "Session",
    )
    api.headers["Idempotency-Key"] = "three"
    final = api.post(
        U + "/verify/finalize",
        json={
            "session_id": sid,
            "expected_version": 2,
            "client_event_id": "three",
            "share_codes": False,
            "include_explanation": True,
        },
    )
    check(final, 200, "Assessment")
    assert web.get("/web" + path).json()["vee_result_state"] == "PAUSE"
    check(api.get(path), 200, "Assessment")
    check(api.get(U + "/assessments"), 200, "Page")
    check(
        api.post(
            U + "/feedback",
            json={
                "request_id": rid,
                "revision": 2,
                "target": "ADVICE",
                "reason": "USEFUL",
            },
        ),
        200,
        "Receipt",
    )
    api.headers["Idempotency-Key"] = "four"
    check(
        api.post(
            base + "/reopen",
            json={"client_event_id": "four", "expected_version": 3, "revision": 2},
        ),
        200,
        "Session",
    )
    check(api.delete(path), 202, "Receipt")
    check(api.get(path), 404, "Error")
    check(api.get(base + "/context"), 404, "Error")
    check(api.get(U + "/assessments/" + rid + "/revisions"), 404, "Error")
    assert post(web, U + "/auth/logout", {}, u["csrf_token"]).status_code == 204
    check(api.get(U + "/health"), 401, "Error")
