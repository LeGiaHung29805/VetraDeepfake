from uuid import UUID

from fastapi import APIRouter, Request

from ..access import auth
from ..access.http import token_type
from ..storage.transactions import Problem
from .models import ManualKnowledgeView, ManualReleaseListing
from .service import listing, owner_view


def mount(api, db, test, user, admin):
    users = APIRouter(prefix=user, tags=["Manual knowledge"])
    operators = APIRouter(prefix=admin, tags=["Manual knowledge"])
    UserToken = token_type(db, test)
    StaffToken = token_type(db, test, "STAFF")
    errors = {
        code: {
            "description": description,
            "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}}},
        }
        for code, description in (
            (401, "Authentication required"),
            (403, "Role or session denied"),
            (404, "Resource unavailable"),
            (422, "Invalid input"),
            (503, "Storage unavailable"),
        )
    }

    @users.get(
        "/assessments/{request_id}/knowledge", response_model=ManualKnowledgeView, responses=errors
    )
    def knowledge(request_id: UUID, token: UserToken, request: Request):
        if request.query_params:
            raise Problem(422, "UNKNOWN_QUERY")
        with db.begin() as c:
            return owner_view(c, auth.bearer(c, token, test), request_id)

    @operators.get(
        "/knowledge/manual/releases", response_model=ManualReleaseListing, responses=errors
    )
    def releases(token: StaffToken, request: Request):
        if request.query_params:
            raise Problem(422, "UNKNOWN_QUERY")
        with db.connect().execution_options(isolation_level="REPEATABLE READ") as c, c.begin():
            return listing(c, auth.bearer(c, token, test, "STAFF"))

    for router in (users, operators):
        api.include_router(router)
        api.include_router(router, prefix="/web", include_in_schema=False)
