from typing import Annotated, Literal
from uuid import UUID

from fastapi import Header, Query, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool

from ..access import auth
from ..feedback.service import submit
from ..history.replay import context
from ..storage.transactions import Problem
from . import service, views
from .presentation import wire_response

Version = Annotated[int, Field(strict=True, ge=0, le=2**63 - 1)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Start(Input):
    request_id: UUID


class Change(Input):
    expected_version: Version
    client_event_id: str = Field(min_length=1, max_length=128, pattern=r"\S")


class Reopen(Change):
    revision: Version


class Command(Change):
    session_id: UUID


class Propose(Command):
    op: Literal["propose"]
    text: str = Field(min_length=1, max_length=350, pattern=r"\S")


class Resolve(Command):
    op: Literal["confirm", "reject"]
    proposal_id: UUID


class Quick(Command):
    op: Literal["quick"]
    question_id: str = Field(min_length=1, max_length=128)
    value: Literal["YES", "NO", "UNKNOWN"]


class Retract(Command):
    op: Literal["retract"]
    fact_id: UUID


class Skip(Command):
    op: Literal["skip"]


class Finalize(Command):
    include_explanation: StrictBool
    share_codes: StrictBool


class Feedback(Input):
    request_id: UUID
    revision: Version
    target: Literal["SEGMENT", "TECHNICAL", "QUESTION", "ADVICE"]
    reason: Literal["WRONG", "MISSING", "MISLEADING", "USEFUL"]
    evidence_id: UUID | None = None


def mount(router, db, test, Token):
    @router.post("/verify/start")
    def start(
        body: Start,
        request: Request,
        token: Token,
        verification_mode: Annotated[Literal["MANUAL_ONLY"] | None, Header()] = None,
    ):
        with db.begin() as c:
            return service.start(
                c,
                auth.bearer(c, token, test),
                body.request_id,
                request.headers["idempotency-key"],
                bool(verification_mode),
            )

    def command(request, token, sid, body, op, **data):
        with db.begin() as c:
            result = service.command(
                c,
                auth.bearer(c, token, test),
                sid,
                request.headers["idempotency-key"],
                op,
                body.client_event_id,
                body.expected_version,
                **data,
            )
            return wire_response(request, result)

    @router.post("/verify/answer")
    def answer(
        body: Annotated[Propose | Resolve | Quick | Retract | Skip, Field(discriminator="op")],
        request: Request,
        token: Token,
    ):
        data = {}
        if isinstance(body, Propose):
            data["text"] = body.text
        if isinstance(body, Resolve):
            data["proposal"] = body.proposal_id
        if isinstance(body, Retract):
            data["fact"] = body.fact_id
        if isinstance(body, Quick):
            data.update(question=body.question_id, value=body.value)
        return command(request, token, body.session_id, body, body.op, **data)

    @router.get("/verify/sessions/{session_id}")
    def read(session_id: UUID, token: Token):
        with db.begin() as c:
            return service.session(c, service.lookup(c, auth.bearer(c, token, test), session_id))

    @router.get("/verify/sessions/{session_id}/context")
    def read_context(session_id: UUID, request: Request, token: Token):
        with db.begin() as c:
            a = auth.bearer(c, token, test)
            return context(
                c,
                a,
                service.lookup(c, a, session_id),
                include_vee=request.url.path.startswith("/web/"),
            )

    @router.post("/verify/sessions/{session_id}/stop")
    def stop(session_id: UUID, body: Change, request: Request, token: Token):
        return command(request, token, session_id, body, "stop")

    @router.post("/verify/sessions/{session_id}/reopen")
    def reopen(session_id: UUID, body: Reopen, request: Request, token: Token):
        return command(request, token, session_id, body, "reopen", revision=body.revision)

    @router.post("/verify/finalize")
    def finalize(
        body: Finalize,
        request: Request,
        token: Token,
        consent_version: Annotated[int | None, Header(ge=0, le=2**63 - 1)] = None,
        notice_version: Annotated[str | None, Header(min_length=1, max_length=80)] = None,
    ):
        if body.share_codes and (consent_version is None) != (notice_version is None):
            raise Problem(422, "INCOMPLETE_CONSENT")
        return command(
            request,
            token,
            body.session_id,
            body,
            "finalize",
            include_explanation=body.include_explanation,
            share_codes=body.share_codes,
            consent_version=consent_version,
            notice=notice_version,
        )

    @router.get("/assessments/{request_id}/revisions")
    def history(
        request_id: UUID,
        token: Token,
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        cursor: Annotated[str | None, Query(max_length=160)] = None,
    ):
        with db.begin() as c:
            return views.revisions(c, auth.bearer(c, token, test), request_id, limit, cursor)

    @router.post("/feedback")
    def feedback(body: Feedback, request: Request, token: Token):
        with db.begin() as c:
            return submit(
                c,
                auth.bearer(c, token, test),
                request.headers["idempotency-key"],
                **body.model_dump(),
            )
