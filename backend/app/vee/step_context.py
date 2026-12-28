"""Per-call observation context. No persistence or application dependencies."""

from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import UTC, datetime

current = ContextVar("vee_observation", default=None)


@dataclass
class Batch:
    steps: list = field(default_factory=list)
    revision: int | None = None
    lookup: tuple | None = None
    silent: str | None = None
    excluded: bool = False
    specific: bool = False
    transition: bool = False
    repeat_pause: bool = False
    pause_winner: bool = False
    question_ms: int | None = None


def note(kind, reason, status="OK", *, index=None, ms=None, at=None, **context):
    batch = current.get()
    if batch is not None:
        batch.steps.append(
            {
                "kind": kind,
                "reason": reason,
                "status": status,
                "context": context,
                "work_index": index,
                "duration_ms": ms,
                "at": at or datetime.now(UTC),
            }
        )


def kb_failure(lookup, reason):
    batch = current.get()
    if batch is not None:
        batch.lookup = (lookup, reason)


def silent(reason):
    batch = current.get()
    if batch is not None:
        batch.silent = reason
