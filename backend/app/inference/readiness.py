"""Read-only rollout gates; metadata verification never enables scoring or private uploads."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

from ..storage.db import one
from ..storage.transactions import Problem
from . import registry
from .config import ROOT, InferenceConfig


class InferenceReadiness(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal["inference-readiness/v1"] = "inference-readiness/v1"
    mode: Literal["fixture", "real"]
    state: Literal["BLOCKED"] = "BLOCKED"
    sample_mode: bool
    private_media_enabled: Literal[False] = False
    runtime_ready: Literal[False] = False
    config_state: Literal["MISSING", "INVALID", "VALID"] = "MISSING"
    handoff_state: Literal["MISSING", "PRESENT", "VERIFIED"] = "MISSING"
    bundle_state: Literal["MISSING", "REGISTERED", "VERIFIED", "INVALID"] = "MISSING"
    environment: Literal["research", "inference-test"] | None = None
    device: Literal["cpu", "cuda"] | None = None
    reasons: list[str]


def inspect(c, *, mode="fixture", test=False, config=None, deep=False):
    reasons = []
    result = InferenceReadiness(mode=mode, sample_mode=mode == "fixture", reasons=reasons)
    try:
        config = config or InferenceConfig.configured(test=test)
        if config.environment == "inference-test" and not test:
            raise Problem(503, "INFERENCE_CONFIG_INVALID")
        result.config_state = "VALID"
        result.environment = config.environment
        result.device = config.device
    except Problem as error:
        result.config_state = "MISSING" if error.code == "INFERENCE_CONFIG_MISSING" else "INVALID"
        reasons.append(error.code)
    report = config.report_file if config else ROOT / "reports/fusion-evaluation.md"
    if report.is_file() and not report.is_symlink():
        result.handoff_state = "PRESENT"
    else:
        reasons.append("HANDOFF_APPROVAL_MISSING")
    if config and result.config_state == "VALID":
        resources_available = True
        try:
            config.check_resources()
        except Problem as error:
            resources_available = False
            reasons.append(error.code)
        # Registration and storage availability are independent observations.
        # An I/O failure must never turn an existing registration into MISSING.
        try:
            row = one(
                c,
                """SELECT b.bundle_id FROM model_bundles b JOIN model_pointers p USING(bundle_id)
                WHERE p.environment=:env AND b.synthetic=:syn""",
                env=config.environment,
                syn=config.synthetic,
            )
            if not row:
                raise Problem(503, "MISSING_BUNDLE")
            result.bundle_state = "REGISTERED"
            if deep and resources_available:
                registry.resolve(c, config, row.bundle_id)
                result.bundle_state = "VERIFIED"
                result.handoff_state = "VERIFIED"
        except Problem as error:
            result.bundle_state = "INVALID" if result.bundle_state != "MISSING" else "MISSING"
            reasons.append(error.code)
    reasons.append("INFERENCE_RUNTIME_NOT_INTEGRATED")
    # T006-T012 are intentionally not implemented in US1.
    result.reasons = reasons
    return result


def require_ready(c, *, test=False, config=None):
    status = inspect(c, mode="real", test=test, config=config, deep=True)
    raise Problem(503, status.reasons[0])
