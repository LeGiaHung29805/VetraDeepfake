"""Collect only bounded codes. Persist atomically after a successful owner response."""

import logging
import os
from contextvars import ContextVar
from datetime import UTC, datetime
from time import perf_counter_ns
from uuid import uuid4

from ..storage.db import execute
from ..vee.step_context import Batch, current, note
from .models import VeeStep

log = logging.getLogger(__name__)


_response = ContextVar("vee_response", default=None)


class PauseTiming:
    """Stamp the outgoing ASGI body before Starlette runs background jobs."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        start = scope.get("state", {}).get("vee_start_ns")
        if start is None:
            return await self.app(scope, receive, send)
        timing = {}
        token = _response.set(timing)

        async def stamp(message):
            if message["type"] == "http.response.start":
                timing["ok"] = 200 <= message["status"] < 300
            if (
                message["type"] != "http.response.body"
                or message.get("more_body")
                or not timing.get("ok")
                or not (job := timing.pop("pause", None))
            ):
                return await send(message)

            # Keep the original timestamp. Register telemetry only once the
            # final body succeeds, before Starlette drains this response's jobs.
            elapsed = (perf_counter_ns() - start) // 1_000_000
            at = datetime.now(UTC)
            await send(message)
            background, db, rid, version = job
            batch = timing["batch"]
            batch.steps.append(
                {
                    "kind": "SESSION",
                    "reason": "PAUSE_SENT",
                    "status": "OK",
                    "context": {"mode": "V2"},
                    "duration_ms": elapsed,
                    "at": at,
                }
            )
            background.add_task(persist, db, rid, version, batch)

        try:
            await self.app(scope, receive, stamp)
        finally:
            _response.reset(token)


def enabled():
    return os.getenv("VETRA_VEE_MONITORING", "1") == "1"


def insert(c, rid, version, revision, batch, steps):
    params = []
    for i, item in enumerate(steps):
        data = dict(item)
        at = data.pop("at", datetime.now(UTC))
        step = VeeStep.model_validate(data)
        params.append(
            {
                "r": rid,
                "v": version,
                "rev": revision,
                "b": batch,
                "i": i,
                "at": at,
                "kind": step.kind,
                "reason": step.reason,
                "status": step.status,
                "ms": step.duration_ms,
                "idx": step.work_index,
                "ctx": step.context.model_dump_json(exclude_none=True),
            }
        )
    if params:
        from sqlalchemy import text

        c.execute(
            text("""INSERT INTO vee_monitoring_steps
        (request_id,version,revision,batch,ordinal,observed_at,kind,status,reason,duration_ms,work_index,context)
        VALUES(:r,:v,:rev,:b,:i,:at,:kind,:status,:reason,:ms,:idx,CAST(:ctx AS jsonb))
        ON CONFLICT(request_id,batch,ordinal) DO NOTHING"""),
            params,
        )


def preserve_acceptance(c, rid, row):
    if not enabled() or not row.completed_at:
        return
    from .telemetry import optional

    step = {
        "kind": "EXPLAIN",
        "status": "OK",
        "reason": "ACCEPTED",
        "at": row.completed_at,
        "context": {"mode": "SIMULATION"},
    }
    if row.fixture == "AUTO_MISS":
        # A new PAUSE must never wait for the monitoring table.
        if batch := current.get():
            batch.steps.append(step)
        return
    optional(c, lambda: insert(c, rid, row.version, None, uuid4(), [step]))


def persist(db, rid, version, batch):
    try:
        identifier = uuid4()
        with db.begin() as c:
            execute(c, "SET LOCAL lock_timeout='150ms'")
            execute(c, "SET LOCAL statement_timeout='750ms'")
            insert(c, rid, version, batch.revision, identifier, batch.steps)
    except Exception:  # noqa: BLE001  # Keep telemetry failures out of the owner response.
        log.warning("VEE_OBSERVATION_UNAVAILABLE")


def observe(db, background, rid, operation, *args, **options):
    if not enabled():
        return operation(*args, **options)
    batch = Batch()
    token = current.set(batch)
    try:
        value = operation(*args, **options)
        timing = _response.get()
        if batch.steps:
            if timing is not None:
                timing["batch"] = batch
                if batch.transition and not batch.repeat_pause and batch.pause_winner:
                    timing["pause"] = (background, db, rid, value.version)
                    return value
            background.add_task(persist, db, rid, value.version, batch)
        return value
    finally:
        current.reset(token)


def record_background(kind, mode, elapsed):
    """Background tasks run serially before persist in the same ASGI request."""
    timing = _response.get()
    if timing and (batch := timing.get("batch")):
        batch.steps.append(
            {
                "kind": kind,
                "status": "OK",
                "reason": "RECORDED",
                "duration_ms": elapsed,
                "at": datetime.now(UTC),
                "context": {"mode": mode},
            }
        )


def command(state, body):
    batch = current.get()
    if batch is None:
        return
    batch.transition = True
    if body.op in ("answer", "replace", "retract"):
        issue = (
            state.open_issue
            if body.op == "answer"
            else next((a.issue for a in state.answers if a.issue.number == body.issue), None)
        )
        if issue:
            reason = {"answer": "ANSWERED", "replace": "REPLACED", "retract": "RETRACTED"}[body.op]
            if body.op == "answer" and body.selections == ["SKIP"]:
                reason = "SKIPPED_BY_USER"
            note(
                "QUESTION",
                reason,
                issue=issue.number,
                question_id=issue.question_id,
                active=issue.active,
            )
    if body.op == "finalize" and not state.auto:
        if state.explain_profile is None:
            note("EXPLAIN", "NOT_PILOT", "SKIPPED", mode="V2")
        elif body.explain is None:
            note("EXPLAIN", "NOT_REQUESTED", "SKIPPED", mode="SIMULATION")


def guidance(state, action, knowledge, extra, deferred, started, idx, *, at=None):
    b = current.get()
    if b is None:
        return
    purpose = "PAUSE_EXTRA" if extra and action == "PAUSE" else "GUIDANCE"
    sample = bool(state.sample_kb_digest)
    release = "TEST_R8" if sample else "PUBLISHED" if state.published_kb_id else None
    kw = {"purpose": purpose, "release": release, "index": idx, "at": at}
    if action == "PAUSE" and not extra:
        if b.transition:
            note(
                "KNOWLEDGE",
                "PAUSE_FIRST" if deferred else "NOT_NEEDED",
                "DEFERRED" if deferred else "SKIPPED",
                lookup="NOT_RUN",
                **kw,
            )
        return
    if knowledge:
        cards = knowledge["cards"]
        reason = (
            "ALLOWED_PAIR"
            if len(cards) == 2
            else "SPECIFIC_OVER_GENERIC"
            if b.specific
            else "PRIMARY_ELIGIBLE"
        )
        note(
            "KNOWLEDGE",
            reason,
            lookup="MATCH",
            ms=started,
            card_count=len(cards),
            cards=[x["id"] for x in cards] if sample else None,
            excluded=b.excluded,
            **kw,
        )
        return
    if b.lookup:
        lookup, reason = b.lookup
    elif not release:
        lookup, reason = "UNAVAILABLE", "PIN_MISSING"
    elif action == "INSUFFICIENT":
        lookup, reason = "MISS", "NEEDS_EVIDENCE"
    elif action in ("VERIFY", "PAUSE"):
        lookup, reason = "MISS", "NO_CARD"
    else:
        lookup, reason = "NOT_RUN", "NOT_NEEDED"
    note(
        "KNOWLEDGE",
        reason,
        "ERROR" if lookup == "ERROR" else "OK" if lookup == "MISS" else "SKIPPED",
        lookup=lookup,
        ms=started,
        **kw,
    )


def decision(state, view, hits, order, elapsed, rule_time, visible):
    b = current.get()
    if b is None:
        return
    b.revision = state.risk_revision
    note("TECHNICAL", view.technical.attachment, attachment=view.technical.attachment)
    for i, hit in enumerate(hits):
        note(
            "RULE",
            "RECORDED",
            ms=elapsed if i == 0 else None,
            at=rule_time,
            index=order[hit.action_ref],
            rule=hit.rule,
            action=hit.action,
            rank=hit.rank,
            winner=i == 0,
            template=hit.template,
            attachment=view.technical.attachment,
            transition=b.transition,
        )
    b.pause_winner = hits[0].action == "PAUSE"
    issue = state.open_issue
    if issue and not visible and issue.active:
        note(
            "QUESTION",
            "PAUSE" if hits[0].action == "PAUSE" else "CARD_GATE_CLOSED",
            "SKIPPED",
            question_id=issue.question_id,
            issue=issue.number,
            active=True,
            asked=state.asked,
        )
    if not b.transition:
        return
    if issue and view.question and issue.number == state.version:
        note(
            "QUESTION",
            "ISSUED",
            ms=b.question_ms,
            index=order[issue.action_ref],
            question_id=issue.question_id,
            issue=issue.number,
            active=issue.active,
            asked=state.asked,
        )
    elif not issue and not state.finalized:
        reason = (
            "PAUSE"
            if hits[0].action == "PAUSE"
            else "USER_STOP"
            if state.stopped
            else "LIMIT_REACHED"
            if state.asked >= 3
            else b.silent or "NO_ELIGIBLE_QUESTION"
        )
        note("QUESTION", reason, "SKIPPED", asked=state.asked)
    if view.explanation and view.explanation.status == "AVAILABLE":
        note("EXPLAIN", "AVAILABLE", mode="SIMULATION")


def failure(db, rid, state, reason):
    if enabled():
        status = "SKIPPED" if reason in ("STALE", "DISABLED") else "ERROR"
        b = Batch(
            revision=state.risk_revision,
            steps=[{"kind": "SHADOW", "reason": reason, "status": status, "context": {}}],
        )
        persist(db, rid, state.version, b)
