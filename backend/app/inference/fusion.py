"""Inference-only M3/M4 and temperature application. Never fit or choose parameters."""

import math
from dataclasses import dataclass
from itertools import islice

from pydantic import ValidationError

from ..storage.transactions import Problem
from .bundle import Fusion
from .channels import Channel


@dataclass(frozen=True)
class Fused:
    mode: str
    status: str
    strategy: str | None
    score: float | None
    target: str | None
    calibration: str | None
    reason: str | None
    g: float | None = None
    temperature: float | None = None
    above_threshold: bool | None = None


def sigmoid(value):
    if not math.isfinite(value):
        raise ValueError("Finite logit required")
    if value >= 0:
        return 1 / (1 + math.exp(-value))
    e = math.exp(value)
    return e / (1 + e)


def combine(channels, spec):
    try:
        measured = tuple(Channel.model_validate(c) for c in islice(iter(channels), 3))
        if len(measured) != 2 or {c.kind for c in measured} != {"M1", "M2"}:
            raise ValueError("Exactly two channel states required")
        visual, audio = sorted(measured, key=lambda c: c.kind)
        usable = [c for c in (visual, audio) if c.status != "MISSING"]
        if not usable:
            return Fused("NONE", "ABSTAIN", None, None, None, None, "NO_USABLE_SIGNALS")
        if len(usable) == 1:
            only = usable[0]
            absent = audio if only.kind == "M1" else visual
            return Fused(
                "B1" if only.kind == "M1" else "B2",
                "DEGRADED",
                only.kind,
                None,
                only.channel,
                None,
                absent.reason + ";SINGLE_CHANNEL_UNCALIBRATED",
            )
        try:
            spec = Fusion.model_validate(spec.model_dump(), strict=True)
        except ValidationError:
            raise Problem(503, "FUSION_CALIBRATION_INVALID") from None
        p = spec.parameters
        if spec.strategy == "M3":
            if set(p) != {"bias", "visual", "audio"}:
                raise Problem(503, "FUSION_PARAMETERS_INVALID")
            g = None
            logit = math.fsum((p["bias"], p["visual"] * visual.logit, p["audio"] * audio.logit))
        else:
            if set(p) != {"gate_bias", "gate_visual", "gate_audio", "bias"}:
                raise Problem(503, "FUSION_PARAMETERS_INVALID")
            g = sigmoid(
                math.fsum(
                    (
                        p["gate_bias"],
                        p["gate_visual"] * visual.quality,
                        p["gate_audio"] * audio.quality,
                    )
                )
            )
            logit = math.fsum((g * visual.logit, (1 - g) * audio.logit, p["bias"]))
        score = sigmoid(logit / spec.temperature)
        degraded = any(c.status == "DEGRADED" for c in measured)
        return Fused(
            "B3",
            "DEGRADED" if degraded else "OK",
            spec.strategy,
            score,
            "OR",
            spec.calibration_version,
            "LOW_QUALITY" if degraded else None,
            g,
            spec.temperature,
            None if spec.threshold is None else score >= spec.threshold,
        )
    except (ValueError, TypeError, OverflowError, ValidationError):
        raise Problem(422, "INFERENCE_OUTPUT_INVALID") from None
