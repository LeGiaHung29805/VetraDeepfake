"""Operator projections. Only server-assigned aliases cross the HTTP boundary."""

import json
from datetime import UTC, datetime
from typing import Generic, Literal, TypeVar
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from ..access.scope import staff
from ..analysis.service import FIXTURES
from ..history.summary import CaseExportSummary as Summary
from ..history.summary import columns
from ..storage.db import one, rows
from ..storage.transactions import Problem
from . import pagination

Action = Literal["VERIFY", "PAUSE", "NO_MATCH", "INSUFFICIENT"]
State = Literal["QUEUED", "RUNNING", "COMPLETED", "CANCELLED", "FAILED"]
T = TypeVar("T")


class Search(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject_ref: UUID | None = None
    q: str | None = Field(default=None, pattern=r"^[0-9a-fA-F-]{1,36}$")
    limit: int = Field(default=20, ge=1, le=100)


class CaseFilters(Search):
    cursor: str | None = Field(default=None, min_length=20, max_length=2048)
    scenario_code: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{1,32}$")
    opened_from: AwareDatetime | None = None
    opened_before: AwareDatetime | None = None
    state: State | None = None
    risk: Action | None = None
    has_timeout: bool | None = None

    @model_validator(mode="after")
    def valid_range(self):
        if self.opened_from and self.opened_before and self.opened_from >= self.opened_before:
            raise ValueError("empty interval")
        if self.q:
            self.q = self.q.lower()
        for field in ("opened_from", "opened_before"):
            if value := getattr(self, field):
                setattr(self, field, value.astimezone(UTC))
        return self


class Results(BaseModel, Generic[T]):
    items: list[T]
    truncated: bool


class Subject(BaseModel):
    subject_ref: UUID
    alias: str
    created_at: datetime
    last_case_at: datetime | None
    opened_count: int
    finalized_count: int


class CaseRow(BaseModel):
    case_ref: UUID
    subject_ref: UUID
    scenario_code: str | None
    opened_at: datetime
    state: State
    action_risk: Action | None
    model_id: UUID
    release_id: UUID | None
    has_timeout: bool


class CasePage(Results[CaseRow]):
    page_cursor: str
    next_cursor: str | None
    as_of: datetime
    snapshot_expires_at: datetime


class Revision(BaseModel):
    revision: int
    created_at: datetime
    finalized_at: datetime | None
    decision: Action
    policy_id: str
    method: str | None
    calls: int | None
    card_id: str | None
    trace_id: UUID


class CaseDetail(CaseRow):
    synthetic: bool
    trace_id: UUID
    model_version: str
    p1: float | None
    calibration_id: str | None
    policy_id: str
    answer_count: int
    revisions: list[Revision]


def limited(c, sql, limit, **params):
    found = rows(c, sql + " LIMIT :take", take=limit + 1, **params)
    return {"items": found[:limit], "truncated": len(found) > limit}


def users(c, actor, search):
    staff(c, actor, "operator")
    predicates = ["u.org_id=:org", "u.realm='USER'", "u.status='ACTIVE'"]
    if search.subject_ref:
        predicates.append("u.subject_ref=:subject_ref")
    if search.q:
        predicates.append("CAST(u.subject_ref AS text) LIKE lower(:q)||'%'")
    # Aggregate finalizations per request before counting cases, including repeat closures.
    return limited(
        c,
        """SELECT u.subject_ref, left(CAST(u.subject_ref AS text),8) AS alias,
        u.created_at,max(a.created_at) last_case_at,count(a.request_id) opened_count,
        coalesce(sum(f.n),0) finalized_count
        FROM principals u LEFT JOIN analysis_requests a ON a.org_id=u.org_id AND a.owner_id=u.principal_id
        AND a.deleted_at IS NULL AND a.expires_at>now()
        LEFT JOIN LATERAL (SELECT count(*) n FROM finalizations WHERE request_id=a.request_id) f ON true
        WHERE """
        + " AND ".join(predicates)
        + """
        GROUP BY u.principal_id ORDER BY last_case_at DESC NULLS LAST,u.subject_ref DESC""",
        org=actor.org,
        **search.model_dump(),
    )


# Map only registered synthetic digests. Never use a client filename or reference.
SCENARIOS = json.dumps({digest: name[:2] for digest, name in FIXTURES.items()})
SCENARIO = (
    "CASE WHEN a.synthetic THEN CAST(:scenarios AS jsonb)->>encode(a.source_sha256,'hex') END"
)
TIMEOUT = """(coalesce(a.reason_code='TIMEOUT',false) OR EXISTS(
    SELECT FROM audit_and_orchestration_logs l WHERE l.request_ref=a.request_id
    AND l.synthetic=a.synthetic AND l.event_type='TIMEOUT' AND l.expires_at>now()))"""
BASE = f"""a.case_ref,u.subject_ref,{SCENARIO} scenario_code,a.created_at opened_at,a.state,
    d.action action_risk,p.bundle_id model_id,p.release_id,{TIMEOUT} has_timeout"""
JOINS = """ FROM analysis_requests a JOIN principals u ON u.principal_id=a.owner_id AND u.org_id=a.org_id
    JOIN ku_pins p USING(request_id)
    LEFT JOIN verification_sessions v USING(request_id)
    LEFT JOIN decision_snapshots d ON d.request_id=a.request_id AND d.revision=v.current_revision """
VISIBLE = """ WHERE a.org_id=:org AND a.deleted_at IS NULL AND a.expires_at>now()
    AND u.realm='USER' AND u.status='ACTIVE'"""
SCOPE = JOINS + VISIBLE
FILTERS = {
    "subject_ref": "u.subject_ref=:subject_ref",
    "q": "(CAST(u.subject_ref AS text) LIKE lower(:q)||'%' OR CAST(a.case_ref AS text) LIKE lower(:q)||'%')",
    "opened_from": "a.created_at>=:opened_from",
    "opened_before": "a.created_at<:opened_before",
    "risk": "d.action=:risk",
    "state": "a.state=:state",
    "scenario_code": f"({SCENARIO})=:scenario_code",
    "has_timeout": f"{TIMEOUT}=:has_timeout",
}


def cases(c, actor, filters):
    staff(c, actor, "operator")
    values = filters.model_dump(exclude_none=True)
    predicates = "".join(" AND " + clause for key, clause in FILTERS.items() if key in values)
    params = {"org": actor.org, "scenarios": SCENARIOS, **values}
    snapshot, before, roles, filtered = pagination.begin(
        c,
        actor,
        filters,
        "SELECT a.request_id,a.owner_id,a.created_at" + SCOPE + predicates,
        params,
    )
    # Membership and order stay fixed; current rights, ownership and filters do not.
    boundary = " AND (m.opened_at,m.request_id)<(:last,:rid)" if before else ""
    found = rows(
        c,
        "SELECT "
        + BASE
        + ",m.opened_at cursor_at,m.request_id cursor_id"
        + JOINS
        + """ JOIN investigation_snapshot_items m ON m.request_id=a.request_id
            AND m.owner_id=a.owner_id AND m.snapshot_id=:sid """
        + VISIBLE
        + predicates
        + boundary
        + " ORDER BY m.opened_at DESC,m.request_id DESC LIMIT :take",
        **params,
        sid=snapshot.snapshot_id,
        take=filters.limit + 1,
        **({"last": before[0], "rid": before[1]} if before else {}),
    )
    items, more = found[: filters.limit], len(found) > filters.limit
    return {
        "items": [CaseRow.model_validate(row) for row in items],
        "truncated": more,
        "page_cursor": pagination.token(actor, snapshot, before, roles, filtered),
        "next_cursor": pagination.token(
            actor, snapshot, (items[-1].cursor_at, items[-1].cursor_id), roles, filtered
        )
        if more
        else None,
        "as_of": snapshot.created_at,
        "snapshot_expires_at": snapshot.expires_at,
    }


def resolve(c, actor, ref, columns):
    staff(c, actor, "operator")
    row = one(
        c,
        "SELECT " + columns + SCOPE + " AND a.case_ref=:ref FOR SHARE OF a",
        org=actor.org,
        ref=ref,
        scenarios=SCENARIOS,
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    return row


def detail(c, actor, ref):
    case = resolve(
        c,
        actor,
        ref,
        BASE
        + """,a.request_id,a.trace_id,a.synthetic,p.policy_version policy_id,
        (SELECT model_version FROM model_bundles WHERE bundle_id=p.bundle_id) model_version,
        (SELECT score FROM p1_assessments WHERE request_id=a.request_id) p1,
        (SELECT calibration_version FROM p1_assessments WHERE request_id=a.request_id) calibration_id,
        (SELECT count(*) FROM asked_questions WHERE request_id=a.request_id
          AND answered_turn_id IS NOT NULL) answer_count""",
    )
    # 002 uses local templates only. No provider call count is inferred for other methods.
    history = rows(
        c,
        """SELECT d.revision,d.created_at,f.finalized_at,d.action decision,
        d.policy_version policy_id,f.method,
        CASE WHEN f.method='template' OR f.method IS NULL THEN 0 END calls,d.card_id,a.trace_id
        FROM decision_snapshots d JOIN analysis_requests a USING(request_id)
        LEFT JOIN finalizations f USING(request_id,revision)
        WHERE d.request_id=:r ORDER BY d.revision DESC""",
        r=case.request_id,
    )
    return CaseDetail.model_validate({**case, "revisions": history})


def summary(c, actor, ref):
    row = resolve(
        c,
        actor,
        ref,
        columns(SCENARIO),
    )
    return Summary.model_validate(row)
