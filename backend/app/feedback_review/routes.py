import re
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.security import APIKeyCookie
from pydantic import BaseModel, ConfigDict, Field

from ..access import auth
from ..storage.transactions import Problem
from . import cases, models

Version = Annotated[int, Field(strict=True, ge=0, le=2**63 - 1)]


class HumanReviewChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: Version


class HumanReviewCreate(HumanReviewChange):
    revision: Annotated[int, Field(strict=True, ge=1, le=2**63 - 1)]


class HumanReviewResolve(HumanReviewChange):
    outcome: Literal["AGREE", "FLAG_ERROR", "INSUFFICIENT"]
    reason: Literal[
        "VERIFY_SOURCE", "MISSING_SIGNAL", "WRONG_CONTEXT", "SECRET_REQUEST", "PAYMENT_REQUEST"
    ]


class HumanReviewSearch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    limit: int = Field(default=20, ge=1, le=100)


def mount(api, db, test, user_prefix, admin_prefix):
    def router(prefix, realm):
        cookie = APIKeyCookie(
            name=auth.COOKIE[realm], scheme_name=realm.lower() + "ReviewSession", auto_error=False
        )
        return APIRouter(prefix=prefix, tags=["Human review"], dependencies=[Depends(cookie)])

    users = router(user_prefix, "USER")
    admins = router(admin_prefix, "STAFF")

    def owner_command(request, r, fn, *args):
        # Commit invalidations independently of a later conflicting command.
        with db.begin() as c:
            a, _ = auth.authenticate(c, request, "USER", test, write=request.method != "GET")
            cases.owner_history(c, a, r)
        with db.begin() as c:
            a, _ = auth.authenticate(c, request, "USER", test, write=request.method != "GET")
            return fn(c, a, r, *args)

    @users.get("/assessments/{id}/reviews", response_model=models.HumanReviewHistory)
    def history(id: UUID, request: Request):
        with db.begin() as c:
            a, _ = auth.authenticate(c, request, "USER", test)
            return cases.owner_history(c, a, id)

    @users.post("/assessments/{id}/reviews", status_code=201, response_model=models.HumanReview)
    def create(id: UUID, request: Request, body: HumanReviewCreate):
        return owner_command(
            request,
            id,
            cases.create,
            body.revision,
            body.expected_version,
            request.headers["idempotency-key"],
        )

    @users.delete("/assessments/{id}/reviews/{rid}", response_model=models.HumanReview)
    def cancel(id: UUID, rid: UUID, request: Request, if_match: Annotated[str, Header()]):
        if not re.fullmatch(r'(?:0|[1-9][0-9]{0,18})|"(?:0|[1-9][0-9]{0,18})"', if_match):
            raise Problem(422, "INVALID_VERSION")
        value = if_match.removeprefix('"').removesuffix('"')
        if (
            not value.isascii()
            or not value.isdecimal()
            or len(value) > 19
            or int(value) > 2**63 - 1
        ):
            raise Problem(422, "INVALID_VERSION")
        return owner_command(
            request, id, cases.cancel, rid, int(value), request.headers["idempotency-key"]
        )

    @admins.get("/reviews", response_model=models.HumanReviewQueue)
    def queue(request: Request, filters: Annotated[HumanReviewSearch, Query()]):
        with db.begin() as c:
            a, _ = auth.authenticate(c, request, "STAFF", test)
            return cases.queue(c, a, filters.limit)

    def staff_command(request, rid, fn, *args, **kw):
        with db.begin() as c:
            a, _ = auth.authenticate(c, request, "STAFF", test, write=request.method != "GET")
            r, s, _ = cases.target(c, a, rid)
            cases.reconcile(c, r, s)
        with db.begin() as c:
            a, _ = auth.authenticate(c, request, "STAFF", test, write=request.method != "GET")
            return fn(c, a, rid, *args, **kw)

    @admins.post("/reviews/{rid}/claim", response_model=models.HumanReview)
    def claim(rid: UUID, request: Request, body: HumanReviewChange):
        return staff_command(
            request,
            rid,
            cases.transition,
            body.expected_version,
            request.headers["idempotency-key"],
        )

    @admins.post("/reviews/{rid}/resolve", response_model=models.HumanReview)
    def resolve(rid: UUID, request: Request, body: HumanReviewResolve):
        return staff_command(
            request,
            rid,
            cases.transition,
            body.expected_version,
            request.headers["idempotency-key"],
            outcome=body.outcome,
            reason=body.reason,
        )

    @admins.get("/reviews/{rid}/conversation", response_model=models.HumanReviewConversation)
    def conversation(rid: UUID, request: Request):
        return staff_command(request, rid, cases.conversation)

    api.include_router(users)
    api.include_router(admins)
