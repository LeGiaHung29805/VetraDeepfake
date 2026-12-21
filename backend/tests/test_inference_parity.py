"""IN03-IN05 TESTED_SYNTHETIC. Tolerance is locked before observations, not fitted."""

import math
from datetime import timedelta
from decimal import Decimal, localcontext
from uuid import uuid4

import pytest

from backend.app.inference.bundle import validate
from backend.app.inference.channels import Channel, normalize
from backend.app.inference.config import InferenceConfig
from backend.app.inference.fusion import combine
from backend.app.inference.result import Context, EvidenceReference, compose
from backend.app.storage.transactions import Problem, now

from .fakes.inference_bundles import fixture

ATOL = 0.00001


def package(tmp_path):
    path, manifests, _ = fixture(tmp_path, aggregation="mean-logit/v1")
    config = InferenceConfig.load(path, test=True)
    return validate(manifests[0], config), config


def channel(kind, z=2.0, q=0.8, *, missing=None):
    return Channel(
        kind=kind,
        channel="VISUAL" if kind == "M1" else "AUDIO",
        model_version="a" + kind,
        logit=None if missing else z,
        quality=None if missing else q,
        status="MISSING" if missing else "OK",
        reason=missing,
    )


def context(bundle):
    return Context(
        request_id=uuid4(),
        source_sha256="a" * 64,
        duration_ms=1000,
        synthetic=True,
        bundle_id=bundle.manifest.identity.bundle_id,
        manifest_hash=bundle.manifest_hash.hex(),
        environment="inference-test",
        expires_at=now() + timedelta(minutes=5),
    )


def bind(ctx, scores):
    return tuple(
        c.model_copy(
            update={
                "request_id": ctx.request_id,
                "source_sha256": ctx.source_sha256,
                "bundle_id": ctx.bundle_id,
                "manifest_hash": ctx.manifest_hash,
                "duration_ms": ctx.duration_ms,
            }
        )
        for c in scores
    )


@pytest.mark.parametrize(
    "zv,za,qv,qa,t",
    [
        (2.0, -1.0, 0.8, 0.2, 1.0),
        (0.0, 0.0, 0.0, 1.0, 2.0),
        (-4.0, 3.0, 1.0, 0.0, 0.5),
        (20.0, -20.0, 0.5, 0.5, 10.0),
    ],
)
@pytest.mark.parametrize("strategy", ["M3", "M4"])
def test_in03_fusion_matches_independent_decimal_reference(tmp_path, zv, za, qv, qa, t, strategy):
    bundle, _ = package(tmp_path)
    weights = (
        {"visual": 0.7, "audio": 1.2, "bias": -0.1}
        if strategy == "M3"
        else {"gate_bias": -0.3, "gate_visual": 1.2, "gate_audio": -0.8, "bias": 0.2}
    )
    spec = bundle.manifest.fusion.model_copy(
        update={"strategy": strategy, "parameters": weights, "temperature": t}
    )
    result = combine((channel("M1", zv, qv), channel("M2", za, qa)), spec)
    with localcontext() as ctx:
        ctx.prec = 60
        d = lambda x: Decimal(str(x))
        sigmoid = lambda x: Decimal(1) / (Decimal(1) + (-x).exp())
        if strategy == "M3":
            z = d(0.7) * d(zv) + d(1.2) * d(za) - d(0.1)
            assert result.g is None
        else:
            g = sigmoid(-d(0.3) + d(1.2) * d(qv) - d(0.8) * d(qa))
            z = g * d(zv) + (1 - g) * d(za) + d(0.2)
            assert abs(result.g - float(g)) <= ATOL
        expected = float(sigmoid(z / d(t)))
    assert abs(result.score - expected) <= ATOL
    assert (result.mode, result.status, result.strategy) == ("B3", "OK", strategy)


