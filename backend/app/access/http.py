"""Shared authentication dependency for user API routes and the same-origin web adapter."""

from typing import Annotated, NamedTuple

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.engine import Connection

from ..storage.db import command_settings
from ..storage.transactions import Actor, Problem, require_ready
from . import auth

Header = Annotated[
    HTTPAuthorizationCredentials | None,
    Depends(HTTPBearer(scheme_name="bearerAuth", auto_error=False)),
]


def transport(request, header):
    if request.url.path.startswith("/web/"):
        if request.headers.get("authorization"):
            raise Problem(403, "WEB_AUTH")
        return None
    if not header:
        raise Problem(401, "BEARER_REQUIRED")
    return header.credentials


def token_type(db, test, realm="USER"):
    def credential(request: Request, header: Header):
        token = transport(request, header)
        if token is not None:
            return token
        with db.begin() as c:
            return auth.web_bearer(c, request, test, realm)

    return Annotated[str, Depends(credential)]


class Authorized(NamedTuple):
    connection: Connection
    actor: Actor
    token: str


def user_transaction(db, test):
    """Vee commands finish their authenticated transaction before sending a response."""

    # Enter and exit on the same async task. Sync dependencies and the endpoint
    # inherit the per-command mapping, which is cleared before background work.
    async def settings_scope():
        with command_settings():
            yield

    def authorize(
        request: Request,
        header: Header,
        _settings: Annotated[None, Depends(settings_scope, scope="function")],
    ):
        with db.begin() as c:
            require_ready(c)
            token = transport(request, header)
            if token is None:
                actor, token = auth.web_identity(c, request, test)
            else:
                actor = auth.bearer(c, token, test)
            yield Authorized(c, actor, token)

    return Annotated[Authorized, Depends(authorize, scope="function")]
