"""Bind measured signals to a case and project closed Technical v4.4 data.

Composition is pure: committing predictions/P1/outbox remains the T010 worker's
transaction. Reading diagnostics never computes or backfills missing numbers.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import islice
from types import MappingProxyType
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, Field, FiniteFloat, ValidationError, model_validator

from ..access.scope import owner
from ..evidence.media import Segment
from ..storage.db import one, rows
from ..storage.transactions import Problem, now
from .channels import Channel, Data
from .fusion import combine


class Context(Data):
    request_id: UUID
    source_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    duration_ms: int = Field(gt=0, le=30000)
    synthetic: bool
    bundle_id: UUID
    manifest_hash: str = Field(pattern="^[0-9a-f]{64}$")
    environment: Literal["research", "inference-test"]
    expires_at: AwareDatetime


class EvidenceReference(Data):
    assessment_id: UUID
    source_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    evidence_id: UUID
    source: Literal["VISUAL", "AUDIO", "ASR", "OCR", "SYNC", "MANUAL"]
    start_ms: int | None
    end_ms: int | None
    extractor_version: str = Field(min_length=1, max_length=100)
    expires_at: AwareDatetime
    illustrative: bool


def resolve_evidence(c, context, evidence_ids, *, at=None):
    """Resolve existing 005 IDs under their real case/digest before composition.

    A caller must never relabel a foreign EvidenceReference using the same bytes.
    Worker T010 must use this lookup inside its checked commit transaction.
    """
    context = Context.model_validate(context)
    ids = tuple(islice(iter(evidence_ids), 1001))
    if len(ids) > 1000 or any(not isinstance(i, UUID) for i in ids) or len(set(ids)) != len(ids):
        raise Problem(422, "INFERENCE_EVIDENCE_INVALID")
    if not ids:
        return ()
    at = at or now()
    records = rows(
        c,
        """SELECT e.*,r.source_sha256,
        LEAST(r.expires_at,coalesce(a.expires_at,r.expires_at),:expiry) AS available_until
        FROM evidence_items e JOIN analysis_requests r USING(request_id)
        LEFT JOIN media_assets a ON a.request_id=e.request_id AND a.asset_id=e.asset_id
        WHERE e.request_id=:r AND e.evidence_id=ANY(:ids) AND r.source_sha256=:sha
        AND r.deleted_at IS NULL AND r.expires_at>:at
        AND (e.asset_id IS NULL OR (a.purge_state='LIVE' AND a.expires_at>:at))""",
        r=context.request_id,
        ids=list(ids),
        sha=bytes.fromhex(context.source_sha256),
        at=at,
        expiry=context.expires_at,
    )
    if len(records) != len(ids) or any(r.duration_ms != context.duration_ms for r in records):
        raise Problem(422, "INFERENCE_EVIDENCE_MISMATCH")
    by_id = {r.evidence_id: r for r in records}
    return tuple(
        EvidenceReference(
            assessment_id=context.request_id,
            source_sha256=context.source_sha256,
            evidence_id=i,
            source=by_id[i].source,
            start_ms=by_id[i].start_ms,
            end_ms=by_id[i].end_ms,
            extractor_version=by_id[i].extractor_version,
            expires_at=by_id[i].available_until,
            illustrative=by_id[i].illustrative,
        )
        for i in ids
    )


class BranchWire(Data):
    channel: Literal["VISUAL", "AUDIO"]
    model_version: str = Field(min_length=1)
    quality: FiniteFloat | None = Field(ge=0, le=1)
    status: Literal["OK", "DEGRADED", "MISSING"]
    reason: str | None

    @model_validator(mode="after")
    def semantics(self):
        if (self.status == "MISSING") != (self.quality is None) or (self.status == "OK") != (
            self.reason is None
        ):
            raise ValueError("Inconsistent branch state")
        return self


class FusionWire(Data):
    variant: Literal["LOGISTIC", "GATED"]
    g: FiniteFloat | None = Field(ge=0, le=1)
    sync_valid: Literal[False] = False
    temperature: FiniteFloat = Field(gt=0)

    @model_validator(mode="after")
    def semantics(self):
        if (self.variant == "LOGISTIC") != (self.g is None):
            raise ValueError("Gate only for M4")
        return self


class TechnicalWire(Data):
    mode: Literal["B1", "B2", "B3", "NONE"]
    status: Literal["OK", "DEGRADED", "ABSTAIN"]
    strategy: Literal["M1", "M2", "M3", "M4"] | None
    p1: FiniteFloat | None = Field(ge=0, le=1)
    category: None = None
    model_version: str = Field(min_length=1)
    preprocess_version: str = Field(min_length=1)
    calibration_version: str | None = None
    reason: str | None = None
    branches: tuple[BranchWire, BranchWire]
    fusion: FusionWire | None = None

    @model_validator(mode="after")
    def semantics(self):
        if {b.channel for b in self.branches} != {"VISUAL", "AUDIO"}:
            raise ValueError("Exactly two branch states required")
        if self.mode == "B3":
            if (
                self.strategy not in ("M3", "M4")
                or self.p1 is None
                or not self.calibration_version
                or self.fusion is None
            ):
                raise ValueError("B3 requires calibrated fusion")
            if self.status not in ("OK", "DEGRADED"):
                raise ValueError("Invalid B3 status")
            if (self.strategy == "M3") != (self.fusion.variant == "LOGISTIC"):
                raise ValueError("Wrong fusion variant")
        elif self.p1 is not None or self.fusion is not None or self.calibration_version is not None:
            raise ValueError("No B3 calibration or score on single/missing channels")
        if self.mode == "NONE" and (self.strategy is not None or self.status != "ABSTAIN"):
            raise ValueError("Invalid abstention")
        if self.mode in ("B1", "B2") and (
            self.strategy != ("M1" if self.mode == "B1" else "M2") or self.status != "DEGRADED"
        ):
            raise ValueError("Invalid single-channel result")
        if self.status != "OK" and not self.reason:
            raise ValueError("Reason required")
        present = {b.channel for b in self.branches if b.status != "MISSING"}
        expected = {
            frozenset(): "NONE",
            frozenset({"VISUAL"}): "B1",
            frozenset({"AUDIO"}): "B2",
            frozenset({"VISUAL", "AUDIO"}): "B3",
        }[frozenset(present)]
        if self.mode != expected:
            raise ValueError("Mode does not match measured branches")
        return self

    def wire(self):
        try:
            data = type(self).model_validate(self).model_dump(mode="json")
        except ValidationError:
            raise Problem(422, "INFERENCE_WIRE_INVALID") from None
        for key in ("calibration_version", "reason", "fusion"):
            if data[key] is None:
                data.pop(key)
        # p1/category and Branch43 quality/reason nulls are semantically required.
        return data


@dataclass(frozen=True)
class Measurement:
    context: Context
    technical: TechnicalWire
    predictions: tuple[Channel, Channel]
    evidence_ids: tuple[UUID, ...]
    missing_reasons: Mapping[str, str]
    above_threshold: bool | None
    target: str | None

    def p1_row(self):
        t = self.technical
        return {
            "mode": t.mode,
            "status": t.status,
            "strategy": t.strategy,
            "score": t.p1,
            "target": self.target,
            "calibration": t.calibration_version,
            "reason": t.reason,
        }

    def prediction_rows(self):
        return tuple(
            {
                "branch": c.kind,
                "model_version": c.model_version,
                "channel": c.channel,
                "logit": c.logit,
                "quality": c.quality,
                "status": c.status,
                "reason": c.reason,
                "calibrated_score": None,
                "calibration_version": None,
                "latency_ms": c.latency_ms,
            }
            for c in self.predictions
        )


def compose(context, bundle, channels, *, evidence=(), at=None):
    try:
        context = Context.model_validate(context)
        identity = bundle.manifest.identity
        at = at or now()
        if (
            context.bundle_id != identity.bundle_id
            or context.manifest_hash != bundle.manifest_hash.hex()
            or context.environment != identity.environment
            or context.synthetic != identity.synthetic
            or context.synthetic != (context.environment == "inference-test")
            or context.expires_at <= at
        ):
            raise Problem(409, "INFERENCE_CONTEXT_MISMATCH")
        channels = tuple(
            sorted(
                (Channel.model_validate(c) for c in islice(iter(channels), 3)), key=lambda c: c.kind
            )
        )
        branches = {b.kind: b for b in bundle.manifest.branches}
        if any(
            c.model_version != branches[c.kind].model_version
            or c.request_id != context.request_id
            or c.source_sha256 != context.source_sha256
            or c.bundle_id != context.bundle_id
            or c.manifest_hash != context.manifest_hash
            or c.duration_ms != context.duration_ms
            for c in channels
        ):
            raise Problem(409, "INFERENCE_CONTEXT_MISMATCH")
        fused = combine(channels, bundle.manifest.fusion)
        candidates = tuple(islice(iter(evidence), 1001))
        if len(candidates) > 1000:
            raise Problem(422, "INFERENCE_EVIDENCE_INVALID")
        refs = tuple(EvidenceReference.model_validate(e) for e in candidates)
        if len(refs) > 1000 or len({r.evidence_id for r in refs}) != len(refs):
            raise Problem(422, "INFERENCE_EVIDENCE_INVALID")
        for ref in refs:
            if (
                ref.assessment_id != context.request_id
                or ref.source_sha256 != context.source_sha256
                or ref.expires_at <= at
                or ref.expires_at > context.expires_at
                or ref.illustrative
                and not context.synthetic
            ):
                raise Problem(422, "INFERENCE_EVIDENCE_MISMATCH")
            Segment(source=ref.source, start_ms=ref.start_ms, end_ms=ref.end_ms).check(
                context.duration_ms
            )
            if (
                ref.source in ("VISUAL", "AUDIO")
                and next(c for c in channels if c.channel == ref.source).status == "MISSING"
            ):
                raise Problem(422, "INFERENCE_EVIDENCE_MISMATCH")
        missing = {c.channel.lower(): c.reason for c in channels if c.status == "MISSING"}
        # Asset/XAI validation belongs to 005. A temporal reference alone proves no XAI.
        missing["evidence"] = "XAI_NOT_AVAILABLE"
        fusion = (
            None
            if fused.mode != "B3"
            else FusionWire(
                variant="LOGISTIC" if fused.strategy == "M3" else "GATED",
                g=fused.g,
                temperature=fused.temperature,
            )
        )
        technical = TechnicalWire(
            mode=fused.mode,
            status=fused.status,
            strategy=fused.strategy,
            p1=fused.score,
            model_version="|".join(c.model_version for c in channels),
            preprocess_version="|".join(b.transform_version for b in bundle.manifest.branches),
            calibration_version=fused.calibration,
            reason=fused.reason,
            branches=tuple(
                BranchWire(
                    channel=c.channel,
                    model_version=c.model_version,
                    quality=c.quality,
                    status=c.status,
                    reason=c.reason,
                )
                for c in channels
            ),
            fusion=fusion,
        )
        return Measurement(
            context,
            technical,
            channels,
            tuple(r.evidence_id for r in refs),
            MappingProxyType(missing),
            fused.above_threshold,
            fused.target,
        )
    except (ValueError, TypeError, StopIteration, ValidationError):
        raise Problem(422, "INFERENCE_OUTPUT_INVALID") from None


class SignalChannel(Data):
    channel: Literal["VISUAL", "AUDIO"]
    status: Literal["OK", "DEGRADED", "MISSING", "NOT_RECORDED"]
    model_version: str | None
    quality: FiniteFloat | None = Field(ge=0, le=1)
    reason: str | None


class SignalSummary(Data):
    schema_version: Literal["inference-signals/v1"] = "inference-signals/v1"
    request_id: UUID
    source: Literal["ILLUSTRATIVE", "TEST_ONLY", "MODEL"]
    mode: Literal["B1", "B2", "B3", "NONE"]
    status: Literal["OK", "DEGRADED", "ABSTAIN"]
    p1: FiniteFloat | None = Field(ge=0, le=1)
    channels: tuple[SignalChannel, SignalChannel]
    fusion_state: Literal["AVAILABLE", "NOT_RECORDED", "NOT_APPLICABLE"]
    fusion: FusionWire | None = None
    missing_reasons: dict[str, str]


def signals(c, actor, request_id):
    case = owner(c, actor, request_id, write=False)
    if case.state != "COMPLETED":
        raise Problem(409, "ANALYSIS_NOT_READY")
    p1 = one(c, "SELECT mode,status,score FROM p1_assessments WHERE request_id=:r", r=request_id)
    if not p1:
        raise Problem(409, "ANALYSIS_NOT_READY")
    pin = one(
        c,
        """SELECT p.environment,b.components FROM ku_pins p JOIN model_bundles b USING(bundle_id)
                  WHERE request_id=:r""",
        r=request_id,
    )
    if not pin:
        raise Problem(503, "INFERENCE_RESULT_INVALID")
    predictions = rows(
        c,
        """SELECT branch,model_version,channel,logit,quality,status,reason,latency_ms
                           FROM model_predictions WHERE request_id=:r ORDER BY branch,model_version LIMIT 3""",
        r=request_id,
    )
    by_kind = {}
    try:
        if len(predictions) > 2:
            raise ValueError("Too many branch records")
        if pin.environment not in ("fixture", "research", "inference-test") or case.synthetic != (
            pin.environment != "research"
        ):
            raise ValueError("Stored environment/source mismatch")
        for prediction in predictions:
            channel = Channel(
                kind=prediction.branch,
                channel=prediction.channel,
                model_version=prediction.model_version,
                logit=prediction.logit,
                quality=prediction.quality,
                status=prediction.status,
                reason=prediction.reason,
                latency_ms=prediction.latency_ms,
            )
            if channel.kind in by_kind:
                raise ValueError("Multiple versions within one immutable measurement")
            by_kind[channel.kind] = channel
        if by_kind and pin.environment != "fixture":
            expected = {
                b["kind"]: b["model_version"] for b in pin.components["manifest"]["branches"]
            }
            if set(by_kind) != {"M1", "M2"} or any(
                c.model_version != expected[k] for k, c in by_kind.items()
            ):
                raise ValueError("Predictions do not match pinned model versions")
        if len(by_kind) == 2:
            available = {c.channel for c in by_kind.values() if c.status != "MISSING"}
            expected_mode = {
                frozenset(): "NONE",
                frozenset({"VISUAL"}): "B1",
                frozenset({"AUDIO"}): "B2",
                frozenset({"VISUAL", "AUDIO"}): "B3",
            }[frozenset(available)]
            if p1.mode != expected_mode:
                raise ValueError("Stored P1/channel mismatch")
        missing = {}
        channels = []
        for kind, label in (("M1", "VISUAL"), ("M2", "AUDIO")):
            item = by_kind.get(kind)
            if item:
                channels.append(
                    SignalChannel(
                        channel=item.channel,
                        status=item.status,
                        model_version=item.model_version,
                        quality=item.quality,
                        reason=item.reason,
                    )
                )
            else:
                channels.append(
                    SignalChannel(
                        channel=label,
                        status="NOT_RECORDED",
                        model_version=None,
                        quality=None,
                        reason="MODEL_MEASUREMENTS_NOT_RECORDED",
                    )
                )
                missing[label.lower()] = "MODEL_MEASUREMENTS_NOT_RECORDED"
        from .records import recorded

        snapshot = recorded(c, request_id)
        if snapshot:
            saved = {b.channel: b for b in snapshot.branches}
            if len(by_kind) != 2 or any(
                (
                    saved[c.channel].model_version,
                    saved[c.channel].status,
                    saved[c.channel].quality,
                    saved[c.channel].reason,
                )
                != (c.model_version, c.status, c.quality, c.reason)
                for c in by_kind.values()
            ):
                raise ValueError("Stored branches do not match snapshot")
        if p1.mode == "B3" and snapshot is None:
            missing["fusion"] = "FUSION_METADATA_NOT_RECORDED"
        missing["evidence"] = "XAI_NOT_AVAILABLE"
        return SignalSummary(
            request_id=request_id,
            source="ILLUSTRATIVE"
            if pin.environment == "fixture"
            else "TEST_ONLY"
            if case.synthetic
            else "MODEL",
            mode=p1.mode,
            status=p1.status,
            p1=p1.score,
            channels=tuple(channels),
            fusion_state=("AVAILABLE" if snapshot else "NOT_RECORDED")
            if p1.mode == "B3"
            else "NOT_APPLICABLE",
            fusion=snapshot.fusion if snapshot else None,
            missing_reasons=missing,
        )
    except (ValueError, TypeError, KeyError, ValidationError):
        raise Problem(503, "INFERENCE_RESULT_INVALID") from None
