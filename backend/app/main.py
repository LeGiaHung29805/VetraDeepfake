import os
from time import perf_counter_ns
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from . import http_contracts, http_models
from .access import auth, consent
from .access.http import token_type
from .analysis import routes as analysis
from .evidence import media
from .feedback_review import routes as human_review
from .knowledge_releases import routes as manual_knowledge
from .knowledge_review import routes as knowledge_workflow
from .model_registry import routes as model_registry
from .monitoring import ops_routes, telemetry
from .monitoring import routes as investigation
from .monitoring.vee_steps import PauseTiming
from .storage.db import engine
from .storage.transactions import Problem, now, require_ready
from .vee import api as vee
from .vee import published_routes as vee_knowledge
from .vee import rag_lookup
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
        405: "Thao tác không được hỗ trợ.",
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
        body["retry_after_s"] = e.retry_after_s
    return JSONResponse(
        body,
        status_code=e.status,
        headers={"Cache-Control": "private, no-store"}
        | ({"Retry-After": str(body["retry_after_s"])} if "retry_after_s" in body else {}),
    )


def create_app(
    database=None,
    *,
    test=False,
    lifespan=None,
    test_origin="https://testserver",
    analysis_runtime=None,
    inference_config=None,
    vee_v2_samples=None,
    vee_rag=None,
):
    from .analysis.runtime import Runtime

    runtime = analysis_runtime or Runtime.from_env()
    db = database or engine("app", test)
    if db.url.database != ("vetra_test" if test else "vetra") or db.url.username != (
        "vetra_test_app" if test else "vetra_app"
    ):
        raise RuntimeError("App role required")
    origin = test_origin if test else os.environ.get("VETRA_WEB_ORIGIN", "https://localhost")
    api = FastAPI(lifespan=lifespan, title="Vetra", version="0.1.0", docs_url=None, redoc_url=None)

    api.add_middleware(PauseTiming)

    @api.middleware("http")
    async def protect(req: Request, call_next):
        session_request = vee_transaction(req.method, req.scope["path"])
        if session_request:
            req.state.vee_start_ns = perf_counter_ns()
        req.state.received_at = now()
        if (
            not session_request
            and req.url.path.startswith(("/api/", "/web/api/"))
            and not req.url.path.endswith("/health")
        ):
            try:
                with db.connect() as connection:
                    require_ready(connection)
            except Problem as exc:
                return error(exc)
            except SQLAlchemyError:
                return error(Problem(503, "STORAGE"))
        if req.method in ("PUT", "POST", "DELETE"):
            direct = (
                req.url.path
                in (
                    USER + "/analyze",
                    USER + "/feedback",
                )
                or req.url.path.startswith(
                    (
                        USER + "/jobs/",
                        USER + "/verify/",
                        USER + "/vee/v2/sessions/",
                        ADMIN + "/knowledge/",
                    )
                )
                or req.url.path == ADMIN + "/feedback/review"
                or req.url.path == ADMIN + "/models/promote"
            )
            if req.headers.get("origin") != origin and (not direct or "origin" in req.headers):
                return error(Problem(403, "ORIGIN"))
            if not 1 <= len(req.headers.get("idempotency-key", "")) <= 200:
                return error(Problem(400, "INVALID_KEY"))
        response = await call_next(req)
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @api.middleware("http")
    async def observation_scope(req: Request, call_next):
        # Propagates to sync route threads, including rejections and later commands.
        with telemetry.worker_scope(runtime.workers):
            return await call_next(req)

    @api.exception_handler(Problem)
    async def domain_error(req, exc):
        return error(exc)

    @api.exception_handler(RequestValidationError)
    async def invalid(req, exc):
        return error(Problem(422, "INVALID_BODY"))

    @api.exception_handler(ResponseValidationError)
    async def invalid_response(req, exc):
        return error(Problem(503, "RESPONSE_UNAVAILABLE"))

    @api.exception_handler(HTTPException)
    async def http_error(req, exc):
        return error(
            Problem(
                exc.status_code, "NOT_FOUND" if exc.status_code == 404 else "METHOD_NOT_ALLOWED"
            )
        )

    @api.exception_handler(SQLAlchemyError)
    async def unavailable(req, exc):
        return error(Problem(503, "STORAGE"))

    def throttle(req, realm, name):
        if not auth.limit(db, test, realm, req.client.host if req.client else "unknown", name):
            raise Problem(429, "RATE_LIMIT")

    @api.post(USER + "/auth/register", status_code=201, response_model=http_models.Registration)
    def register(body: auth.Registration, request: Request):
        throttle(request, "REGISTER", body.handle)
        with db.begin() as c:
            return auth.register(c, body, request.headers["idempotency-key"], test)

    def mount(prefix, realm):
        router = APIRouter(prefix=prefix + "/auth")
        cookie = auth.COOKIE[realm]

        @router.post("/login", response_model=http_models.Profile)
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

        @router.get("/me", response_model=http_models.Profile)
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
    from .inference import routes as inference_routes

    inference_routes.mount(api, db, test, runtime, inference_config)
    manual_knowledge.mount(api, db, test, USER, ADMIN)
    knowledge_workflow.mount(api, db, test, ADMIN)
    vee_knowledge.mount(api, db, test, ADMIN)
    model_registry.mount(api, db, test, ADMIN)

    @api.get(USER + "/assessments/{request_id}/consents", response_model=http_models.Consents)
    def get_scopes(request_id: UUID, request: Request):
        with db.begin() as c:
            actor, _ = auth.authenticate(c, request, "USER", test)
            return consent.read(c, actor, request_id)

    @api.put(
        USER + "/assessments/{request_id}/consents/{scope}",
        response_model=http_models.ConsentChange,
    )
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
    if vee_v2_samples is None:
        vee_v2_samples = os.environ.get("VETRA_VEE_V2_SAMPLES") == "1"
    analysis.mount(
        user_api, db, test, USER, token, runtime, inference_config, vee_v2_samples=vee_v2_samples
    )
    media.mount(user_api, db, test, token)
    verification.mount(user_api, db, test, token)
    vee_config = {
        "context_enabled": (
            vee_v2_samples
            and os.environ.get("VETRA_VEE_CONTEXT_V2") == "1"
            and (test or origin.partition("://")[2].split(":")[0] in {"localhost", "127.0.0.1"})
        ),
        "sample_kb": vee_v2_samples and os.environ.get("VETRA_VEE_V2_SAMPLE_KB") == "1",
        "published_kb": os.environ.get("VETRA_VEE_PUBLISHED_KB") == "1",
        "risk_local": vee_v2_samples
        and (test or origin.partition("://")[2].split(":")[0] in {"localhost", "127.0.0.1"}),
        "explain_enabled": (
            vee_v2_samples
            and os.environ.get("VETRA_VEE_EXPLAIN_SIMULATION") == "1"
            and os.environ.get("VETRA_VEE_PUBLISHED_KB") != "1"
            and (test or origin.partition("://")[2].split(":")[0] in {"localhost", "127.0.0.1"})
        ),
    }
    lookup = rag_lookup.configure(vee_rag, vee_config, origin, test)
    api.state.vee_rag = lookup
    api.state.vee_runtime = {
        "rag_configured": "ON" if os.getenv("VETRA_VEE_RAG") == "1" else "OFF",
        "rag": "DISABLED",
        "v2": "V2" if vee_v2_samples else "DISABLED",
        "knowledge": "PUBLISHED"
        if vee_config["published_kb"]
        else "TEST_R8"
        if vee_config["sample_kb"]
        else "DISABLED",
        "explain": "SIMULATION" if vee_config["explain_enabled"] else "DISABLED",
        "risk_local": "ON" if vee_config["risk_local"] else "OFF",
    }
    vee_transaction = vee.mount(user_api, db, test, rag=lookup, **vee_config)
    api.include_router(user_api)
    http_contracts.include_web(api, user_api)

    @api.get("/web/openapi.json", include_in_schema=False)
    def web_schema():
        return api.state.web_openapi

    http_contracts.publish(api)
    return api
