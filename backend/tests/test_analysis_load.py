"""A20: isolated PostgreSQL schemas, native fixture decoding, identical 1/2/4 load.

This measures pipeline mechanics only. 010 and an approved real bundle are BLOCKED.
Budget and arrival schedule are declared before measurement, never inferred from pytest.
"""

import hashlib
import json
import platform
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event

from backend.app.analysis.runtime import Runtime
from backend.app.jobs.runner import run_once
from backend.app.main import create_app
from backend.app.monitoring import overview, telemetry
from backend.app.monitoring.models import OpsFilters
from backend.app.storage.db import one

from .conftest import person
from .test_analysis_lifecycle import SAMPLES, W, upload
from .test_identity_consent import signup

ROOT = Path(__file__).parents[2]
BUDGET_MS = 60000
ARRIVAL_INTERVAL_S = 0.05
REPETITIONS = 2


def configured(env, tmp_path, **kwargs):
    return TestClient(
        create_app(env.app, test=True, analysis_runtime=Runtime(probe_root=tmp_path, **kwargs)),
        base_url="https://testserver",
    )


@pytest.mark.parametrize("workers", [1, 2, 4])
def test_a20_identical_native_fixture_load(env, tmp_path, workers):
    web = configured(env, tmp_path, workers=workers)
    user = signup(web, "load-" + str(workers))
    assert web.get(W + "/ready").status_code == 200  # Exclude cold readiness from steady load.
    manifest = ROOT / "backend/app/analysis/fixtures.json"
    clips = json.loads(manifest.read_text(encoding="utf-8"))["clips"]
    corpus = [item["file"] for item in clips.values()] * REPETITIONS
    notice = web.get(W + "/retention").json()
    headers = {
        "Origin": "https://testserver",
        "X-CSRF-Token": user["csrf_token"],
        "Retention-Policy": notice["policy_version"],
        "Retention-Notice": notice["notice_version"],
    }
    stop = Event()

    def work():
        while not stop.is_set():
            if not run_once(env.worker, worker_count=workers):
                stop.wait(0.02)

    def send(name):
        return web.post(
            W + "/analyze",
            files={"media": (name, (SAMPLES / name).read_bytes(), "application/octet-stream")},
            headers=headers | {"Idempotency-Key": uuid4().hex},
        )

    started = time.monotonic()
    with (
        ThreadPoolExecutor(max_workers=workers) as pool,
        ThreadPoolExecutor(max_workers=len(corpus)) as arrivals,
    ):
        tasks = [pool.submit(work) for _ in range(workers)]
        futures = []
        try:
            for index, name in enumerate(corpus):
                remaining = started + index * ARRIVAL_INTERVAL_S - time.monotonic()
                if remaining > 0:
                    time.sleep(remaining)
                futures.append(arrivals.submit(send, name))
            responses = [future.result(timeout=30) for future in futures]
            assert all(r.status_code == 202 for r in responses), [r.status_code for r in responses]
            deadline = started + BUDGET_MS / 1000
            while True:
                with env.app.connect() as c:
                    pending = c.exec_driver_sql(
                        "SELECT count(*) FROM analysis_requests WHERE state IN ('QUEUED','RUNNING')"
                    ).scalar_one()
                if not pending or time.monotonic() >= deadline:
                    break
                time.sleep(0.05)
        finally:
            stop.set()
        for task in tasks:
            task.result(timeout=15)  # Worker exceptions fail the measurement.
    with env.migrate.begin() as c:
        actor = person(c, "operator")
        pin = one(
            c,
            "SELECT manifest_hash,pipeline_id FROM model_bundles WHERE bundle_id=:b",
            b=env.bundle,
        )
    for _ in range(workers):
        telemetry.tick(env.app, workers=workers, worker_instance=uuid4())
    with env.app.begin() as c:
        data = overview.overview(c, actor, OpsFilters(synthetic=True, workers=workers))
    n = len(corpus)
    report = {
        "status": "MEASURED_SYNTHETIC",
        "real_inference": "BLOCKED_010_T005_AND_APPROVED_BUNDLE",
        "workers": workers,
        "device": "cpu",
        "os": platform.system(),
        "source": "allowlisted-fixture-native-decode",
        "pipeline_id": pin.pipeline_id,
        "bundle_manifest_sha256": pin.manifest_hash.hex(),
        "fixtures_manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
        "workload": {
            "samples": n,
            "repetitions": REPETITIONS,
            "arrival_interval_ms": ARRIVAL_INTERVAL_S * 1000,
            "queue_capacity": 16,
            "cold_readiness_excluded": True,
        },
        "budget": {
            "p95_total_ms": BUDGET_MS,
            "declared_before_run": True,
            "scope": "local fixture pipeline; not a production SLO",
        },
        "http": {
            "accepted": sum(r.status_code == 202 for r in responses),
            "rejected_429": sum(r.status_code == 429 for r in responses),
            "unavailable_503": sum(r.status_code == 503 for r in responses),
        },
        "resource_scope": "API and worker share one process; process high-water RSS only. ffmpeg child RSS and GPU not measured.",
        "observation": data.model_dump(mode="json", by_alias=True),
    }
    target = ROOT / f"artifacts/001-load-{workers}.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    assert data.counts["accepted"] == data.counts["completed"] == n
    assert data.counts["error_events"] == data.counts["timeout_events"] == 0
    assert len(data.groups) == 1 and data.groups[0].workers == workers
    for phase in data.latency.values():
        assert phase.n == n and phase.missing == 0
    assert data.latency["total"].p95_ms <= BUDGET_MS


