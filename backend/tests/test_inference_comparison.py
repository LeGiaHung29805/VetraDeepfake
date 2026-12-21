from dataclasses import replace
from uuid import uuid4

import pytest

from backend.app.inference.result import compose

from .inference_comparison import ComparisonPlan, Observed, observation
from .test_inference_parity import bind, channel, context, package


def protocol(tmp_path):
    bundle, _ = package(tmp_path)
    ctx = context(bundle)
    m = compose(ctx, bundle, bind(ctx, (channel("M1"), channel("M2"))))
    measured = Observed(m, "cpu", "float32")
    expected = observation("private-source-key", measured)
    plan = ComparisonPlan.lock(
        bundle_id=ctx.bundle_id,
        manifest_hash=ctx.manifest_hash,
        device="cpu",
        dtype="float32",
        synthetic=True,
        cases=(expected,),
    )
    return plan, measured


def test_tolerance_is_sealed_before_runtime_and_public_report_has_no_case_identifier(tmp_path):
    plan, m = protocol(tmp_path)
    seen = []

    def measure(key):
        seen.append(key)
        return m

    result = plan.run(measure)
    assert seen == ["private-source-key"] and result["parity"] == "PASS"
    assert result["source"] == "SYNTHETIC" and result["deployment_approval"] == "NOT_EVALUATED"
    assert "private-source-key" not in str(result) and str(
        m.measurement.context.request_id
    ) not in str(result)
    invalid = plan.model_copy(update={"tolerances": (0.5,) * 7})
    with pytest.raises(ValueError):
        invalid.run(measure)
    assert len(seen) == 1


def test_threshold_side_is_exact_even_if_p1_difference_is_within_tolerance(tmp_path):
    plan, m = protocol(tmp_path)
    m = replace(m, measurement=replace(m.measurement, above_threshold=True))
    result = plan.run(lambda key: m)
    assert result["parity"] == "FAIL"
    assert result["discrete_mismatches"]["above_threshold"] == 1
    assert result["max_absolute_error"]["p1"] == 0


@pytest.mark.parametrize("change", ["device", "dtype", "case", "bundle", "nonfinite", "failure"])
def test_incompatible_observation_is_never_a_parity_pass(tmp_path, change):
    plan, m = protocol(tmp_path)
    if change in ("device", "dtype"):
        m = replace(m, **{change: "cuda" if change == "device" else "float16"})
    elif change in ("case", "bundle"):
        ctx = m.measurement.context.model_copy(
            update={"source_sha256": "b" * 64} if change == "case" else {"bundle_id": uuid4()}
        )
        m = replace(m, measurement=replace(m.measurement, context=ctx))
    elif change == "nonfinite":
        t = m.measurement.technical.model_copy(update={"p1": float("nan")})
        m = replace(m, measurement=replace(m.measurement, technical=t))
    else:

        def failed(key):
            raise RuntimeError("private path C:/secret/model.pth")

        result = plan.run(failed)
        assert result["measurement_failures"] == 1 and "secret" not in str(result)
        assert result["max_absolute_error"]["p1"] is None
        assert result["numeric_samples"]["p1"] == 0
        return
    assert plan.run(lambda key: m)["parity"] == "FAIL"


def test_overflow_in_differences_is_reported_without_infinite_json_values(tmp_path):
    import json

    plan, m = protocol(tmp_path)
    expected = plan.cases[0].model_copy(update={"visual_logit": 1e308})
    plan = ComparisonPlan.lock(
        bundle_id=plan.bundle_id,
        manifest_hash=plan.manifest_hash,
        device=plan.device,
        dtype=plan.dtype,
        synthetic=True,
        cases=(expected,),
    )
    channels = (
        m.measurement.predictions[0].model_copy(update={"logit": -1e308}),
        m.measurement.predictions[1],
    )
    m = replace(m, measurement=replace(m.measurement, predictions=channels))
    report = plan.run(lambda key: m)
    assert report["parity"] == "FAIL" and report["nonfinite_differences"]["visual_logit"] == 1
    assert report["max_absolute_error"]["visual_logit"] is None
    json.dumps(report, allow_nan=False)
