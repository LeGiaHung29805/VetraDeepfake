"""Shared authentication dependency for user API routes and the same-origin web adapter."""

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ..storage.transactions import Problem
from . import auth


def token_type(db, test, realm="USER"):
    security = HTTPBearer(scheme_name="bearerAuth", auto_error=False)

    def credential(
        request: Request, header: Annotated[HTTPAuthorizationCredentials | None, Depends(security)]
    ):
        if request.url.path.startswith("/web/"):
            if request.headers.get("authorization"):
                raise Problem(403, "WEB_AUTH")
            with db.begin() as c:
                return auth.web_bearer(c, request, test, realm)
        if not header:
            raise Problem(401, "BEARER_REQUIRED")
        return header.credentials

    return Annotated[str, Depends(credential)]
