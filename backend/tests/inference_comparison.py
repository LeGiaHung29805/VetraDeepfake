"""T011: lock references and tolerances before calling an independent measurement path.

Only aggregate diagnostics are returned. This proves integration parity, never
permission to deploy a model, FPR/recall, or correctness of a reference dataset.
"""

import hashlib
import json
import math
import time
from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, Field, FiniteFloat, model_validator

from backend.app.inference.channels import Channel, Data
from backend.app.inference.result import Context, Measurement
from backend.app.storage.transactions import now

NUMBERS = (
    "visual_logit",
    "audio_logit",
    "visual_quality",
    "audio_quality",
    "g",
    "p1",
    "temperature",
)
DISCRETE = (
    "mode",
    "status",
    "strategy",
    "visual_status",
    "audio_status",
    "visual_reason",
    "audio_reason",
    "model_version",
    "preprocess_version",
    "calibration_version",
    "above_threshold",
)


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


class Expected(Data):
    key: str = Field(min_length=1, max_length=128)
    source_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    mode: Literal["B1", "B2", "B3", "NONE"]
    status: Literal["OK", "DEGRADED", "ABSTAIN"]
    strategy: Literal["M1", "M2", "M3", "M4"] | None
    visual_status: Literal["OK", "DEGRADED", "MISSING"]
    audio_status: Literal["OK", "DEGRADED", "MISSING"]
    visual_reason: str | None
    audio_reason: str | None
    model_version: str
    preprocess_version: str
    calibration_version: str | None
    above_threshold: bool | None
    visual_logit: FiniteFloat | None
    audio_logit: FiniteFloat | None
    visual_quality: FiniteFloat | None = Field(ge=0, le=1)
    audio_quality: FiniteFloat | None = Field(ge=0, le=1)
    g: FiniteFloat | None = Field(ge=0, le=1)
    p1: FiniteFloat | None = Field(ge=0, le=1)
    temperature: FiniteFloat | None = Field(gt=0)


@dataclass(frozen=True)
class Observed:
    measurement: Measurement
    device: str
    dtype: str


def observation(key, measured):
    m = measured.measurement
    context = Context.model_validate(m.context)
    t = m.technical
    t.wire()  # Revalidate NaN/model_copy and mode/null semantics.
    channels = tuple(Channel.model_validate(c) for c in m.predictions)
    if len(channels) != 2 or {c.kind for c in channels} != {"M1", "M2"}:
        raise ValueError("Invalid branch set")
    visual, audio = sorted(channels, key=lambda c: c.kind)
    if any(
        (c.request_id, c.bundle_id, c.manifest_hash, c.source_sha256, c.duration_ms)
        != (
            context.request_id,
            context.bundle_id,
            context.manifest_hash,
            context.source_sha256,
            context.duration_ms,
        )
        for c in channels
    ):
        raise ValueError("Observation channel binding mismatch")
    return Expected(
        key=key,
        source_sha256=context.source_sha256,
        mode=t.mode,
        status=t.status,
        strategy=t.strategy,
        visual_status=visual.status,
        audio_status=audio.status,
        visual_reason=visual.reason,
        audio_reason=audio.reason,
        model_version=t.model_version,
        preprocess_version=t.preprocess_version,
        calibration_version=t.calibration_version,
        above_threshold=m.above_threshold,
        visual_logit=visual.logit,
        audio_logit=audio.logit,
        visual_quality=visual.quality,
        audio_quality=audio.quality,
        g=t.fusion.g if t.fusion else None,
        p1=t.p1,
        temperature=t.fusion.temperature if t.fusion else None,
    )


