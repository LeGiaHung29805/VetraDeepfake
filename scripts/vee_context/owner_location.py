"""Read-only screen questions. The G–I selector is kept for receipt comparison."""

import re
from dataclasses import replace

from . import owner_reading as activity
from .evidence007 import gate, intent, screen, screen_context, study
from .pairs import fold

# A location card never explains changing a setting. Check the whole utterance,
# even if the command follows a valid lookup. "theo dõi" is an audience verb.
_SETTING = (
    r"(?:muc (?:am thanh|am luong|loa|tieng)|am luong|am thanh|loa|tieng|"
    r"cua so|nguon (?:phat|chieu)|man hinh|danh sach (?:khach|nguoi)|"
    r"den bao|bieu tuong|tin hieu|quyen (?:chieu|xem))"
)
_CHANGE = re.compile(
    r"\b(?:(?<!theo )doi|thay doi|chinh|dieu chinh|tuy chinh|dieu tiet|"
    r"tang|giam|nang|ha|tat|bat|an|sua|chuyen|dat lai|chon lai|chuyen sang)"
    r"(?: (?:lai|bot|ho|cho|giup|dung|phan|cai|em|anh|chi|minh|toi|chu|bac|chau|con)){0,4} "
    + _SETTING
    + r"\b"
)
_AFTER = re.compile(
    r"\b" + _SETTING + r" (?:thi |cho |muon |can )?"
    r"(?:to len|nho di|nho lai|lon hon|nho hon|tang len|giam xuong|"
    r"(?:chinh|doi|tat|bat|tang|giam) (?:nhu the nao|the nao|ho|giup|di|ngay))\b"
)
_NAME_POSITION = re.compile(r"\b(?:vị trí|hàng) nào\b")
_QUERY = (
    activity._PERSON + r"(?:(?:cần|muốn|có thể) )?"
    r"(?:(?:tra|tìm|xem|coi|nhìn|kiểm tra)(?: lại)? )?"
)
_WHERE = (
    r"(?:[,;] *" + _QUERY + r"| )"
    r"(?:(?:nằm |ghi |hiện )?(?:ở|tại|trong) )?"
    r"(?:đâu|(?:vị trí|chỗ|dòng|hàng|mục|ô|phần|góc|cột|bảng|trang) nào)"
    + activity._END
)


def changes_setting(item):
    text = fold(intent.command_view(item.row.probe, item.pool))
    return bool(_CHANGE.search(text) or _AFTER.search(text))


def location(item):
    """One complete field, one visible title and one location. No other verbs."""
    if item.row.work != "screen" or not gate.ready(item):
        return None
    result = activity._activity(item, containers=True)
    if not result:
        return None
    noun, method, fields = result
    raw = intent.nfc(item.row.probe).strip()
    if raw.count(noun) != 1:
        return None
    invitation = screen_context._INVITATION.fullmatch(raw)
    if (
        invitation
        and invitation["title"] == noun
        and invitation["how"] == method
        and screen.is_name_location(_NAME_POSITION.sub("mục nào", invitation["tail"]))
    ):
        return activity.Reading("Tên người mời ở đâu?", frozenset({"origin"}))

    # A title ending in “đá / đa / dạ” followed by a comma and “xem” is
    # not evidence of a completed event. The field must describe this stage.
    if "selection" not in fields or item.row.stage not in {
        "before",
        "preparing",
        "done",
    }:
        return None
    done = item.row.stage == "done"
    subject = "cửa sổ đã chiếu" if done else "cửa sổ được chọn"
    if not re.fullmatch(
        _QUERY + subject + r" (?:cho )?(?:bài|phần) " + re.escape(noun) + _WHERE,
        raw,
    ):
        return None
    if not any(
        c.aspect == "selection"
        and re.fullmatch(
            subject + r" (?:cho )?(?:bài|phần) " + re.escape(noun), intent.nfc(c.title)
        )
        and intent.nfc(c.title) in intent.nfc(c.lines[0])
        for c in item.pool
    ):
        return None
    return activity.Reading(subject + " ở đâu?", frozenset({"selection"}))


def hints(item, options):
    if item.row.work == "screen" and changes_setting(item):
        return {}
    reading = location(item)
    if not reading:
        return activity.hints(item, options)
    normal = replace(item, row=replace(item.row, probe=reading.text))
    proposed = screen_context.hints(normal, options)
    return {k: v for k, v in proposed.items() if options[k].aspect in reading.fields}


def message(item, options):
    return study.message(item, options, hint_reader=hints)


def checked(item, similarity, chosen):
    """Never add IDs, remove extras or accept a proposal on hints alone."""
    _, prior = activity.current(item, similarity, chosen)
    if item.row.work != "screen" or not chosen:
        return prior, prior
    if changes_setting(item):
        return prior, gate.Verdict("UNSUPPORTED_OPERATION") if prior.topics else prior
    if not prior.topics and prior.reason not in activity._REVISIT:
        return prior, prior
    reading = location(item)
    if not reading:
        return prior, prior
    return activity.recheck(item, similarity, chosen, prior, reading)
