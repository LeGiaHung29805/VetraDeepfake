from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Query, Request
from fastapi.responses import JSONResponse

from ..access import auth
from ..access.http import token_type
from ..storage.transactions import Problem
from . import overview, vee_trace
from .models import OPS_MEDIA, VEE_MEDIA, OpsOverview, OpsTrace, VeeFilters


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
    for rank, media in enumerate(("application/json", OPS_MEDIA, VEE_MEDIA)):
        if rank and not any(k == media for k, q in ranges):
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
            choices.append((quality, rank, media if rank else None))
    if not choices:
        raise Problem(406, "NOT_ACCEPTABLE")
    return max(choices)[2]


def mount(api, db, test, prefix):
    router = APIRouter(prefix=prefix, tags=["System monitoring"])
    Token = token_type(db, test, "STAFF")

    def send(data, extended):
        if extended:
            body = data.model_dump(mode="json", by_alias=True)
            for event in body.get("events", ()):
                if event["stage"] == "VEE":
                    event["context"] = {k: v for k, v in event["context"].items() if v is not None}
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
            media_type=extended if extended else "application/json",
            headers={"Vary": "Accept"},
        )

    @router.get("/monitoring/overview", response_model=OpsOverview)
    def index(
        request: Request,
        token: Token,
        filters: Annotated[VeeFilters, Query()],
        accept: Annotated[str | None, Header()] = None,
    ):
        extended = accepts(accept)
        with db.connect().execution_options(isolation_level="REPEATABLE READ") as c, c.begin():
            a = auth.bearer(c, token, test, "STAFF")
            if (filters.protocol or filters.vee_state) and (
                extended != VEE_MEDIA
                or (filters.vee_state and filters.protocol not in (None, "V2"))
            ):
                raise Problem(422, "INVALID_FILTER")
            config = dict(api.state.vee_runtime) if extended == VEE_MEDIA else None
            if config is not None and (lookup := getattr(api.state, "vee_rag", None)):
                try:
                    config["rag"] = lookup.provider.mode if lookup.enabled() else "DISABLED"
                except Exception:  # noqa: BLE001
                    config["rag"] = "UNAVAILABLE"
            return send(overview.overview(c, a, filters, vee_config=config), extended)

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
            result = overview.trace(c, a, trace_id)
            if extended == VEE_MEDIA:
                if request.query_params:
                    raise Problem(422, "INVALID_FILTER")
                result = vee_trace.project(c, a, result)
            return send(result, extended)

    api.include_router(router)
    from ..http_contracts import include_web

    include_web(api, router)
