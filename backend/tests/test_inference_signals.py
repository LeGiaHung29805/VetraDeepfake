"""Owner projection of recorded measurements; no scoring request from the browser."""

from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.jobs.runner import run_once
from backend.app.main import create_app
from backend.app.storage.db import execute, one

from .test_analysis_lifecycle import W, upload
from .test_identity_consent import signup


def test_signals_are_owner_only_and_legacy_samples_never_get_invented_channels(env):
    a, b = [
        TestClient(create_app(env.app, test=True), base_url="https://testserver") for _ in range(2)
    ]
    ua = signup(a, "signal-owner-a")
    ub = signup(b, "signal-owner-b")
    accepted = upload(a, ua).json()
    r = accepted["request_id"]
    path = W + "/assessments/" + r + "/signals"
    assert (
        TestClient(create_app(env.app, test=True), base_url="https://testserver")
        .get(path)
        .status_code
        == 401
    )
    other = upload(b, ub).json()["request_id"]
    assert other != r
    assert a.get(path).status_code == 409
    assert run_once(env.worker)
    with env.app.connect() as c:
        before = dict(one(c, "SELECT * FROM p1_assessments WHERE request_id=:r", r=UUID(r)))
    result = a.get(path)
    assert result.status_code == 200
    body = result.json()
    assert body["source"] == "ILLUSTRATIVE" and body["p1"] == 0.79 and body["mode"] == "B3"
    assert {x["status"] for x in body["channels"]} == {"NOT_RECORDED"}
    assert all(x["quality"] is None for x in body["channels"])
    assert body["fusion_state"] == "NOT_RECORDED"
    assert not any(
        key in result.text
        for key in ("manifest_hash", "bundle_id", "logit", "threshold", "approval_ref")
    )
    assert b.get(path).status_code == 404
    assert run_once(env.worker)
    assert b.get(W + "/assessments/" + other + "/signals").json()["request_id"] == other
    assert a.post(path, json={"p1": 1}).status_code in (403, 405)
    with env.app.connect() as c:
        assert dict(one(c, "SELECT * FROM p1_assessments WHERE request_id=:r", r=UUID(r))) == before
    deleted = a.delete(
        W + "/jobs/" + r,
        headers={
            "Origin": "https://testserver",
            "X-CSRF-Token": ua["csrf_token"],
            "Idempotency-Key": uuid4().hex,
        },
    )
    assert deleted.status_code == 202 and a.get(path).status_code == 404


def test_recorded_predictions_are_projected_without_logits_or_recomputation(env):
    from backend.app.analysis.store import accept
    from backend.app.inference.result import signals
    from backend.app.jobs.leases import claim, complete

    from .fakes.inference import result

    with env.app.begin() as c:
        r = accept(c, env.a, "projection", bytes(32))
    with env.worker.begin() as c:
        job = claim(c, "fixture")
        for branch, channel, quality in [("M1", "VISUAL", 0.8), ("M2", "AUDIO", 0.7)]:
            execute(
                c,
                """INSERT INTO model_predictions(request_id,branch,model_version,channel,
                       logit,quality,status) VALUES(:r,:branch,'TEST_ONLY',:channel,2,:q,'OK')""",
                r=r,
                branch=branch,
                channel=channel,
                q=quality,
            )
        complete(c, job, result())
    with env.app.connect() as c:
        data = signals(c, env.a, r)
    assert [x.quality for x in data.channels] == [0.8, 0.7]
    assert data.source == "ILLUSTRATIVE" and data.fusion_state == "NOT_RECORDED"
    assert "logit" not in data.model_dump_json()


def test_in05_context_changes_keep_p1_immutable_on_existing_002_flow(env):
    from .test_context_store import opened, turn

    r = opened(env)
    with env.app.connect() as c:
        before = dict(one(c, "SELECT * FROM p1_assessments WHERE request_id=:r", r=r))
    turn(env, r, 0, "finalize")
    turn(env, r, 1, "reopen", revision=1)
    turn(env, r, 2, "finalize")
    with env.app.connect() as c:
        assert dict(one(c, "SELECT * FROM p1_assessments WHERE request_id=:r", r=r)) == before


