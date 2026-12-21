"""US3 TESTED_SYNTHETIC. Real native transforms/reference clips remain blocked."""

import hashlib
import json
import os
import time
from datetime import timedelta
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest

from backend.app.inference import registry
from backend.app.inference.config import InferenceConfig
from backend.app.inference.execution import ProcessExecutor, Task
from backend.app.inference.result import Context, signals
from backend.app.jobs.inference_worker import Source, commit, run_once
from backend.app.jobs.leases import claim
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Actor, Problem, now

from .fakes.inference_bundles import fixture
from .fakes.inference_runtime import abandon_process, consumes_memory, delayed, measured, times_out


def setup(env, tmp_path, *, strategy="M3", timeout=30):
    from backend.app.analysis.store import accept

    path, manifests, catalog = fixture(tmp_path, aggregation="mean-logit/v1", strategy=strategy)
    config = InferenceConfig.load(path, test=True).model_copy(
        update={
            "ram_bytes": 268435456,
            "job_timeout_s": timeout,
            "lease_s": 5,
            "heartbeat_s": 1,
        }
    )
    with env.migrate.begin() as c:
        bid = registry.install(c, config, manifests[0])
        registry.activate(c, config, bid, expected_version=None)
        bundle = registry.resolve(c, config, bid)
    source = tmp_path / "source.bin"
    source.write_bytes(b"TEST_ONLY owned bytes, no native model or video inference")
    sha = hashlib.sha256(source.read_bytes()).digest()
    verify = lambda c, b: registry.resolve(c, config, b)

    def new(actor=env.a):
        with env.app.begin() as c:
            return accept(
                c,
                actor,
                uuid4().hex,
                sha,
                environment="inference-test",
                inference_config=config,
                verify_bundle=verify,
                received_at=now(),
            )

    def context(r):
        with env.app.connect() as c:
            expiry = one(
                c, "SELECT expires_at FROM analysis_requests WHERE request_id=:r", r=r
            ).expires_at
        return Context(
            request_id=r,
            source_sha256=sha.hex(),
            duration_ms=1000,
            synthetic=True,
            bundle_id=bid,
            manifest_hash=bundle.manifest_hash.hex(),
            environment="inference-test",
            expires_at=expiry,
        )

    return SimpleNamespace(
        config=config,
        bundle=bundle,
        source=source,
        sha=sha,
        verify=verify,
        new=new,
        context=context,
        catalog=catalog,
        manifests=manifests,
        provider=lambda r, sha: Source(source, 1000),
    )


def counts(env, r):
    with env.app.connect() as c:
        return tuple(
            one(c, f"SELECT count(*) n FROM {table} WHERE request_id=:r", r=r).n
            for table in ("p1_assessments", "model_predictions", "inference_results")
        )


def start(env, s, r):
    with env.worker.begin() as c:
        job = claim(c, "unit", environment="inference-test", verify_bundle=s.verify)
    assert job.request_id == r
    ctx = s.context(r)
    task = Task(ctx, s.bundle, s.config, s.source, s.config.workspace_root)
    return job, ctx, measured(task)["channels"]


def test_worker_requires_an_explicit_runtime_before_claiming(env, tmp_path):
    path, _, _ = fixture(tmp_path, aggregation="mean-logit/v1")
    config = InferenceConfig.load(path, test=True)
    with pytest.raises(Problem, match="INFERENCE_RUNTIME_UNAVAILABLE"):
        run_once(env.worker, config, test=True)
    with env.app.connect() as c:
        assert c.exec_driver_sql("SELECT count(*) FROM p1_assessments").scalar_one() == 0


def test_http_waits_for_schema_upgrade_instead_of_claiming_readiness(db):
    from fastapi.testclient import TestClient

    from backend.app.analysis.service import seed
    from backend.app.main import create_app

    from .test_identity_consent import signup

    db.upgrade("m13")
    web = TestClient(create_app(db.app, test=True), base_url="https://testserver")
    root = "/web/api/v1/deepfake"
    assert web.get(root + "/health").status_code == 401
    result = web.get(root + "/ready")
    assert result.status_code == 503 and result.json()["code"] == "SCHEMA_UPGRADE_REQUIRED"
    db.upgrade()
    with db.migrate.begin() as c:
        seed(c)
    signup(web, "schema-ready")
    assert web.get(root + "/ready").status_code == 200


