from datetime import timedelta

from ..storage.db import execute, one
from ..storage.transactions import Problem, emit, now


def claim(c, worker, *, at=None, synthetic_only=False):
    at = at or now()
    while True:
        job = one(
            c,
            """SELECT r.request_id,r.deadline,l.attempt,p.bundle_id FROM analysis_requests r
         JOIN job_leases l USING(request_id) JOIN ku_pins p USING(request_id)
         WHERE (NOT :synthetic_only OR r.synthetic) AND r.deleted_at IS NULL AND r.expires_at>:at AND l.available_at<=:at
         AND (r.state='QUEUED' OR (r.state='RUNNING' AND l.lease_until<=:at))
         ORDER BY r.created_at,r.request_id LIMIT 1 FOR UPDATE OF r SKIP LOCKED""",
            at=at,
            synthetic_only=synthetic_only,
        )
        if not job:
            return None
        r = job.request_id
        if job.deadline <= at or job.attempt >= 3:
            execute(
                c,
                "UPDATE analysis_requests SET state='FAILED',reason_code='TIMEOUT' WHERE request_id=:r",
                r=r,
            )
            emit(c, r, "FAILED")
            continue
        execute(
            c,
            "UPDATE analysis_requests SET state='RUNNING',version=version+1 WHERE request_id=:r",
            r=r,
        )
        return one(
            c,
            """UPDATE job_leases SET generation=generation+1,attempt=attempt+1,
        worker_id=:w,lease_until=:end,heartbeat_at=:at WHERE request_id=:r
        RETURNING request_id,generation,worker_id,:b AS bundle_id""",
            w=worker,
            r=r,
            at=at,
            end=min(job.deadline, at + timedelta(seconds=30)),
            b=job.bundle_id,
        )


def check(c, job, at):
    pin = one(
        c,
        """SELECT r.deadline,b.calibration_version FROM analysis_requests r JOIN job_leases l USING(request_id)
    JOIN ku_pins p USING(request_id) JOIN model_bundles b USING(bundle_id)
    WHERE request_id=:r AND r.deleted_at IS NULL AND r.expires_at>:at AND r.deadline>:at
    AND state='RUNNING' AND generation=:g AND worker_id=:w AND lease_until>:at AND p.bundle_id=:b
    FOR UPDATE OF r,l""",
        r=job.request_id,
        at=at,
        g=job.generation,
        w=job.worker_id,
        b=job.bundle_id,
    )
    if not pin:
        raise Problem(409, "LEASE_LOST")
    return pin


def heartbeat(c, job, *, at=None):
    at = at or now()
    pin = check(c, job, at)
    execute(
        c,
        "UPDATE job_leases SET heartbeat_at=:at,lease_until=:end WHERE request_id=:r",
        at=at,
        end=min(pin.deadline, at + timedelta(seconds=30)),
        r=job.request_id,
    )


def complete(c, job, measurement, *, at=None, failure="INFERENCE_FAILED"):
    at = at or now()
    pin = check(c, job, at)
    r = job.request_id
    if measurement is not None:
        if measurement.get("score") is not None and (
            not pin.calibration_version or measurement.get("calibration") != pin.calibration_version
        ):
            raise Problem(409, "CALIBRATION")
        execute(
            c,
            """INSERT INTO p1_assessments(request_id,mode,status,strategy,score,target,calibration_version,reason,committed_at)
        VALUES(:r,:mode,:status,:strategy,:score,:target,:calibration,:reason,:at)""",
            r=r,
            at=at,
            **measurement,
        )
        state, reason = "COMPLETED", None
    else:
        state, reason = "FAILED", failure
    execute(
        c,
        "UPDATE analysis_requests SET state=:state,reason_code=:reason,version=version+1 WHERE request_id=:r",
        r=r,
        state=state,
        reason=reason,
    )
    emit(c, r, state)