def test_nonfixture_policy_and_evidence_integration_remain_explicitly_unsupported(env, tmp_path):
    from backend.app.analysis.store import accept
    from backend.app.evidence.media import manifest
    from backend.app.inference import registry
    from backend.app.inference.result import signals
    from backend.app.jobs.leases import claim, complete
    from backend.app.storage.transactions import Problem
    from backend.app.verification.service import FixturePolicy

    from .test_inference_parity import bind, channel, context, package

    bundle, config = package(tmp_path)
    with env.migrate.begin() as c:
        bid = registry.install(c, config, config.bundle_root / "a/bundle.json")
        registry.activate(c, config, bid, expected_version=None)
    verifier = lambda c, b: registry.resolve(c, config, b)
    with env.app.begin() as c:
        r = accept(
            c,
            env.a,
            "numeric-test",
            bytes.fromhex("a" * 64),
            environment="inference-test",
            inference_config=config,
            verify_bundle=verifier,
        )
    ctx = context(bundle).model_copy(update={"request_id": r})
    from backend.app.inference.result import compose

    measured = compose(ctx, bundle, bind(ctx, (channel("M1"), channel("M2"))))
    with env.worker.begin() as c:
        job = claim(c, "test-only", environment="inference-test", verify_bundle=verifier)
        for row in measured.prediction_rows():
            execute(
                c,
                """INSERT INTO model_predictions(request_id,branch,model_version,channel,logit,quality,status,reason,inference_generation)
                       VALUES(:r,:branch,:model_version,:channel,:logit,:quality,:status,:reason,:generation)""",
                r=r,
                generation=job.generation,
                **row,
            )
        complete(c, job, measured.p1_row(), verify_bundle=verifier)
    with env.app.connect() as c:
        assert signals(c, env.a, r).source == "TEST_ONLY"
        import json
        from pathlib import Path

        from jsonschema import Draft202012Validator
        from starlette.requests import Request

        from backend.app.analysis.service import assessment
        from backend.app.verification.presentation import wire_response

        document = json.loads(
            (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
                encoding="utf-8"
            )
        )
        public = wire_response(
            Request(
                {
                    "type": "http",
                    "method": "GET",
                    "path": "/api/v1/deepfake/jobs/" + str(r),
                    "headers": [],
                }
            ),
            assessment(c, env.a, r),
        )
        Draft202012Validator(
            {"$ref": "#/components/schemas/Assessment", "components": document["components"]}
        ).validate(json.loads(json.dumps(public, default=str)))
        with pytest.raises(Problem, match="UNSUPPORTED_PIN"):
            FixturePolicy(c, r)
        with pytest.raises(Problem, match="NO_MANIFEST"):
            manifest(c, env.a, r)


def test_foreign_evidence_id_is_rejected_even_when_bytes_and_supplied_metadata_match(env, tmp_path):
    from backend.app.analysis.store import accept
    from backend.app.inference import registry
    from backend.app.inference.result import resolve_evidence
    from backend.app.storage.transactions import Problem

    from .test_inference_parity import context, package

    bundle, config = package(tmp_path)
    with env.migrate.begin() as c:
        bid = registry.install(c, config, config.bundle_root / "a/bundle.json")
        registry.activate(c, config, bid, expected_version=None)
    verifier = lambda c, b: registry.resolve(c, config, b)
    with env.app.begin() as c:
        ra, rb = [
            accept(
                c,
                a,
                str(uuid4()),
                bytes.fromhex("a" * 64),
                environment="inference-test",
                inference_config=config,
                verify_bundle=verifier,
            )
            for a in (env.a, env.b)
        ]
    with env.worker.begin() as c:
        eid = execute(
            c,
            """INSERT INTO evidence_items(request_id,source,start_ms,end_ms,duration_ms,
                  label,extractor_version,illustrative) VALUES(:r,'ASR',0,200,1000,'TEST_ONLY','test-1',true)
                  RETURNING evidence_id""",
            r=ra,
        ).scalar_one()
    with env.app.connect() as c:
        assert (
            resolve_evidence(c, context(bundle).model_copy(update={"request_id": ra}), [eid])[
                0
            ].evidence_id
            == eid
        )
        with pytest.raises(Problem, match="EVIDENCE_MISMATCH"):
            resolve_evidence(c, context(bundle).model_copy(update={"request_id": rb}), [eid])
