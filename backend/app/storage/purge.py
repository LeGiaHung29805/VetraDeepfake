"""Privacy operations. Object adapters must delete idempotently using opaque UUIDs."""

import base64
import hmac
import json
from datetime import datetime, timedelta
from uuid import UUID

from ..access import consent
from ..access.scope import owner
from ..feedback_review import cases as human_review
from .db import execute, one, rows
from .retention import policy
from .transactions import Problem, emit, lock, mac, now


def remove(c, a, r, key, *, at=None):
    at = at or now()
    ref = mac(r, a.test)
    actor = mac(a.id, a.test)
    secret = mac(key, a.test)
    lock(c, "delete:" + ref.hex())
    previous = one(c, """SELECT * FROM deletion_jobs WHERE request_ref=:ref""", ref=ref)
    if previous:
        if (
            previous.actor_key_mac != actor
            or previous.delete_key_mac != secret
            or previous.receipt_expires_at <= at
        ):
            raise Problem(404, "NOT_FOUND")
        return previous.receipt_id
    case = owner(c, a, r, at=at)
    return tombstone(c, case, ref, actor, secret, at)


def receipt(c, a, event, *, at=None):
    if a.realm != "USER" or "user" not in a.roles:
        raise Problem(403, "USER_REQUIRED")
    row = one(
        c,
        """SELECT j.*, r.state AS job_state FROM deletion_jobs j
           LEFT JOIN deletion_inventory i USING(deletion_id)
           LEFT JOIN analysis_requests r USING(request_id)
           WHERE j.receipt_id=:event AND j.actor_key_mac=:actor AND j.receipt_expires_at>:at""",
        event=event,
        actor=mac(a.id, a.test),
        at=at or now(),
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    state = "DELETION_PENDING"
    if row.state == "VERIFIED":
        state = "DELETION_DONE"
    elif row.state == "REQUESTED" and row.job_state == "CANCELLED":
        state = "CANCELLED"
    at = at or now()
    overdue = row.state != "VERIFIED" and row.deadline <= at
    return {
        "event_id": event,
        "status": row.state,
        "vee_state": state,
        "requested_at": row.requested_at,
        "deadline": row.deadline,
        "updated_at": row.updated_at,
        "receipt_expires_at": row.receipt_expires_at,
        "backup_expires_at": row.backup_expires_at,
        "attempts": row.attempts,
        "overdue": overdue,
        "next_attempt_at": row.next_attempt_at
        if row.state in ("REQUESTED", "PURGING", "RETRY_WAIT")
        else None,
        "online_verified_at": row.completed_at,
        "error_code": row.error_code or ("DEADLINE_EXCEEDED" if overdue else None),
    }


def receipts(c, a, *, limit=20, cursor=None):
    if a.realm != "USER" or "user" not in a.roles:
        raise Problem(403, "USER_REQUIRED")
    if not 1 <= limit <= 100:
        raise Problem(422, "LIMIT")
    at, before = now(), None
    scope = ["deletions", a.org, a.id, limit]
    if cursor:
        try:
            payload, signature = json.loads(base64.urlsafe_b64decode(cursor))
            if not hmac.compare_digest(mac([scope, payload], a.test).hex(), signature):
                raise ValueError
            at = datetime.fromisoformat(payload[0])
            before = (datetime.fromisoformat(payload[1]), UUID(payload[2]))
            if at.tzinfo is None or not 0 <= (now() - at).total_seconds() <= 600:
                raise ValueError
        except (ValueError, TypeError, IndexError):
            raise Problem(400, "CURSOR") from None
    records = rows(
        c,
        """SELECT receipt_id,requested_at FROM deletion_jobs
        WHERE actor_key_mac=:a AND receipt_expires_at>clock_timestamp() AND requested_at<=:at"""
        + (" AND (requested_at,receipt_id)<(:last,:id)" if before else "")
        + " ORDER BY requested_at DESC,receipt_id DESC LIMIT :n",
        a=mac(a.id, a.test),
        at=at,
        n=limit + 1,
        **({"last": before[0], "id": before[1]} if before else {}),
    )
    result = {"items": [receipt(c, a, row.receipt_id) for row in records[:limit]]}
    if len(records) > limit:
        last = records[limit - 1]
        payload = [at.isoformat(), last.requested_at.isoformat(), str(last.receipt_id)]
        result["next_cursor"] = base64.urlsafe_b64encode(
            json.dumps([payload, mac([scope, payload], a.test).hex()]).encode()
        ).decode()
    return result


def tombstone(c, case, ref, actor, secret, at):
    r = case.request_id
    execute(
        c,
        """UPDATE analysis_requests SET deleted_at=:at,version=version+1,
       state=CASE WHEN state IN ('RUNNING','QUEUED') THEN 'CANCELLED' ELSE state END WHERE request_id=:r""",
        r=r,
        at=at,
    )
    execute(
        c, "UPDATE job_leases SET generation=generation+1,lease_until=NULL WHERE request_id=:r", r=r
    )
    execute(c, "UPDATE verification_sessions SET state='EXPIRED' WHERE request_id=:r", r=r)
    consent.head(c, r)
    consent.cancel(c, r, "DELETED")
    consent.withdraw(c, r)
    execute(
        c,
        """INSERT INTO erased_intents VALUES(:actor,:key,:expiry) ON CONFLICT DO NOTHING""",
        actor=actor,
        key=case.idempotency_key,
        expiry=at + timedelta(days=7),
    )
    terms = policy(c, case.retention_policy_id)
    proof = one(
        c,
        "SELECT deletion_id,receipt_id FROM deletion_jobs WHERE request_ref=:ref",
        ref=ref,
    )
    if proof:
        # An isolated restore reuses the independent receipt; 202/old VERIFIED is
        # not proof that restored objects have been reconciled.
        execute(
            c,
            """UPDATE deletion_jobs SET state='REQUESTED',attempts=0,
            next_attempt_at=:at,updated_at=:at,completed_at=NULL,error_code=NULL WHERE deletion_id=:id""",
            at=at,
            id=proof.deletion_id,
        )
    else:
        proof = one(
            c,
            """INSERT INTO deletion_jobs(request_ref,actor_key_mac,delete_key_mac,requested_at,deadline,next_attempt_at,
        updated_at,receipt_expires_at,backup_expires_at)
       VALUES(:ref,:actor,:key,:at,:deadline,:at,:at,:receipt_expiry,:backup_expiry) RETURNING deletion_id,receipt_id""",
            ref=ref,
            actor=actor,
            key=secret,
            at=at,
            deadline=at + terms.deletion_ttl,
            receipt_expiry=at + terms.receipt_ttl,
            backup_expiry=at + terms.backup_ttl,
        )
    execute(
        c,
        "INSERT INTO deletion_inventory VALUES(:job,:r) ON CONFLICT DO NOTHING",
        job=proof.deletion_id,
        r=r,
    )
    emit(c, r, "ERASE", proof.deletion_id)
    return proof.receipt_id


def purge(database, r, delete_object, *, at=None):
    at = at or now()
    with database.begin() as c:
        job = one(
            c,
            """SELECT j.* FROM deletion_jobs j JOIN deletion_inventory i USING(deletion_id)
           JOIN analysis_requests r USING(request_id) WHERE request_id=:r AND r.deleted_at IS NOT NULL
           AND j.state NOT IN ('VERIFIED','BLOCKED') AND j.next_attempt_at<=:at FOR UPDATE OF j SKIP LOCKED""",
            r=r,
            at=at,
        )
        if not job:
            return False
        attempt = job.attempts + 1
        execute(
            c,
            """UPDATE deletion_jobs SET state='PURGING',attempts=:n,next_attempt_at=:retry,updated_at=:at WHERE deletion_id=:id""",
            n=attempt,
            retry=at + timedelta(minutes=5),
            id=job.deletion_id,
            at=at,
        )
        objects = rows(
            c,
            "SELECT object_ref FROM media_assets WHERE request_id=:r AND object_ref IS NOT NULL",
            r=r,
        )
    try:
        for item in objects:
            if hasattr(delete_object, "delete_for_request"):
                delete_object.delete_for_request(r, item.object_ref)
            else:
                delete_object(item.object_ref)
        if hasattr(delete_object, "purge_request"):
            delete_object.purge_request(r)
            if delete_object.remaining(r):
                raise OSError("OBJECTS_REMAIN")
    except OSError:
        with database.begin() as c:
            execute(
                c,
                """UPDATE deletion_jobs SET state=:state,error_code='OBJECT_UNAVAILABLE',next_attempt_at=:retry,updated_at=:at
            WHERE deletion_id=:id AND attempts=:n AND state='PURGING'""",
                id=job.deletion_id,
                n=attempt,
                state="BLOCKED" if attempt >= 5 else "RETRY_WAIT",
                retry=at + timedelta(seconds=2**attempt),
                at=at,
            )
        return False
    with database.begin() as c:
        if not one(
            c,
            "SELECT 1 FROM deletion_jobs WHERE deletion_id=:id AND attempts=:n AND state='PURGING' FOR UPDATE",
            id=job.deletion_id,
            n=attempt,
        ):
            return False
        execute(c, "DELETE FROM audit_and_orchestration_logs WHERE request_ref=:r", r=r)
        execute(c, "DELETE FROM outbox_events WHERE aggregate_id=:r", r=r)
        execute(
            c, "DELETE FROM analysis_requests WHERE request_id=:r AND deleted_at IS NOT NULL", r=r
        )
        execute(c, "DELETE FROM deletion_inventory WHERE deletion_id=:id", id=job.deletion_id)
        execute(
            c,
            "UPDATE deletion_jobs SET state='VERIFIED',completed_at=:at,updated_at=:at,error_code=NULL WHERE deletion_id=:id",
            id=job.deletion_id,
            at=at,
        )
    return True


def sweep(db, delete_object, at=None, *, test=None):
    if test is None:
        test = db.app.url.database == "vetra_test"
    at = at or now()
    with db.purge.begin() as c:
        expired = rows(
            c,
            """UPDATE media_assets SET purge_state='PURGING'
        WHERE expires_at<=:at AND object_ref IS NOT NULL RETURNING object_ref,request_id""",
            at=at,
        )
        execute(c, "DELETE FROM extracted_features WHERE expires_at<=:at", at=at)
        execute(
            c,
            """UPDATE fact_proposals SET state='EXPIRED' WHERE state='PENDING' AND request_id IN
         (SELECT request_id FROM verification_sessions WHERE expires_at<=:at)""",
            at=at,
        )
        execute(c, "UPDATE verification_sessions SET state='EXPIRED' WHERE expires_at<=:at", at=at)
        execute(c, "DELETE FROM auth_sessions WHERE expires_at<=:at", at=at)
        execute(c, "DELETE FROM auth_limits WHERE until_at<=:at", at=at)
        execute(c, "DELETE FROM audit_and_orchestration_logs WHERE expires_at<=:at", at=at)
        from ..monitoring.telemetry import optional

        for table in (
            "monitoring_events",
            "service_heartbeats",
            "knowledge_scan_jobs",
            "knowledge_release_builds",
            "knowledge_workflow_events",
            "investigation_snapshots",
        ):
            optional(
                c,
                lambda table=table: execute(c, f"DELETE FROM {table} WHERE expires_at<=:at", at=at),
            )
        execute(c, "DELETE FROM erased_intents WHERE expires_at<=:at", at=at)
        execute(
            c, "DELETE FROM idempotency_records WHERE request_id IS NULL AND expires_at<=:at", at=at
        )
    for record in expired:
        try:
            if hasattr(delete_object, "delete_for_request"):
                delete_object.delete_for_request(record.request_id, record.object_ref)
            else:
                delete_object(record.object_ref)
        except OSError:
            continue
        with db.purge.begin() as c:
            execute(
                c,
                "UPDATE media_assets SET object_ref=NULL,purge_state='PURGED' WHERE object_ref=:ref",
                ref=record.object_ref,
            )
    with db.app.begin() as c:
        for case in rows(
            c,
            """SELECT * FROM analysis_requests WHERE expires_at<=:at AND deleted_at IS NULL
                ORDER BY request_id FOR UPDATE SKIP LOCKED""",
            at=at,
        ):
            tombstone(
                c,
                case,
                mac(case.request_id, test),
                mac(case.owner_id, test),
                mac("expire", test),
                at,
            )
        for case in rows(
            c,
            """SELECT r.request_id FROM analysis_requests r WHERE r.deleted_at IS NULL
            AND EXISTS(SELECT FROM case_reviews cr WHERE cr.request_id=r.request_id
            AND cr.state IN ('PENDING','ASSIGNED')) ORDER BY r.request_id
            FOR UPDATE OF r SKIP LOCKED""",
        ):
            human_review.reconcile(
                c, case.request_id, human_review.locked_session(c, case.request_id)
            )
        jobs = rows(c, "SELECT request_id FROM deletion_inventory")
    for j in jobs:
        purge(db.purge, j.request_id, delete_object, at=at)
    blocked_orphans = False
    if hasattr(delete_object, "deleted_request_ids"):
        for request_id in delete_object.deleted_request_ids():
            try:
                delete_object.purge_request(request_id)
                if delete_object.remaining(request_id):
                    raise OSError("OBJECTS_REMAIN")
            except OSError:
                blocked_orphans = True
                with db.purge.begin() as c:
                    execute(
                        c,
                        """UPDATE deletion_jobs SET state='BLOCKED',error_code='OBJECTS_REMAIN',updated_at=:at
                        WHERE request_ref=:ref""",
                        at=at,
                        ref=mac(request_id, test),
                    )
            else:
                with db.purge.begin() as c:
                    execute(
                        c,
                        """UPDATE deletion_jobs SET state='VERIFIED',error_code=NULL,completed_at=:at,updated_at=:at
                        WHERE request_ref=:ref AND error_code='OBJECTS_REMAIN'
                        AND NOT EXISTS(SELECT 1 FROM deletion_inventory i WHERE i.deletion_id=deletion_jobs.deletion_id)""",
                        at=at,
                        ref=mac(request_id, test),
                    )
    with db.purge.begin() as c:
        execute(
            c,
            """DELETE FROM deletion_jobs WHERE state='VERIFIED'
            AND receipt_expires_at<=:at AND backup_expires_at<=:at
            AND NOT EXISTS(SELECT 1 FROM deletion_inventory i WHERE i.deletion_id=deletion_jobs.deletion_id)""",
            at=at,
        )
        marker_ttl = execute(c, "SELECT max(receipt_ttl) FROM retention_policies").scalar_one()
    if hasattr(delete_object, "prune_markers") and not blocked_orphans:
        delete_object.prune_markers(at - marker_ttl)


def restore_barrier(db, ledger, delete_object, *, test=None, backup_at=None):
    """Compatibility entry point; an unsigned set can no longer reopen a restore."""
    from .recovery import reconcile

    return reconcile(db, ledger, backup_at=backup_at or now(), objects=delete_object)