def test_commit_is_atomic_and_old_generation_cannot_publish(env, tmp_path, monkeypatch):
    from sqlalchemy.exc import IntegrityError

    from backend.app.jobs import inference_worker as module

    s = setup(env, tmp_path)
    r = s.new()
    old, ctx, channels = start(env, s, r)
    with env.worker.begin() as c:
        new = claim(
            c,
            "winner",
            at=now() + timedelta(seconds=6),
            environment="inference-test",
            verify_bundle=s.verify,
        )
    assert new.request_id == r and new.generation == old.generation + 1
    with pytest.raises(IntegrityError) as stale, env.worker.begin() as c:
        execute(
            c,
            """INSERT INTO model_predictions(request_id,branch,model_version,channel,logit,quality,status,inference_generation)
            VALUES(:r,'M1','aM1','VISUAL',2,.8,'OK',:generation)""",
            r=r,
            generation=old.generation,
        )
    assert stale.value.orig.sqlstate == "23514"
    with env.worker.begin() as c, pytest.raises(Problem, match="LEASE_LOST"):
        commit(c, old, ctx, s.bundle, channels)
    assert counts(env, r) == (0, 0, 0)
    real_execute = module.execute

    def unavailable(c, sql, **params):
        if "INSERT INTO inference_results" in sql:
            raise RuntimeError("synthetic storage outage")
        return real_execute(c, sql, **params)

    with monkeypatch.context() as patch:
        patch.setattr(module, "execute", unavailable)
        with env.worker.begin() as c, pytest.raises(RuntimeError):
            commit(c, new, ctx, s.bundle, channels)
    assert counts(env, r) == (0, 0, 0)
    with env.app.connect() as c:
        assert (
            one(c, "SELECT state FROM analysis_requests WHERE request_id=:r", r=r).state
            == "RUNNING"
        )
        assert (
            one(
                c,
                "SELECT count(*) n FROM outbox_events WHERE aggregate_id=:r AND type='COMPLETED'",
                r=r,
            ).n
            == 0
        )
    with env.worker.begin() as c:
        commit(c, new, ctx, s.bundle, channels)
    assert counts(env, r) == (1, 2, 1)
    with env.worker.begin() as c, pytest.raises(Problem, match="LEASE_LOST"):
        commit(c, new, ctx, s.bundle, channels)


def test_commit_rejects_same_bytes_from_another_owner_and_mismatched_source(env, tmp_path):
    s = setup(env, tmp_path)
    a, b = s.new(), s.new(env.b)
    job, ctx, channels = start(env, s, a)
    for invalid in (s.context(b), ctx.model_copy(update={"source_sha256": "b" * 64})):
        with env.worker.begin() as c, pytest.raises(Problem, match="CONTEXT_MISMATCH"):
            commit(c, job, invalid, s.bundle, channels)
    assert counts(env, a) == counts(env, b) == (0, 0, 0)


@pytest.mark.parametrize("mode", ["B1", "B2", "B3", "NONE"])
def test_snapshot_preserves_all_modes_and_has_database_guards(env, tmp_path, mode):
    from sqlalchemy.exc import IntegrityError, ProgrammingError

    s = setup(env, tmp_path)
    r = s.new()
    job, ctx, _ = start(env, s, r)
    channels = measured(
        Task(ctx, s.bundle, s.config, s.source, s.config.workspace_root), mode=mode
    )["channels"]
    with env.worker.begin() as c:
        commit(c, job, ctx, s.bundle, channels)
    with env.app.connect() as c:
        data = signals(c, env.a, r)
        observed = dict(
            execute(
                c, "SELECT channel,usable FROM monitoring_channels WHERE request_id=:r", r=r
            ).all()
        )
    assert observed == {
        "visual": mode in {"B1", "B3"},
        "audio": mode in {"B2", "B3"},
    }
    assert data.mode == mode and data.source == "TEST_ONLY"
    assert data.fusion_state == ("AVAILABLE" if mode == "B3" else "NOT_APPLICABLE")
    assert (data.fusion is not None) == (mode == "B3")
    assert (data.p1 is None) == (mode != "B3")
    with pytest.raises(IntegrityError), env.migrate.begin() as c:
        execute(c, "UPDATE inference_results SET technical=technical WHERE request_id=:r", r=r)
    with pytest.raises(ProgrammingError) as denied, env.app.begin() as c:
        execute(c, "DELETE FROM inference_results WHERE request_id=:r", r=r)
    assert denied.value.orig.sqlstate == "42501"


