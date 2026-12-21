from typing import Annotated
from uuid import UUID, uuid4

from fastapi import Query, Request, Response
from starlette.concurrency import run_in_threadpool

from ..access import auth
from ..access.scope import owner
from ..history.queries import history
from ..http_models import CaseRetention, Deletions, DeletionStatus, RetentionNotice
from ..inference.result import SignalSummary, signals
from ..monitoring import telemetry
from ..storage import retention
from ..storage.purge import receipt, receipts, remove
from ..storage.transactions import Problem
from ..vee.protocol import web_protocol
from ..verification import views
from ..verification.presentation import wire_response
from . import service
from .store import accept


def mount(router, db, test, prefix, Token, runtime, inference_config=None, *, vee_v2_samples=False):
    @router.get("/assessments/{request_id}/signals", response_model=SignalSummary)
    def signal_details(request_id: UUID, token: Token):
        with db.begin() as c:
            return signals(c, auth.bearer(c, token, test), request_id)

    @router.get("/retention", response_model=RetentionNotice)
    def retention_notice(token: Token):
        with db.begin() as c:
            auth.bearer(c, token, test)
            return retention.notice(c)

    @router.get("/assessments/{request_id}/retention", response_model=CaseRetention)
    def retained(request_id: UUID, token: Token):
        with db.begin() as c:
            return retention.case_retention(c, auth.bearer(c, token, test), request_id)

    @router.get("/deletions", response_model=Deletions)
    def deletion_list(
        token: Token,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        cursor: Annotated[str | None, Query(max_length=1024)] = None,
    ):
        with db.begin() as c:
            return receipts(c, auth.bearer(c, token, test), limit=limit, cursor=cursor)

    @router.get("/health")
    def health(token: Token):
        with db.begin() as c:
            auth.bearer(c, token, test)
        return {"status": "OK"}

    @router.get("/ready")
    def ready(token: Token):
        with db.begin() as c:
            auth.bearer(c, token, test)
            service.ready(c, runtime=runtime, test=test, inference_config=inference_config)
        return {"status": "OK"}

    def submit(token, key, sha, ref, explain, *, received_at=None, retention_terms=None):
        with db.begin() as c:
            a = auth.bearer(c, token, test)
            r = accept(
                c,
                a,
                key,
                sha,
                client_ref=ref,
                explain=explain,
                verify_bundle=lambda c, bundle: service.ready(
                    c, bundle, runtime=runtime, test=test, inference_config=inference_config
                ),
                capacity=runtime.capacity,
                retry_after_s=runtime.retry_after_s,
                received_at=received_at,
                retention_terms=retention_terms,
            )
            return {
                "request_id": r,
                "trace_id": owner(c, a, r, write=False).trace_id,
                "state": "QUEUED",
            }

    @router.post("/analyze", status_code=202)
    async def analyze(request: Request, response: Response, token: Token):
        await run_in_threadpool(health, token)

        def check_notice():
            with db.begin() as c:
                return retention.require_notice(c, request, auth.bearer(c, token, test))

        terms = await run_in_threadpool(check_notice)
        try:
            fields = await service.parse(request)
            result = await run_in_threadpool(
                submit,
                token,
                request.headers["idempotency-key"],
                *fields,
                received_at=request.state.received_at,
                retention_terms=terms,
            )
        except Problem as problem:
            problem.trace_id = uuid4()

            def rejected(trace_id=problem.trace_id):
                with db.begin() as c:
                    actor = auth.bearer(c, token, test)
                telemetry.rejection(db, actor, trace_id)

            await run_in_threadpool(rejected)
            raise
        response.headers["Location"] = prefix + "/jobs/" + str(result["request_id"])
        return result

    @router.get("/jobs/{request_id}")
    def read(request_id: UUID, request: Request, token: Token):
        with db.begin() as c:
            result = wire_response(
                request, views.assessment(c, auth.bearer(c, token, test), request_id)
            )
            if request.url.path.startswith("/web/"):
                protocol = web_protocol(c, request_id, vee_v2_samples)
                if protocol is not None:
                    result["vee_protocol"] = protocol
            return result

    @router.delete("/jobs/{request_id}", status_code=202)
    def delete(request_id: UUID, request: Request, token: Token):
        with db.begin() as c:
            event = remove(
                c, auth.bearer(c, token, test), request_id, request.headers["idempotency-key"]
            )
            return wire_response(
                request, {"event_id": event, "status": "ACCEPTED", "vee_state": "DELETION_PENDING"}
            )

    @router.get("/deletions/{event_id}", response_model=DeletionStatus)
    def deletion(event_id: UUID, token: Token):
        with db.begin() as c:
            return receipt(c, auth.bearer(c, token, test), event_id)

    @router.get("/assessments")
    def page(
        token: Token,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        cursor: Annotated[str | None, Query(max_length=1024)] = None,
    ):
        with db.begin() as c:
            return history(c, auth.bearer(c, token, test), limit, cursor)
