"""Reconcile an isolated restore using a signed suppression ledger kept outside its backup.

Only metadata needed to preserve deletions/revocations is exported. No credentials,
conversations, media, or model artifacts are copied into the ledger.
"""

import hmac
import json
import re
from datetime import datetime, timedelta
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ..access import consent
from . import retention
from .db import execute, one, rows
from .purge import sweep, tombstone
from .transactions import Actor, Problem, mac, now


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Deleted(Record):
    request_ref: str = Field(pattern="^[a-f0-9]{64}$")
    actor_key_mac: str = Field(pattern="^[a-f0-9]{64}$")
    delete_key_mac: str = Field(pattern="^[a-f0-9]{64}$")
    receipt_id: UUID
    requested_at: datetime
    deadline: datetime
    receipt_expires_at: datetime
    backup_expires_at: datetime


class Erased(Record):
    actor_key_mac: str = Field(pattern="^[a-f0-9]{64}$")
    key_digest: str = Field(pattern="^[a-f0-9]{64}$")
    expires_at: datetime


class RevokedConsent(Record):
    request_id: UUID
    scope: Literal["media", "chat", "training", "share_codes"]
    version: int = Field(ge=0)


class Principal(Record):
    principal_id: UUID
    status: Literal["ACTIVE", "DISABLED"]
    last_totp: int | None
    credential_mac: str = Field(pattern="^[a-f0-9]{64}$")


class Grant(Record):
    principal_id: UUID
    role: Literal["user", "editor", "reviewer", "publisher", "operator", "case_reviewer"]
    revoked_at: datetime


class RevokedKnowledge(Record):
    event_id: UUID
    target_kind: Literal["SOURCE", "RELEASE", "CARD"]
    target_id: str = Field(min_length=1, max_length=256)
    reason: str = Field(max_length=256)
    effective_at: datetime
    actor_id: UUID


class Payload(Record):
    version: Literal[1]
    database: Literal["vetra", "vetra_test"]
    instance_id: UUID
    created_at: datetime
    deletions: list[Deleted]
    erased_intents: list[Erased]
    consents: list[RevokedConsent]
    principals: list[Principal]
    grants: list[Grant]
    knowledge: list[RevokedKnowledge]


def _json(value):
    if isinstance(value, (bytes, memoryview)):
        return bytes(value).hex()
    return str(value)


def _credential(principal, test):
    return mac(
        [
            principal.password_hash,
            bytes(principal.mfa_cipher).hex() if principal.mfa_cipher else None,
        ],
        test,
    ).hex()


def export_ledger(db):
    test = db.app.url.database == "vetra_test"
    with db.migrate.connect().execution_options(isolation_level="REPEATABLE READ") as c, c.begin():
        captured_at = execute(c, "SELECT transaction_timestamp()").scalar_one()
        data = {
            "version": 1,
            "database": db.app.url.database,
            "instance_id": execute(
                c, "SELECT instance_id FROM recovery_state WHERE singleton"
            ).scalar_one(),
            "created_at": captured_at,
            "deletions": [
                dict(r)
                for r in rows(
                    c,
                    """SELECT request_ref,actor_key_mac,delete_key_mac,
                receipt_id,requested_at,deadline,receipt_expires_at,backup_expires_at FROM deletion_jobs ORDER BY receipt_id""",
                )
            ],
            "erased_intents": [
                dict(r)
                for r in rows(c, "SELECT * FROM erased_intents ORDER BY actor_key_mac,key_digest")
            ],
            "consents": [
                dict(r)
                for r in rows(
                    c,
                    """SELECT s.request_id,s.scope,h.version FROM consent_scopes s
                JOIN consent_heads h USING(request_id) WHERE NOT s.enabled ORDER BY s.request_id,s.scope""",
                )
            ],
            "principals": [
                {
                    "principal_id": p.principal_id,
                    "status": p.status,
                    "last_totp": p.last_totp,
                    "credential_mac": _credential(p, test),
                }
                for p in rows(c, "SELECT * FROM principals ORDER BY principal_id")
            ],
            "grants": [
                dict(r)
                for r in rows(
                    c,
                    "SELECT principal_id,role,revoked_at FROM role_grants WHERE revoked_at IS NOT NULL ORDER BY principal_id,role",
                )
            ],
            "knowledge": [
                dict(r) for r in rows(c, "SELECT * FROM ku_revocations ORDER BY event_id")
            ],
        }
    payload = Payload.model_validate(json.loads(json.dumps(data, default=_json))).model_dump(
        mode="json"
    )
    return {"payload": payload, "signature": mac(payload, test).hex()}