def test_dl02_class_order_and_sign_are_checked(tmp_path):
    bundle, _ = package(tmp_path)
    branch = bundle.manifest.branches[1].model_copy(
        update={"class_order": ("FAKE", "REAL"), "fake_logit_sign": -1}
    )
    data = {
        "class_order": ("FAKE", "REAL"),
        "windows": ({"start_ms": 0, "end_ms": 1000, "logits": (3.0, 1.0)},),
        "quality": 0.9,
    }
    assert normalize(branch, data, 1000).logit == 2
    data["windows"] = ({"start_ms": 0, "end_ms": 1000, "logits": (1.0, 3.0)},)
    assert normalize(branch, data, 1000).logit == -2
    with pytest.raises(Problem, match="CLASS_ORDER"):
        normalize(branch, data | {"class_order": ("REAL", "FAKE")}, 1000)
    with pytest.raises(Problem, match="LABELS"):
        normalize(branch.model_copy(update={"fake_logit_sign": 1}), data, 1000)


@pytest.mark.parametrize(
    "visual,audio,mode,strategy,status",
    [
        (True, True, "B3", "M3", "OK"),
        (True, False, "B1", "M1", "DEGRADED"),
        (False, True, "B2", "M2", "DEGRADED"),
        (False, False, "NONE", None, "ABSTAIN"),
    ],
)
def test_in04_all_channel_modes_and_closed_wire_schema(
    tmp_path, visual, audio, mode, strategy, status
):
    import json
    from pathlib import Path

    from jsonschema import Draft202012Validator

    bundle, _ = package(tmp_path)
    scores = (
        channel("M1", missing=None if visual else "NO_FACE"),
        channel("M2", missing=None if audio else "NO_VOICE"),
    )
    ctx = context(bundle)
    result = compose(ctx, bundle, bind(ctx, scores))
    wire = result.technical.wire()
    assert (wire["mode"], wire["strategy"], wire["status"]) == (mode, strategy, status)
    assert wire["category"] is None
    assert (wire["p1"] is not None) == (mode == "B3")
    assert ("fusion" in wire) == (mode == "B3")
    assert result.missing_reasons["evidence"] == "XAI_NOT_AVAILABLE"
    doc = json.loads(
        (Path(__file__).parents[2] / "contracts/ENG03_OpenAPI_v4.4.json").read_text(
            encoding="utf-8"
        )
    )
    schema = {"$ref": "#/components/schemas/Technical", "components": doc["components"]}
    Draft202012Validator(schema).validate(wire)
    assert "logit" not in json.dumps(wire) and "threshold" not in wire


def test_threshold_is_inclusive_and_single_channel_never_uses_b3_calibration(tmp_path):
    bundle, _ = package(tmp_path)
    spec = bundle.manifest.fusion.model_copy(
        update={
            "parameters": {"visual": 1.0, "audio": 1.0, "bias": 0.0},
            "threshold": 0.5,
            "temperature": 1.0,
        }
    )
    assert combine((channel("M1", 0.0), channel("M2", 0.0)), spec).above_threshold is True
    assert combine((channel("M1", 0.0), channel("M2", -1e-10)), spec).above_threshold is False
    single = combine((channel("M1"), channel("M2", missing="NO_VOICE")), spec)
    assert single.score is None and single.calibration is None and single.above_threshold is None


@pytest.mark.parametrize(
    "weights",
    [
        {},
        {"visual": 1.0, "audio": 1.0, "bias": 0.0, "sync": 1.0},
        {"visual": float("nan"), "audio": 1.0, "bias": 0.0},
    ],
)
def test_unknown_or_invalid_fusion_parameters_do_not_produce_a_score(tmp_path, weights):
    bundle, _ = package(tmp_path)
    with pytest.raises(Problem):
        combine(
            (channel("M1"), channel("M2")),
            bundle.manifest.fusion.model_copy(update={"parameters": weights}),
        )


