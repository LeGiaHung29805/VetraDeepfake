"""Explicit, isolated inference configuration. No runtime installation or fallback."""

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from ..storage.transactions import Problem

ROOT = Path(__file__).resolve().parents[3]


def unlinked(path):
    """Reject symlinks and Windows reparse points, including ancestor junctions."""
    try:
        return not any(
            p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & 0x400
            for p in (Path(path), *Path(path).parents)
            if p.exists() or p.is_symlink()
        )
    except OSError:
        return False


def bounded_json(path, limit=1048576):
    path = Path(path)
    try:
        if not unlinked(path) or not path.is_file() or path.stat().st_size > limit:
            raise ValueError("Invalid JSON input")
        with path.open("rb") as stream:
            payload = stream.read(limit + 1)
        if len(payload) > limit:
            raise ValueError("JSON grew beyond limit")

        def unique(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError("Duplicate key")
                result[key] = value
            return result

        return json.loads(payload, object_pairs_hook=unique)
    except (OSError, ValueError, RecursionError):
        raise Problem(503, "INFERENCE_CONFIG_INVALID") from None


def contained_file(root, relative):
    if not unlinked(root):
        raise Problem(503, "BUNDLE_PATH_INVALID")
    root = Path(root).resolve()
    # Manifest paths are portable relative POSIX paths, never URLs or OS paths.
    if not isinstance(relative, str) or not relative or "\\" in relative or ":" in relative:
        raise Problem(503, "BUNDLE_PATH_INVALID")
    parts = relative.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise Problem(503, "BUNDLE_PATH_INVALID")
    target = root
    for part in parts:
        target /= part
        if not unlinked(target):
            raise Problem(503, "BUNDLE_PATH_INVALID")
    if not target.resolve().is_relative_to(root) or not target.is_file():
        raise Problem(503, "BUNDLE_PATH_INVALID")
    return target


class InferenceConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    environment: Literal["research", "inference-test"]
    synthetic: bool
    device: Literal["cpu", "cuda"]
    dtype: Literal["float32", "float16"]
    bundle_root: Path
    workspace_root: Path
    approval_file: Path
    report_file: Path
    workers: int = Field(ge=1, le=4)
    threads: int = Field(ge=1, le=16)
    job_timeout_s: int = Field(ge=1, le=600)
    lease_s: int = Field(ge=5, le=120)
    heartbeat_s: int = Field(ge=1, le=30)
    max_attempts: int = Field(ge=1, le=3)
    ram_bytes: int = Field(ge=16777216, le=1099511627776)
    vram_bytes: int = Field(ge=0, le=1099511627776)
    temp_bytes: int = Field(ge=31457280, le=1099511627776)
    max_bundle_bytes: int = Field(ge=1, le=21474836480)

    @model_validator(mode="after")
    def coherent(self):
        if self.heartbeat_s * 2 >= self.lease_s or self.lease_s > self.job_timeout_s:
            raise ValueError("Invalid lease budget")
        if self.device == "cpu" and (self.vram_bytes or self.dtype != "float32"):
            raise ValueError("Invalid CPU settings")
        if self.device == "cuda" and not self.vram_bytes:
            raise ValueError("Explicit VRAM required")
        if self.synthetic != (self.environment == "inference-test"):
            raise ValueError("Environment/source mismatch")
        paths = [self.bundle_root, self.workspace_root, self.approval_file, self.report_file]
        for item in paths:
            if not item.is_absolute() or not unlinked(item):
                raise ValueError("Absolute non-symlink paths required")
            if item.resolve().is_relative_to((ROOT / "frontend").resolve()):
                raise ValueError("Public storage forbidden")
        bundle, workspace = self.bundle_root.resolve(), self.workspace_root.resolve()
        if bundle.is_relative_to(workspace) or workspace.is_relative_to(bundle):
            raise ValueError("Separate bundle/workspace roots required")
        from ..analysis.runtime import default_root

        fixture_root = Path(os.environ.get("VETRA_ANALYSIS_PROBE_ROOT", default_root())).resolve()
        if any(
            x.is_relative_to(fixture_root) or fixture_root.is_relative_to(x)
            for x in (bundle, workspace)
        ):
            raise ValueError("Fixture storage must remain separate")
        if any(
            x.resolve().is_relative_to(parent)
            for parent in (bundle, workspace)
            for x in (self.approval_file, self.report_file)
        ):
            raise ValueError("Approval must be outside the candidate bundle")
        return self

    @classmethod
    def load(cls, path, *, test=False):
        try:
            doc = bounded_json(path, 65536)
            # JSON paths are strings, all other scalar fields remain strict.
            for key in ("bundle_root", "workspace_root", "approval_file", "report_file"):
                doc[key] = Path(doc[key])
            result = cls.model_validate(doc, strict=True)
            if result.environment == "inference-test" and not test:
                raise ValueError("Test environment requires test database")
            return result
        except (KeyError, TypeError, ValueError, ValidationError):
            raise Problem(503, "INFERENCE_CONFIG_INVALID") from None

    @classmethod
    def configured(cls, *, test=False):
        path = os.environ.get("VETRA_INFERENCE_CONFIG")
        if not path:
            raise Problem(503, "INFERENCE_CONFIG_MISSING")
        return cls.load(path, test=test)

    def check_resources(self):
        if not unlinked(self.bundle_root) or not self.bundle_root.is_dir():
            raise Problem(503, "BUNDLE_STORAGE_UNAVAILABLE")
        try:
            if not unlinked(self.workspace_root):
                raise OSError("Linked workspace")
            self.workspace_root.mkdir(parents=True, exist_ok=True, mode=0o700)
            if shutil.disk_usage(self.workspace_root).free < self.temp_bytes:
                raise OSError("Insufficient temporary space")
            with tempfile.TemporaryDirectory(prefix="probe-", dir=self.workspace_root) as folder:
                probe = Path(folder) / "readback"
                probe.write_bytes(b"inference-readiness")
                if probe.read_bytes() != b"inference-readiness":
                    raise OSError("Readback failed")
                probe.unlink()
        except OSError:
            raise Problem(503, "INFERENCE_RESOURCES_UNAVAILABLE") from None
