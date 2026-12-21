"""IN01/IN02 on isolated generated bundles; real acceptance remains BLOCKED."""

import hashlib
import json
import sys
from types import SimpleNamespace

import pytest
from sqlalchemy.exc import IntegrityError

from backend.app.analysis.store import accept
from backend.app.inference import registry
from backend.app.inference.bundle import validate
from backend.app.inference.config import InferenceConfig
from backend.app.jobs.leases import claim, complete, heartbeat
from backend.app.storage.db import execute, one
from backend.app.storage.transactions import Problem

from .fakes.inference_bundles import canonical, fixture


def setup(tmp_path):
    path, manifests, catalog = fixture(tmp_path)
    return InferenceConfig.load(path, test=True), manifests, catalog


def test_config_and_bundle_validation(tmp_path):
    config, manifests, _ = setup(tmp_path)
    config.check_resources()
    bundle = validate(manifests[0], config)
    assert bundle.manifest.identity.environment == "inference-test"
    assert len(bundle.manifest_hash) == 32
    assert not list(config.workspace_root.iterdir())
    with pytest.raises(Problem):
        InferenceConfig.load(tmp_path / "missing.json", test=True)


@pytest.mark.parametrize(
    "field,value",
    [
        ("heartbeat_s", 30),
        ("ram_bytes", 0),
        ("vram_bytes", 1),
        ("dtype", "float16"),
        ("max_attempts", 4),
        ("environment", "fixture"),
    ],
)
def test_invalid_resource_configuration(tmp_path, field, value):
    path, _, _ = fixture(tmp_path)
    doc = json.loads(path.read_text())
    doc[field] = value
    path.write_text(json.dumps(doc))
    with pytest.raises(Problem, match="INFERENCE_CONFIG_INVALID"):
        InferenceConfig.load(path, test=True)


def test_real_profile_cannot_enable_test_bundle_or_shared_paths(tmp_path):
    path, _, _ = fixture(tmp_path)
    with pytest.raises(Problem):
        InferenceConfig.load(path, test=False)
    doc = json.loads(path.read_text())
    doc["workspace_root"] = doc["bundle_root"]
    path.write_text(json.dumps(doc))
    with pytest.raises(Problem):
        InferenceConfig.load(path, test=True)


def test_inference_workspace_cannot_reuse_fixture_storage(tmp_path, monkeypatch):
    path, _, _ = fixture(tmp_path)
    doc = json.loads(path.read_bytes())
    monkeypatch.setenv("VETRA_ANALYSIS_PROBE_ROOT", doc["workspace_root"])
    with pytest.raises(Problem, match="INFERENCE_CONFIG_INVALID"):
        InferenceConfig.load(path, test=True)


@pytest.mark.parametrize(
    "mutation",
    [
        "weights",
        "calibration",
        "transform",
        "rights",
        "environment",
        "schema",
        "traversal",
        "approval",
        "report",
        "expired",
    ],
)
def test_in01_rejects_tampered_or_unapproved_bundle(tmp_path, mutation):
    config, manifests, catalog = setup(tmp_path)
    path = manifests[0]
    doc = json.loads(path.read_text())
    if mutation == "weights":
        (path.parent / "M1.bin").write_bytes(b"tampered")
    elif mutation == "approval":
        data = json.loads(catalog.read_text())
        data["approvals"][0]["revoked"] = True
        catalog.write_text(json.dumps(data))
    elif mutation == "report":
        config.report_file.write_text("changed")
    elif mutation == "expired":
        data = json.loads(catalog.read_text())
        data["approvals"][0]["valid_until"] = "2000-01-01T00:00:00Z"
        catalog.write_text(json.dumps(data))
    else:
        if mutation == "calibration":
            doc["fusion"]["temperature"] = 0
        if mutation == "transform":
            doc["branches"][0]["transform_version"] = "other"
        if mutation == "rights":
            doc["identity"]["rights_ref"] = ""
        if mutation == "environment":
            doc["identity"]["environment"] = "research"
        if mutation == "schema":
            doc["schema_version"] = "unknown"
        if mutation == "traversal":
            doc["branches"][0]["weights"]["path"] = "../outside.bin"
        path.write_text(json.dumps(doc))
    with pytest.raises(Problem):
        validate(path, config)


