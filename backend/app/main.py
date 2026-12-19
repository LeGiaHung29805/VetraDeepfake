import json
import os
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import SQLAlchemyError

from .access import auth, consent
from .access.http import token_type
from .analysis import routes as analysis
from .evidence import media
from .feedback_review import routes as human_review
from .knowledge_releases import routes as manual_knowledge
from .knowledge_review import routes as knowledge_workflow
from .monitoring import ops_routes
from .monitoring import routes as investigation
from .storage.db import engine
from .storage.transactions import Problem, now
from .verification import routes as verification

USER = "/api/v1/deepfake"
ADMIN = "/api/v1/admin"


class ConsentInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    enabled: bool
    expected_version: int = Field(ge=0, le=9223372036854775807)
    notice_version: str = Field(min_length=1, max_length=80)


def error(e):
    messages = {
        400: "Yêu cầu thiếu thông tin.",
        401: "Thông tin xác thực không hợp lệ.",
        403: "Không có quyền thực hiện.",
        404: "Không tìm thấy hồ sơ.",
        406: "Định dạng phản hồi không được hỗ trợ.",
        409: "Dữ liệu đã thay đổi hoặc bị trùng.",
        413: "Video vượt quá 30 MiB.",
        415: "Định dạng video không được hỗ trợ.",
        422: "Dữ liệu không hợp lệ.",
        429: "Vui lòng thử lại sau.",
        503: "Dịch vụ chưa sẵn sàng.",
    }
    body = {
        "trace_id": str(getattr(e, "trace_id", None) or uuid4()),
        "code": e.code,
        "message_vi": messages[e.status],
    }
    if e.current is not None:
        body["current_version"] = e.current
    if e.status in (429, 503):
        body["retry_after_s"] = 60
    return JSONResponse(
        body,
        status_code=e.status,
        headers={"Cache-Control": "private, no-store"}
        | ({"Retry-After": "60"} if "retry_after_s" in body else {}),
    )


