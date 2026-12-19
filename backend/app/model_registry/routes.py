"""Contract boundary for promotion, closed until operations/001 approves the capability."""

from typing import Literal

from fastapi import Request
from pydantic import BaseModel, ConfigDict, Field

from ..access import auth
from ..access.http import token_type
from ..access.scope import staff
from ..storage.transactions import Problem


class Promote(BaseModel):
    model_config = ConfigDict(extra="forbid")
    manifest_hash: str = Field(min_length=1)
    evaluation_ref: str = Field(min_length=1)
    approved_by: str = Field(min_length=1)
    environment: Literal["staging", "pilot"]


def mount(api, db, test, prefix):
    Token = token_type(db, test, "STAFF")

    @api.post(prefix + "/models/promote")
    def promote(body: Promote, request: Request, token: Token):
        with db.begin() as c:
            staff(c, auth.bearer(c, token, test, "STAFF"), "operator")
        # approved_by in a client payload cannot substitute for server-side approval.
        raise Problem(503, "MODEL_PROMOTION_NOT_ENABLED")
