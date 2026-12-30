"""Run native decoding on allowlisted examples. Scores are illustrative only."""

import logging
import os
import subprocess
import time
from contextlib import asynccontextmanager
from threading import Event, Thread
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError

from ..analysis.service import sample, verify
from ..content_events.fixtures import evidence
from ..monitoring import telemetry
from ..storage.db import one
from ..storage.purge import sweep
from ..storage.transactions import Problem
from .leases import claim, complete


def fixture_decode_threads(workers):
    """Bound the fixture decoder per worker, leaving room for the API and DB."""
    cores = getattr(os, "process_cpu_count", os.cpu_count)() or 1
    return max(1, min(3, cores // (2 * max(1, workers))))


def measure(digest, worker_count=1):
    path = sample(digest)
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-protocol_whitelist",
            "file",
            "-threads",
            str(fixture_decode_threads(worker_count)),
            "-i",
            str(path),
            "-f",
            "null",
            "-",
        ],
        timeout=10,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    if path.name == "08.mp4":
        return {
            "mode": "NONE",
            "status": "ABSTAIN",
            "strategy": None,
            "score": None,
            "target": None,
            "calibration": None,
            "reason": "MISSING_CHANNEL",
        }
    return {
        "mode": "B3",
        "status": "OK",
        "strategy": "M3",
        "score": {"01": 0.79, "02": 0.96, "03": 0.08, "10": 0.67, "14": 0.62}[path.name[:2]],
        "target": "OR",
        "calibration": "c1",
        "reason": None,
    }


def run_once(worker, *, worker_count=1):
    with telemetry.worker_scope(worker_count):
        return _run_once(worker, worker_count)


def run_inference_once(worker, config, *, source=None, executor=None, test=False):
    """Private US3 path. HTTP fixture admission never selects a model runtime."""
    from .inference_worker import run_once as inference_once

    return inference_once(worker, config, source=source, executor=executor, test=test)


def _run_once(worker, worker_count):
    with worker.begin() as c:
        job = claim(c, uuid4().hex, synthetic_only=True)
        if not job:
            return False
    failure = "INFERENCE_FAILED"
    try:
        with worker.begin() as c:
            verify(c, job.bundle_id)
            row = one(
                c,
                "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r AND synthetic AND deleted_at IS NULL",
                r=job.request_id,
            )
        if not row:
            return True
        result = measure(row.source_sha256, worker_count)
    except subprocess.CalledProcessError:
        result, failure = None, "DECODE_FAILED"
    except (Problem, OSError, subprocess.SubprocessError):
        result = None
    try:
        with worker.begin() as c:
            complete(c, job, result, failure=failure)
            if result is not None:
                evidence(c, job.request_id, row.source_sha256)
    except Problem as e:
        if e.code != "LEASE_LOST":
            raise
    return True


def reject_unknown_object(_):
    raise OSError("No object store configured")


def lifespan_for(db, *, runtime=None):
    from ..analysis.runtime import Runtime

    runtime = runtime or Runtime.from_env()
    stop = Event()

    def loop(index, instance):
        from ..knowledge_sources.scanner import run_once as scan_once

        due = 0
        heartbeat_due = 0
        while not stop.is_set():
            try:
                with db.app.connect() as connection:
                    if not one(
                        connection, "SELECT 1 FROM recovery_state WHERE singleton AND state='READY'"
                    ):
                        stop.wait(0.5)
                        continue
                if time.monotonic() >= heartbeat_due:
                    telemetry.tick(
                        db.app,
                        workers=runtime.workers,
                        worker_instance=instance,
                        include_api=index == 0,
                    )
                    heartbeat_due = time.monotonic() + 10
                if index == 0 and time.monotonic() >= due:
                    due = time.monotonic() + 60
                    sweep(db, reject_unknown_object)
                analysis_work = runtime.mode == "fixture" and run_once(
                    db.worker, worker_count=runtime.workers
                )
                scan_work = index == 0 and scan_once(db.worker)
                if not analysis_work and not scan_work:
                    stop.wait(0.5)
            except (SQLAlchemyError, Problem, OSError):
                logging.getLogger(__name__).warning("Worker temporarily unavailable")
                stop.wait(2)

    @asynccontextmanager
    async def lifespan(app):
        threads = [
            Thread(target=loop, args=(index, uuid4()), daemon=True)
            for index in range(runtime.workers)
        ]
        for thread in threads:
            thread.start()
        try:
            yield
        finally:
            stop.set()
            for thread in threads:
                thread.join(15)

    return lifespan