def test_concurrent_queue_bound_and_same_intent(env, tmp_path):
    web = configured(env, tmp_path, capacity=2, retry_after_s=3)
    user = signup(web, "full-queue")
    assert web.get(W + "/ready").status_code == 200
    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda i: upload(web, user, key=f"intent-{i}"), range(8)))
    assert sum(r.status_code == 202 for r in responses) == 2
    assert sum(r.status_code == 429 for r in responses) == 6
    accepted = next((i, r) for i, r in enumerate(responses) if r.status_code == 202)
    assert upload(web, user, key=f"intent-{accepted[0]}").json() == accepted[1].json()
    for response in responses:
        if response.status_code == 429:
            assert response.headers["retry-after"] == "3" and "request_id" not in response.json()
    with env.app.connect() as c:
        assert c.exec_driver_sql("SELECT count(*) FROM analysis_requests").scalar_one() == 2
        assert c.exec_driver_sql("SELECT count(*) FROM job_leases").scalar_one() == 2


@pytest.mark.parametrize("stage", ["ready", "admission"])
def test_database_connection_loss_503_and_recovery(env, tmp_path, stage):
    web = configured(env, tmp_path)
    user = signup(web, "db-loss")
    assert web.get(W + "/ready").status_code == 200
    assert upload(web, user, key="already-queued").status_code == 202
    # Keep queued work while taking only the isolated app connection down.
    notice = web.get(W + "/retention").json()
    fired = []

    def disconnect(connection, cursor, statement, parameters, context, executemany):
        match = (
            "SELECT state FROM recovery_state"
            if stage == "ready"
            else "INSERT INTO analysis_requests"
        )
        if match in statement and not fired:
            fired.append(True)
            connection.connection.driver_connection.close()

    event.listen(env.app, "before_cursor_execute", disconnect)
    try:
        if stage == "ready":
            response = web.get(W + "/ready")
        else:
            response = web.post(
                W + "/analyze",
                files={"media": ("sample.mp4", (SAMPLES / "01-voice.mp4").read_bytes())},
                headers={
                    "Origin": "https://testserver",
                    "X-CSRF-Token": user["csrf_token"],
                    "Idempotency-Key": "recover",
                    "Retention-Policy": notice["policy_version"],
                    "Retention-Notice": notice["notice_version"],
                },
            )
        assert fired and response.status_code == 503
        assert response.headers["retry-after"] == "60" and "request_id" not in response.json()
    finally:
        event.remove(env.app, "before_cursor_execute", disconnect)
    with env.app.connect() as c:
        assert c.exec_driver_sql("SELECT count(*) FROM analysis_requests").scalar_one() == 1
        assert c.exec_driver_sql("SELECT count(*) FROM job_leases").scalar_one() == 1
    assert web.get(W + "/ready").status_code == 200
    assert upload(web, user, key="recover").status_code == 202
    assert run_once(env.worker) and run_once(env.worker)
    with env.app.connect() as c:
        assert c.exec_driver_sql("SELECT count(*) FROM p1_assessments").scalar_one() == 2