@pytest.mark.skipif(os.name != "nt", reason="Windows CPU resource executor")
@pytest.mark.parametrize("strategy", ["M3", "M4"])
def test_process_worker_snapshot_http_read_owner_and_no_recomputation(env, tmp_path, strategy):
    from pathlib import Path

    from fastapi.testclient import TestClient
    from jsonschema import Draft202012Validator
    from starlette.requests import Request

    from backend.app.main import create_app
    from backend.app.verification.presentation import wire_response

    from .test_identity_consent import signup

    s = setup(env, tmp_path, strategy=strategy)
    web, other = [
        TestClient(create_app(env.app, test=True), base_url="https://testserver") for _ in range(2)
    ]
    user = signup(web, "us3-owner")
    other_user = signup(other, "us3-other")
    actor = Actor(UUID(user["id"]), env.a.org, test=True)
    r = s.new(actor)
    assert run_once(
        env.worker, s.config, source=s.provider, executor=ProcessExecutor(measured), test=True
    )
    assert counts(env, r) == (1, 2, 1)
    assert not run_once(
        env.worker, s.config, source=s.provider, executor=ProcessExecutor(measured), test=True
    )
    root = "/web/api/v1/deepfake"
    data = web.get(root + f"/jobs/{r}")
    assert data.status_code == 200, data.text
    result = data.json()
    assert result["state"] == "COMPLETED" and result["technical"]["strategy"] == strategy
    assert result["technical"]["fusion"]["sync_valid"] is False
    assert (result["technical"]["fusion"]["g"] is None) == (strategy == "M3")
    frozen = json.loads(
        (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
            encoding="utf-8"
        )
    )
    public = wire_response(
        Request(
            {"type": "http", "method": "GET", "path": f"/api/v1/deepfake/jobs/{r}", "headers": []}
        ),
        result,
    )
    Draft202012Validator(
        {"$ref": "#/components/schemas/Assessment", "components": frozen["components"]}
    ).validate(public)
    summary = web.get(root + f"/assessments/{r}/signals").json()
    assert (
        summary["fusion_state"] == "AVAILABLE"
        and summary["fusion"] == result["technical"]["fusion"]
    )
    assert not any(
        value in json.dumps(summary)
        for value in ("logit", "threshold", "manifest_hash", str(tmp_path))
    )
    assert other.get(root + f"/assessments/{r}/signals").status_code == 404
    assert web.get(root + f"/jobs/{r}").json()["technical"] == result["technical"]
    other_case = s.new(Actor(UUID(other_user["id"]), env.a.org, test=True))
    assert other_case != r
    assert run_once(
        env.worker, s.config, source=s.provider, executor=ProcessExecutor(measured), test=True
    )
    assert other.get(root + f"/assessments/{other_case}/signals").status_code == 200
    assert web.get(root + f"/assessments/{other_case}/signals").status_code == 404
    assert not list((s.config.workspace_root / "attempts").iterdir())
    with env.app.connect() as c:
        event = one(
            c, "SELECT * FROM monitoring_events WHERE request_id=:r AND kind='COMPLETE'", r=r
        )
    assert event.environment == "inference-test" and event.memory_kind == "JOB_COMMIT"
    assert 0 < event.ram_peak_bytes <= s.config.ram_bytes
    assert event.wait_ms is not None and event.process_ms is not None and event.total_ms is not None
    from backend.app.inference.records import read_measurement

    from .inference_comparison import ComparisonPlan, Observed, observation

    with env.app.connect() as c:
        saved = read_measurement(c, r)
    expected = observation("reference", Observed(saved.measurement, saved.device, saved.dtype))
    plan = ComparisonPlan.lock(
        bundle_id=saved.measurement.context.bundle_id,
        manifest_hash=saved.measurement.context.manifest_hash,
        device="cpu",
        dtype="float32",
        synthetic=True,
        cases=(expected,),
    )

    def reader(key):
        with env.app.connect() as c:
            actual = read_measurement(c, r)
        return Observed(actual.measurement, actual.device, actual.dtype)

    assert plan.run(reader)["parity"] == "PASS"


