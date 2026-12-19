"""Versioned fixture policy and immutable absolute deadlines. No personal-media admission."""

import hashlib
import json

from ..access.scope import owner
from .db import execute, one
from .transactions import Problem, mac


def policy(c, policy_id=None):
    row = one(
        c,
        """SELECT p.* FROM retention_policies p
        WHERE p.retention_policy_id=coalesce(:id,
        (SELECT retention_policy_id FROM retention_policy_heads WHERE environment='fixture'))""",
        id=policy_id,
    )
    if not row or not row.synthetic_only:
        raise Problem(503, "POLICY_UNAVAILABLE")
    return row


def notice(c):
    return describe(policy(c))


def describe(row):
    result = {
        "policy_id": row.retention_policy_id,
        "notice_version": row.notice_version,
        "synthetic_only": row.synthetic_only,
        "starts_at": "ACCEPTANCE",
        "session_starts_at": "SESSION_START",
    }
    result.update(
        {
            name + "_s": int(row[name].total_seconds())
            for name in (
                "media_ttl",
                "session_ttl",
                "case_ttl",
                "deletion_ttl",
                "backup_ttl",
                "receipt_ttl",
            )
        }
    )
    result["policy_version"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return result


def require_notice(c, request, actor):
    current = notice(c)
    supplied = (request.headers.get("retention-policy"), request.headers.get("retention-notice"))
    if supplied == (None, None) and not request.url.path.startswith("/web/"):
        # Frozen bearer clients retain fixture-only behavior. No real media is enabled.
        return
    if None in supplied:
        raise Problem(409, "RETENTION_NOTICE_REQUIRED")
    if supplied != (current["policy_version"], current["notice_version"]):
        previous = one(
            c,
            """SELECT r.retention_snapshot FROM idempotency_records i
            JOIN analysis_requests r USING(request_id) WHERE i.actor_id=:a AND i.realm='USER'
            AND i.method='POST' AND i.resource_key='analyze' AND i.key_digest=:key
            AND r.org_id=:org AND r.owner_id=:a AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp()""",
            a=actor.id,
            org=actor.org,
            key=mac(request.headers["idempotency-key"], actor.test),
        )
        if (
            previous
            and previous.retention_snapshot
            and supplied
            == (
                previous.retention_snapshot["policy_version"],
                previous.retention_snapshot["notice_version"],
            )
        ):
            return describe(policy(c, previous.retention_snapshot["policy_id"]))
        raise Problem(409, "RETENTION_POLICY_CHANGED")
    return current


def snapshot(row, accepted_at, expires_at):
    data = describe(row)
    return {
        "policy_id": data["policy_id"],
        "policy_version": data["policy_version"],
        "notice_version": data["notice_version"],
        "accepted_at": accepted_at.isoformat(),
        "media_expires_at": min(accepted_at + row.media_ttl, expires_at).isoformat(),
        "session_ttl_s": int(row.session_ttl.total_seconds()),
        "case_expires_at": expires_at.isoformat(),
    }


def case_retention(c, actor, request_id):
    case = owner(c, actor, request_id, write=False)
    data = case.retention_snapshot or snapshot(
        policy(c, case.retention_policy_id), case.created_at, case.expires_at
    )
    available = one(
        c,
        """SELECT 1 FROM media_assets WHERE request_id=:r
        AND purge_state='LIVE' AND expires_at>clock_timestamp() LIMIT 1""",
        r=request_id,
    )
    session = one(
        c, "SELECT expires_at FROM verification_sessions WHERE request_id=:r", r=request_id
    )
    return {
        **data,
        "media_available": bool(available),
        "session_expires_at": session.expires_at if session else None,
    }


def backfill(database, *, batch_size=100, stop_after=None):
    """Restartable short transactions. Invalid legacy ownership blocks the migration."""
    if not 1 <= batch_size <= 1000:
        raise ValueError("batch_size must be 1..1000")
    total, batches = 0, 0
    policies = {}
    while True:
        with database.begin() as c:
            records = (
                execute(
                    c,
                    """SELECT r.*,p.principal_id AS valid_owner FROM analysis_requests r
              LEFT JOIN principals p ON p.principal_id=r.owner_id AND p.org_id=r.org_id AND p.realm='USER'
              WHERE r.retention_snapshot IS NULL ORDER BY r.request_id LIMIT :n FOR UPDATE OF r SKIP LOCKED""",
                    n=batch_size,
                )
                .mappings()
                .all()
            )
            if any(case.valid_owner is None for case in records):
                raise Problem(503, "OWNER_BACKFILL_REQUIRED")
            for case in records:
                if case.retention_policy_id not in policies:
                    policies[case.retention_policy_id] = policy(c, case.retention_policy_id)
                data = snapshot(
                    policies[case.retention_policy_id], case.created_at, case.expires_at
                )
                execute(
                    c,
                    "UPDATE analysis_requests SET retention_snapshot=CAST(:data AS jsonb) WHERE request_id=:r",
                    data=json.dumps(data),
                    r=case.request_id,
                )
        total += len(records)
        batches += 1
        if not records or stop_after is not None and batches >= stop_after:
            return total
