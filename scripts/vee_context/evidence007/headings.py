"""Disambiguate a possible connector using local evidence from several headings.

A phrase in an actual card is evidence for a reading, never for permission or
correctness. Only change syntactic counting in the 007 lab. All actual IDs,
scores, the original question and the stage stay bound to the case.
"""

import re
from collections import Counter
from dataclasses import replace
from itertools import pairwise

from ..pairs import fold
from . import gate, intent, lookup, reading

_WORD = re.compile(r"[^\W_]+")
_CONNECTOR = frozenset(("lan", "kem", "voi", "cung", "va"))
# A heading ending in the actual conjunct, or a lead-in such as "xem", must
# not teach that an unsupported field is the name of the activity.
_FUNCTION_WORDS = (
    "coi",
    "xem",
    "tìm",
    "thử",
    "tra",
    "nhìn",
    "đọc",
    "và",
    "với",
    "kèm",
    "hay",
    "hãy",
    "cùng",
    "cả",
    "lẫn",
    "thôi",
    "mục",
    "tên",
    "gì",
    "hoặc",
    "bảo",
    "ẩn",
    "xóa",
    "sửa",
    "đổi",
)
_LEAD = frozenset(_FUNCTION_WORDS).union(map(fold, _FUNCTION_WORDS))


def title_compounds(pool):
    counts = Counter()
    for card in pool:
        words = _WORD.findall(intent.nfc(card.title))
        counts.update(set(pairwise(words)))
    # At least two titles have distinct fields in an authorized view.
    return {
        (a, b)
        for (a, b), n in counts.items()
        if n >= 2 and b in _CONNECTOR and a not in _LEAD and not gate.field_hints(a)
    }


def bind_title(probe, pool, *, repeated_field=False):
    """Mask only an unmarked homonym; preserve all marked coordination."""
    text = intent.nfc(probe)
    compounds = title_compounds(pool)
    if not compounds:
        return text
    replacements = []
    for left, right in pairwise(_WORD.finditer(text)):
        if (
            not text[left.end() : right.start()].isspace()
            or right.group() not in _CONNECTOR
        ):
            continue
        if not any(
            right.group() == b and left.group() in {a, fold(a)} for a, b in compounds
        ):
            continue
        # Never consume the beginning of the next field in an unmarked
        # coordination. A marked conjunction remains available in all cases.
        tail = text[right.end() :].lstrip()
        if re.match(r"^(?:với|voi|như|nhu)\b", tail):
            continue
        head = text[: right.start()]
        left_fields, right_fields = gate.field_hints(head), gate.field_hints(tail)
        # A predicate describing the same measure is not a second field.
        # Keep actual connectors and all new subjects for the usual checks.
        repeated_measure = (
            repeated_field
            and left_fields == right_fields
            and left_fields in ({"sound"}, {"size"})
            and re.match(r"^(?:sẽ |đang |vốn )?(?:to|lớn|nhỏ|nặng|chiếm|tốn)\b", tail)
        )
        if (
            left_fields
            and right_fields
            and not repeated_measure
            and not re.match(r"^(?:,|[;?!]|va\b|và\b|lẫn\b|kèm\b|với\b|cùng\b)", tail)
        ):
            continue
        replacements.append(right.span())
    for start, stop in reversed(replacements):
        text = text[:start] + "vật" + text[stop:]
    return text


def paired(item, similarity, chosen):
    _, before = lookup.paired(item, similarity, chosen)
    if (
        before.reason != "PARTIAL"
        or not chosen
        or not reading.LOCATOR.search(fold(item.row.probe))
    ):
        return before, before
    original = item.row.probe
    bound = bind_title(original, item.pool)
    if bound == intent.nfc(original) or gate.conflicts(
        item.row.stage, fold(original), item.row.work
    ):
        return before, before
    # Never lift a prohibition or a request to take action. This pass only
    # resolves a source-grounded homonym in an otherwise incomplete lookup.
    command = intent.command_view(original, item.pool)
    if gate.unsupported_operation(command) or reading.ACTION.search(fold(command)):
        return before, before
    corrected = replace(item, row=replace(item.row, probe=bound))
    _, after = lookup.paired(corrected, similarity, chosen)
    if not after.topics or set(after.topics) != {c.topic for c in chosen}:
        return before, before
    if gate.field_hints(original) != gate.field_hints(bound):
        return before, before
    return before, replace(after, stamp=gate.stamp(item, after.topics))
