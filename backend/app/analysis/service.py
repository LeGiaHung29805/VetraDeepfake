"""Synthetic-only media admission and owner projections for ENG03."""

import hashlib
import json
import shutil
import subprocess
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

from python_multipart.exceptions import MultipartParseError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser

from ..access.scope import owner
from ..storage.db import execute, one
from ..storage.transactions import Problem
from ..verification.presentation import job_state

MAX_BYTES = 30 * 1024 * 1024
MAX_BODY = MAX_BYTES + 65536
SAMPLES = Path(__file__).resolve().parents[3] / "frontend/public/samples"
TIMELINE = json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf8"))
# Keep the bundle hash independent of illustrative annotations and historical timelines.
FIXTURES = {digest: clip["file"] for digest, clip in TIMELINE["clips"].items()}
MANIFEST = json.dumps(FIXTURES, sort_keys=True, separators=(",", ":"))
HASH = hashlib.sha256(MANIFEST.encode()).digest()
VERSION = ("fixture", "demo-1", "probe-1", "c1", "fixture")


def seed(c):
    execute(
        c,
        """INSERT INTO model_bundles(manifest_hash,pipeline_id,model_version,transform_version,
    calibration_version,components,approval_ref,synthetic)
    VALUES(:h,:pipeline,:model,:transform,:cal,CAST(:manifest AS jsonb),:approval,true)
    ON CONFLICT (manifest_hash) DO NOTHING""",
        h=HASH,
        manifest=MANIFEST,
        pipeline=VERSION[0],
        model=VERSION[1],
        transform=VERSION[2],
        cal=VERSION[3],
        approval=VERSION[4],
    )
    bundle = one(c, "SELECT bundle_id FROM model_bundles WHERE manifest_hash=:h", h=HASH).bundle_id
    execute(c, "INSERT INTO model_pointers VALUES('fixture',:b,0) ON CONFLICT DO NOTHING", b=bundle)
    return bundle


def verify(c, bundle_id=None):
    predicate = (
        "bundle_id=:b"
        if bundle_id
        else "bundle_id=(SELECT bundle_id FROM model_pointers WHERE environment='fixture')"
    )
    b = one(
        c,
        """SELECT pipeline_id,model_version,transform_version,calibration_version,approval_ref
    FROM model_bundles WHERE synthetic AND manifest_hash=:h AND components=CAST(:manifest AS jsonb) AND """
        + predicate,
        b=bundle_id,
        h=HASH,
        manifest=MANIFEST,
    )
    if not b or tuple(b.values()) != VERSION:
        raise Problem(503, "MISSING_BUNDLE")


def sample(digest):
    name = FIXTURES.get(digest.hex())
    if not name:
        raise Problem(403, "FIXTURE_ONLY")
    path = SAMPLES / name
    try:
        if path.is_file() and hashlib.sha256(path.read_bytes()).digest() == digest:
            return path
    except OSError:
        pass
    raise Problem(503, "FIXTURE_UNAVAILABLE")


def ready(c, bundle_id=None, *, runtime=None, test=False, inference_config=None):
    from .runtime import Runtime

    runtime = runtime or Runtime.from_env()
    if runtime.mode == "real":
        from ..inference.readiness import require_ready

        require_ready(c, test=test, config=inference_config)
    runtime.check()
    verify(c, bundle_id)
    from ..storage.retention import policy

    policy(c)
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        raise Problem(503, "DECODER_UNAVAILABLE")
    for digest in FIXTURES:
        sample(bytes.fromhex(digest))


def validate_probe(size, meta):
    if size > MAX_BYTES:
        raise Problem(413, "MEDIA_SIZE")
    try:
        fmt = meta["format"]
        if not set(fmt["format_name"].split(",")) & {"webm", "mov", "mp4"}:
            raise Problem(415, "CONTAINER")
        streams = meta["streams"]
        video = False
        for s in [fmt, *streams]:
            duration = Decimal(s.get("duration", fmt["duration"]))
            if not duration.is_finite() or not 0 < duration <= 30:
                raise Problem(422, "DURATION")
            if s.get("codec_type") == "video":
                video = True
                w, h = s["width"], s["height"]
                if min(w, h) < 1 or w * h > 4096 * 2304:
                    raise Problem(422, "DIMENSIONS")
        if not video:
            raise Problem(422, "VIDEO_REQUIRED")
    except (InvalidOperation, TypeError, ValueError, KeyError):
        raise Problem(422, "INVALID_MEDIA") from None


