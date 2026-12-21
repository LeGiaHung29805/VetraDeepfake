"""Private per-generation scratch; never follow links or delete outside its root."""

import hashlib
import os
import re
import shutil
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from ..storage.db import one
from ..storage.transactions import Problem, now
from .config import unlinked

NAME = re.compile(r"job-(inference-test|research)-([0-9a-f]{32})-([1-9][0-9]{0,18})-[0-9a-f]{32}\Z")
MAX_MEDIA = 30 * 1024 * 1024


def attempt_root(config):
    root = config.workspace_root / "attempts"
    if not unlinked(root):
        raise Problem(503, "INFERENCE_WORKSPACE_INVALID")
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    return root.resolve()


def contained(root, path):
    root, path = Path(root), Path(path)
    # Verify the absolute target before every recursive delete on Windows.
    if (
        not root.is_absolute()
        or not path.is_absolute()
        or not NAME.fullmatch(path.name)
        or not unlinked(root)
        or not unlinked(path)
        or path.resolve().parent != root.resolve()
        or not path.is_dir()
    ):
        raise Problem(503, "INFERENCE_WORKSPACE_INVALID")
    return path.resolve()


def tree_size(path):
    pending, count, size = [(Path(path), 0)], 0, 0
    while pending:
        parent, depth = pending.pop()
        if depth > 8 or not unlinked(parent):
            raise Problem(503, "INFERENCE_WORKSPACE_INVALID")
        with os.scandir(parent) as entries:
            for entry in entries:
                count += 1
                if count > 4096:
                    raise Problem(503, "INFERENCE_TEMP_EXHAUSTED")
                if not unlinked(entry.path):
                    raise Problem(503, "INFERENCE_WORKSPACE_INVALID")
                if entry.is_dir(follow_symlinks=False):
                    pending.append((Path(entry.path), depth + 1))
                elif entry.is_file(follow_symlinks=False):
                    size += entry.stat(follow_symlinks=False).st_size
                else:
                    raise Problem(503, "INFERENCE_WORKSPACE_INVALID")
    return size


class Scratch:
    def __init__(self, config, job):
        self.root = attempt_root(config)
        self.path = (
            self.root
            / f"job-{config.environment}-{job.request_id.hex}-{job.generation}-{uuid4().hex}"
        )
        self.path.mkdir(mode=0o700)
        self.limit = config.temp_bytes

    def check(self):
        if tree_size(contained(self.root, self.path)) > self.limit:
            raise Problem(503, "INFERENCE_TEMP_EXHAUSTED")

    def remove(self):
        if not self.path.exists() and not self.path.is_symlink():
            return
        target = contained(self.root, self.path)
        tree_size(target)  # Reject junctions/reparse points anywhere below it.
        shutil.rmtree(target)


def copy_source(source, destination, expected):
    source, destination = Path(source), Path(destination)
    if not source.is_absolute() or not unlinked(source) or not source.is_file():
        raise Problem(503, "SOURCE_UNAVAILABLE")
    size, digest = 0, hashlib.sha256()
    try:
        with source.open("rb") as incoming, destination.open("xb") as output:
            while chunk := incoming.read(262144):
                size += len(chunk)
                if size > MAX_MEDIA:
                    raise Problem(422, "INFERENCE_SOURCE_SIZE")
                digest.update(chunk)
                output.write(chunk)
    except OSError:
        raise Problem(503, "SOURCE_UNAVAILABLE") from None
    if not size or digest.hexdigest() != expected:
        raise Problem(422, "INFERENCE_SOURCE_MISMATCH")


@contextmanager
def slot(config):
    """One host worker per private workspace, without a database connection/lock."""
    config.check_resources()
    path = config.workspace_root / ".worker.lock"
    if not unlinked(path):
        raise Problem(503, "INFERENCE_WORKSPACE_INVALID")
    with path.open("a+b") as stream:
        stream.seek(0, 2)
        if not stream.tell():
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False
            return
        try:
            yield True
        finally:
            stream.seek(0)
            if os.name == "nt":
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream, fcntl.LOCK_UN)


def reap(worker, config, *, at=None, limit=32):
    """Bounded scan. Active generation stays; unknown paths stay untouched."""
    from uuid import UUID

    if type(limit) is not int or not 1 <= limit <= 128:
        raise ValueError("Invalid reaper budget")
    at = at or now()
    root = attempt_root(config)
    result = {"scanned": 0, "deleted": 0, "blocked": 0}
    with os.scandir(root) as entries:
        for entry in entries:
            if result["scanned"] >= limit:
                break
            result["scanned"] += 1
            match = NAME.fullmatch(entry.name)
            if not match or match[1] != config.environment:
                continue
            with worker.connect() as c:
                active = one(
                    c,
                    """SELECT 1 FROM job_leases l JOIN analysis_requests r USING(request_id)
                    JOIN ku_pins p USING(request_id) WHERE request_id=:r AND generation=:g
                    AND p.environment=:env AND state='RUNNING' AND deleted_at IS NULL
                    AND lease_until>:at AND r.deadline>:at AND r.expires_at>:at""",
                    r=UUID(match[2]),
                    g=int(match[3]),
                    env=config.environment,
                    at=at,
                )
            if active:
                continue
            try:
                target = contained(root, Path(entry.path))
                tree_size(target)
                shutil.rmtree(target)
                result["deleted"] += 1
            except (OSError, Problem):
                result["blocked"] += 1
    return result
