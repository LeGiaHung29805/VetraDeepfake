"""Second-stage selection by complete, unambiguous subject sets in the atelier corpus."""

import math
import re

from ..corpus import eligible, inventory
from ..generation import aliases, grounded
from ..pairs import digest, exact, fold, require
from ..retrieve import make_query, order, pack, requirements

# In this lab a negative focus or a correction cannot be safely interpreted as
# a search intent. M2 has to resolve it first. No inference of new facts here.
UNSAFE_FOCUS = re.compile(
    r"\b(khong|khoi|bo qua|thay vi|chang|dung|ngoai tru|chu|tru|"
    r"gia su|neu|hoac|hay la|dinh chinh|nham)\b"
)


def scope(view, denied):
    if view.get("route") != "lookup":
        return ()
    signals = view["signals"]
    query = view["query"]
    if UNSAFE_FOCUS.search(fold(query["Q0"])):
        return ()
    if make_query({"probe": query["Q0"], "signals": signals}) != query:
        return ()
    pool = view["legal"]
    if not pool or eligible(inventory(), signals, denied) != tuple(pool):
        return ()
    if len({c.key for c in pool}) != len(pool) or any(
        not c.permit("embed", denied) or not c.permit("generate", denied) for c in pool
    ):
        return ()
    needs = requirements(query["Q0"], pool)
    targets = [c for c in pool if c.topic in needs]
    if not targets or len(targets) > 3:
        return ()
    for card in targets:
        if sum(c.aspect == card.aspect for c in pool) != 1:
            return ()
    return tuple(targets)


def consensus(view, ranks, calibration, denied=(), limit=1200):
    """Compare weakest requested source to strongest outsider, never to a co-source.

    Keep the individual DEV score and separation floors from BM25 and dense.
    RRF is ordinal. Require the same complete leading set from all three lists
    and a strict boundary. A priority tiebreak must never turn into evidence.
    """
    targets = scope(view, denied)
    if not targets:
        return ()
    keys = {c.key for c in targets}
    priority = {c.key: c.priority for c in view["legal"]}
    for method in ("R2", "R3", "R4"):
        raw = ranks.get(method, {})
        if raw.keys() != priority.keys() or not all(
            math.isfinite(n) for n in raw.values()
        ):
            return ()
        floor = calibration.get(method)
        if not floor or not all(
            math.isfinite(floor[k]) and floor[k] >= 0 for k in ("margin", "score")
        ):
            return ()
        lowest = min(raw[k] for k in keys)
        rival = max((s for k, s in raw.items() if k not in keys), default=0)
        if lowest <= 0 or lowest <= rival:
            return ()
        if method != "R4" and (
            lowest < floor["score"] or lowest - rival < floor["margin"]
        ):
            return ()
    lookup = {c.key: c for c in targets}
    ordered = [lookup[k] for k in order(ranks["R4"], priority)[: len(keys)]]
    return pack(ordered, {c.topic for c in targets}, limit)


def prove(view, bundle, current, denied=(), receipt=None):
    """Validate a sealed G4a realization or a local excerpt, never a partial answer."""
    require(view["signals"] == current, "STALE")
    targets = scope(view, denied)
    require(
        bool(targets) and len(targets) == len(bundle) and set(targets) == set(bundle),
        "MISSING_SUPPORT",
    )
    by_topic = {c.topic: (k, c) for k, c in aliases(bundle).items()}
    if receipt is not None:
        exact(receipt, {"claims", "variants", "sources", "digest", "count"})
    claims = receipt["claims"] if receipt is not None else list(by_topic)
    variants = receipt["variants"] if receipt is not None else [0] * len(claims)
    sentences = []
    for topic, idx in zip(claims, variants, strict=True):
        require(topic in by_topic, "UNSUPPORTED_CLAIM")
        key, card = by_topic[topic]
        require(type(idx) is int and 0 <= idx < len(card.lines), "INVALID_VARIANT")
        sentences.append({"refs": [key], "text": card.lines[idx]})
    verified = grounded(
        {"sentences": sentences},
        aliases(bundle),
        set(by_topic),
        denied,
        signals=current,
    )
    if receipt is not None:
        require(digest(receipt) == digest(verified), "BAD_RECEIPT")
    return verified
