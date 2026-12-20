"""Admission resources for fixture decoding; real inference remains gated by 010.

The workspace contains generated readiness probes only, never personal uploads.
No database rows or public URLs are created by these checks.
"""

import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from threading import Lock

from ..storage.transactions import Problem

PROBE_LOCK = Lock()


def default_root():
    return (
        Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir()))
        / "VetraDeepfake"
        / "fixture-probes"
    )


def check_private_workspace(root):
    root = Path(root)
    public = Path(__file__).resolve().parents[3] / "frontend"
    try:
        if root.is_symlink() or root.resolve().is_relative_to(public.resolve()):
            raise OSError("PUBLIC_WORKSPACE")
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
        # A fresh opaque directory also checks write, read and delete permissions.
        with tempfile.TemporaryDirectory(prefix="ready-", dir=root) as directory:
            target = Path(directory) / "probe"
            with target.open("xb") as output:
                output.write(b"vetra-readiness")
            if target.read_bytes() != b"vetra-readiness":
                raise OSError("READBACK")
            target.unlink()
    except OSError:
        raise Problem(503, "PRIVATE_STORAGE_UNAVAILABLE") from None


def probe_containers(root):
    """Exercise actual demux/decode of tiny generated MP4, MOV and WebM files."""
    from .service import validate_probe

    binaries = [shutil.which(name) for name in ("ffmpeg", "ffprobe")]
    if not all(binaries):
        raise Problem(503, "DECODER_UNAVAILABLE")
    ffmpeg, ffprobe = binaries
    result = {}
    try:
        with tempfile.TemporaryDirectory(prefix="containers-", dir=root) as directory:
            for suffix, codec in (("mp4", "mpeg4"), ("mov", "mpeg4"), ("webm", "libvpx-vp9")):
                path = Path(directory) / ("probe." + suffix)
                common = [ffmpeg, "-nostdin", "-v", "error"]
                subprocess.run(
                    common
                    + [
                        "-f",
                        "lavfi",
                        "-i",
                        "color=black:s=16x16:r=5:d=0.2",
                        "-c:v",
                        codec,
                        "-threads",
                        "1",
                        str(path),
                    ],
                    check=True,
                    timeout=5,
                    capture_output=True,
                )
                meta = subprocess.run(
                    [
                        ffprobe,
                        "-v",
                        "error",
                        "-protocol_whitelist",
                        "file",
                        "-show_entries",
                        "format=format_name,duration:stream=codec_type,width,height,duration",
                        "-of",
                        "json",
                        str(path),
                    ],
                    check=True,
                    timeout=5,
                    capture_output=True,
                )
                validate_probe(path.stat().st_size, json.loads(meta.stdout))
                subprocess.run(
                    common
                    + [
                        "-xerror",
                        "-protocol_whitelist",
                        "file",
                        "-threads",
                        "1",
                        "-i",
                        str(path),
                        "-f",
                        "null",
                        "-",
                    ],
                    check=True,
                    timeout=5,
                    capture_output=True,
                )
                result[suffix] = True
    except (OSError, ValueError, subprocess.SubprocessError, Problem):
        raise Problem(503, "CONTAINER_PROBE_FAILED") from None
    return result


@lru_cache(maxsize=8)
def verified_containers(root, tool_identity):
    # Cache only successful native probes, invalidating when a binary changes.
    return probe_containers(root)


@dataclass
class Runtime:
    mode: str = "fixture"
    capacity: int = 16
    workers: int = 1
    retry_after_s: int = 60
    probe_root: Path = field(default_factory=default_root)

    def __post_init__(self):
        if self.mode not in ("fixture", "real"):
            raise ValueError("VETRA_ANALYSIS_MODE must be fixture or real")
        if (
            not 1 <= self.capacity <= 1024
            or self.workers not in (1, 2, 4)
            or not 1 <= self.retry_after_s <= 3600
        ):
            raise ValueError("Invalid analysis capacity, workers or retry interval")

    @classmethod
    def from_env(cls):
        return cls(
            mode=os.environ.get("VETRA_ANALYSIS_MODE", "fixture"),
            capacity=int(os.environ.get("VETRA_ANALYSIS_QUEUE_CAPACITY", "16")),
            workers=int(os.environ.get("VETRA_ANALYSIS_WORKERS", "1")),
            retry_after_s=int(os.environ.get("VETRA_ANALYSIS_RETRY_AFTER_S", "60")),
            probe_root=Path(os.environ.get("VETRA_ANALYSIS_PROBE_ROOT", default_root())),
        )

    def check(self):
        if self.mode != "fixture":
            raise Problem(503, "REAL_INFERENCE_BLOCKED", retry_after_s=self.retry_after_s)
        check_private_workspace(self.probe_root)
        try:
            tools = tuple(
                (str(path), Path(path).stat().st_mtime_ns, Path(path).stat().st_size)
                for path in (shutil.which("ffmpeg"), shutil.which("ffprobe"))
                if path
            )
            if len(tools) != 2:
                raise Problem(503, "DECODER_UNAVAILABLE")
            with PROBE_LOCK:
                verified_containers(str(self.probe_root.resolve()), tools)
        except OSError:
            raise Problem(503, "DECODER_UNAVAILABLE") from None
