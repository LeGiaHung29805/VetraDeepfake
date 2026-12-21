"""Data-only bundle validation. Never unpickle/import/execute candidate artifacts."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    ValidationError,
    field_validator,
    model_validator,
)

from ..storage.transactions import Problem, now
from .config import bounded_json, contained_file, unlinked


class Closed(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)


class FileRef(Closed):
    path: str = Field(min_length=1, max_length=256)
    sha256: str = Field(pattern="^[0-9a-f]{64}$")
    size: int = Field(ge=1)


class Identity(Closed):
    bundle_id: UUID
    environment: Literal["research", "inference-test"]
    pipeline_id: str = Field(min_length=1, max_length=100)
    synthetic: bool
    rights_ref: str = Field(min_length=1, max_length=200)
    approval_ref: str = Field(min_length=1, max_length=200)


class Branch(Closed):
    kind: Literal["M1", "M2"]
    target: Literal["VISUAL", "AUDIO"]
    model_version: str = Field(min_length=1, max_length=100)
    final: Literal[True]
    weights: FileRef
    class_order: tuple[Literal["REAL", "FAKE"], Literal["REAL", "FAKE"]]
    fake_logit_sign: Literal[-1, 1]
    transform_version: str = Field(min_length=1, max_length=100)
    transform_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    aggregation_version: str = Field(min_length=1, max_length=100)

    @field_validator("final", "fake_logit_sign", mode="before")
    @classmethod
    def literal_types(cls, value, info):
        expected = bool if info.field_name == "final" else int
        if type(value) is not expected:
            raise ValueError("Exact JSON literal type required")
        return value

    @model_validator(mode="after")
    def matches(self):
        if len(set(self.class_order)) != 2 or (self.kind == "M1") != (self.target == "VISUAL"):
            raise ValueError("Invalid branch semantics")
        return self


class Fusion(Closed):
    strategy: Literal["M3", "M4"]
    target: Literal["OR"]
    temperature: FiniteFloat = Field(gt=0)
    calibration_version: str = Field(min_length=1, max_length=100)
    quality_version: str = Field(min_length=1, max_length=100)
    parameters: dict[str, FiniteFloat] = Field(min_length=1, max_length=64)
    threshold: FiniteFloat | None = Field(ge=0, le=1)


class Handoff(Closed):
    selection: FileRef
    fusion_report: FileRef
    paired_test: FileRef


class Manifest(Closed):
    schema_version: Literal["inference-bundle/v1"]
    identity: Identity
    branches: tuple[Branch, Branch]
    fusion: Fusion
    handoff: Handoff

    @model_validator(mode="after")
    def exactly_two(self):
        if {b.kind for b in self.branches} != {"M1", "M2"}:
            raise ValueError("Exactly one final M1 and M2 required")
        return self


class Approval(Identity):
    manifest_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    report_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    scope: Literal["research-evaluation"]
    valid_until: AwareDatetime
    revoked: bool


class Catalog(Closed):
    schema_version: Literal[1]
    approvals: tuple[Approval, ...] = Field(max_length=1000)

    @field_validator("schema_version", mode="before")
    @classmethod
    def integer_version(cls, value):
        if type(value) is not int:
            raise ValueError("Integer schema version required")
        return value


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()


def fingerprint(path, *, limit):
    path = Path(path)
    try:
        if not unlinked(path) or not path.is_file() or not 0 < path.stat().st_size <= limit:
            raise ValueError("File limit")
        digest = hashlib.sha256()
        count = 0
        with path.open("rb") as stream:
            while part := stream.read(1048576):
                count += len(part)
                if count > limit:
                    raise ValueError("File grew beyond limit")
                digest.update(part)
        return digest.hexdigest(), count
    except (OSError, ValueError):
        raise Problem(503, "BUNDLE_ARTIFACT_INVALID") from None


@dataclass(frozen=True)
class VerifiedBundle:
    manifest: Manifest
    manifest_hash: bytes
    manifest_ref: str
    document_json: str


def validate(path, config, *, at=None):
    try:
        path = Path(path)
        relative = path.relative_to(config.bundle_root).as_posix()
        path = contained_file(config.bundle_root, relative)
        manifest = Manifest.model_validate_json(canonical(bounded_json(path)), strict=True)
        document = manifest.model_dump(mode="json")
        digest = hashlib.sha256(canonical(document)).digest()
        identity = manifest.identity
        if identity.environment != config.environment or identity.synthetic != config.synthetic:
            raise Problem(503, "BUNDLE_ENVIRONMENT_MISMATCH")
        catalog = Catalog.model_validate_json(
            canonical(bounded_json(config.approval_file)), strict=True
        )
        matches = [
            a
            for a in catalog.approvals
            if a.bundle_id == identity.bundle_id and a.environment == config.environment
        ]
        if len(matches) != 1:
            raise Problem(503, "BUNDLE_NOT_APPROVED")
        approval = matches[0]
        if approval.revoked or approval.valid_until <= (at or now()):
            raise Problem(503, "BUNDLE_REVOKED")
        if any(
            getattr(approval, name) != getattr(identity, name) for name in Identity.model_fields
        ):
            raise Problem(503, "BUNDLE_APPROVAL_MISMATCH")
        if approval.manifest_sha256 != digest.hex():
            raise Problem(503, "BUNDLE_HASH_MISMATCH")
        if fingerprint(config.report_file, limit=8388608)[0] != approval.report_sha256:
            raise Problem(503, "HANDOFF_REPORT_MISMATCH")
        files = [b.weights for b in manifest.branches] + [
            manifest.handoff.selection,
            manifest.handoff.fusion_report,
            manifest.handoff.paired_test,
        ]
        if (
            len({f.path for f in files}) != len(files)
            or sum(f.size for f in files) > config.max_bundle_bytes
        ):
            raise Problem(503, "BUNDLE_ARTIFACT_INVALID")
        for ref in files:
            if fingerprint(
                contained_file(path.parent, ref.path), limit=min(ref.size, config.max_bundle_bytes)
            ) != (ref.sha256, ref.size):
                raise Problem(503, "BUNDLE_ARTIFACT_INVALID")
        selected = bounded_json(contained_file(path.parent, manifest.handoff.selection.path))
        fused = bounded_json(contained_file(path.parent, manifest.handoff.fusion_report.path))
        paired = bounded_json(contained_file(path.parent, manifest.handoff.paired_test.path))
        if canonical(selected) != canonical(
            {
                "schema_version": 1,
                "pipeline_id": identity.pipeline_id,
                "branches": document["branches"],
            }
        ):
            raise Problem(503, "SELECTION_MISMATCH")
        if canonical(fused) != canonical(
            {
                "schema_version": 1,
                "pipeline_id": identity.pipeline_id,
                "fusion": document["fusion"],
            }
        ):
            raise Problem(503, "FUSION_HANDOFF_MISMATCH")
        if (
            set(paired)
            != {
                "schema_version",
                "pipeline_id",
                "selection_sha256",
                "fusion_sha256",
                "comparison_cases",
                "mismatches",
            }
            or type(paired["schema_version"]) is not int
            or paired["schema_version"] != 1
            or paired["pipeline_id"] != identity.pipeline_id
            or paired["selection_sha256"] != manifest.handoff.selection.sha256
            or paired["fusion_sha256"] != manifest.handoff.fusion_report.sha256
            or type(paired["comparison_cases"]) is not int
            or paired["comparison_cases"] < 1
            or type(paired["mismatches"]) is not int
            or paired["mismatches"] != 0
        ):
            raise Problem(503, "PAIRED_HANDOFF_MISMATCH")
        return VerifiedBundle(manifest, digest, relative, canonical(document).decode())
    except Problem:
        raise
    except (OSError, ValueError, TypeError, KeyError, ValidationError):
        raise Problem(503, "BUNDLE_INVALID") from None
