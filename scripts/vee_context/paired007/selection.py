"""Second, disjoint selection diagnostic. No generated prose and no session writes."""

import re
from dataclasses import replace

from ..grounding.consensus import UNSAFE_FOCUS
from ..pairs import fold, require
from ..retrieve import order, pack, requirements, reranked, scores


def unsafe_focus(probe):
    # Interpret only accented, unambiguous forms before the conservative folded check.
    text = probe.casefold()
    text = re.sub(r"\bứng\s+dụng\b|\bdùng\b", " phần mềm ", text)
    text = re.sub(r"\bchứ(?:\s+ạ)?\s*\?\s*$", " ", text)
    return bool(UNSAFE_FOCUS.search(fold(text)))


def local_patch(item):
    if not item.query or unsafe_focus(item.row.probe):
        return ()
    return pack(item.pool, requirements(item.row.probe, item.pool))


def shortlist(item):
    require(
        item.action == "VERIFY" and item.query and 2 <= len(item.pool) <= 5, "BAD_POOL"
    )
    priority = {c.key: c.priority for c in item.pool}
    index = {c.key: c for c in item.pool}
    ranked = order(scores(item.pool, "K2", item.query, {})["R2"], priority)
    require(set(ranked) == set(index), "INCOMPLETE_POOL")
    return {f"s{i}": index[k] for i, k in enumerate(ranked)}


def proposal(item, refs, value):
    ids = reranked(value, refs)
    selected = tuple(refs[k] for k in ids)
    require(all(c in item.pool and c.permit("generate") for c in selected), "STALE")
    if selected:
        require(
            pack(selected, {c.topic for c in selected}) == selected, "MISSING_SUPPORT"
        )
    return replace(item, cards=selected)
