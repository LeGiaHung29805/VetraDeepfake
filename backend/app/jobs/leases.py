from datetime import timedelta

from ..monitoring import telemetry
from ..storage.db import execute, one
from ..storage.transactions import Problem, emit, now


def claim(c, worker, *, at=None, synthetic_only=True, environment="fixture", verify_bundle=None):
    at = at or now()
    if environment not in ("fixture", "inference-test", "research"):
        raise Problem(503, "INFERENCE_ENVIRONMENT_INVALID")
    if environment != "fixture" and verify_bundle is None:
        raise Problem(503, "INFERENCE_BUNDLE_CHECK_REQUIRED")
    if not one(c, "SELECT 1 FROM recovery_state WHERE singleton AND state='READY'"):
        return None
    query = """SELECT r.request_id,r.deadline,l.attempt,l.attempt_limit,l.lease_seconds,l.heartbeat_seconds,p.bundle_id,p.environment,
         p.bundle_manifest_hash,r.synthetic FROM analysis_requests r
         JOIN job_leases l USING(request_id) JOIN ku_pins p USING(request_id)
         JOIN model_bundles b ON b.bundle_id=p.bundle_id AND b.manifest_hash=p.bundle_manifest_hash
         WHERE r.synthetic=:synthetic_only AND b.synthetic=r.synthetic AND p.environment=:env
         AND r.deleted_at IS NULL AND r.expires_at>:at AND l.available_at<=:at
         AND (CAST(:id AS uuid) IS NULL OR r.request_id=:id)
         AND (r.state='QUEUED' OR (r.state='RUNNING' AND l.lease_until<=:at))
         ORDER BY r.created_at,r.request_id LIMIT 1"""
    # Bound verification/row locks per poll even when a whole bundle is withdrawn.
    for _ in range(32):
        candidate = one(c, query, at=at, env=environment, synthetic_only=synthetic_only, id=None)
        if not candidate:
            return None
        unavailable = False
        # File integrity checks happen before acquiring the case row lock.
        if (
            verify_bundle
            and candidate.deadline > at
            and candidate.attempt < candidate.attempt_limit
        ):
            try:
                verify_bundle(c, candidate.bundle_id)
            except Problem:
                unavailable = True
        job = one(
            c,
            query + " FOR UPDATE OF r SKIP LOCKED",
            at=at,
            env=environment,
            synthetic_only=synthetic_only,
            id=candidate.request_id,
        )
        if not job:
            # Another worker won this candidate; retry on the next bounded poll.
            return None
        r = job.request_id
        if job.deadline <= at or job.attempt >= job.attempt_limit or unavailable:
            execute(
                c,
                "UPDATE analysis_requests SET state='FAILED',reason_code=:reason WHERE request_id=:r",
                r=r,
                reason="BUNDLE_UNAVAILABLE" if unavailable else "TIMEOUT",
            )
            emit(c, r, "FAILED")
            continue
        execute(
            c,
            "UPDATE analysis_requests SET state='RUNNING',version=version+1 WHERE request_id=:r",
            r=r,
        )
        lease = one(
            c,
            """UPDATE job_leases SET generation=generation+1,attempt=attempt+1,
            worker_id=:w,lease_until=:end,heartbeat_at=:at WHERE request_id=:r
            RETURNING request_id,generation,worker_id,:b AS bundle_id,:env AS environment,
            :hash AS bundle_manifest_hash,:syn AS synthetic,:lease AS lease_seconds,:heartbeat AS heartbeat_seconds""",
            w=worker,
            r=r,
            at=at,
            end=min(job.deadline, at + timedelta(seconds=job.lease_seconds)),
            b=job.bundle_id,
            env=job.environment,
            hash=job.bundle_manifest_hash,
            syn=job.synthetic,
            lease=job.lease_seconds,
            heartbeat=job.heartbeat_seconds,
        )
        telemetry.optional(
            c,
            lambda r=r: execute(
                c,
                "UPDATE job_leases SET started_at=:at,first_started_at=coalesce(first_started_at,:at) WHERE request_id=:r",
                r=r,
                at=at,
            ),
        )
        if job.attempt:
            telemetry.optional(c, lambda r=r: telemetry.case_event(c, r, "RETRY", at=at))
        telemetry.optional(c, lambda r=r: telemetry.case_event(c, r, "START", at=at))
        return lease