def test_in02_pins_a_b_a_and_never_claims_other_environment(env, tmp_path):
    config, manifests, catalog = setup(tmp_path)
    with env.migrate.begin() as c:
        a = registry.install(c, config, manifests[0])
        b = registry.install(c, config, manifests[1])
        registry.activate(c, config, a, expected_version=None)
    verifier = lambda c, bundle: registry.resolve(c, config, bundle)

    def submit(key):
        with env.app.begin() as c:
            return accept(
                c,
                env.a,
                key,
                bytes(32),
                environment="inference-test",
                inference_config=config,
                verify_bundle=verifier,
            )

    first = submit("a")
    with env.migrate.begin() as c:
        registry.activate(c, config, b, expected_version=0)
    second = submit("b")
    with env.app.begin() as c:
        assert (
            accept(
                c,
                env.a,
                "a",
                bytes(32),
                environment="inference-test",
                inference_config=config,
                verify_bundle=verifier,
            )
            == first
        )
    # Claim the old A while the current pointer is B, before rolling back.
    with env.worker.begin() as c:
        job = claim(c, "inference-worker", environment="inference-test", verify_bundle=verifier)
        assert job.request_id == first and job.bundle_id == a
        complete(c, job, None, verify_bundle=verifier)
    with env.migrate.begin() as c:
        registry.activate(c, config, a, expected_version=1)
    third = submit("a-again")
    with env.app.connect() as c:
        ids = [
            one(c, "SELECT bundle_id FROM ku_pins WHERE request_id=:r", r=r).bundle_id
            for r in (first, second, third)
        ]
        assert ids == [a, b, a]
    with env.worker.begin() as c:
        assert claim(c, "fixture-worker") is None
    # Withdraw A: B stays eligible, an old A is failed, never silently repinned to B.
    data = json.loads(catalog.read_text())
    data["approvals"][0]["revoked"] = True
    catalog.write_text(json.dumps(data))
    with env.worker.begin() as c:
        other = claim(
            c,
            "inference-worker",
            environment="inference-test",
            verify_bundle=verifier,
        )
        assert other.bundle_id == b
        complete(c, other, None, verify_bundle=verifier)
        assert (
            claim(
                c,
                "inference-worker",
                environment="inference-test",
                verify_bundle=verifier,
            )
            is None
        )
    with env.app.connect() as c:
        row = one(c, "SELECT state,reason_code FROM analysis_requests WHERE request_id=:r", r=third)
        assert row.state == "FAILED" and row.reason_code == "BUNDLE_UNAVAILABLE"


def test_pins_and_bundle_content_are_immutable_in_database(env):
    with env.app.begin() as c:
        r = accept(c, env.a, "pin", bytes(32))
    with pytest.raises(IntegrityError), env.migrate.begin() as c:
        execute(c, "UPDATE ku_pins SET environment='research' WHERE request_id=:r", r=r)
    with pytest.raises(IntegrityError), env.migrate.begin() as c:
        execute(
            c, "UPDATE model_bundles SET pipeline_id='swapped' WHERE bundle_id=:b", b=env.bundle
        )


def test_readiness_http_is_redacted_and_real_admission_stays_closed(env, tmp_path):
    from fastapi.testclient import TestClient

    from backend.app.analysis.runtime import Runtime
    from backend.app.main import create_app

    from .test_analysis_lifecycle import W, upload
    from .test_identity_consent import signup

    config, manifests, _ = setup(tmp_path)
    with env.migrate.begin() as c:
        bid = registry.install(c, config, manifests[0])
        registry.activate(c, config, bid, expected_version=None)
    web = TestClient(
        create_app(env.app, test=True, inference_config=config), base_url="https://testserver"
    )
    assert web.get(W + "/inference/readiness").status_code == 401
    user = signup(web, "bundle-http")
    status = web.get(W + "/inference/readiness")
    assert status.status_code == 200
    assert (
        status.json()["bundle_state"] == "REGISTERED" and not status.json()["private_media_enabled"]
    )
    assert (
        str(tmp_path) not in status.text
        and "test-approval" not in status.text
        and str(bid) not in status.text
    )
    assert web.get("/web/api/v1/admin/inference/readiness").status_code == 401
    real = TestClient(
        create_app(
            env.app,
            test=True,
            inference_config=config,
            analysis_runtime=Runtime(mode="real", probe_root=tmp_path / "probes"),
        ),
        base_url="https://testserver",
    )
    real.cookies.update(web.cookies)
    ready = real.get(W + "/ready")
    assert ready.status_code == 503 and ready.json()["code"] == "INFERENCE_RUNTIME_NOT_INTEGRATED"
    result = upload(real, user, key="blocked-real")
    assert result.status_code == 503 and "request_id" not in result.json()
    with env.app.connect() as c:
        assert c.exec_driver_sql("SELECT count(*) FROM analysis_requests").scalar_one() == 0


