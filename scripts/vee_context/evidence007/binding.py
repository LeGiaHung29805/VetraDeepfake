"""Use one local reading for Vietnamese field hints and the final evidence check.

The original V2 view stays authoritative. The only possible answer is still
the complete set proposed by Lite. A field hint alone cannot select an ID.
"""

import re
from dataclasses import replace

from ..pairs import fold
from . import gate, headings, intent, lookup, reading

# A marked preposition makes this a review about an object. Never restore
# "ve" by guessing: price requests and unmarked collisions stay blocked.
_REVIEW = re.compile(r"\b(?:đánh giá|danh gia)(?=\s+về\b)")
# "dung" as a former user's action requires both an agent and an object.
# Do not rewrite an isolated imperative or a correction.
_PAST_USER = re.compile(
    r"\b((?:nguoi|khach|ban|nguoi ta) (?:tung|da tung)) dung "
    r"(?=(?:ung dung|app|phan mem|cong cu|thu vien|dich vu|tien ich|san pham|goi)\b)"
)
# The permission object stays visible to command and tense checks.
_PENDING = re.compile(
    r"\b(?:quyền (?:đang|sẽ) (?:được )?(?:xin|yêu cầu|đề nghị)|"
    r"quyen (?:dang|se) (?:duoc )?(?:xin|yeu cau|de nghi))\b"
)
# Mapping only to terms already available in the scoped card catalogue.
# These are subject tags, not facts about the user, labels or accepted IDs.
_FIELDS = {
    "recipient": "bên nhận hoặc người xem",
    "origin": "nguồn hoặc người mời",
    "ticket": "mã tham chiếu",
    "history": "nhật ký hoặc phiên bản",
    "feedback": "nhận xét",
    "status": "trạng thái",
    "size": "dung lượng",
    "permission": "quyền truy cập",
    "selection": "phạm vi hình ảnh",
    "indicator": "tín hiệu",
    "sound": "âm lượng",
}


def reading_for(item):
    probe = intent.nfc(item.row.probe)
    # Preserve the agent, the reviewed object, all conjunctions and punctuation.
    probe = _REVIEW.sub("nhận xét", probe)
    probe = _PAST_USER.sub(r"\1 xai ", probe)
    if item.row.work == "install" and item.row.stage != "done":
        probe = _PENDING.sub(
            lambda m: "quyền truy cập " + m.group().split(" ", 1)[1], probe
        )
    return probe


def requested(item):
    text = reading_for(item)
    return gate.field_hints(reading.focus(intent.clarify(text), item.pool))


def hints(item, options):
    """One advisory entry per recognized field. No inferred facts or new sources."""
    known = requested(item)
    return {
        k: _FIELDS[c.aspect]
        for k, c in options.items()
        if c.aspect in known and c.aspect in _FIELDS
    }


def paired(item, similarity, chosen):
    """Keep the original Z decision for a comparison on the same proposal."""
    _, old = headings.paired(item, similarity, chosen)
    if not chosen or old.reason not in lookup.RECONSIDER | {"SUPPORTED"}:
        return old, old
    probe = item.row.probe
    text = reading_for(item)
    aspects = {c.aspect for c in chosen}
    # An explicit but missing permission cannot become a silent omission.
    if item.row.work == "install" and _PENDING.search(intent.nfc(probe)):
        if item.row.stage == "done":
            return old, gate.Verdict("WRONG_STAGE")
        if "permission" not in aspects:
            return old, gate.Verdict("MISSING_ASPECT")
    if old.topics or not reading.LOCATOR.search(fold(probe)):
        return old, old
    if gate.conflicts(item.row.stage, fold(probe), item.row.work):
        return old, old
    # A second reading needs positive coverage for every field. Do not use
    # a title to authorize an operation or infer a missing second answer.
    if not gate.field_hints(probe) <= aspects or requested(item) != aspects:
        return old, old
    text = headings.bind_title(text, item.pool, repeated_field=True)
    if text == intent.nfc(probe):
        return old, old
    command = intent.command_view(text, item.pool)
    if gate.unsupported_operation(command) or reading.ACTION.search(fold(command)):
        return old, old
    corrected = replace(item, row=replace(item.row, probe=text))
    _, new = headings.paired(corrected, similarity, chosen)
    if not new.topics or new.topics != tuple(c.topic for c in chosen):
        return old, old
    return old, replace(new, stamp=gate.stamp(item, new.topics))
