"""Generation-bound US3 worker. Explicit TEST_ONLY ingress; real admission stays closed."""

import json
import time
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from ..inference import registry
from ..inference.execution import Output, Task
from ..inference.result import Context, compose, resolve_evidence
from ..inference.workspace import Scratch, reap, slot
from ..monitoring.telemetry import worker_scope
from ..storage.db import execute, one
from ..storage.transactions import Problem, now
from .leases import check, claim, complete, heartbeat, unsuccessful


@dataclass(frozen=True)
class Source:
    path: Path
    duration_ms: int


def binding(bundle):
    """A constant verifier only after files/approval were verified outside row locks."""

    def verify(c, bundle_id):
        if bundle_id != bundle.manifest.identity.bundle_id:
            raise Problem(503, "BUNDLE_HASH_MISMATCH")
        return bundle

    return verify


def commit(c, job, context, bundle, channels, *, evidence_ids=(), metrics=None, at=None):
    at = at or now()
    context = Context.model_validate(context)
    with c.begin_nested():
        check(c, job, at, verify_bundle=binding(bundle))
        row = one(
            c,
            "SELECT source_sha256,expires_at,synthetic FROM analysis_requests WHERE request_id=:r",
            r=job.request_id,
        )
        if (
            context.request_id != job.request_id
            or context.source_sha256 != row.source_sha256.hex()
            or context.expires_at != row.expires_at
            or context.synthetic != row.synthetic
            or context.bundle_id != job.bundle_id
            or context.manifest_hash != job.bundle_manifest_hash.hex()
            or context.environment != job.environment
        ):
            raise Problem(422, "INFERENCE_CONTEXT_MISMATCH")
        references = resolve_evidence(c, context, evidence_ids, at=at)
        measurement = compose(context, bundle, channels, evidence=references, at=at)
        for prediction in measurement.prediction_rows():
            execute(
                c,
                """INSERT INTO model_predictions(request_id,branch,model_version,channel,
                logit,quality,status,reason,calibrated_score,calibration_version,latency_ms,inference_generation)
                VALUES(:r,:branch,:model_version,:channel,:logit,:quality,:status,:reason,
                :calibrated_score,:calibration_version,:latency_ms,:generation)""",
                r=job.request_id,
                generation=job.generation,
                **prediction,
            )
        complete(
            c, job, measurement.p1_row(), at=at, verify_bundle=binding(bundle), metrics=metrics
        )
        ram = (metrics or {}).get("ram_peak_bytes")
        execute(
            c,
            """INSERT INTO inference_results(request_id,bundle_id,manifest_hash,source_sha256,
            environment,synthetic,duration_ms,generation,technical,missing_reasons,evidence_ids,
            ram_peak_bytes,memory_kind,committed_at,expires_at,device,dtype,above_threshold)
            VALUES(:r,:b,:hash,:sha,:env,:syn,:duration,:generation,CAST(:technical AS jsonb),
            CAST(:missing AS jsonb),:evidence,:ram,:kind,:at,:expiry,:device,:dtype,:side)""",
            r=job.request_id,
            b=job.bundle_id,
            hash=job.bundle_manifest_hash,
            sha=bytes.fromhex(context.source_sha256),
            env=context.environment,
            syn=context.synthetic,
            duration=context.duration_ms,
            generation=job.generation,
            technical=json.dumps(measurement.technical.wire(), allow_nan=False),
            missing=json.dumps(dict(measurement.missing_reasons), allow_nan=False),
            evidence=list(measurement.evidence_ids),
            ram=ram,
            kind="JOB_COMMIT" if ram else "NOT_MEASURED",
            at=at,
            expiry=context.expires_at,
            device=(metrics or {}).get("device"),
            dtype=(metrics or {}).get("dtype"),
            side=measurement.above_threshold,
        )
    return measurement


