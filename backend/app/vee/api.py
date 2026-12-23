"""Mount the separate Vee v2 owner endpoints on bearer and same-origin routers."""

from uuid import UUID

from fastapi import BackgroundTasks, Request
from pydantic import ValidationError

from ..access.auth import bearer
from ..storage.transactions import Problem
from . import risk_shadow, service
from .api_models import VeeCommandInput, VeeSessionView, VeeStart

PATH = "/vee/v2/sessions/{request_id}"


def mount(
    router,
    db,
    test,
    Token,
    *,
    sample_kb=False,
    published_kb=False,
    explain_enabled=False,
    risk_local=False,
):
    def after_response(background, token, request_id):
        if not risk_local or not risk_shadow.enabled():
            return None

        def defer(state, scopes, hits):
            background.add_task(
                risk_shadow.dispatch, db, token, test, request_id, state, scopes, hits
            )

        return defer

    def run(token, operation, request_id, *args, **options):
        try:
            with db.begin() as c:
                actor = bearer(c, token, test)
                return operation(
                    c,
                    actor,
                    request_id,
                    *args,
                    sample_kb=sample_kb,
                    published_kb=published_kb,
                    explain_enabled=explain_enabled,
                    **options,
                )
        except ValidationError:
            raise Problem(503, "RESPONSE_UNAVAILABLE") from None

    @router.post(PATH, response_model=VeeSessionView)
    def start_vee_session(
        request_id: UUID,
        body: VeeStart,
        request: Request,
        token: Token,
        background: BackgroundTasks,
    ):
        return run(
            token,
            service.start,
            request_id,
            request.headers["idempotency-key"],
            body.topic,
            defer_risk=after_response(background, token, request_id),
        )

    @router.get(PATH, response_model=VeeSessionView)
    def read_vee_session(request_id: UUID, token: Token):
        return run(token, service.read, request_id)

    @router.post(PATH + "/commands", response_model=VeeSessionView)
    def command_vee_session(
        request_id: UUID,
        body: VeeCommandInput,
        request: Request,
        token: Token,
        background: BackgroundTasks,
    ):
        def defer():
            background.add_task(service.dispatch_explain, db, token, test, request_id)

        return run(
            token,
            service.command,
            request_id,
            request.headers["idempotency-key"],
            body,
            defer=defer,
            defer_risk=after_response(background, token, request_id),
        )

    @router.post(PATH + "/explanation/withdraw", response_model=VeeSessionView)
    def withdraw_vee_explanation(request_id: UUID, token: Token):
        return run(token, service.withdraw_explain, request_id)
