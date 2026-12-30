"""Read-only interpretations for a pinned screen presentation.

Only a closed location question may bind an activity. The original utterance,
query vector, IDs and score order stay untouched. Advisory hints are not proof.
"""

import re
from dataclasses import dataclass, replace

from .evidence007 import gate, intent, screen, screen_context, study
from .pairs import fold


@dataclass(frozen=True)
class Reading:
    text: str
    fields: frozenset[str]


_PERSON = r"(?:(?:em|cháu|bác|mình|cô|anh|chị|tôi|chú|con) )?"
_LOCATOR = (
    r"(?:(?:nằm |ghi )?(?:ở|tại|trong) )?"
    r"(?:đâu|(?:chỗ|dòng|mục|ô|phần|góc|cột|vị trí) nào)"
)
_END = r"(?: (?:ạ|vậy|nhỉ|thế|nha|hả|với))*[?!.]*"


def title_pattern(verbs):
    return re.compile(
        r"\b(?P<method>cách " + verbs + r") (?P<noun>[^\W\d_]+(?: [^\W\d_]+){1,6})$"
    )


_TITLE = title_pattern(r"(?:làm|tạo)")
# Reject a second object, a time clause, negation or an instruction in the
# candidate name. "Viền" alone is still a field, never a usable activity.
_UNSAFE = re.compile(
    r"\b(?:và|với|lẫn|kèm|cùng|hoặc|hay|rồi|để|thêm|xem|đã|sẽ|vừa|không|"
    r"dừng|ngừng|đổi|bật|tắt|sửa|xóa|xoá|gửi|cấp|lấy|xin|chọn|chuyển|"
    r"hủy|huỷ|mở|mời|đóng|mã|phí|giá|tiền|hẹn|đặt|tên|giờ|tài khoản|mật khẩu)\b"
)
_REVISIT = frozenset(
    {
        "WRONG_STAGE",
        "PARTIAL",
        "UNSUPPORTED_OPERATION",
        "UNSUPPORTED_INTENT",
        "UNBOUND_ASPECT",
        "MISSING_ASPECT",
        "AMBIGUOUS_FOCUS",
    }
)


def _nominal(text):
    """Only a fully accented interior verb, between the object and its contents."""
    return text.replace(" đựng ", " chứa ")


def _activity(item, *, containers=False, title_pattern=_TITLE):
    origins = [intent.nfc(c.title) for c in item.pool if c.aspect == "origin"]
    match = title_pattern.search(origins[0]) if len(origins) == 1 else None
    if not match:
        return None
    noun = match["noun"]
    if (
        noun == fold(noun)
        or noun.split()[-1] in {"da", "đã"}
        or _UNSAFE.search(noun)
        or gate.ambiguous(_nominal(noun) if containers else noun, item.row.stage)
        or gate.unsupported_operation(intent.command_view(noun, item.pool))
        or gate.field_hints(noun.replace(" viền ", " "))
    ):
        return None
    # A repeated exact suffix on distinct current cards, including the inviter.
    # A title from another view, a partial word or an unmarked variant cannot bind.
    fields = frozenset(
        c.aspect
        for c in item.pool
        if intent.nfc(c.title).endswith(" " + noun)
        and intent.nfc(c.title) in intent.nfc(c.lines[0])
    )
    if len(fields) < 3 or "origin" not in fields:
        return None
    return noun, match["method"], fields


