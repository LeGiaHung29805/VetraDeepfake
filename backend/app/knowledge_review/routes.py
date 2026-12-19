from uuid import UUID

from fastapi import APIRouter, Request

from ..access import auth
from ..access.http import token_type
from ..storage.transactions import Intent, Problem
from . import models as m
from . import workflow as w


def mount(api, db, test, admin):
    router = APIRouter(prefix=admin, tags=["Knowledge workflow"])
    Token = token_type(db, test, "STAFF")
    errors = {
        code: {
            "description": "Request rejected",
            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}},
        }
        for code in (400, 401, 403, 404, 409, 422, 429, 503)
    }

    def run(request, token, role, body, operation):
        with db.begin() as c:
            a = auth.bearer(c, token, test, "STAFF")
            return w.command(
                c,
                a,
                role,
                request.url.path.removeprefix("/web"),
                request.headers["idempotency-key"],
                body.model_dump(mode="json"),
                lambda: operation(c, a),
                method=request.method,
            )

    @router.post(
        "/knowledge/sources",
        response_model=m.WorkflowReceipt,
        response_model_exclude_none=True,
        responses=errors,
    )
    def register(body: m.WorkflowSource, request: Request, token: Token):
        return run(request, token, "editor", body, lambda c, a: w.register(c, a, body))

    @router.put(
        "/knowledge/sources/{source_id}",
        response_model=m.WorkflowReceipt,
        response_model_exclude_none=True,
        responses=errors,
    )
    def source_edit(source_id: str, body: m.WorkflowSourceEdit, request: Request, token: Token):
        return run(
            request, token, "editor", body, lambda c, a: w.edit_source(c, a, source_id, body)
        )

    @router.post(
        "/knowledge/scan", response_model=m.WorkflowScanResult, status_code=202, responses=errors
    )
    def scan(body: m.WorkflowScan, request: Request, token: Token):
        return run(request, token, "editor", body, lambda c, a: w.enqueue(c, a, body))

    @router.get("/knowledge/scan/{job_id}", response_model=m.WorkflowScanResult, responses=errors)
    def scan_read(job_id: UUID, token: Token):
        with db.begin() as c:
            a = auth.bearer(c, token, test, "STAFF")
            w.staff(c, a, "editor")
            return w.scan_view(c, a, job_id)

    @router.post(
        "/knowledge/proposals",
        response_model=m.WorkflowCard,
        response_model_exclude_none=True,
        responses=errors,
    )
    def draft(body: m.WorkflowDraft, request: Request, token: Token):
        return run(
            request,
            token,
            "editor",
            body,
            lambda c, a: w.create_card(c, a, body.model_dump(mode="json")),
        )

    @router.put(
        "/knowledge/proposals/{card_id}",
        response_model=m.WorkflowCard,
        response_model_exclude_none=True,
        responses=errors,
    )
    def draft_edit(card_id: UUID, body: m.WorkflowEdit, request: Request, token: Token):
        return run(request, token, "editor", body, lambda c, a: w.edit_card(c, a, card_id, body))

    @router.get(
        "/knowledge/proposals",
        response_model=list[m.WorkflowCard],
        response_model_exclude_none=True,
        responses=errors,
    )
    def proposals(token: Token):
        with db.begin() as c:
            a = auth.bearer(c, token, test, "STAFF")
            w.staff(c, a, "reviewer")
            return [
                {
                    k: v
                    for k, v in row.items()
                    if k
                    in (
                        "card_id",
                        "version",
                        "state",
                        "topic",
                        "source_id",
                        "question_id",
                        "expires_at",
                    )
                }
                for row in w.listing(c, a)["cards"]
            ]

    @router.post("/knowledge/test", response_model=m.WorkflowReport, responses=errors)
    def check(body: m.WorkflowCheck, request: Request, token: Token):
        return run(request, token, "reviewer", body, lambda c, a: w.check(c, a, body))

    @router.post(
        "/knowledge/review",
        response_model=m.WorkflowCard,
        response_model_exclude_none=True,
        responses=errors,
    )
    def review(body: m.WorkflowReview, request: Request, token: Token):
        return run(request, token, "reviewer", body, lambda c, a: w.review(c, a, body))

    @router.post("/knowledge/build", response_model=m.WorkflowBuildResult, responses=errors)
    def build(body: m.WorkflowBuild, request: Request, token: Token):
        with db.begin() as c:
            a = auth.bearer(c, token, test, "STAFF")
            w.staff(c, a, "publisher")
            intent = Intent(
                c,
                a,
                "POST",
                request.url.path.removeprefix("/web"),
                request.headers["idempotency-key"],
                body.model_dump(mode="json"),
            )
            if intent.old:
                from ..storage.db import one

                saved = one(
                    c,
                    "SELECT result FROM knowledge_workflow_events WHERE event_id=:id AND org_id=:o",
                    id=intent.old.result_id,
                    o=a.org,
                )
                if not saved:
                    raise Problem(404, "NOT_FOUND")
                return saved.result
            selected, expected, version = w.capture(c, a, body)
        prepared = w.prepare(selected, expected, version)
        return run(request, token, "publisher", body, lambda c, a: w.save_build(c, a, prepared))

    @router.post("/knowledge/publish", response_model=m.WorkflowRelease, responses=errors)
    def publish(body: m.WorkflowPublish, request: Request, token: Token):
        return run(request, token, "publisher", body, lambda c, a: w.publish(c, a, body))

    @router.post(
        "/knowledge/revoke",
        response_model=m.WorkflowReceipt,
        response_model_exclude_none=True,
        responses=errors,
    )
    def revoke(body: m.WorkflowRevoke, request: Request, token: Token):
        return run(request, token, "publisher", body, lambda c, a: w.revoke(c, a, body))

    @router.post("/knowledge/rollback", response_model=m.WorkflowRelease, responses=errors)
    def rollback(body: m.WorkflowRollback, request: Request, token: Token):
        return run(request, token, "publisher", body, lambda c, a: w.rollback(c, a, body))

    @router.get("/knowledge/releases", response_model=list[m.WorkflowRelease], responses=errors)
    def releases(token: Token):
        with db.begin() as c:
            a = auth.bearer(c, token, test, "STAFF")
            w.staff(c, a, "publisher")
            return [
                {k: v for k, v in row.items() if k != "active"}
                for row in w.listing(c, a)["releases"]
            ]

    @router.post(
        "/feedback/review",
        response_model=m.WorkflowReceipt,
        response_model_exclude_none=True,
        responses=errors,
    )
    def feedback(body: m.WorkflowFeedbackReview, request: Request, token: Token):
        return run(request, token, "reviewer", body, lambda c, a: w.feedback(c, a, body))

    @router.get("/knowledge/workspace", response_model=m.WorkflowWorkspace, responses=errors)
    def workspace(token: Token, request: Request):
        if request.query_params:
            raise Problem(422, "UNKNOWN_QUERY")
        with db.connect().execution_options(isolation_level="REPEATABLE READ") as c, c.begin():
            return w.listing(c, auth.bearer(c, token, test, "STAFF"))

    api.include_router(router)
    api.include_router(router, prefix="/web", include_in_schema=False)
