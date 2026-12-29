"""Conservative Vietnamese lookup grammar used only in the 007 study.

Build a secondary *reading* of the original question. Never write it into a
session, transmit it, add a candidate, or overrule a failed scope/rights check.
"""

import re
from dataclasses import replace

from ..pairs import fold
from . import gate, intent, reading

# Match a closed grammar for a location complement. Matching the whole suffix
# is intentional: a field, a price, a negation or a follow-up survives.
_LOCATION = re.compile(
    r"(?:(?:minh|em|toi|ban|anh|chi|chu|co|bac|chau|thay|con|tui|to|thi|muon|can|xin|nho|phai|nen|se) )*"
    r"(?:(?:mo|tra|tim|doc|coi|xem|dom|ngo|nhin|vao|vo|nam|ghi|hien|hien thi|o|toi|den|bam|chon|thu|lai|trong) )*"
    r"(?:dau|mo|(?:o|cho|phan|muc|trang|cot|dong|khung|bang|noi|goc|nut) (?:nao|dau|mo))"
    r"(?: (?:de|nhin|thay|xem|tim|coi|doc|tra|duoc|giup|gium|ho|voi|ro|biet|the|vay|nhi|a|ta|nhe|ha|day|anh|chi|em|bac|co|chu|oi))*"
)
_NAME = re.compile(
    r"(?:de )?(?:doc|xem|coi|nhin|thay|tim|nhin thay) (?:duoc )?(?:ho )?ten"
    r"(?: (?:vay|day|nhi|a|ha|ta|the|bac|co|chu|em|oi))*$"
)
# Only the support check reads canonical phrases, after checking the actual
# operation, tense and command. Never replace the operative verb on its own.
_AUDIENCE = re.compile(
    r"\b(?:danh sách |những |các )?(?:người|bạn|khách) (đã|sẽ|dự kiến) "
    r"(?:xem|coi|theo dõi|tham dự|tham gia)\b"
)
_STOP_INDICATOR = re.compile(
    r"\b(?:biểu tượng|đèn hiệu|đèn báo|tín hiệu|dấu hiệu) (?:đã |báo )?dừng\b"
)
_READ_TIME = re.compile(
    r"\b(?:giờ|lúc|thời điểm|mốc giờ|thời gian) (?:mở|đọc|nhấn xem) "
    r"(?:phiếu mời|tin nhắn|thông báo|tin mời|lời mời|tin|thư)\b"
)
_PHASE = re.compile(
    r"\b(?:tới|đến) đâu (?:để )?(?:xem|tra|coi|đọc|tìm|nhìn)(?=[\s?!.…]|$)"
)
_RECONSIDER = frozenset(
    {
        "AMBIGUOUS_FOCUS",
        "PARTIAL",
        "UNSUPPORTED_OPERATION",
        "MISSING_ASPECT",
        "UNBOUND_ASPECT",
        "UNSUPPORTED_INTENT",
    }
)


def location_tail(text):
    pieces = list(re.finditer(r"[,;]", text))
    if not pieces:
        return text
    boundary = pieces[-1].start()
    prefix = text[:boundary]
    suffix = text[boundary + 1 :].strip()
    fields = gate.field_hints(prefix)
    if not fields or gate.ambiguous(suffix) or gate.requested_aspects(suffix):
        return text
    tail = fold(suffix)
    name = _NAME.search(tail)
    if name and fields in ({"origin"}, {"recipient"}):
        tail = tail[: name.start()].strip()
    if _LOCATION.fullmatch(tail):
        return prefix + " ở đâu?"
    return text


def normalize_lookup(item):
    probe = intent.nfc(item.row.probe)
    if not reading.LOCATOR.search(fold(probe)):
        return probe
    # 'chứng minh' is an evidentiary demand. A clause ending with a
    # prepositional expression and the next speaker pronoun cannot form it.
    probe = re.sub(r"\b(?:nửa|giữa) chừng(?=\s*[,;]\s*mình\b)", "giữa giai đoạn", probe)
    probe = reading.clause_reading(probe, item.pool)
    if item.row.work == "screen":

        def audience(match):
            phase = match.group(1)
            if phase == "đã":
                return "người tham dự" if item.row.stage == "done" else match.group(0)
            return "người sẽ xem" if item.row.stage != "done" else match.group(0)

        probe = _AUDIENCE.sub(audience, probe)
        if item.row.stage == "done":
            probe = _STOP_INDICATOR.sub("đèn báo dừng", probe)
    if (
        _PHASE.search(probe)
        and gate.field_hints(_PHASE.sub("", probe)) - {"status"}
        and not re.search(r"\b(?:va|voi|cung|kem|lan|con|ca|tien do)\b", fold(probe))
    ):
        probe = _PHASE.sub("xem ở đâu", probe)
    probe = _READ_TIME.sub("nhật ký", probe)
    return location_tail(probe)


def new_subject(probe):
    """A different person's name must not inherit a preceding field."""
    parts = re.split(r"[,;]", intent.nfc(probe))
    for i, part in enumerate(parts[1:], 1):
        if not gate.field_hints(" ".join(parts[:i])):
            continue
        match = re.search(
            r"\bten (?:cua )?(?:nguoi|ben|don vi|nha|nhom|doi|to chuc|cong ty|dai dien|ban) \w+",
            fold(part),
        )
        if match and not gate.field_hints(part):
            return True
    return False


def paired(item, similarity, chosen):
    """Accept a clarification only when *all* proposed fields are bound."""
    _, old = reading.compare_clauses(item, similarity, chosen)
    if (old.topics or old.reason in _RECONSIDER) and new_subject(item.row.probe):
        return old, gate.Verdict("PARTIAL")
    if old.reason not in _RECONSIDER:
        return old, old
    original = item.row.probe
    if gate.conflicts(item.row.stage, fold(original), item.row.work):
        return old, old
    text = normalize_lookup(item)
    if text == intent.nfc(original):
        return old, old
    if gate.unsupported_operation(
        intent.command_view(original, item.pool)
    ) and not re.search(
        r"\b(?:nửa|giữa) chừng(?=\s*[,;]\s*mình\b)", intent.nfc(original)
    ):
        return old, old
    # Counts for coordinating conjunctions are checked before and after,
    # independent of any location phrase. No suppression of unsupported asks.
    if reading.conjunction_deficit(original, len(chosen)):
        return old, old
    corrected = replace(item, row=replace(item.row, probe=text))
    reviewed = reading.scoped(corrected, similarity, chosen)
    if not reviewed.topics:
        return old, old
    if gate.field_hints(reading.focus(text, item.pool)) != {c.aspect for c in chosen}:
        return old, old
    return old, replace(reviewed, stamp=gate.stamp(item, reviewed.topics))