@lru_cache(maxsize=32)
def _fixture_probe(path, digest, tool, tool_identity):
    """Keep metadata only. The allowlisted bytes and executable identify each entry."""
    # This cache is intentionally below the upload and local-copy hash checks.
    # Never cache user media, validation failures, the worker decode or its scores.
    raw = subprocess.check_output(
        [
            tool,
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
        timeout=5,
        stderr=subprocess.DEVNULL,
    )
    validate_probe(path.stat().st_size, json.loads(raw))
    return raw


def inspect(upload):
    if upload.size > MAX_BYTES:
        raise Problem(413, "MEDIA_SIZE")
    f = upload.file
    header = f.read(12)
    if header[4:8] != b"ftyp" and not header.startswith(bytes.fromhex("1a45dfa3")):
        raise Problem(415, "CONTAINER")
    f.seek(0)
    digest = hashlib.file_digest(f, "sha256").digest()
    # Only the verified local copy reaches native decoders.
    path = sample(digest)
    if not shutil.which("ffmpeg"):
        raise Problem(503, "DECODER_UNAVAILABLE")
    try:
        tool = shutil.which("ffprobe")
        if not tool:
            raise Problem(503, "PROBE_UNAVAILABLE")
        info = Path(tool).stat()
        raw = _fixture_probe(
            path,
            digest,
            tool,
            (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns),
        )
        # Re-apply the request limits to this upload, including on a cache hit.
        validate_probe(upload.size, json.loads(raw))
    except (OSError, subprocess.TimeoutExpired):
        raise Problem(503, "PROBE_UNAVAILABLE") from None
    except (subprocess.CalledProcessError, ValueError):
        raise Problem(422, "INVALID_MEDIA") from None
    return digest


class MediaParser(MultiPartParser):
    """Limit the binary part before spooling, including chunked HTTP requests."""

    finished = False
    media_bytes = 0

    def on_part_data(self, data, start, end):
        if self._current_part.file is not None:
            self.media_bytes += end - start
            if self.media_bytes > MAX_BYTES:
                raise MultiPartException("body_limit")
        super().on_part_data(data, start, end)

    def on_end(self):
        self.finished = True
        super().on_end()


async def parse(request):
    if (
        request.headers.get("content-type", "").split(";")[0].strip().lower()
        != "multipart/form-data"
    ):
        raise Problem(415, "MULTIPART_REQUIRED")

    async def bounded():
        total = 0
        async for chunk in request.stream():
            total += len(chunk)
            if total > MAX_BODY:
                raise MultiPartException("body_limit")
            yield chunk

    try:
        parser = MediaParser(
            request.headers, bounded(), max_files=1, max_fields=2, max_part_size=4096
        )
        form = await parser.parse()
    except (MultiPartException, MultipartParseError) as e:
        if getattr(e, "message", None) == "body_limit":
            raise Problem(413, "MEDIA_SIZE") from None
        raise Problem(400, "MULTIPART") from None
    try:
        media = form.get("media")
        ref = form.get("case_ref")
        explain = form.get("include_explanation", "false")
        if (
            not parser.finished
            or len(form) != len(form.multi_items())
            or set(form) - {"media", "include_explanation", "case_ref"}
            or not isinstance(media, UploadFile)
            or explain not in ("true", "false")
            or ref is not None
            and (not isinstance(ref, str) or not ref.strip())
        ):
            raise Problem(400, "MEDIA_FIELDS")

        return await run_in_threadpool(inspect, media), ref, explain == "true"
    finally:
        await form.close()


def assessment(c, a, r):
    row = owner(c, a, r, write=False)
    item = {
        "request_id": r,
        "state": row.state,
        "trace_id": row.trace_id,
        "simulated": row.synthetic,
    }
    t = one(
        c,
        """SELECT t.*,b.model_version,b.transform_version,p.release_id,
       COALESCE(
           (SELECT h.release_id FROM manual_release_heads h
            WHERE h.org_id=:org AND h.environment=p.environment AND h.locale=p.locale),
           (SELECT u.release_id FROM ku_current_release u
            WHERE u.environment=p.environment AND u.locale=p.locale),
           p.release_id
       ) IS DISTINCT FROM p.release_id AS knowledge_update_available,
       EXISTS(SELECT 1 FROM media_assets WHERE request_id=:r AND purge_state='LIVE' AND expires_at>now()) AS available
       FROM ku_pins p JOIN model_bundles b USING(bundle_id) LEFT JOIN p1_assessments t USING(request_id)
       WHERE p.request_id=:r""",
        r=r,
        org=row.org_id,
    )
    if t.knowledge_update_available:
        item["knowledge_update_available"] = True
    if t.release_id:
        item["release_id"] = t.release_id
    if row.reason_code:
        item["reason_code"] = row.reason_code
    if t.mode:
        technical = {
            "mode": t.mode,
            "status": t.status,
            "p1": t.score,
            "strategy": t.strategy,
            "category": None,
            "model_version": t.model_version,
            "preprocess_version": t.transform_version,
        }
        if t.calibration_version:
            technical["calibration_version"] = t.calibration_version
        if t.reason:
            technical["reason"] = t.reason
        from ..inference.records import recorded

        snapshot = recorded(c, r)
        if snapshot is not None:
            technical = snapshot.wire()
        item["technical"] = technical
        if not t.available:
            item["reason_code"] = "MEDIA_EXPIRED"
    item["vee_state"] = job_state(row.state, row.reason_code, t.mode, t.status)
    return item