def test_operator_can_probe_but_reviewer_cannot(env, tmp_path):
    import pyotp
    from fastapi.testclient import TestClient

    from backend.app.main import create_app

    from .fakes.operator import provision
    from .test_identity_consent import A, post

    config, manifests, _ = setup(tmp_path)
    with env.migrate.begin() as c:
        bid = registry.install(c, config, manifests[0])
        registry.activate(c, config, bid, expected_version=None)
    for role, expected in [("reviewer", 403), ("operator", 200)]:
        _actor, login, secret = provision(env, role)
        web = TestClient(
            create_app(env.app, test=True, inference_config=config), base_url="https://testserver"
        )
        assert (
            post(web, A + "/auth/login", login | {"otp": pyotp.TOTP(secret).now()}).status_code
            == 200
        )
        result = web.get("/web" + A + "/inference/readiness")
        assert result.status_code == expected
        if expected == 200:
            assert (
                result.json()["bundle_state"] == "VERIFIED"
                and result.json()["handoff_state"] == "VERIFIED"
            )
            assert not result.json()["runtime_ready"]


def test_false_source_filter_never_means_all_jobs(env):
    with env.app.begin() as c:
        accept(c, env.a, "fixture-only", bytes(32))
    with env.worker.begin() as c:
        assert claim(c, "wrong-source", synthetic_only=False) is None
        assert claim(c, "fixture-source", synthetic_only=True) is not None


@pytest.mark.parametrize(
    "name,field,value,code",
    [
        ("selection", "pipeline_id", "wrong", "SELECTION_MISMATCH"),
        ("fusion_report", "pipeline_id", "wrong", "FUSION_HANDOFF_MISMATCH"),
        ("paired_test", "mismatches", 1, "PAIRED_HANDOFF_MISMATCH"),
        ("paired_test", "mismatches", False, "PAIRED_HANDOFF_MISMATCH"),
    ],
)
def test_handoff_semantics_even_with_matching_hashes(tmp_path, name, field, value, code):
    config, manifests, catalog = setup(tmp_path)
    path = manifests[0]
    doc = json.loads(path.read_bytes())
    ref = doc["handoff"][name]
    file = path.parent / ref["path"]
    body = json.loads(file.read_bytes())
    body[field] = value
    file.write_bytes(canonical(body))
    ref.update(sha256=hashlib.sha256(file.read_bytes()).hexdigest(), size=file.stat().st_size)
    path.write_bytes(canonical(doc))
    approvals = json.loads(catalog.read_bytes())
    approvals["approvals"][0]["manifest_sha256"] = hashlib.sha256(canonical(doc)).hexdigest()
    catalog.write_bytes(canonical(approvals))
    with pytest.raises(Problem, match=code):
        validate(path, config)


def test_malformed_and_duplicate_json_are_rejected(tmp_path):
    config, manifests, _ = setup(tmp_path)
    manifests[0].write_text('{"schema_version":1,"schema_version":2}')
    with pytest.raises(Problem):
        validate(manifests[0], config)
    manifests[0].write_text("[]")
    with pytest.raises(Problem):
        validate(manifests[0], config)
    manifests[0].write_bytes(b" " * 1048577)
    with pytest.raises(Problem, match="INFERENCE_CONFIG_INVALID"):
        validate(manifests[0], config)


@pytest.mark.parametrize("field,value", [("final", 1), ("fake_logit_sign", True)])
def test_literal_type_coercion_cannot_change_bundle_meaning(tmp_path, field, value):
    config, manifests, _ = setup(tmp_path)
    doc = json.loads(manifests[0].read_bytes())
    doc["branches"][0][field] = value
    manifests[0].write_bytes(canonical(doc))
    with pytest.raises(Problem, match="BUNDLE_INVALID"):
        validate(manifests[0], config)


def test_revoked_running_bundle_cannot_heartbeat_or_complete(env, tmp_path):
    config, manifests, catalog = setup(tmp_path)
    config = config.model_copy(update={"lease_s": 20, "heartbeat_s": 3, "max_attempts": 2})
    with env.migrate.begin() as c:
        bid = registry.install(c, config, manifests[0])
        registry.activate(c, config, bid, expected_version=None)
    verifier = lambda c, bundle: registry.resolve(c, config, bundle)
    with env.app.begin() as c:
        r = accept(
            c,
            env.a,
            "run-revoked",
            bytes(32),
            environment="inference-test",
            inference_config=config,
            verify_bundle=verifier,
        )
    with env.worker.begin() as c:
        job = claim(c, "worker", environment="inference-test", verify_bundle=verifier)
        assert job.lease_seconds == 20 and job.heartbeat_seconds == 3
        assert (
            one(c, "SELECT attempt_limit FROM job_leases WHERE request_id=:r", r=r).attempt_limit
            == 2
        )
    data = json.loads(catalog.read_bytes())
    data["approvals"][0]["revoked"] = True
    catalog.write_bytes(canonical(data))
    for action in (heartbeat, lambda c, j, **kw: complete(c, j, None, **kw)):
        with pytest.raises(Problem, match="BUNDLE_REVOKED"), env.worker.begin() as c:
            action(c, job, verify_bundle=verifier)
    with env.app.connect() as c:
        assert not one(c, "SELECT 1 FROM p1_assessments WHERE request_id=:r", r=r)
        assert one(c, "SELECT bundle_id FROM ku_pins WHERE request_id=:r", r=r).bundle_id == bid


