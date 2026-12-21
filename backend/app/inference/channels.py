"""Bounded channel normalization and an explicit seam for approved native adapters.

No adapter is installed by default. Candidate manifests never select Python code.
Decoded frames/audio and native transforms are supplied by trusted worker code.
"""

import math
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, ValidationError, model_validator

from ..storage.transactions import Problem


class Data(BaseModel):
    model_config = ConfigDict(
        extra="forbid", frozen=True, strict=True, revalidate_instances="always"
    )


class Window(Data):
    start_ms: int = Field(ge=0, lt=30000)
    end_ms: int = Field(gt=0, le=30000)
    logits: tuple[FiniteFloat, FiniteFloat]


class Observation(Data):
    class_order: tuple[Literal["REAL", "FAKE"], Literal["REAL", "FAKE"]]
    windows: tuple[Window, ...] = Field(max_length=900)
    quality: FiniteFloat | None = Field(ge=0, le=1)
    reason: Literal["NO_FACE", "NO_FRAMES", "NO_TRACK", "NO_VOICE", "LOW_QUALITY"] | None = None
    degraded: bool = False

    @model_validator(mode="after")
    def coherent(self):
        if not self.windows:
            if self.quality is not None or self.reason in (None, "LOW_QUALITY") or self.degraded:
                raise ValueError("Missing channel requires explicit absence, never a score")
        elif self.quality is None or (self.reason is not None) != self.degraded:
            raise ValueError("Usable channel requires quality and consistent degradation")
        elif self.reason not in (None, "LOW_QUALITY"):
            raise ValueError("Absence cannot have scored windows")
        return self


class Channel(Data):
    kind: Literal["M1", "M2"]
    channel: Literal["VISUAL", "AUDIO"]
    model_version: str = Field(min_length=1, max_length=100)
    status: Literal["OK", "DEGRADED", "MISSING"]
    logit: FiniteFloat | None
    quality: FiniteFloat | None = Field(ge=0, le=1)
    reason: Literal["NO_FACE", "NO_FRAMES", "NO_TRACK", "NO_VOICE", "LOW_QUALITY"] | None = None
    latency_ms: int | None = Field(default=None, ge=0)
    request_id: UUID | None = Field(default=None, repr=False)
    source_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$", repr=False)
    bundle_id: UUID | None = Field(default=None, repr=False)
    manifest_hash: str | None = Field(default=None, pattern="^[0-9a-f]{64}$", repr=False)
    duration_ms: int | None = Field(default=None, gt=0, le=30000, repr=False)

    @model_validator(mode="after")
    def coherent(self):
        if (self.kind == "M1") != (self.channel == "VISUAL"):
            raise ValueError("Channel identity mismatch")
        if self.status == "MISSING":
            if self.logit is not None or self.quality is not None or not self.reason:
                raise ValueError("No measurements for missing channels")
        elif self.logit is None or self.quality is None:
            raise ValueError("Usable channel requires finite measurements")
        if (self.status == "OK") != (self.reason is None):
            raise ValueError("Reason required exactly for missing/degraded channels")
        return self


def normalize(branch, observation, duration_ms, *, latency_ms=None):
    try:
        data = Observation.model_validate(observation)
        if type(duration_ms) is not int or not 0 < duration_ms <= 30000:
            raise ValueError("Invalid decoded duration")
        if data.class_order != branch.class_order:
            raise Problem(422, "CHANNEL_CLASS_ORDER_MISMATCH")
        # The sign orients raw (second - first) towards FAKE.
        expected_sign = 1 if branch.class_order == ("REAL", "FAKE") else -1
        if branch.fake_logit_sign != expected_sign:
            raise Problem(503, "BUNDLE_LABELS_INVALID")
        if branch.aggregation_version not in ("mean-logit/v1", "duration-weighted-logit/v1"):
            raise Problem(503, "AGGREGATION_UNAVAILABLE")
        if not data.windows:
            allowed = {"NO_FACE", "NO_FRAMES"} if branch.kind == "M1" else {"NO_TRACK", "NO_VOICE"}
            if data.reason not in allowed:
                raise ValueError("Wrong absence reason for channel")
            z = None
        else:
            spans = [(w.start_ms, w.end_ms) for w in data.windows]
            if spans != sorted(set(spans)) or any(not 0 <= a < b <= duration_ms for a, b in spans):
                raise ValueError("Invalid/duplicate/unsorted windows")
            margins = [branch.fake_logit_sign * (w.logits[1] - w.logits[0]) for w in data.windows]
            if branch.aggregation_version == "mean-logit/v1":
                z = math.fsum(x / len(margins) for x in margins)
            elif branch.aggregation_version == "duration-weighted-logit/v1":
                durations = [b - a for a, b in spans]
                total = sum(durations)
                z = math.fsum(x * (d / total) for x, d in zip(margins, durations, strict=True))
            else:
                raise Problem(503, "AGGREGATION_UNAVAILABLE")
        return Channel(
            kind=branch.kind,
            channel=branch.target,
            model_version=branch.model_version,
            status="MISSING" if not data.windows else "DEGRADED" if data.degraded else "OK",
            logit=z,
            quality=data.quality,
            reason=data.reason,
            latency_ms=latency_ms,
            duration_ms=duration_ms,
        )
    except (ValueError, TypeError, OverflowError, ValidationError):
        raise Problem(422, "INFERENCE_OUTPUT_INVALID") from None


