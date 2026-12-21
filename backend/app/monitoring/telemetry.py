"""Typed internal observations only; failures cannot roll back a business command."""

import hashlib
import json
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import UTC, timedelta
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError

from ..storage.db import execute, one, rows
from ..storage.transactions import Problem, now
from .metrics import process_peak_rss

INSTANCE = uuid4()
WORKERS = ContextVar("analysis_workers", default=1)


@contextmanager
def worker_scope(count):
    token = WORKERS.set(count)
    try:
        yield
    finally:
        WORKERS.reset(token)


def optional(c, operation):
    try:
        with c.begin_nested():
            return operation()
    except (SQLAlchemyError, Problem):
        return None


def record(
    c,
    *,
    org,
    kind,
    synthetic,
    request_id=None,
    trace_id=None,
    event_id=None,
    observed_at=None,
    model_id=None,
    environment=None,
    device="cpu",
    workers=None,
    expires_at=None,
    wait_ms=None,
    process_ms=None,
    total_ms=None,
    ram_peak_bytes=None,
    vram_peak_bytes=None,
    received_at=None,
    memory_kind=None,
):
    at = (observed_at or now()).astimezone(UTC)
    if request_id is not None and model_id is None:
        pin = one(c, "SELECT bundle_id FROM ku_pins WHERE request_id=:r", r=request_id)
        model_id = pin.bundle_id if pin else None
    values = {
        "id": event_id or uuid4(),
        "org": org,
        "r": request_id,
        "trace": trace_id or uuid4(),
        "kind": kind,
        "syn": synthetic,
        "env": environment or ("fixture" if synthetic else "production"),
        "device": device,
        "workers": WORKERS.get() if workers is None else workers,
        "model": model_id,
        "at": at,
        "expiry": expires_at.astimezone(UTC) if expires_at else at + timedelta(days=7),
        "wait": wait_ms,
        "process": process_ms,
        "total": total_ms,
        "ram": ram_peak_bytes,
        "vram": vram_peak_bytes,
        "received": received_at.astimezone(UTC) if received_at else None,
        "memory_kind": (memory_kind or "PROCESS_HIGH_WATER") if ram_peak_bytes else None,
    }
    # Preserve v1 event digests for historical RSS/no-memory redeliveries.
    hashed = {
        key: value for key, value in values.items() if key != "memory_kind" or value == "JOB_COMMIT"
    }
    digest = hashlib.sha256(json.dumps(hashed, sort_keys=True, default=str).encode()).digest()
    out = execute(
        c,
        """INSERT INTO monitoring_events(event_id,org_id,request_id,trace_id,kind,synthetic,environment,
        device,worker_count,model_id,observed_at,expires_at,wait_ms,process_ms,total_ms,ram_peak_bytes,vram_peak_bytes,payload_hash,received_at,memory_kind)
        VALUES(:id,:org,:r,:trace,:kind,:syn,:env,:device,:workers,:model,:at,:expiry,:wait,:process,:total,:ram,:vram,:hash,:received,:memory_kind)
        ON CONFLICT(event_id) DO UPDATE SET deliveries=monitoring_events.deliveries+1
        WHERE monitoring_events.payload_hash=excluded.payload_hash RETURNING event_id""",
        **values,
        hash=digest,
    ).scalar()
    if out is None:
        raise Problem(409, "EVENT_CONFLICT")
    return out


def case_event(c, r, kind, *, event_id=None, at=None, resources=False, received_at=None):
    row = one(
        c,
        """SELECT r.org_id,r.trace_id,r.synthetic,r.created_at,r.expires_at,r.reason_code,
        p.bundle_id,p.environment,l.first_started_at,l.started_at,adm.received_at FROM analysis_requests r JOIN ku_pins p USING(request_id)
        JOIN job_leases l USING(request_id) LEFT JOIN monitoring_events adm ON adm.request_id=r.request_id AND adm.kind='ACCEPTED'
        WHERE r.request_id=:r AND r.deleted_at IS NULL""",
        r=r,
    )
    if not row:
        return None
    at = at or now()
    if kind == "ERROR" and row.reason_code == "TIMEOUT":
        kind = "TIMEOUT"

    def elapsed(a, b):
        if a is None or b is None:
            return None
        delta = (a - b).total_seconds()
        return round(delta * 1000) if delta >= 0 else None

    received = received_at or row.received_at
    sample = resources if isinstance(resources, dict) else {}
    return record(
        c,
        org=row.org_id,
        request_id=r,
        trace_id=row.trace_id,
        kind=kind,
        synthetic=row.synthetic,
        model_id=row.bundle_id,
        device=sample.get("device", "cpu" if row.synthetic else "unknown"),
        environment=row.environment,
        event_id=event_id,
        observed_at=at,
        expires_at=row.expires_at,
        wait_ms=elapsed(row.first_started_at, received) if row.first_started_at else None,
        process_ms=elapsed(at, row.started_at) if kind == "COMPLETE" else None,
        total_ms=elapsed(at, received) if kind == "COMPLETE" else None,
        ram_peak_bytes=sample.get("ram_peak_bytes")
        if isinstance(resources, dict)
        else process_peak_rss()
        if resources and row.environment == "fixture"
        else None,
        vram_peak_bytes=sample.get("vram_peak_bytes"),
        memory_kind=sample.get("memory_kind"),
        received_at=received,
    )


def outbox_event(c, r, event, event_id, ref=None, *, received_at=None, resources=None):
    kind = {"QUEUED": "ACCEPTED", "COMPLETED": "COMPLETE", "FAILED": "ERROR"}.get(event)
    if kind:
        optional(
            c,
            lambda: case_event(
                c,
                r,
                kind,
                event_id=event_id,
                resources=resources if resources is not None else kind == "COMPLETE",
                received_at=received_at,
            ),
        )
    elif event == "TURN" and ref:

        def finalized():
            turn = one(
                c,
                "SELECT op FROM verification_turns WHERE request_id=:r AND turn_id=:id",
                r=r,
                id=ref,
            )
            if turn and turn.op == "finalize":
                return case_event(c, r, "FINALIZE", event_id=event_id)
            return None

        optional(c, finalized)


def beat(c, org, source, *, synthetic=True, device="cpu", workers=1, instance=None, at=None):
    at = at or now()
    execute(
        c,
        """INSERT INTO service_heartbeats VALUES(:o,:s,:id,:syn,:env,:d,:w,:at,:exp)
        ON CONFLICT(org_id,source,instance_id,synthetic,environment,device,worker_count)
        DO UPDATE SET observed_at=excluded.observed_at,expires_at=excluded.expires_at""",
        o=org,
        s=source,
        id=instance or INSTANCE,
        syn=synthetic,
        env="fixture" if synthetic else "production",
        d=device,
        w=workers,
        at=at,
        exp=at + timedelta(days=1),
    )


def tick(database, *, workers=1, worker_instance=None, include_api=True):
    with database.begin() as c:
        for org in rows(c, "SELECT org_id FROM organizations"):
            if include_api:
                optional(c, lambda org=org: beat(c, org.org_id, "api", workers=workers))
            optional(
                c,
                lambda org=org: beat(
                    c, org.org_id, "worker", workers=workers, instance=worker_instance
                ),
            )


def rejection(database, actor, trace_id=None):
    try:
        with database.begin() as c:
            optional(
                c,
                lambda: record(
                    c,
                    org=actor.org,
                    kind="REJECTED",
                    synthetic=True,
                    device="unknown",
                    trace_id=trace_id,
                ),
            )
    except SQLAlchemyError:
        pass
