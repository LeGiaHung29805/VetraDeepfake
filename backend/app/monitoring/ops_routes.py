from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Query, Request
from fastapi.responses import JSONResponse

from ..access import auth
from ..access.http import token_type
from ..storage.transactions import Problem
from . import overview
from .models import OPS_MEDIA, OpsFilters, OpsOverview, OpsTrace


def accepts(value):
    ranges = []
    for part in (value or "*/*").split(","):
        media, *params = part.strip().lower().split(";")
        quality = 1.0
        for param in params:
            if param.strip().startswith("q="):
                try:
                    quality = float(param.strip()[2:])
                except ValueError:
                    raise Problem(406, "NOT_ACCEPTABLE") from None
        if not 0 <= quality <= 1:
            raise Problem(406, "NOT_ACCEPTABLE")
        ranges.append((media, quality))
    choices = []
    for media in ("application/json", OPS_MEDIA):
        if media == OPS_MEDIA and not any(k == media for k, q in ranges):
            continue
        matches = [
            (2 if kind == media else 1 if kind == "application/*" else 0, q)
            for kind, q in ranges
            if kind in (media, "application/*", "*/*")
        ]
        if not matches:
            continue
        specificity = max(x[0] for x in matches)
        quality = max(q for level, q in matches if level == specificity)
        if quality > 0:
            choices.append((quality, media == OPS_MEDIA))
    if not choices:
        raise Problem(406, "NOT_ACCEPTABLE")
    return max(choices)[1]


def mount(api, db, test, prefix):
    router = APIRouter(prefix=prefix, tags=["System monitoring"])
    Token = token_type(db, test, "STAFF")

    def send(data, extended):
        if extended:
            body = data.model_dump(mode="json", by_alias=True)
        elif isinstance(data, OpsOverview):
            counts = data.counts
            body = {
                "as_of": (data.as_of or data.generated_at).isoformat(),
                "partial": data.partial,
                "attempts": counts["attempts"] or 0,
                "assessments": counts["cases"] or 0,
                "explain_calls": counts["explain_calls"] or 0,
                "kb_matches": counts["kb_matches"] or 0,
                "dups": (counts["duplicate_commands"] or 0) + (counts["duplicate_deliveries"] or 0),
                "revoked": counts["revoked"] or 0,
            }
        else:
            body = {
                "trace_id": str(data.trace_id),
                "stages": list(dict.fromkeys(e.stage for e in data.events)),
                "as_of": (data.as_of or data.generated_at).isoformat(),
                "partial": data.partial,
            }
        return JSONResponse(
            body,
            media_type=OPS_MEDIA if extended else "application/json",
            headers={"Vary": "Accept"},
        )

    @router.get("/monitoring/overview", response_model=OpsOverview)
    def index(
        request: Request,
        token: Token,
        filters: Annotated[OpsFilters, Query()],
        accept: Annotated[str | None, Header()] = None,
    ):
        extended = accepts(accept)
        with db.connect().execution_options(isolation_level="REPEATABLE READ") as c, c.begin():
            a = auth.bearer(c, token, test, "STAFF")
            return send(overview.overview(c, a, filters), extended)

    @router.get("/monitoring/traces/{trace_id}", response_model=OpsTrace)
    def trace(
        trace_id: UUID,
        request: Request,
        token: Token,
        accept: Annotated[str | None, Header()] = None,
    ):
        extended = accepts(accept)
        with db.connect().execution_options(isolation_level="REPEATABLE READ") as c, c.begin():
            a = auth.bearer(c, token, test, "STAFF")
            return send(overview.trace(c, a, trace_id), extended)

    api.include_router(router)
    from ..http_contracts import include_web

    include_web(api, router)