class DecodedClip(Data):
    request_id: UUID
    source_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    duration_ms: int = Field(gt=0, le=30000)
    synthetic: bool
    payload: Any = Field(repr=False, exclude=True)


class AdapterBinding(Data):
    kind: Literal["M1", "M2"]
    model_version: str
    weights_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    transform_version: str
    transform_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    aggregation_version: str
    quality_version: str
    class_order: tuple[Literal["REAL", "FAKE"], Literal["REAL", "FAKE"]]
    device: Literal["cpu", "cuda"]
    dtype: Literal["float32", "float16"]
    synthetic: bool


@dataclass(frozen=True)
class NativeAdapter:
    binding: AdapterBinding
    extract_and_score: Callable[[DecodedClip], Observation | dict]


def measure(clip, bundle, config, adapters: Mapping[str, NativeAdapter]):
    """Run only pre-registered transforms/models with the pinned metadata and device.

    Worker must pass an already verified bundle and enforce lease/resources. No
    fallback, downloads, model deserialization or filesystem path comes from HTTP.
    """
    clip = DecodedClip.model_validate(clip)
    adapters = MappingProxyType(dict(adapters))
    identity = bundle.manifest.identity
    if (
        clip.synthetic != config.synthetic
        or identity.synthetic != config.synthetic
        or identity.environment != config.environment
    ):
        raise Problem(503, "INFERENCE_ENVIRONMENT_INVALID")
    results = []
    for branch in sorted(bundle.manifest.branches, key=lambda b: b.kind):
        adapter = adapters.get(branch.kind)
        if adapter is None:
            raise Problem(503, "CHANNEL_ADAPTER_UNAVAILABLE")
        expected = AdapterBinding(
            kind=branch.kind,
            model_version=branch.model_version,
            weights_sha256=branch.weights.sha256,
            transform_version=branch.transform_version,
            transform_sha256=branch.transform_sha256,
            aggregation_version=branch.aggregation_version,
            quality_version=bundle.manifest.fusion.quality_version,
            class_order=branch.class_order,
            device=config.device,
            dtype=config.dtype,
            synthetic=config.synthetic,
        )
        if adapter.binding != expected:
            raise Problem(503, "CHANNEL_ADAPTER_MISMATCH")
        started = time.perf_counter()
        try:
            observed = adapter.extract_and_score(clip)
        except MemoryError:
            raise Problem(503, "INFERENCE_MEMORY_EXHAUSTED") from None
        except TimeoutError:
            raise Problem(503, "INFERENCE_TIMEOUT") from None
        except (OSError, RuntimeError):
            raise Problem(503, "INFERENCE_DEVICE_ERROR") from None
        except (ValueError, TypeError):
            raise Problem(422, "INFERENCE_OUTPUT_INVALID") from None
        results.append(
            normalize(
                branch,
                observed,
                clip.duration_ms,
                latency_ms=max(0, round((time.perf_counter() - started) * 1000)),
            ).model_copy(
                update={
                    "request_id": clip.request_id,
                    "source_sha256": clip.source_sha256,
                    "bundle_id": identity.bundle_id,
                    "manifest_hash": bundle.manifest_hash.hex(),
                }
            )
        )
    return tuple(results)
