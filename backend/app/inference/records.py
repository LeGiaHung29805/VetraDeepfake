"""Immutable snapshots; legacy rows stay legacy rather than being recomputed."""

import json
from dataclasses import dataclass
from types import MappingProxyType

from pydantic import ValidationError

from ..storage.db import one, rows
from ..storage.transactions import Problem
from .channels import Channel
from .result import Context, Measurement, TechnicalWire


def _recorded(c, request_id):
    row = one(
        c,
        """SELECT i.*,p.mode,p.status,p.strategy,p.score,p.calibration_version,p.reason,p.target,
        b.model_version,b.transform_version,r.source_sha256 AS actual_sha,r.synthetic AS actual_syn,
        r.expires_at AS actual_expiry,k.bundle_id AS actual_bundle,k.bundle_manifest_hash AS actual_hash,
        k.environment AS actual_env
        FROM inference_results i JOIN p1_assessments p USING(request_id)
        JOIN analysis_requests r USING(request_id) JOIN ku_pins k USING(request_id)
        JOIN model_bundles b ON b.bundle_id=k.bundle_id WHERE request_id=:r""",
        r=request_id,
    )
    if row is None:
        return None
    try:
        t = TechnicalWire.model_validate_json(json.dumps(row.technical, allow_nan=False))
        if (
            (row.bundle_id, row.manifest_hash, row.source_sha256, row.synthetic, row.environment)
            != (row.actual_bundle, row.actual_hash, row.actual_sha, row.actual_syn, row.actual_env)
            or row.expires_at != row.actual_expiry
            or (t.mode, t.status, t.strategy, t.p1, t.calibration_version, t.reason)
            != (row.mode, row.status, row.strategy, row.score, row.calibration_version, row.reason)
            or (t.model_version, t.preprocess_version) != (row.model_version, row.transform_version)
        ):
            raise ValueError("Snapshot does not match immutable P1 and pin")
        return row, t
    except (ValueError, TypeError, ValidationError):
        raise Problem(503, "INFERENCE_RESULT_INVALID") from None


def recorded(c, request_id):
    value = _recorded(c, request_id)
    return value[1] if value else None


@dataclass(frozen=True)
class SavedMeasurement:
    measurement: Measurement
    device: str | None
    dtype: str | None
    ram_peak_bytes: int | None
    memory_kind: str


def read_measurement(c, request_id):
    """Private evaluator input. No recomputation; never returned by owner HTTP APIs."""
    value = _recorded(c, request_id)
    if value is None:
        raise Problem(409, "INFERENCE_RESULT_NOT_RECORDED")
    row, technical = value
    context = Context(
        request_id=request_id,
        bundle_id=row.bundle_id,
        manifest_hash=row.manifest_hash.hex(),
        source_sha256=row.source_sha256.hex(),
        duration_ms=row.duration_ms,
        synthetic=row.synthetic,
        environment=row.environment,
        expires_at=row.expires_at,
    )
    try:
        predictions = tuple(
            Channel(
                **dict(r),
                request_id=request_id,
                bundle_id=row.bundle_id,
                manifest_hash=context.manifest_hash,
                source_sha256=context.source_sha256,
                duration_ms=context.duration_ms,
            )
            for r in rows(
                c,
                """SELECT branch AS kind,channel,model_version,logit,quality,status,reason,latency_ms
                FROM model_predictions WHERE request_id=:r ORDER BY branch,model_version LIMIT 3""",
                r=request_id,
            )
        )
        if len(predictions) != 2 or {p.kind for p in predictions} != {"M1", "M2"}:
            raise ValueError("Invalid saved branch set")
        branches = {b.channel: b for b in technical.branches}
        if any(
            (p.model_version, p.status, p.quality, p.reason)
            != (
                branches[p.channel].model_version,
                branches[p.channel].status,
                branches[p.channel].quality,
                branches[p.channel].reason,
            )
            for p in predictions
        ):
            raise ValueError("Saved branch mismatch")
        measured = Measurement(
            context,
            technical,
            predictions,
            tuple(row.evidence_ids),
            MappingProxyType(row.missing_reasons),
            row.above_threshold,
            row.target,
        )
        return SavedMeasurement(
            measured, row.device, row.dtype, row.ram_peak_bytes, row.memory_kind
        )
    except (ValueError, TypeError, KeyError, ValidationError):
        raise Problem(503, "INFERENCE_RESULT_INVALID") from None