def _compute(worker, config, executor, job, context, bundle, media, deadline, metrics):
    scratch = Scratch(config, job)
    handle = None
    try:
        started = last_beat = time.monotonic()
        handle = executor.start(Task(context, bundle, config, Path(media.path), scratch.path))
        while True:
            if now() >= deadline or time.monotonic() - started >= config.job_timeout_s:
                raise Problem(503, "TIMEOUT")
            scratch.check()
            if time.monotonic() - last_beat >= job.heartbeat_seconds:
                with worker.connect() as c:
                    fresh = registry.resolve(c, config, job.bundle_id)
                with worker.begin() as c:
                    heartbeat(c, job, verify_bundle=binding(fresh))
                last_beat = time.monotonic()
            result = handle.poll()
            if result is not None:
                return Output.model_validate(result)
            time.sleep(0.025)
    finally:
        if handle is not None:
            try:
                metrics.update(handle.metrics())
            finally:
                handle.close()
        try:
            scratch.remove()
        except (OSError, Problem):
            raise Problem(503, "INFERENCE_CLEANUP_FAILED") from None


def _failed(worker, job, code, deadline, metrics):
    if code == "INFERENCE_TIMEOUT" or deadline is not None and now() >= deadline:
        code = "TIMEOUT"
    if code == "LEASE_LOST":
        return
    try:
        with worker.begin() as c:
            unsuccessful(
                c,
                job,
                code,
                retry=code in {"SOURCE_UNAVAILABLE", "INFERENCE_TRANSIENT"},
                metrics=metrics,
            )
    except Problem as stale:
        if stale.code != "LEASE_LOST":
            raise


def run_once(worker, config, *, source=None, executor=None, test=False):
    if source is None or executor is None:
        raise Problem(503, "INFERENCE_RUNTIME_UNAVAILABLE")
    if (
        test is not True
        or worker.url.database != "vetra_test"
        or worker.url.username != "vetra_test_worker"
        or config.environment != "inference-test"
        or not config.synthetic
    ):
        raise Problem(503, "REAL_INFERENCE_BLOCKED")
    executor.check(config)
    with worker_scope(config.workers), slot(config) as acquired:
        if not acquired:
            return False
        reap(worker, config)
        verifier = lambda c, b: registry.resolve(c, config, b)
        with worker.begin() as c:
            job = claim(c, uuid4().hex, environment=config.environment, verify_bundle=verifier)
        if not job:
            return False
        metrics, deadline = {}, None
        try:
            with worker.connect() as c:
                bundle = verifier(c, job.bundle_id)
                row = one(
                    c,
                    """SELECT source_sha256,expires_at,deadline FROM analysis_requests
                    WHERE request_id=:r AND deleted_at IS NULL""",
                    r=job.request_id,
                )
            if not row:
                raise Problem(409, "LEASE_LOST")
            deadline = row.deadline
            try:
                media = source(job.request_id, row.source_sha256)
            except (OSError, TimeoutError):
                raise Problem(503, "SOURCE_UNAVAILABLE") from None
            if not isinstance(media, Source):
                raise Problem(422, "INFERENCE_SOURCE_INVALID")
            context = Context(
                request_id=job.request_id,
                source_sha256=row.source_sha256.hex(),
                duration_ms=media.duration_ms,
                synthetic=job.synthetic,
                bundle_id=job.bundle_id,
                manifest_hash=job.bundle_manifest_hash.hex(),
                environment=job.environment,
                expires_at=row.expires_at,
            )
            with worker.begin() as c:
                heartbeat(c, job, verify_bundle=binding(bundle))
            result = _compute(
                worker, config, executor, job, context, bundle, media, deadline, metrics
            )
            with worker.connect() as c:
                fresh = verifier(c, job.bundle_id)
            with worker.begin() as c:
                commit(
                    c,
                    job,
                    context,
                    fresh,
                    result.channels,
                    evidence_ids=result.evidence_ids,
                    metrics=metrics,
                )
            return True
        except Problem as error:
            _failed(worker, job, error.code, deadline, metrics)
            return True
        except (ValueError, TypeError):
            _failed(worker, job, "INFERENCE_OUTPUT_INVALID", deadline, metrics)
            return True
        except OSError:
            _failed(worker, job, "INFERENCE_WORKSPACE_UNAVAILABLE", deadline, metrics)
            return True