def interpret(item, *, containers=False):
    if item.row.work != "screen" or not gate.ready(item):
        return None
    activity = _activity(item, containers=containers)
    if not activity:
        return None
    noun, method, fields = activity
    raw = intent.nfc(item.row.probe).strip()
    if raw.count(noun) != 1 or not re.search(r"\b" + re.escape(noun) + r"\b", raw):
        return None
    invitation = screen_context._INVITATION.fullmatch(raw)
    if (
        invitation
        and invitation["title"] == noun
        and invitation["how"] == method
        and screen.is_name_location(invitation["tail"])
    ):
        return Reading("Tên người mời ở đâu?", frozenset({"origin"}))
    title = re.escape(noun)
    done = item.row.stage == "done"
    if (
        done
        and "indicator" in fields
        and re.fullmatch(
            _PERSON + r"(?:(?:tìm|tra|xem|nhìn) )?(?:biểu tượng|tín hiệu|dấu hiệu) "
            r"dừng (?:chia sẻ|chiếu) (?:bài |phần )?" + title + " " + _LOCATOR + _END,
            raw,
        )
        and any(
            c.aspect == "indicator" and screen_context._STOP.search(intent.nfc(c.title))
            for c in item.pool
        )
    ):
        return Reading("Dấu hiệu dừng chia sẻ ở đâu?", frozenset({"indicator"}))
    # Preserve every character outside the independently attested title.
    # An actual "đừng", an ASCII "dung", a missing accent or a second
    # request must still reach the usual ambiguity and coverage checks.
    neutral = raw.replace(noun, _nominal(noun)) if containers else raw
    # "Viền" can be part of the depicted object as well as a status
    # indicator. Only remove its field hint within a named presentation.
    # Keep every other word, especially the number of requests, operation,
    # audience and event. A real indicator outside the title is never hidden.
    if " viền " in noun and re.fullmatch(
        r"[^;!?.,]*\b(?:bài|phần|buổi chiếu|trình chiếu|chia sẻ|bài học) "
        + title
        + " "
        + _LOCATOR
        + _END,
        raw,
    ):
        masked = raw.replace(noun, "bài học")
        local = replace(item, row=replace(item.row, probe=masked))
        requested = screen._fields(local)
        if (
            1 <= len(requested) <= 2
            and requested <= fields
            and "indicator" not in requested
            and screen._fields(item) == requested | {"indicator"}
            and not screen.wrong_time(item, raw, ())
            and not screen_context._changing_time(raw, item.pool)
            and not gate.unsupported_operation(intent.command_view(raw, item.pool))
            and not gate.ambiguous(neutral, item.row.stage)
        ):
            return Reading(masked, frozenset(requested))
    if (
        item.row.stage in {"before", "preparing"}
        and "sound" in fields
        and re.fullmatch(
            r"(?:mức loa|âm lượng|mức âm thanh) (?:của )?(?:bài |phần )?"
            + title
            + r"[,;] *"
            + _PERSON
            + r"(?:xem|tìm|tra|coi) "
            + _LOCATOR
            + r" trước (?:khi|lúc) (?:trình chiếu|chiếu|chia sẻ)"
            + _END,
            raw,
        )
    ):
        return Reading("Mức loa ở đâu?", frozenset({"sound"}))
    if neutral != raw and gate.LOCATION.search(fold(raw)):
        head, _, tail = raw.partition(noun)
        # A generic field detector need not recognise an unrelated alternative.
        # A title may end this reading only if all remaining words locate it.
        if re.search(
            r"\b(?:hay|hoặc|thay vì|phần khác|đúng không)\b", head
        ) or not re.fullmatch(
            r"(?:[,;] *)?"
            + _PERSON
            + r"(?:(?:tìm|tra|coi|xem|nhìn) )?"
            + _LOCATOR
            + _END,
            tail.strip(),
        ):
            return None
        requested = screen._fields(item)
        local = replace(item, row=replace(item.row, probe=neutral))
        if (
            1 <= len(requested) <= 2
            and requested <= fields
            and screen._fields(local) == requested
            and not gate.ambiguous(neutral, item.row.stage)
            and not screen.wrong_time(item, raw, ())
            and not screen_context._changing_time(raw, item.pool)
            and not gate.unsupported_operation(intent.command_view(raw, item.pool))
        ):
            return Reading(neutral, frozenset(requested))
    return None


def hints(item, options):
    reading = interpret(item, containers=True)
    if not reading:
        return screen_context.hints(item, options)
    revised = replace(item, row=replace(item.row, probe=reading.text))
    fields = screen_context.hints(revised, options)
    return {k: v for k, v in fields.items() if options[k].aspect in reading.fields}


def message(item, options):
    return study.message(item, options, hint_reader=hints)


def checked(item, similarity, chosen):
    """The D–F comparison remains frozen for the read-only receipt audit."""
    _, prior = screen_context.checked(item, similarity, chosen)
    return _check(item, similarity, chosen, prior, containers=False)


def current(item, similarity, chosen):
    """Compare the D–F gate and the current gate on the very same IDs."""
    _, prior = checked(item, similarity, chosen)
    if " đựng " not in intent.nfc(item.row.probe):
        return prior, prior
    return _check(item, similarity, chosen, prior, containers=True)


def _check(item, similarity, chosen, prior, *, containers):
    if not chosen or (not prior.topics and prior.reason not in _REVISIT):
        return prior, prior
    reading = interpret(item, containers=containers)
    if not reading:
        return prior, prior
    return recheck(item, similarity, chosen, prior, reading)


def recheck(item, similarity, chosen, prior, reading):
    if (
        len(chosen) != len(reading.fields)
        or {c.aspect for c in chosen} != reading.fields
    ):
        return prior, gate.Verdict("UNBOUND_ASPECT") if prior.topics else prior
    if prior.topics:
        return prior, prior
    # Re-evaluate exactly the same IDs against all native eligibility, event,
    # confidence, ordering and source checks. Restore the original proof binding.
    revised = replace(item, row=replace(item.row, probe=reading.text))
    _, after = screen_context.checked(revised, similarity, chosen)
    if after.topics != tuple(c.topic for c in chosen):
        return prior, prior
    return prior, replace(after, stamp=gate.stamp(item, after.topics))
