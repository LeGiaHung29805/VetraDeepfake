from starlette.requests import Request

from backend.app.access.auth import COOKIE, web_bearer
from backend.app.storage.db import execute

from .test_case_investigation import staff
from .test_identity_consent import A, client


def bearer(env, web, realm="STAFF"):
    request = Request(
        {
            "type": "http",
            "method": "GET",
            "headers": [(b"cookie", f"{COOKIE[realm]}={web.cookies[COOKIE[realm]]}".encode())],
        }
    )
    with env.app.begin() as c:
        return web_bearer(c, request, True, realm)


def test_26th_operation_remains_closed_without_operations_approval(env):
    web, _ = staff(env)
    token = bearer(env, web)
    api = client(env)
    body = {
        "manifest_hash": "fixture",
        "evaluation_ref": "unapproved",
        "approved_by": "client-assertion",
        "environment": "staging",
    }
    path = A + "/models/promote"
    assert api.post(path, json=body, headers={"Idempotency-Key": "one"}).status_code == 401
    api.headers.update({"Authorization": "Bearer " + token, "Idempotency-Key": "promote"})
    with env.app.begin() as c:
        before = list(execute(c, "SELECT * FROM model_pointers ORDER BY environment"))
    response = api.post(path, json=body)
    assert response.status_code == 503 and response.json()["code"] == "MODEL_PROMOTION_NOT_ENABLED"
    assert api.post(path, json=body | {"role": "operator"}).status_code == 422
    api.headers.pop("Idempotency-Key")
    assert api.post(path, json=body).status_code == 400
    with env.app.begin() as c:
        assert list(execute(c, "SELECT * FROM model_pointers ORDER BY environment")) == before
    reviewer, _ = staff(env, "reviewer")
    api.headers.update(
        {"Authorization": "Bearer " + bearer(env, reviewer), "Idempotency-Key": "role"}
    )
    assert api.post(path, json=body).status_code == 403