def create_app(database=None, *, test=False, lifespan=None, test_origin="https://testserver"):
    db = database or engine("app", test)
    if db.url.database != ("vetra_test" if test else "vetra") or db.url.username != (
        "vetra_test_app" if test else "vetra_app"
    ):
        raise RuntimeError("App role required")
    origin = test_origin if test else os.environ.get("VETRA_WEB_ORIGIN", "https://localhost")
    api = FastAPI(lifespan=lifespan, title="Vetra", version="0.1.0", docs_url=None, redoc_url=None)

    @api.middleware("http")
    async def protect(req: Request, call_next):
        req.state.received_at = now()
        if req.method in ("PUT", "POST", "DELETE"):
            direct = (
                req.url.path
                in (
                    USER + "/analyze",
                    USER + "/feedback",
                )
                or req.url.path.startswith(
                    (USER + "/jobs/", USER + "/verify/", ADMIN + "/knowledge/")
                )
                or req.url.path == ADMIN + "/feedback/review"
            )
            if req.headers.get("origin") != origin and (not direct or "origin" in req.headers):
                return error(Problem(403, "ORIGIN"))
            if not 1 <= len(req.headers.get("idempotency-key", "")) <= 200:
                return error(Problem(400, "INVALID_KEY"))
        response = await call_next(req)
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @api.exception_handler(Problem)
    async def domain_error(req, exc):
        return error(exc)

    @api.exception_handler(RequestValidationError)
    async def invalid(req, exc):
        return error(Problem(422, "INVALID_BODY"))

    @api.exception_handler(SQLAlchemyError)
    async def unavailable(req, exc):
        return error(Problem(503, "STORAGE"))

    def throttle(req, realm, name):
        if not auth.limit(db, test, realm, req.client.host if req.client else "unknown", name):
            raise Problem(429, "RATE_LIMIT")

    @api.post(USER + "/auth/register", status_code=201)
    def register(body: auth.Registration, request: Request):
        throttle(request, "REGISTER", body.handle)
        with db.begin() as c:
            return auth.register(c, body, request.headers["idempotency-key"], test)

    def mount(prefix, realm):
        router = APIRouter(prefix=prefix + "/auth")
        cookie = auth.COOKIE[realm]

        @router.post("/login")
        def login(body: auth.Login, request: Request, response: Response):
            throttle(request, realm, body.handle)
            with db.begin() as c:
                token, profile = auth.login(c, realm, body, request.cookies.get(cookie), test)
                if realm == "USER":
                    auth.revoke(c, request.cookies.get(auth.COOKIE["STAFF"]), test)
                    response.delete_cookie(
                        auth.COOKIE["STAFF"], secure=True, httponly=True, samesite="strict"
                    )
            response.set_cookie(cookie, token, secure=True, httponly=True, samesite="strict")
            return profile

        @router.get("/me")
        def me(request: Request):
            with db.begin() as c:
                return auth.authenticate(c, request, realm, test)[1]

        @router.post("/logout", status_code=204)
        def logout(request: Request):
            with db.begin() as c:
                auth.authenticate(c, request, realm, test, write=True)
                auth.revoke(c, request.cookies[cookie], test)
            resp = Response(status_code=204)
            resp.delete_cookie(cookie, secure=True, httponly=True, samesite="strict")
            return resp

        api.include_router(router)

    mount(USER, "USER")
    mount(ADMIN, "STAFF")
    investigation.mount(api, db, test, ADMIN)
    human_review.mount(api, db, test, USER, ADMIN)
    ops_routes.mount(api, db, test, ADMIN)
    manual_knowledge.mount(api, db, test, USER, ADMIN)
    knowledge_workflow.mount(api, db, test, ADMIN)

    @api.get(USER + "/assessments/{request_id}/consents")
    def get_scopes(request_id: UUID, request: Request):
        with db.begin() as c:
            actor, _ = auth.authenticate(c, request, "USER", test)
            return consent.read(c, actor, request_id)

    @api.put(USER + "/assessments/{request_id}/consents/{scope}")
    def update_scope(
        request_id: UUID,
        scope: Literal["chat", "media", "training", "share_codes"],
        body: ConsentInput,
        request: Request,
    ):
        with db.begin() as c:
            actor, _ = auth.authenticate(c, request, "USER", test, write=True)
            return consent.put(
                c,
                actor,
                request_id,
                scope,
                body.enabled,
                body.expected_version,
                body.notice_version,
                request.headers["idempotency-key"],
            )

    user_api = APIRouter(prefix=USER)
    token = token_type(db, test)
    analysis.mount(user_api, db, test, USER, token)
    media.mount(user_api, db, test, token)
    verification.mount(user_api, db, test, token)
    api.include_router(user_api)
    api.include_router(user_api, prefix="/web", include_in_schema=False)
    # Publish the frozen wire schemas for implemented paths alongside optional
    # query/header extensions. Context and commands remain separate operations.
    baseline = json.loads(
        (Path(__file__).resolve().parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
            encoding="utf8"
        )
    )
    schema = api.openapi()
    for name, values in baseline["components"].items():
        schema["components"].setdefault(name, {}).update(values)
    for path, operations in schema["paths"].items():
        for method, op in operations.items():
            if path in baseline["paths"]:
                extensions = [p for p in op.get("parameters", []) if p["in"] in ("query", "header")]
                source = baseline["paths"][path][method]
                operations[method] = {
                    **source,
                    "security": baseline["security"],
                    "parameters": source["parameters"] + extensions,
                }
    from .monitoring.models import OPS_MEDIA

    for suffix, name in [("overview", "OpsOverview"), ("traces/{trace_id}", "OpsTrace")]:
        schema["paths"][ADMIN + "/monitoring/" + suffix]["get"]["responses"]["200"]["content"][
            OPS_MEDIA
        ] = {"schema": {"$ref": "#/components/schemas/" + name}}
    # Mounting the compiled site invalidates FastAPI's automatic schema cache.
    for path, operations in schema["paths"].items():
        if path.startswith(ADMIN + "/knowledge/") and path not in baseline["paths"]:
            for method, operation in operations.items():
                if method in ("post", "put"):
                    operation.setdefault("parameters", []).append(
                        {
                            "name": "Idempotency-Key",
                            "in": "header",
                            "required": True,
                            "schema": {"type": "string", "minLength": 1, "maxLength": 200},
                        }
                    )
    # The two HTML routes are private to the host and do not extend ENG03.
    api.openapi = lambda: schema
    return api
