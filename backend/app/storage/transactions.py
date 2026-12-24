"""Short transactions only. Pass one SQLAlchemy Connection through a whole command."""

import hashlib
import hmac
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from .db import execute, one, setting


class Problem(Exception):
    def __init__(self, status, code, current=None, *, retry_after_s=60):
        self.status, self.code, self.current = status, code, current
        self.retry_after_s = retry_after_s
        super().__init__(code)


def require_ready(c):
    """Check the live recovery flag and schema before any business operation."""
    gate = one(
        c,
        """SELECT state,to_regclass('inference_results') IS NOT NULL
                     AS inference_schema FROM recovery_state WHERE singleton""",
    )
    if not gate or gate.state != "READY":
        raise Problem(503, "RECOVERY_PENDING")
    if not gate.inference_schema:
        raise Problem(503, "SCHEMA_UPGRADE_REQUIRED")


def now():
    return datetime.now(UTC)


@dataclass(frozen=True)
class Actor:
    id: UUID
    org: UUID
    realm: str = "USER"
    roles: tuple = ("user",)
    test: bool = False


def mac(value, test=False):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode()
    return hmac.digest(setting("KEY", test).encode(), raw, hashlib.sha256)


def lock(c, name):
    execute(c, "SELECT pg_advisory_xact_lock(hashtextextended(:key,0))", key=name)


def emit(c, r, event, ref=None, *, received_at=None, resources=None):
    event_id = execute(
        c,
        "INSERT INTO outbox_events(aggregate_id,type,payload_ref) VALUES (:r,:e,:p) RETURNING event_id",
        r=r,
        e=event,
        p=ref,
    ).scalar_one()
    from ..monitoring.telemetry import outbox_event

    outbox_event(c, r, event, event_id, ref, received_at=received_at, resources=resources)
    return event_id


def consume(c, consumer, event_id, handle):
    row = one(c, "SELECT * FROM outbox_events WHERE event_id=:e FOR UPDATE", e=event_id)
    if not row:
        return False
    if row.type != "ERASE" and not one(
        c,
        "SELECT 1 FROM analysis_requests WHERE request_id=:r AND deleted_at IS NULL AND expires_at>now()",
        r=row.aggregate_id,
    ):
        return False
    result = execute(
        c,
        "INSERT INTO consumer_receipts VALUES(:n,:e,now()) ON CONFLICT DO NOTHING",
        n=consumer,
        e=event_id,
    )
    if not result.rowcount:
        return False
    handle(c, row)
    execute(c, "UPDATE outbox_events SET published_at=now() WHERE event_id=:e", e=event_id)
    return True


class Intent:
    def __init__(self, c, a, method, resource, key, payload):
        if not key or len(key) > 200:
            raise Problem(400, "INVALID_KEY")
        self.c = c
        self.args = {
            "actor": a.id,
            "realm": a.realm,
            "m": method,
            "path": resource,
            "k": mac(key, a.test),
        }
        self.digest = mac(payload, a.test)
        lock(c, str(a.id) + resource + self.args["k"].hex())
        self.old = one(
            c,
            """SELECT * FROM idempotency_records WHERE actor_id=:actor AND realm=:realm
        AND method=:m AND resource_key=:path AND key_digest=:k""",
            **self.args,
        )
        if self.old and not hmac.compare_digest(self.digest, self.old.payload_mac):
            raise Problem(409, "KEY_CONFLICT")

    def save(self, kind, result, version=None, r=None):
        execute(
            self.c,
            """INSERT INTO idempotency_records
        (realm,actor_id,method,resource_key,key_digest,payload_mac,response_kind,result_id,result_version,request_id,expires_at)
        VALUES(:realm,:actor,:m,:path,:k,:digest,:kind,:id,:v,:r,now()+interval '7 days')""",
            **self.args,
            digest=self.digest,
            kind=kind,
            id=result,
            v=version,
            r=r,
        )
