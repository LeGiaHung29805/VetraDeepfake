"""Staff commands for the authorized Vee release workflow."""

from uuid import UUID

from fastapi import APIRouter, Request

from ..access import auth
from ..access.http import token_type
from ..http_contracts import include_web
from ..knowledge_review.workflow import command
from . import published_knowledge as kb
from . import published_models as models


def mount(api, db, test, admin):
    router = APIRouter(prefix=admin + "/knowledge/vee", tags=["Vee knowledge releases"])
    Token = token_type(db, test, "STAFF")

    def run(request, token, role, body, operation):
        with db.begin() as c:
            actor = auth.bearer(c, token, test, "STAFF")
            return command(
                c,
                actor,
                role,
                request.url.path.removeprefix("/web"),
                request.headers["idempotency-key"],
                body.model_dump(mode="json"),
                lambda: operation(c, actor, body),
            )

    @router.post("/stage", response_model=models.VeeReleaseReceipt)
    def stage(body: models.VeeCardReleaseInput, request: Request, token: Token):
        return run(request, token, "editor", body, kb.stage)

    @router.get("/releases/{release_id}", response_model=models.VeeReleaseForReview)
    def release_for_review(release_id: UUID, token: Token):
        with db.begin() as c:
            actor = auth.bearer(c, token, test, "STAFF")
            return kb.for_review(c, actor, release_id)

    @router.post("/review", response_model=models.VeeReleaseReceipt)
    def review(body: models.VeeGrantReview, request: Request, token: Token):
        return run(request, token, "reviewer", body, kb.review)

    @router.post("/activate", response_model=models.VeeReleaseReceipt)
    def activate(body: models.VeeGrantActivation, request: Request, token: Token):
        return run(request, token, "publisher", body, kb.activate)

    @router.post("/revoke", response_model=models.VeeRevocationReceipt)
    def revoke(body: models.VeeGrantRevocation, request: Request, token: Token):
        return run(request, token, "publisher", body, kb.revoke)

    api.include_router(router)
    include_web(api, router)