@pytest.mark.skipif(os.name != "nt", reason="Windows Job Object resource accounting")
def test_resource_snapshot_samples_final_job_peak_after_child_finishes(env, tmp_path):
    s = setup(env, tmp_path)
    r = s.new()
    context = s.context(r)
    from backend.app.inference.workspace import Scratch

    scratch = Scratch(s.config, SimpleNamespace(request_id=r, generation=1))
    handle = None
    try:
        handle = ProcessExecutor(measured).start(
            Task(context, s.bundle, s.config, s.source, scratch.path)
        )
        initial = handle.ram_peak_bytes or 0
        # Let the complete child import/staging/measurement run without parent polls.
        # A final resource sample must include peaks after the last observed poll.
        assert handle.pipe.poll(15)
        observed_peak = handle.job.peak()
        assert observed_peak > initial
        metrics = handle.metrics()
        assert metrics["ram_peak_bytes"] >= observed_peak
        assert metrics["memory_kind"] == "JOB_COMMIT"
    finally:
        if handle is not None:
            handle.close()
        scratch.remove()


def test_reaper_preserves_live_generations_and_other_environments(env, tmp_path):
    from backend.app.inference.workspace import Scratch, reap

    s = setup(env, tmp_path)
    r = s.new()
    job, _, _ = start(env, s, r)
    live = Scratch(s.config, job)
    (live.path / "private.tmp").write_bytes(b"TEST_ONLY")
    old = Scratch(s.config, SimpleNamespace(request_id=r, generation=job.generation + 1))
    (old.path / "orphan.tmp").write_bytes(b"TEST_ONLY")
    research = Scratch(s.config.model_copy(update={"environment": "research"}), job)
    result = reap(env.worker, s.config)
    assert result["deleted"] == 1 and not old.path.exists()
    assert live.path.exists() and research.path.exists()
    live.remove()
    research.remove()


def test_reaper_rejects_link_outside_scratch_and_keeps_target(env, tmp_path):
    from backend.app.inference.workspace import Scratch, reap

    s = setup(env, tmp_path)
    scratch = Scratch(s.config, SimpleNamespace(request_id=uuid4(), generation=1))
    external = tmp_path / "external"
    external.mkdir()
    target = external / "keep.txt"
    target.write_text("TEST_ONLY keep", encoding="utf-8")
    link = scratch.path / "escape"
    try:
        link.symlink_to(external, target_is_directory=True)
    except OSError:
        scratch.remove()
        pytest.skip("Windows account cannot create symlinks")
    try:
        assert reap(env.worker, s.config)["blocked"] == 1
        assert target.read_text(encoding="utf-8") == "TEST_ONLY keep"
    finally:
        link.unlink()
        scratch.remove()


