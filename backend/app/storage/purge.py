"""Privacy operations. Object adapters must delete idempotently using opaque UUIDs."""

from datetime import timedelta

from ..access import consent
from ..access.scope import owner
from ..feedback_review import cases as human_review
from .db import execute, one, rows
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
            or previous.requested_at + timedelta(days=7) <= at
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
        """SELECT j.state, r.state AS job_state FROM deletion_jobs j
           LEFT JOIN deletion_inventory i USING(deletion_id)
           LEFT JOIN analysis_requests r USING(request_id)
           WHERE j.receipt_id=:event AND j.actor_key_mac=:actor AND j.requested_at>:cutoff""",
        event=event,
        actor=mac(a.id, a.test),
        cutoff=(at or now()) - timedelta(days=7),
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    state = "DELETION_PENDING"
    if row.state == "VERIFIED":
        state = "DELETION_DONE"
    elif row.state == "REQUESTED" and row.job_state == "CANCELLED":
        state = "CANCELLED"
    return {"event_id": event, "status": row.state, "vee_state": state}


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
    proof = one(
        c,
        """INSERT INTO deletion_jobs(request_ref,actor_key_mac,delete_key_mac,requested_at,deadline,next_attempt_at)
       VALUES(:ref,:actor,:key,:at,:deadline,:at) RETURNING deletion_id,receipt_id""",
        ref=ref,
        actor=actor,
        key=secret,
        at=at,
        deadline=at + timedelta(hours=1),
    )
    execute(c, "INSERT INTO deletion_inventory VALUES(:job,:r)", job=proof.deletion_id, r=r)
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
            """UPDATE deletion_jobs SET state='PURGING',attempts=:n,next_attempt_at=:retry WHERE deletion_id=:id""",
            n=attempt,
            retry=at + timedelta(minutes=5),
            id=job.deletion_id,
        )
        objects = rows(
            c,
            "SELECT object_ref FROM media_assets WHERE request_id=:r AND object_ref IS NOT NULL",
            r=r,
        )
    try:
        for item in objects:
            delete_object(item.object_ref)
    except OSError:
        with database.begin() as c:
            execute(
                c,
                """UPDATE deletion_jobs SET state=:state,error_code='OBJECT_UNAVAILABLE',next_attempt_at=:retry
            WHERE deletion_id=:id AND attempts=:n AND state='PURGING'""",
                id=job.deletion_id,
                n=attempt,
                state="BLOCKED" if attempt >= 5 else "RETRY_WAIT",
                retry=at + timedelta(seconds=2**attempt),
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
            "UPDATE deletion_jobs SET state='VERIFIED',completed_at=:at,error_code=NULL WHERE deletion_id=:id",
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
        delete_object(record.object_ref)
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


def restore_barrier(db, erased_refs, delete_object, *, test=None):
    """Run offline with a trusted deletion ledger newer than the backup."""
    if test is None:
        test = db.app.url.database == "vetra_test"
    if erased_refs is None:
        raise Problem(503, "LEDGER_REQUIRED")
    with db.app.begin() as c:
        for case in rows(
            c,
            "SELECT * FROM analysis_requests WHERE deleted_at IS NULL ORDER BY request_id FOR UPDATE",
        ):
            ref = mac(case.request_id, test)
            if ref in erased_refs:
                tombstone(c, case, ref, mac(case.owner_id, test), mac("restore", test), now())
    sweep(db, delete_object, test=test)
    with db.app.begin() as c:
        if one(c, "SELECT 1 FROM deletion_inventory LIMIT 1"):
            raise Problem(503, "PURGE_PENDING")