class ComparisonPlan(Data):
    bundle_id: UUID
    manifest_hash: str = Field(pattern="^[0-9a-f]{64}$")
    device: Literal["cpu", "cuda"]
    dtype: Literal["float32", "float16"]
    synthetic: bool
    cases: tuple[Expected, ...] = Field(min_length=1, max_length=10000)
    tolerances: tuple[FiniteFloat, ...] = Field(min_length=7, max_length=7)
    reference_hash: str
    protocol_hash: str
    locked_at: AwareDatetime

    @model_validator(mode="after")
    def locked(self):
        if len({c.key for c in self.cases}) != len(self.cases) or any(
            x < 0 or x > 1 for x in self.tolerances
        ):
            raise ValueError("Invalid reference/tolerance set")
        if self.reference_hash != digest([c.model_dump(mode="json") for c in self.cases]):
            raise ValueError("References changed after lock")
        document = self.model_dump(mode="json", exclude={"protocol_hash"})
        if self.protocol_hash != digest(document):
            raise ValueError("Protocol changed after lock")
        return self

    @classmethod
    def lock(
        cls, *, bundle_id, manifest_hash, device, dtype, synthetic, cases, tolerances=(0.00001,) * 7
    ):
        cases = tuple(Expected.model_validate(c) for c in cases)
        values = {
            "bundle_id": bundle_id,
            "manifest_hash": manifest_hash,
            "device": device,
            "dtype": dtype,
            "synthetic": synthetic,
            "cases": cases,
            "tolerances": tuple(tolerances),
            "locked_at": now(),
            "reference_hash": digest([c.model_dump(mode="json") for c in cases]),
        }
        document = {
            **values,
            "bundle_id": str(bundle_id),
            "locked_at": values["locked_at"].isoformat(),
            "cases": [c.model_dump(mode="json") for c in cases],
        }
        # Pydantic JSON uses the same canonical UTC timestamp when computing the seal.
        document["locked_at"] = document["locked_at"].replace("+00:00", "Z")
        return cls(**values, protocol_hash=digest(document))

    def run(self, measure):
        plan = type(self).model_validate(self)
        started = time.monotonic()
        failures, maximum, numeric, discrete, binding = (
            0,
            {name: None for name in NUMBERS},
            {name: 0 for name in NUMBERS},
            {name: 0 for name in DISCRETE},
            0,
        )
        nonfinite = {name: 0 for name in NUMBERS}
        samples = {name: 0 for name in NUMBERS}
        unavailable = {name: 0 for name in NUMBERS}
        for expected in plan.cases:
            try:
                actual = measure(expected.key)  # Never supply expected scores to the runtime.
                if not isinstance(actual, Observed):
                    raise TypeError("Observed envelope required")
                ctx = Context.model_validate(actual.measurement.context)
                if (
                    ctx.bundle_id,
                    ctx.manifest_hash,
                    ctx.source_sha256,
                    ctx.synthetic,
                    ctx.environment,
                    actual.device,
                    actual.dtype,
                ) != (
                    plan.bundle_id,
                    plan.manifest_hash,
                    expected.source_sha256,
                    plan.synthetic,
                    "inference-test" if plan.synthetic else "research",
                    plan.device,
                    plan.dtype,
                ):
                    binding += 1
                    continue
                output = observation(expected.key, actual)
                for name, tolerance in zip(NUMBERS, plan.tolerances, strict=True):
                    left, right = getattr(expected, name), getattr(output, name)
                    if left is None or right is None:
                        numeric[name] += left is not right
                        unavailable[name] += 1
                    else:
                        samples[name] += 1
                        error = abs(left - right)
                        if not math.isfinite(error):
                            maximum[name] = None
                            nonfinite[name] += 1
                            numeric[name] += 1
                        else:
                            if not nonfinite[name]:
                                maximum[name] = max(maximum[name] or 0.0, error)
                            numeric[name] += error > tolerance
                for name in DISCRETE:
                    discrete[name] += getattr(expected, name) != getattr(output, name)
            except Exception:  # noqa: BLE001 - per-case boundary counts and redacts measurement failures.
                failures += 1
        passed = not (failures or binding or any(numeric.values()) or any(discrete.values()))
        return {
            "schema_version": "inference-comparison/v1",
            "protocol_hash": plan.protocol_hash,
            "reference_hash": plan.reference_hash,
            "manifest_hash": plan.manifest_hash,
            "device": plan.device,
            "dtype": plan.dtype,
            "source": "SYNTHETIC" if plan.synthetic else "MEASURED",
            "cases": len(plan.cases),
            "measurement_failures": failures,
            "binding_failures": binding,
            "numeric_mismatches": numeric,
            "discrete_mismatches": discrete,
            "max_absolute_error": maximum,
            "nonfinite_differences": nonfinite,
            "numeric_samples": samples,
            "numeric_unavailable": unavailable,
            "tolerances": dict(zip(NUMBERS, plan.tolerances, strict=True)),
            "parity": "PASS" if passed else "FAIL",
            "deployment_approval": "NOT_EVALUATED",
            "comparison_elapsed_ms": max(0, round((time.monotonic() - started) * 1000)),
        }