@pytest.mark.skipif(os.name != "nt", reason="Windows CPU resource executor")
def test_deletion_during_compute_stops_child_and_prevents_late_results(env, tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    from backend.app.storage.purge import purge, remove

    s = setup(env, tmp_path)
    r = s.new()
    with ThreadPoolExecutor(max_workers=1) as pool:
        running = pool.submit(
            run_once,
            env.worker,
            s.config,
            source=s.provider,
            executor=ProcessExecutor(delayed),
            test=True,
        )
        until = time.monotonic() + 10
        while time.monotonic() < until:
            if list(s.config.workspace_root.glob("attempts/job-*/source.mp4")):
                break
            time.sleep(0.05)
        else:
            pytest.fail("Child never reached private staging")
        with env.app.begin() as c:
            remove(c, env.a, r, "remove-during-inference")
        assert running.result(timeout=10)
    assert counts(env, r) == (0, 0, 0)
    assert not list((s.config.workspace_root / "attempts").iterdir())
    with env.app.connect() as c, pytest.raises(Problem, match="NOT_FOUND"):
        signals(c, env.a, r)
    assert purge(env.purge, r, lambda reference: None)


@pytest.mark.skipif(os.name != "nt", reason="Windows CPU resource executor")
def test_revocation_during_compute_fails_without_switching_to_new_pointer(env, tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    s = setup(env, tmp_path)
    r = s.new()
    with env.migrate.begin() as c:
        b = registry.install(c, s.config, s.manifests[1])
        registry.activate(c, s.config, b, expected_version=0)
    with ThreadPoolExecutor(max_workers=1) as pool:
        running = pool.submit(
            run_once,
            env.worker,
            s.config,
            source=s.provider,
            executor=ProcessExecutor(delayed),
            test=True,
        )
        until = time.monotonic() + 10
        while time.monotonic() < until:
            if list(s.config.workspace_root.glob("attempts/job-*/source.mp4")):
                break
            time.sleep(0.05)
        else:
            pytest.fail("Child never started")
        catalog = json.loads(s.catalog.read_text(encoding="utf-8"))
        for approval in catalog["approvals"]:
            if approval["bundle_id"] == str(s.bundle.manifest.identity.bundle_id):
                approval["revoked"] = True
        replacement = s.catalog.with_name("approvals.next.json")
        replacement.write_text(json.dumps(catalog), encoding="utf-8")
        assert replacement.resolve().parent == s.catalog.resolve().parent == tmp_path.resolve()
        os.replace(replacement, s.catalog)
        assert running.result(timeout=10)
    assert counts(env, r) == (0, 0, 0)
    with env.app.connect() as c:
        row = one(c, "SELECT state,reason_code FROM analysis_requests WHERE request_id=:r", r=r)
        pin = one(c, "SELECT bundle_id FROM ku_pins WHERE request_id=:r", r=r)
    assert row.state == "FAILED" and row.reason_code == "BUNDLE_REVOKED"
    assert pin.bundle_id == s.bundle.manifest.identity.bundle_id
    assert not list((s.config.workspace_root / "attempts").iterdir())


@pytest.mark.skipif(os.name != "nt", reason="Windows Job Object crash recovery")
def test_supervisor_crash_kills_child_and_expired_generation_is_recovered_once(env, tmp_path):
    import ctypes as ct
    import multiprocessing
    from ctypes import wintypes as wt

    from backend.app.inference.workspace import Scratch, reap

    s = setup(env, tmp_path)
    r = s.new()
    job, ctx, _ = start(env, s, r)
    scratch = Scratch(s.config, job)
    task = Task(ctx, s.bundle, s.config, s.source, scratch.path)
    process_context = multiprocessing.get_context("spawn")
    incoming, outgoing = process_context.Pipe(duplex=False)
    release = process_context.Event()
    supervisor = process_context.Process(target=abandon_process, args=(task, outgoing, release))
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes, kernel.OpenProcess.restype = (
        [wt.DWORD, wt.BOOL, wt.DWORD],
        wt.HANDLE,
    )
    kernel.WaitForSingleObject.argtypes, kernel.WaitForSingleObject.restype = (
        [wt.HANDLE, wt.DWORD],
        wt.DWORD,
    )
    kernel.CloseHandle.argtypes, kernel.CloseHandle.restype = [wt.HANDLE], wt.BOOL
    handle = None
    try:
        supervisor.start()
        outgoing.close()
        assert incoming.poll(10), "Supervisor never started its child"
        pid = incoming.recv()
        handle = kernel.OpenProcess(0x00100000, False, pid)
        assert handle
        release.set()
        supervisor.join(5)
        assert supervisor.exitcode == 17
        assert kernel.WaitForSingleObject(handle, 3000) == 0, "Child survived its supervisor"
    finally:
        if handle:
            kernel.CloseHandle(handle)
        if supervisor.is_alive():
            supervisor.kill()
            supervisor.join(3)
        supervisor.close()
        incoming.close()
    assert counts(env, r) == (0, 0, 0)
    assert reap(env.worker, s.config)["deleted"] == 0  # Lease still protects this generation.
    with env.migrate.begin() as c:
        execute(
            c,
            "UPDATE job_leases SET lease_until=now()-interval '1 second' WHERE request_id=:r",
            r=r,
        )
    assert run_once(
        env.worker, s.config, source=s.provider, executor=ProcessExecutor(measured), test=True
    )
    assert counts(env, r) == (1, 2, 1)
    with env.app.connect() as c:
        assert one(c, "SELECT generation FROM job_leases WHERE request_id=:r", r=r).generation == 2
        assert (
            one(
                c,
                "SELECT count(*) n FROM outbox_events WHERE aggregate_id=:r AND type='COMPLETED'",
                r=r,
            ).n
            == 1
        )
    assert not list((s.config.workspace_root / "attempts").iterdir())


@pytest.mark.skipif(os.name != "nt", reason="Windows CPU resource executor")
def test_heartbeat_keeps_generation_alive_beyond_initial_lease(env, tmp_path):
    s = setup(env, tmp_path)
    r = s.new()
    assert run_once(
        env.worker, s.config, source=s.provider, executor=ProcessExecutor(delayed), test=True
    )
    assert counts(env, r) == (1, 2, 1)
    with env.app.connect() as c:
        row = one(c, "SELECT * FROM job_leases WHERE request_id=:r", r=r)
    assert row.attempt == row.generation == 1
    assert (row.heartbeat_at - row.started_at).total_seconds() >= 5


@pytest.mark.skipif(os.name != "nt", reason="Windows CPU resource executor")
@pytest.mark.parametrize(
    "callback,timeout,reason",
    [(times_out, 5, "TIMEOUT"), (consumes_memory, 30, "INFERENCE_MEMORY_EXHAUSTED")],
)
def test_timeout_and_os_memory_cap_never_become_abstention(
    env, tmp_path, callback, timeout, reason
):
    s = setup(env, tmp_path, timeout=timeout)
    r = s.new()
    assert run_once(
        env.worker, s.config, source=s.provider, executor=ProcessExecutor(callback), test=True
    )
    assert counts(env, r) == (0, 0, 0)
    with env.app.connect() as c:
        row = one(c, "SELECT state,reason_code FROM analysis_requests WHERE request_id=:r", r=r)
    assert (row.state, row.reason_code) == ("FAILED", reason)
    assert not list((s.config.workspace_root / "attempts").iterdir())


@pytest.mark.skipif(os.name != "nt", reason="Windows CPU resource executor")
def test_source_retry_is_bounded_and_wrong_digest_is_terminal(env, tmp_path):
    s = setup(env, tmp_path)
    r = s.new()
    absent = lambda r, sha: Source(tmp_path / "absent.bin", 1000)
    for attempt in range(1, 4):
        assert run_once(
            env.worker, s.config, source=absent, executor=ProcessExecutor(measured), test=True
        )
        assert counts(env, r) == (0, 0, 0)
        with env.app.connect() as c:
            state = one(
                c, "SELECT state,reason_code FROM analysis_requests WHERE request_id=:r", r=r
            )
        assert state.state == ("QUEUED" if attempt < 3 else "FAILED")
        if attempt < 3:
            assert not run_once(
                env.worker, s.config, source=absent, executor=ProcessExecutor(measured), test=True
            )
            with env.migrate.begin() as c:
                execute(c, "UPDATE job_leases SET available_at=now() WHERE request_id=:r", r=r)
    assert state.reason_code == "SOURCE_UNAVAILABLE"
    r = s.new()
    s.source.write_bytes(b"different TEST_ONLY bytes")
    assert run_once(
        env.worker, s.config, source=s.provider, executor=ProcessExecutor(measured), test=True
    )
    assert counts(env, r) == (0, 0, 0)
    with env.app.connect() as c:
        assert (
            one(c, "SELECT reason_code FROM analysis_requests WHERE request_id=:r", r=r).reason_code
            == "INFERENCE_SOURCE_MISMATCH"
        )