def test_in05_evidence_is_bound_to_request_not_only_same_bytes(tmp_path):
    bundle, _ = package(tmp_path)
    ctx = context(bundle)
    ref = EvidenceReference(
        assessment_id=ctx.request_id,
        source_sha256=ctx.source_sha256,
        evidence_id=uuid4(),
        source="AUDIO",
        start_ms=0,
        end_ms=500,
        extractor_version="test-v1",
        expires_at=ctx.expires_at,
        illustrative=True,
    )
    scores = bind(ctx, (channel("M1"), channel("M2")))
    good = compose(ctx, bundle, scores, evidence=(ref,))
    assert good.evidence_ids == (ref.evidence_id,)
    with pytest.raises(Problem, match="EVIDENCE"):
        other = ctx.model_copy(update={"request_id": uuid4()})
        compose(other, bundle, bind(other, scores), evidence=(ref,))
    with pytest.raises(Problem):
        compose(ctx, bundle, scores, evidence=(ref.model_copy(update={"end_ms": 1001}),))
    assert compose(ctx, bundle, scores).technical.wire() == good.technical.wire()


def test_same_bytes_different_request_or_pinned_model_cannot_reuse_channel_result(tmp_path):
    bundle, _ = package(tmp_path)
    ctx = context(bundle)
    scores = bind(ctx, (channel("M1"), channel("M2")))
    with pytest.raises(Problem, match="CONTEXT"):
        compose(ctx.model_copy(update={"request_id": uuid4()}), bundle, scores)
    with pytest.raises(Problem, match="CONTEXT"):
        compose(ctx, bundle, (scores[0].model_copy(update={"model_version": "wrong"}), scores[1]))


def test_native_adapter_bindings_and_resource_failure_are_explicit(tmp_path):
    from backend.app.inference.channels import AdapterBinding, DecodedClip, NativeAdapter, measure

    bundle, config = package(tmp_path)
    ctx = context(bundle)
    clip = DecodedClip(
        request_id=ctx.request_id,
        source_sha256=ctx.source_sha256,
        duration_ms=1000,
        synthetic=True,
        payload=b"TEST_ONLY_DECODED",
    )

    def output(_clip):
        return {
            "class_order": ("REAL", "FAKE"),
            "quality": 0.7,
            "windows": ({"start_ms": 0, "end_ms": 1000, "logits": (1.0, 3.0)},),
        }

    adapters = {}
    for branch in bundle.manifest.branches:
        adapters[branch.kind] = NativeAdapter(
            AdapterBinding(
                kind=branch.kind,
                model_version=branch.model_version,
                weights_sha256=branch.weights.sha256,
                transform_version=branch.transform_version,
                transform_sha256=branch.transform_sha256,
                aggregation_version=branch.aggregation_version,
                quality_version=bundle.manifest.fusion.quality_version,
                class_order=branch.class_order,
                device="cpu",
                dtype="float32",
                synthetic=True,
            ),
            output,
        )
    scores = measure(clip, bundle, config, adapters)
    result = compose(ctx, bundle, scores)
    assert result.technical.mode == "B3" and result.context.request_id == ctx.request_id
    assert all(c.logit == 2 for c in scores)
    with pytest.raises(Problem, match="ADAPTER_UNAVAILABLE"):
        measure(clip, bundle, config, {})
    broken = dict(adapters)
    broken["M1"] = NativeAdapter(
        adapters["M1"].binding.model_copy(update={"transform_version": "other"}), output
    )
    with pytest.raises(Problem, match="ADAPTER_MISMATCH"):
        measure(clip, bundle, config, broken)
    broken["M1"] = NativeAdapter(
        adapters["M1"].binding.model_copy(update={"weights_sha256": "0" * 64}), output
    )
    with pytest.raises(Problem, match="ADAPTER_MISMATCH"):
        measure(clip, bundle, config, broken)
    with pytest.raises(Problem, match="ENVIRONMENT"):
        measure(clip.model_copy(update={"synthetic": False}), bundle, config, adapters)

    def oom(_):
        raise MemoryError("must never become NO_FACE")

    broken["M1"] = NativeAdapter(adapters["M1"].binding, oom)
    with pytest.raises(Problem, match="MEMORY_EXHAUSTED"):
        measure(clip, bundle, config, broken)
    for error, code in (
        (TimeoutError, "TIMEOUT"),
        (RuntimeError, "DEVICE_ERROR"),
        (ValueError, "OUTPUT_INVALID"),
    ):

        def fail(_, factory=error):
            raise factory("never become a missing channel")

        broken["M1"] = NativeAdapter(adapters["M1"].binding, fail)
        with pytest.raises(Problem, match=code):
            measure(clip, bundle, config, broken)


