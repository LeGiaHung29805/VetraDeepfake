"""Metadata only. No persistent URL or byte access is granted by a manifest."""

from base64 import b64decode
from datetime import datetime
from hashlib import sha256
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..access import auth
from ..access.scope import owner
from ..analysis.service import TIMELINE
from ..evidence.timeline import segments_for
from ..storage.transactions import Problem, now

Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Millis = Annotated[int, Field(strict=True, ge=0, le=30000)]


class Asset(BaseModel):
    assessment_id: UUID
    asset_id: UUID
    source_sha256: Digest
    sha256: Digest
    expires_at: datetime
    content_type: str
    byte_length: int = Field(gt=0)

    def check(self, request_id, digest, payload):
        if self.assessment_id != request_id or self.source_sha256 != digest:
            raise Problem(404, "NOT_FOUND")
        if self.expires_at <= now():
            raise Problem(404, "ASSET_EXPIRED")
        if self.byte_length != len(payload) or self.sha256 != sha256(payload).hexdigest():
            raise Problem(422, "ASSET_MISMATCH")


class Heatmap(BaseModel):
    frame_ms: Millis
    crop: tuple[int, int, int, int]  # x, y, width, height in source pixels
    target_class: Literal["REAL", "FAKE"]
    model_version: str = Field(min_length=1)
    limitation: str = Field(min_length=1)
    asset: Asset

    @model_validator(mode="after")
    def valid_crop(self):
        x, y, w, h = self.crop
        if min(x, y) < 0 or min(w, h) <= 0 or self.asset.content_type != "image/png":
            raise ValueError("Invalid Grad-CAM")
        return self


class Waveform(BaseModel):
    sample_rate: int = Field(gt=0)
    bin_ms: int = Field(gt=0)
    asset: Asset


class Segment(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    source: Literal["VISUAL", "AUDIO", "ASR", "OCR", "MANUAL", "SYNC"]
    start_ms: Millis | None
    end_ms: Millis | None
    quality: float | None = Field(default=None, ge=0, le=1)
    heatmap: Heatmap | None = None
    waveform: Waveform | None = None
    mask_delta: float | None = None
    sync_valid: bool | None = None

    def check(self, duration_ms):
        a, b = self.start_ms, self.end_ms
        if self.source == "MANUAL" and a is None and b is None:
            seekable = False
        elif a is None or b is None or not 0 <= a < b <= duration_ms:
            raise Problem(422, "INVALID_INTERVAL")
        else:
            seekable = True
        if self.heatmap and (self.source != "VISUAL" or not a <= self.heatmap.frame_ms < b):
            raise Problem(422, "INVALID_FRAME")
        if self.mask_delta is not None and (self.source != "AUDIO" or b - a != 200):
            raise Problem(422, "INVALID_MASK")
        if self.waveform and self.source != "AUDIO":
            raise Problem(422, "INVALID_WAVEFORM")
        if self.source == "SYNC" and self.sync_valid is not True:
            raise Problem(422, "SYNC_UNAVAILABLE")
        return seekable


class EvidenceItem(Segment):
    id: UUID
    label: str
    illustrative: bool
    extractor_version: str
    seekable: bool


class Manifest(BaseModel):
    version: str
    assessment_id: UUID
    source_sha256: Digest
    synthetic: bool
    expires_at: datetime
    duration_ms: Millis
    channels: dict[str, Literal["available", "missing", "abstain"]]
    missing_reasons: dict[str, str]
    evidence: list[EvidenceItem]

    @model_validator(mode="after")
    def validate_items(self):
        for item in self.evidence:
            if item.check(self.duration_ms) != item.seekable:
                raise ValueError("Invalid seek state")
            for derived in (item.heatmap, item.waveform):
                if derived and (
                    derived.asset.assessment_id != self.assessment_id
                    or derived.asset.source_sha256 != self.source_sha256
                    or derived.asset.expires_at <= now()
                ):
                    raise ValueError("Invalid asset")
        return self


def clip_segments(clip, request_id, source_sha256, duration_ms, *, heatmap=None):
    """Adapt ENG03 clip output before persistence. Never infer a crop or a model version."""
    if clip["sha256"] != source_sha256 or clip["duration"] * 1000 != duration_ms:
        raise Problem(422, "CLIP_MISMATCH")
    xai = clip.get("xai") or {}
    segments = []
    if heatmap is not None:
        video = clip["video"]
        peak = video["peak"]
        times = video["times_ms"]
        if (
            not 0 <= peak < len(times)
            or times[peak] != heatmap.frame_ms
            or xai.get("gradcam_target") != heatmap.target_class
        ):
            raise Problem(422, "INVALID_FRAME")
        heatmap.asset.check(request_id, source_sha256, b64decode(xai["gradcam_png"], validate=True))
        # The map applies only at the scored frame, never to the following frames.
        segments.append(
            Segment(
                source="VISUAL",
                start_ms=heatmap.frame_ms,
                end_ms=heatmap.frame_ms + 1,
                quality=video["quality"],
                heatmap=heatmap,
            )
        )
    for window in xai.get("occlusion") or []:
        segments.append(
            Segment(
                source="AUDIO",
                start_ms=window["start_ms"],
                end_ms=window["end_ms"],
                mask_delta=window["delta"],
                quality=clip["audio"]["quality"],
            )
        )
    for segment in segments:
        segment.check(duration_ms)
    return sorted(segments, key=lambda segment: segment.start_ms)


def manifest(c, actor, r):
    case = owner(c, actor, r, write=False)
    if case.state != "COMPLETED":
        raise Problem(409, "ANALYSIS_NOT_READY")
    digest = case.source_sha256.hex()
    clip = TIMELINE["clips"].get(digest) if case.synthetic else None
    if not clip:
        raise Problem(404, "NO_MANIFEST")
    items = [
        EvidenceItem(
            id=s.evidence_id,
            label=s.label,
            source=s.source,
            start_ms=s.start_ms,
            end_ms=s.end_ms,
            illustrative=s.illustrative,
            extractor_version=s.extractor_version,
            seekable=True,
        )
        for s in segments_for(c, r)
    ]
    reasons = {"visual": "NO_FACE", "sync": "NOT_MEASURED"}
    if clip["channels"]["audio"] == "missing":
        reasons.update(audio="NO_TRACK", sync="NO_AUDIO")
    if not items:
        reasons["content"] = "NO_SEGMENT"
    return Manifest(
        version=TIMELINE["version"],
        assessment_id=case.request_id,
        synthetic=case.synthetic,
        source_sha256=digest,
        expires_at=case.expires_at,
        duration_ms=clip["duration_ms"],
        channels=clip["channels"],
        missing_reasons=reasons,
        evidence=items,
    )


def mount(router, db, test, Token):
    @router.get("/assessments/{request_id}/evidence", response_model=Manifest)
    def read_evidence(request_id: UUID, token: Token):
        with db.begin() as c:
            return manifest(c, auth.bearer(c, token, test), request_id)