def _validated(document, database, backup_at, at, instance_id):
    try:
        if not isinstance(document, dict) or set(document) != {"payload", "signature"}:
            raise ValueError
        if not isinstance(document["signature"], str) or not hmac.compare_digest(
            mac(document["payload"], database == "vetra_test").hex(), document["signature"]
        ):
            raise ValueError
        payload = Payload.model_validate(document["payload"])
        if (
            payload.database != database
            or payload.instance_id != instance_id
            or payload.created_at.tzinfo is None
            or backup_at.tzinfo is None
        ):
            raise ValueError
    except (ValueError, TypeError, ValidationError):
        raise Problem(503, "LEDGER_INVALID") from None
    if (
        payload.created_at < backup_at
        or payload.created_at > at + timedelta(minutes=5)
        or backup_at < at - timedelta(days=7)
    ):
        raise Problem(503, "LEDGER_STALE")
    return payload


def _gate(db, state, checkpoint=None):
    with db.migrate.begin() as c:
        execute(
            c,
            "UPDATE recovery_state SET state=:s,checkpoint=:p,updated_at=clock_timestamp() WHERE singleton",
            s=state,
            p=checkpoint,
        )
        if state == "LOCKED":
            execute(
                c,
                """UPDATE job_leases SET generation=generation+1,lease_until=clock_timestamp()
                WHERE lease_until IS NOT NULL""",
            )