def test_db_guards_hash_and_source_and_lease_tuple(env):
    with env.app.begin() as c:
        r = accept(c, env.a, "source-pin", bytes(32))
    for query in (
        "UPDATE ku_pins SET bundle_manifest_hash=decode(repeat('ab',32),'hex') WHERE request_id=:r",
        "UPDATE analysis_requests SET synthetic=false WHERE request_id=:r",
    ):
        with pytest.raises(IntegrityError), env.migrate.begin() as c:
            execute(c, query, r=r)
    with env.worker.begin() as c:
        job = claim(c, "worker")
    wrong = SimpleNamespace(**(dict(job) | {"bundle_manifest_hash": b"a" * 32}))
    with pytest.raises(Problem, match="LEASE_LOST"), env.worker.begin() as c:
        complete(c, wrong, None)


def test_offline_check_never_connects_database(tmp_path, monkeypatch, capsys):
    from backend import inference

    config, manifests, _ = fixture(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["inference", "check", "--config", str(config), "--manifest", str(manifests[0]), "--test"],
    )

    def no_db(*args, **kwargs):
        raise AssertionError("check must remain read-only/offline")

    monkeypatch.setattr(inference, "engine", no_db)
    inference.main()
    result = json.loads(capsys.readouterr().out)
    assert result["verification"] == "METADATA_AND_ARTIFACTS_VERIFIED"
    assert result["runtime_ready"] is False and result["private_media_enabled"] is False


def test_fixture_and_inference_queues_coexist_without_cross_claim(env, tmp_path):
    config, manifests, _ = setup(tmp_path)
    with env.migrate.begin() as c:
        bid = registry.install(c, config, manifests[0])
        registry.activate(c, config, bid, expected_version=None)
    verifier = lambda c, bundle: registry.resolve(c, config, bundle)
    with env.app.begin() as c:
        fixture_job = accept(c, env.a, "same-key", bytes(32), capacity=1)
        inference_job = accept(
            c,
            env.a,
            "inference-key",
            bytes(32),
            capacity=1,
            environment="inference-test",
            inference_config=config,
            verify_bundle=verifier,
        )
    with pytest.raises(Problem, match="KEY_CONFLICT"), env.app.begin() as c:
        accept(
            c,
            env.a,
            "same-key",
            bytes(32),
            environment="inference-test",
            inference_config=config,
            verify_bundle=verifier,
        )
    with env.worker.begin() as c:
        job = claim(c, "fixture")
        assert job.request_id == fixture_job
        complete(c, job, None)
        assert claim(c, "fixture") is None
    with env.worker.begin() as c:
        job = claim(c, "isolated", environment="inference-test", verify_bundle=verifier)
        assert job.request_id == inference_job
        complete(c, job, None, verify_bundle=verifier)


def test_m13_backfills_existing_m12_pin_without_changing_job(db):
    from backend.app.analysis.service import seed

    from .conftest import person

    db.upgrade("m12")
    with db.migrate.begin() as c:
        a = person(c)
        bid = seed(c)
        r = execute(
            c,
            """INSERT INTO analysis_requests(org_id,owner_id,idempotency_key,digest,
            source_sha256,deadline,expires_at,synthetic,retention_policy_id)
            VALUES(:org,:owner,:h,:h,:h,now()+interval '5 minutes',now()+interval '1 day',true,'fixture-v1')
            RETURNING request_id""",
            org=a.org,
            owner=a.id,
            h=bytes(32),
        ).scalar_one()
        execute(
            c,
            "INSERT INTO ku_pins VALUES(:r,:b,'policy-4.4',NULL,'default-v1',NULL,'vi','fixture','fallback-1')",
            r=r,
            b=bid,
        )
        execute(c, "INSERT INTO job_leases(request_id,available_at) VALUES(:r,now())", r=r)
    db.upgrade()
    with db.migrate.connect() as c:
        pin = one(
            c,
            """SELECT p.bundle_manifest_hash,b.manifest_hash,l.attempt_limit,
                  l.lease_seconds,l.heartbeat_seconds,r.state FROM ku_pins p
                  JOIN model_bundles b USING(bundle_id) JOIN job_leases l USING(request_id)
                  JOIN analysis_requests r USING(request_id) WHERE request_id=:r""",
            r=r,
        )
        assert pin.bundle_manifest_hash == pin.manifest_hash and len(pin.manifest_hash) == 32
        assert (pin.attempt_limit, pin.lease_seconds, pin.heartbeat_seconds, pin.state) == (
            3,
            30,
            5,
            "QUEUED",
        )