def test_calibration_and_sync_are_never_inferred(tmp_path):
    bundle, _ = package(tmp_path)
    scores = (channel("M1"), channel("M2"))
    for invalid in (
        {"temperature": 0.0},
        {"temperature": float("inf")},
        {"calibration_version": ""},
    ):
        with pytest.raises(Problem, match="CALIBRATION"):
            combine(scores, bundle.manifest.fusion.model_copy(update=invalid))
    params = {"gate_bias": math.log(3), "gate_visual": 0.0, "gate_audio": 0.0, "bias": 0.0}
    spec = bundle.manifest.fusion.model_copy(
        update={"strategy": "M4", "parameters": params, "temperature": 1.0}
    )
    fused = combine((channel("M1", 2.0), channel("M2", -1.0)), spec)
    assert abs(fused.g - 0.75) <= ATOL and abs(fused.score - 0.7772998611746911) <= ATOL
    with pytest.raises(Problem, match="PARAMETERS"):
        combine(scores, spec.model_copy(update={"parameters": params | {"sync": 0.25}}))


def test_expired_or_unbounded_evidence_never_creates_measurement(tmp_path):
    bundle, _ = package(tmp_path)
    ctx = context(bundle)
    scores = bind(ctx, (channel("M1"), channel("M2")))
    ref = EvidenceReference(
        assessment_id=ctx.request_id,
        source_sha256=ctx.source_sha256,
        evidence_id=uuid4(),
        source="AUDIO",
        start_ms=0,
        end_ms=200,
        extractor_version="test-1",
        expires_at=now() - timedelta(seconds=1),
        illustrative=True,
    )
    with pytest.raises(Problem, match="EVIDENCE"):
        compose(ctx, bundle, scores, evidence=(ref,))
    with pytest.raises(Problem, match="EVIDENCE"):
        compose(ctx, bundle, scores, evidence=(ref for _ in range(1002)))
    with pytest.raises(Problem, match="CONTEXT"):
        compose(ctx.model_copy(update={"duration_ms": 2000}), bundle, scores)


def test_wire_validation_runs_again_before_returning_data(tmp_path):
    bundle, _ = package(tmp_path)
    ctx = context(bundle)
    data = compose(ctx, bundle, bind(ctx, (channel("M1"), channel("M2"))))
    with pytest.raises(Problem, match="WIRE_INVALID"):
        data.technical.model_copy(update={"p1": float("nan")}).wire()


def test_duration_aggregation_and_degraded_quality(tmp_path):
    bundle, _ = package(tmp_path)
    branch = bundle.manifest.branches[0].model_copy(
        update={"aggregation_version": "duration-weighted-logit/v1"}
    )
    observed = {
        "class_order": ("REAL", "FAKE"),
        "quality": 0.2,
        "degraded": True,
        "reason": "LOW_QUALITY",
        "windows": (
            {"start_ms": 0, "end_ms": 250, "logits": (0.0, 0.0)},
            {"start_ms": 250, "end_ms": 1000, "logits": (0.0, 4.0)},
        ),
    }
    scored = normalize(branch, observed, 1000)
    assert scored.logit == 3 and scored.quality == 0.2 and scored.status == "DEGRADED"


def test_invalid_channel_measurement_is_failure_not_missing(tmp_path):
    bundle, _ = package(tmp_path)
    bad = {
        "class_order": ("REAL", "FAKE"),
        "quality": 0.7,
        "windows": ({"start_ms": 0, "end_ms": 1000, "logits": (0.0, math.inf)},),
    }
    with pytest.raises(Problem):
        normalize(bundle.manifest.branches[0], bad, 1000)