def reconcile(db, document, *, backup_at, objects, at=None):
    """Offline only. Refuse the live databases' public schemas and keep failures closed."""
    if db.app.url.database != "vetra_test" or not re.fullmatch(
        r"(?:t|restore)_[a-f0-9]{32}", getattr(db, "schema", "")
    ):
        raise Problem(503, "ISOLATION_REQUIRED")
    _gate(db, "LOCKED")
    at = at or now()
    with db.migrate.connect() as connection:
        instance_id = execute(
            connection, "SELECT instance_id FROM recovery_state WHERE singleton"
        ).scalar_one()
    ledger = _validated(document, db.app.url.database, backup_at, at, instance_id)
    test = True
    erased = {bytes.fromhex(row.request_ref) for row in ledger.deletions}
    with db.migrate.begin() as c:
        for row in ledger.deletions:
            execute(
                c,
                """INSERT INTO deletion_jobs(request_ref,actor_key_mac,delete_key_mac,receipt_id,
                requested_at,deadline,updated_at,next_attempt_at,receipt_expires_at,backup_expires_at)
                VALUES(:ref,:actor,:key,:receipt,:requested,:deadline,:at,:at,:expiry,:backup)
                ON CONFLICT(request_ref) DO NOTHING""",
                ref=bytes.fromhex(row.request_ref),
                actor=bytes.fromhex(row.actor_key_mac),
                key=bytes.fromhex(row.delete_key_mac),
                receipt=row.receipt_id,
                requested=row.requested_at,
                deadline=row.deadline,
                at=at,
                expiry=row.receipt_expires_at,
                backup=row.backup_expires_at,
            )
        for row in ledger.erased_intents:
            execute(
                c,
                "INSERT INTO erased_intents VALUES(:a,:k,:e) ON CONFLICT DO NOTHING",
                a=bytes.fromhex(row.actor_key_mac),
                k=bytes.fromhex(row.key_digest),
                e=row.expires_at,
            )
        for case in rows(c, "SELECT * FROM analysis_requests ORDER BY request_id FOR UPDATE"):
            ref = mac(case.request_id, test)
            if ref in erased:
                tombstone(c, case, ref, mac(case.owner_id, test), mac("restore", test), at)
        # Revoke restored sessions, preserve newer MFA counters, and never revive old credentials.
        execute(c, "UPDATE auth_sessions SET revoked_at=coalesce(revoked_at,:at)", at=at)
        for principal in ledger.principals:
            old = one(
                c, "SELECT * FROM principals WHERE principal_id=:id", id=principal.principal_id
            )
            if old:
                disabled = principal.status == "DISABLED" or not hmac.compare_digest(
                    _credential(old, test), principal.credential_mac
                )
                execute(
                    c,
                    """UPDATE principals SET status=CASE WHEN :disabled THEN 'DISABLED' ELSE status END,
                    last_totp=greatest(last_totp,:step) WHERE principal_id=:id""",
                    disabled=disabled,
                    step=principal.last_totp,
                    id=principal.principal_id,
                )
        for grant in ledger.grants:
            execute(
                c,
                """UPDATE role_grants SET revoked_at=:at WHERE principal_id=:id AND role=:role
                AND valid_from<=:at AND revoked_at IS NULL""",
                at=grant.revoked_at,
                id=grant.principal_id,
                role=grant.role,
            )
        for item in ledger.consents:
            case = one(
                c,
                "SELECT * FROM analysis_requests WHERE request_id=:r AND deleted_at IS NULL AND expires_at>:at",
                r=item.request_id,
                at=at,
            )
            if case:
                version = consent.head(c, case.request_id)
                version = max(version, item.version)
                execute(
                    c,
                    "UPDATE consent_heads SET version=:v WHERE request_id=:r",
                    v=version,
                    r=case.request_id,
                )
                consent.change(
                    c,
                    Actor(case.owner_id, case.org_id, test=test),
                    case.request_id,
                    item.scope,
                    False,
                    version,
                    consent.NOTICE,
                )
        for item in ledger.knowledge:
            if not one(c, "SELECT 1 FROM principals WHERE principal_id=:id", id=item.actor_id):
                raise Problem(503, "REVOCATION_ACTOR_MISSING")
            execute(
                c,
                """INSERT INTO ku_revocations(event_id,target_kind,target_id,reason,effective_at,actor_id)
                VALUES(:event_id,:target_kind,:target_id,:reason,:effective_at,:actor_id) ON CONFLICT(event_id) DO NOTHING""",
                **item.model_dump(),
            )
    retention.backfill(db.migrate)
    try:
        sweep(db, objects, at=at, test=test)
        # Objects written after the snapshot, including orphan worker temporaries.
        for request_id in objects.request_ids():
            if mac(request_id, test) in erased:
                objects.purge_request(request_id)
                if objects.remaining(request_id):
                    raise OSError("OBJECTS_REMAIN")
    except OSError:
        raise Problem(503, "PURGE_PENDING") from None
    with db.migrate.begin() as c:
        if one(c, "SELECT 1 FROM analysis_requests WHERE retention_snapshot IS NULL LIMIT 1"):
            raise Problem(503, "BACKFILL_PENDING")
        if one(
            c,
            """SELECT 1 FROM analysis_requests r LEFT JOIN principals p
            ON p.principal_id=r.owner_id AND p.org_id=r.org_id AND p.realm='USER'
            WHERE p.principal_id IS NULL LIMIT 1""",
        ):
            raise Problem(503, "OWNER_BACKFILL_REQUIRED")
        if one(c, "SELECT 1 FROM deletion_inventory LIMIT 1"):
            raise Problem(503, "PURGE_PENDING")
        for case in rows(c, "SELECT request_id FROM analysis_requests"):
            if mac(case.request_id, test) in erased:
                raise Problem(503, "RESTORE_NOT_RECONCILED")
    _gate(db, "READY", ledger.created_at)
    return {
        "state": "READY",
        "checkpoint": ledger.created_at.isoformat(),
        "deletions": len(ledger.deletions),
    }
