from typing import Annotated
from uuid import UUID, uuid4

from fastapi import Query, Request, Response
from starlette.concurrency import run_in_threadpool

from ..access import auth
from ..access.scope import owner
from ..history.queries import history
from ..monitoring import telemetry
from ..storage.purge import remove
from ..storage.transactions import Problem
from ..verification import views
from . import service
from .store import accept


def mount(router, db, test, prefix, Token):
    @router.get("/health")
    def health(token: Token):
        with db.begin() as c:
            auth.bearer(c, token, test)
        return {"status": "OK"}

    @router.get("/ready")
    def ready(token: Token):
        with db.begin() as c:
            auth.bearer(c, token, test)
            service.ready(c)
        return {"status": "OK"}

    def submit(token, key, sha, ref, explain, *, received_at=None):
        with db.begin() as c:
            a = auth.bearer(c, token, test)
            r = accept(
                c,
                a,
                key,
                sha,
                client_ref=ref,
                explain=explain,
                verify_bundle=service.verify,
                received_at=received_at,
            )
            return {
                "request_id": r,
                "trace_id": owner(c, a, r, write=False).trace_id,
                "state": "QUEUED",
            }

    @router.post("/analyze", status_code=202)
    async def analyze(request: Request, response: Response, token: Token):
        await run_in_threadpool(health, token)
        try:
            fields = await service.parse(request)
            result = await run_in_threadpool(
                submit,
                token,
                request.headers["idempotency-key"],
                *fields,
                received_at=request.state.received_at,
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
    def read(request_id: UUID, token: Token):
        with db.begin() as c:
            return views.assessment(c, auth.bearer(c, token, test), request_id)

    @router.delete("/jobs/{request_id}", status_code=202)
    def delete(request_id: UUID, request: Request, token: Token):
        with db.begin() as c:
            event = remove(
                c, auth.bearer(c, token, test), request_id, request.headers["idempotency-key"]
            )
            return {"event_id": event, "status": "ACCEPTED"}

    @router.get("/assessments")
    def page(
        token: Token,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        cursor: Annotated[str | None, Query(max_length=1024)] = None,
    ):
        with db.begin() as c:
            return history(c, auth.bearer(c, token, test), limit, cursor)
