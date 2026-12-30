"""Mount the separate Vee v2 owner endpoints on bearer and same-origin routers."""

from time import perf_counter
from uuid import UUID

from fastapi import BackgroundTasks, Request
from pydantic import ValidationError

from ..access.http import token_type, user_transaction
from ..monitoring.vee_steps import observe
from ..storage.transactions import Problem
from . import risk_shadow, service
from .api_models import (
    VeeCommandInput,
    VeePreviewInput,
    VeePreviewResult,
    VeeRagAnswer,
    VeeRagInput,
    VeeSessionView,
    VeeStart,
)

PATH = "/vee/v2/sessions/{request_id}"


def mount(
    router,
    db,
    test,
    *,
    sample_kb=False,
    published_kb=False,
    explain_enabled=False,
    risk_local=False,
    context_enabled=False,
    rag=None,
):
    Access = user_transaction(db, test)
    Token = token_type(db, test)

    def after_response(background, token, request_id):
        if not risk_local or not risk_shadow.enabled():
            return None

        def defer(state, scopes, hits):
            background.add_task(
                risk_shadow.dispatch, db, token, test, request_id, state, scopes, hits
            )

        return defer

    def run(access, background, operation, request_id, *args, **options):
        try:
            view = observe(
                db,
                background,
                request_id,
                operation,
                access.connection,
                access.actor,
                request_id,
                *args,
                sample_kb=sample_kb,
                published_kb=published_kb,
                explain_enabled=explain_enabled,
                **options,
            )
            if rag:
                rag.offer(view)
            return view
        except ValidationError:
            raise Problem(503, "RESPONSE_UNAVAILABLE") from None

    @router.post(PATH, response_model=VeeSessionView)
    def start_vee_session(
        request_id: UUID,
        body: VeeStart,
        request: Request,
        access: Access,
        background: BackgroundTasks,
    ):
        return run(
            access,
            background,
            service.start,
            request_id,
            request.headers["idempotency-key"],
            body.topic,
            context_enabled=context_enabled,
            defer_risk=after_response(background, access.token, request_id),
        )

    @router.get(PATH, response_model=VeeSessionView)
    def read_vee_session(
        request_id: UUID,
        access: Access,
        background: BackgroundTasks,
        include_pause_knowledge: bool = False,
    ):
        return run(
            access,
            background,
            service.read,
            request_id,
            include_pause_knowledge=include_pause_knowledge,
        )

    @router.post(PATH + "/context-preview", response_model=VeePreviewResult)
    def preview_vee_context(
        request_id: UUID, body: VeePreviewInput, request: Request, access: Access
    ):
        # Read-only. No command observation, provider, durable intent or background task.
        return service.preview(
            access.connection,
            access.actor,
            request_id,
            request.headers["idempotency-key"],
            body,
            sample_kb=sample_kb and not published_kb,
        )

    @router.post(PATH + "/rag-lookup", response_model=VeeRagAnswer)
    def lookup_vee_sources(
        request_id: UUID,
        body: VeeRagInput,
        request: Request,
        token: Token,
        background: BackgroundTasks,
    ):
        # A short-lived credential, not the command transaction, spans network I/O.
        if (
            not rag
            or not request.client
            or request.client.host
            not in ({"127.0.0.1", "::1", "testclient"} if test else {"127.0.0.1", "::1"})
        ):
            raise Problem(404, "NOT_FOUND")
        return rag.dispatch(
            db,
            test,
            token,
            request_id,
            request.headers["idempotency-key"],
            body,
            background,
            perf_counter(),
        )

    @router.post(PATH + "/commands", response_model=VeeSessionView)
    def command_vee_session(
        request_id: UUID,
        body: VeeCommandInput,
        request: Request,
        access: Access,
        background: BackgroundTasks,
    ):
        token = access.token

        def defer():
            background.add_task(service.dispatch_explain, db, token, test, request_id)

        return run(
            access,
            background,
            service.command,
            request_id,
            request.headers["idempotency-key"],
            body,
            defer=defer,
            defer_risk=after_response(background, access.token, request_id),
        )

    @router.post(PATH + "/explanation/withdraw", response_model=VeeSessionView)
    def withdraw_vee_explanation(request_id: UUID, access: Access, background: BackgroundTasks):
        return run(access, background, service.withdraw_explain, request_id)

    # Restrict the shared checkout to these endpoints, all using Access. Derive
    # matching from registered routes so a similar prefix cannot opt out of the gate.
    endpoints = {
        preview_vee_context,
        start_vee_session,
        read_vee_session,
        command_vee_session,
        withdraw_vee_explanation,
    }
    routes = [r for r in router.routes if getattr(r, "endpoint", None) in endpoints]

    def checks_recovery_in_transaction(method, path):
        path = path.removeprefix("/web")
        return any(method in r.methods and r.path_regex.fullmatch(path) for r in routes)

    return checks_recovery_in_transaction