def check(c, job, at, verify_bundle=None):
    if not one(c, "SELECT 1 FROM recovery_state WHERE singleton AND state='READY'"):
        raise Problem(503, "RECOVERY_PENDING")
    if job.environment != "fixture":
        if verify_bundle is None:
            raise Problem(503, "INFERENCE_BUNDLE_CHECK_REQUIRED")
        verify_bundle(c, job.bundle_id)
    pin = one(
        c,
        """SELECT r.deadline,b.calibration_version,l.lease_seconds FROM analysis_requests r JOIN job_leases l USING(request_id)
    JOIN ku_pins p USING(request_id) JOIN model_bundles b USING(bundle_id)
    WHERE request_id=:r AND r.deleted_at IS NULL AND r.expires_at>:at AND r.deadline>:at
    AND state='RUNNING' AND generation=:g AND worker_id=:w AND lease_until>:at AND p.bundle_id=:b
    AND p.environment=:env AND p.bundle_manifest_hash=:hash AND b.manifest_hash=:hash AND r.synthetic=:syn AND b.synthetic=:syn
    FOR UPDATE OF r,l""",
        r=job.request_id,
        at=at,
        g=job.generation,
        w=job.worker_id,
        b=job.bundle_id,
        env=job.environment,
        hash=job.bundle_manifest_hash,
        syn=job.synthetic,
    )
    if not pin:
        raise Problem(409, "LEASE_LOST")
    return pin


def heartbeat(c, job, *, at=None, verify_bundle=None):
    at = at or now()
    pin = check(c, job, at, verify_bundle)
    execute(
        c,
        "UPDATE job_leases SET heartbeat_at=:at,lease_until=:end WHERE request_id=:r",
        at=at,
        end=min(pin.deadline, at + timedelta(seconds=pin.lease_seconds)),
        r=job.request_id,
    )


def complete(
    c, job, measurement, *, at=None, failure="INFERENCE_FAILED", verify_bundle=None, metrics=None
):
    at = at or now()
    pin = check(c, job, at, verify_bundle)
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
        if measurement["mode"] in ("B1", "B2", "B3") or (
            job.environment != "fixture" and measurement["mode"] == "NONE"
        ):

            def channels():
                for channel, usable in [
                    ("visual", measurement["mode"] in ("B1", "B3")),
                    ("audio", measurement["mode"] in ("B2", "B3")),
                ]:
                    execute(
                        c,
                        "INSERT INTO monitoring_channels VALUES(:r,:ch,:usable) ON CONFLICT DO NOTHING",
                        r=r,
                        ch=channel,
                        usable=usable,
                    )

            telemetry.optional(c, channels)
    else:
        state, reason = "FAILED", failure
    execute(
        c,
        "UPDATE analysis_requests SET state=:state,reason_code=:reason,version=version+1 WHERE request_id=:r",
        r=r,
        state=state,
        reason=reason,
    )
    emit(c, r, state, resources=metrics)


def unsuccessful(c, job, code, *, retry=False, at=None, metrics=None):
    """No P1 is written; even a withdrawn bundle must be allowed to fail safely."""
    at = at or now()
    if code == "TIMEOUT":
        if not one(c, "SELECT 1 FROM recovery_state WHERE singleton AND state='READY'"):
            raise Problem(503, "RECOVERY_PENDING")
        owned = one(
            c,
            """SELECT 1 FROM analysis_requests r JOIN job_leases l USING(request_id)
            JOIN ku_pins p USING(request_id) WHERE request_id=:r AND r.deleted_at IS NULL
            AND r.expires_at>:at AND r.state='RUNNING' AND l.generation=:g AND l.worker_id=:w
            AND p.bundle_id=:b AND p.bundle_manifest_hash=:h AND p.environment=:env
            AND (l.lease_until>:at OR r.deadline<=:at) FOR UPDATE OF r,l""",
            r=job.request_id,
            g=job.generation,
            w=job.worker_id,
            b=job.bundle_id,
            h=job.bundle_manifest_hash,
            env=job.environment,
            at=at,
        )
        if not owned:
            raise Problem(409, "LEASE_LOST")
        retry = False
    else:
        check(c, job, at, verify_bundle=lambda c, b: None)
    row = one(
        c, "SELECT attempt,attempt_limit FROM job_leases WHERE request_id=:r", r=job.request_id
    )
    case = one(c, "SELECT deadline FROM analysis_requests WHERE request_id=:r", r=job.request_id)
    available = at + timedelta(seconds=2**row.attempt)
    retry = retry and row.attempt < row.attempt_limit and available < case.deadline
    execute(
        c,
        """UPDATE analysis_requests SET state=:state,reason_code=:reason,version=version+1
                  WHERE request_id=:r""",
        r=job.request_id,
        state="QUEUED" if retry else "FAILED",
        reason=None if retry else code,
    )
    execute(
        c,
        """UPDATE job_leases SET generation=generation+1,worker_id=NULL,lease_until=NULL,
                  available_at=:available WHERE request_id=:r""",
        r=job.request_id,
        available=available,
    )
    emit(c, job.request_id, "RETRY_SCHEDULED" if retry else "FAILED", resources=metrics)
    return retry
