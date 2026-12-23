"""Project trusted ML0 evidence into independent action scopes."""

from dataclasses import dataclass

from .engine import DEVICE, EMPTY, Scope

LABELS = frozenset(
    (
        "AUTH",
        "PAY",
        "APP",
        "PRESS",
        "FIRST",
        "MISMATCH",
        "UNVERIFIED_ORIGIN",
        "DUBBED",
        "DISCLOSE",
        "RECOVER",
        "REPOST",
        "SYNC",
    )
)


@dataclass(frozen=True)
class Observation:
    event_id: str
    action_ref: str
    source: str
    label: str
    aspect: str | None
    polarity: str
    evidence_ids: tuple[str, ...]
    extractor_version: str
    status: str = "ACTIVE"
    # Supplied by the trusted adapter after applying source-specific quality and rights.
    usable: bool = False
    actor: str | None = None
    target: str | None = None
    start_ms: int | None = None
    end_ms: int | None = None
    confidence: float | None = None


def valid_span(start, end):
    return (start is None and end is None) or (
        type(start) is int and type(end) is int and 0 <= start < end
    )


def project(observations, *, refs=()):
    fields = ("direct", "negated", "confirmed", "denied")
    groups = {}
    quotes = set()
    seen = set()
    for item in observations:
        if item.event_id in seen or not item.event_id or not item.action_ref:
            raise ValueError("Missing or duplicate evidence identity")
        seen.add(item.event_id)
        if item.status != "ACTIVE" or not item.usable:
            continue
        if not item.extractor_version or not item.evidence_ids or item.label not in LABELS:
            continue
        if not all(item.evidence_ids) or not valid_span(item.start_ms, item.end_ms):
            continue
        if item.aspect is not None and item.label != "APP":
            continue
        key = item.label
        if key == "APP":
            if item.aspect not in DEVICE:
                continue
            key = item.aspect
        if item.source == "SELF_REPORT":
            # DUBBED is a self-report. A sync measurement can only arrive via
            # a separate, versioned technical adapter (outside this projection).
            if key == "SYNC" or item.start_ms is not None or item.confidence is not None:
                continue
            field = {"YES": "confirmed", "NO": "denied"}.get(item.polarity)
        elif item.source in {"MANUAL", "ASR", "OCR"}:
            if key in {"MISMATCH", "SYNC", "DUBBED", "UNVERIFIED_ORIGIN"}:
                continue
            field = {"DIRECT": "direct", "NEGATED": "negated"}.get(item.polarity)
            if item.polarity == "QUOTED":
                quotes.add(item.action_ref)
        else:
            continue
        if field:
            groups.setdefault(item.action_ref, {}).setdefault(field, set()).add(key)
    return tuple(
        Scope(
            ref,
            quoted=ref in quotes,
            **{field: frozenset(groups.get(ref, {}).get(field, EMPTY)) for field in fields},
        )
        for ref in sorted(set(refs) | groups.keys() | quotes)
    )
