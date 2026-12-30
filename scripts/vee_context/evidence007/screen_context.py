"""Interpret event times and presentation titles in the isolated screen-sharing path.

The advisory hints and final checks share a reading. Never rewrite the user
wording or the proposed IDs. Reconsider only a one-field lookup with
an operation veto. Any accepted reading must pass the existing checks again.
"""

import re
from dataclasses import replace

from ..pairs import fold
from . import gate, intent, read_only, reading, screen, screen_terms

# In an accented title the word before "kết thúc" can end a noun phrase.
# A literal "cam kết" and an unmarked, ambiguous boundary are still unsafe.
_END_NOUN = re.compile(r"\b(\w+ cầm) (?=kết thúc\b)")


# Only a closed question about the inviter. A request for instructions such
# as "chỉ cách làm", an unmarked ambiguity, or a second clause cannot match.
def invitation_pattern(verbs):
    return re.compile(
        r"(?:(?:bên|người|đơn vị|nhóm) nào|ai) (?:đã |vừa )?mời "
        r"(?:(?:em|cháu|bác|mình|cô|anh|chị|tôi|chú|con) )?"
        r"(?:giới thiệu|thuyết trình|trình bày|chia sẻ|chiếu|nói về) "
        r"(?P<how>cách "
        + verbs
        + r") (?P<title>\w+(?: \w+){1,6})[,;] *(?P<tail>[^,;!?.\n]+)[?!.]*"
    )


_INVITATION = invitation_pattern(r"(?:làm|tạo)")
_BUSINESS_TIME = re.compile(
    r"\b(?:(?:gio|luc|thoi gian|thoi diem|lich) (?:mo cua|dong cua|lam viec|khoi hanh|"
    r"tan ca|don khach|bat dau ban|nghi|phuc vu)|(?:mo cua|dong cua) (?:luc|may gio))\b"
)


def _covered(title, card, pool):
    pattern = re.compile(r"\b" + re.escape(title) + r"\b")
    return (
        pattern.search(intent.nfc(card.title))
        and sum(bool(pattern.search(intent.nfc(other.title))) for other in pool) >= 2
    )


def _reading(item, card, raw):
    if not reading.LOCATOR.search(fold(raw)) or gate.field_hints(raw) != {card.aspect}:
        return None
    if card.aspect == "history" and item.row.stage == "done":
        match = _END_NOUN.search(raw)
        if match and _covered(match[1], card, item.pool):
            return raw[: match.end()] + "đã " + raw[match.end() :]
    if card.aspect == "origin":
        match = _INVITATION.fullmatch(raw)
        if (
            match
            and screen.is_name_location(match["tail"])
            and _covered(match["title"], card, item.pool)
            and re.search(
                r"\bcách (?:tạo|làm) " + re.escape(match["title"]) + r"\b",
                intent.nfc(card.title),
            )
            and not gate.field_hints(match["title"])
        ):
            return raw[: match.start("how")] + "về" + raw[match.end("how") :]
    return None


def _supports_time(raw, chosen):
    query = fold(screen_terms.canonical(raw))
    if _BUSINESS_TIME.search(query):
        return False
    for card in chosen:
        if card.aspect == "history":
            asked = screen.time_events(query)
            return len(asked) == 1 and asked == screen.time_events(fold(card.title))
    return True


def hints(item, options):
    """Use the same window and time interpretation before asking for IDs."""
    if item.row.work != "screen":
        return screen.hints(item, options)
    raw = intent.nfc(item.row.probe)
    text = screen_terms.window(raw, item.row.stage)
    revised = replace(item, row=replace(item.row, probe=text))
    advisory = screen.hints(revised, options)
    return {
        key: value
        for key, value in advisory.items()
        if options[key].aspect != "history" or _supports_time(raw, (options[key],))
    }


def paired(item, similarity, chosen):
    """Keep the P decision for a paired post-selection comparison."""
    _, prior = read_only.compare(item, similarity, chosen)
    if item.row.work != "screen" or not chosen:
        return prior, prior
    raw = intent.nfc(item.row.probe)
    if prior.topics and not _supports_time(raw, chosen):
        return prior, gate.Verdict("MISSING_ASPECT")
    if prior.reason != "UNSUPPORTED_OPERATION" or len(chosen) != 1:
        return prior, prior
    text = _reading(item, chosen[0], raw)
    if not text or not _supports_time(raw, chosen):
        return prior, prior
    revised = replace(item, row=replace(item.row, probe=text))
    _, result = read_only.compare(revised, similarity, chosen)
    if result.topics != (chosen[0].topic,):
        return prior, prior
    return prior, replace(result, stamp=gate.stamp(item, result.topics))


# A time field only documents an event. Never grant write instructions even
# when a request is split into a lookup followed by a change. Detect verbs on
# the command view so that accented "thấy" or "đội" does not become an edit.
_EDIT = (
    r"(?:thay doi|dieu chinh|cap nhat|sua doi|sua|doi|thay|dat|lui|day|dich|xoa|huy|"
    r"chinh|chuyen|rut ngan|keo dai|ghi de|hen|dinh lai|lap lai)"
)
_WHEN = r"(?:gio|lich|thoi diem|thoi gian|moc|ket thuc|ngung chieu|bat dau)"
_CLOCK_CHANGE = re.compile(
    rf"\b{_EDIT} (?:(?:lai|ho|giup|cho|toi|em|minh|bac|chau|cai|phan|truong|ngay|muc|den|vao|sang|ca|luon) )*{_WHEN}\b"
)
_CLOCK_FIELD = re.compile(rf"\b{_WHEN}\b")
_EXTRA_CHANGE = re.compile(
    rf"\b(?:roi|muon|can|cach|thi|xin|va|de|thay vi|co the|lam sao|vao dau|o dau|cho nao|duoc phep) "
    rf"(?:de |em |toi |minh |co the )*{_EDIT}\b"
)


def _changing_time(raw, pool):
    # Test a verb with its object or with a clear request, never an isolated
    # ASCII word anywhere in the title (e.g. "theo dõi", "nói chuyện").
    command = intent.command_view(raw, pool)
    command = re.sub(r"\b(?:dõi|dơi|chuyện|chuyến|đây|dây)\b", "vật", command)
    text = fold(command)
    return _CLOCK_CHANGE.search(text) or (
        _CLOCK_FIELD.search(text) and _EXTRA_CHANGE.search(text)
    )


# A complete, accented perception question. No conjunction or extra object can
# be consumed unless it belongs to a title in the permitted view.
_SIGN = re.compile(
    r"(?:(?:em|tôi|cháu|mình|bác|anh|chị|con|cô|chú|sẽ|có thể|muốn|nhìn) )*"
    r"thấy (?:đèn báo|tín hiệu|dấu hiệu|viền|biểu tượng)"
    r"(?P<event> dừng| ngừng| kết thúc)?(?: chia sẻ| chiếu)?"
    r"(?: (?:bài|phim|clip|đoạn|phần|buổi|hình))?"
    r"(?: (?P<title>\w+(?: \w+){0,8}))? "
    r"(?P<place>tại|ở) (?:đâu|(?:ô|phần|mục|chỗ|góc|dòng|vị trí) nào)"
    r"(?: (?:vậy|ạ|nhỉ|thế|nha|nữa|hả|với|anh|chị|em))*[?!.]*"
)
_STOP = re.compile(r"\b(?:dừng|ngừng|kết thúc)\b")
_INVITER = re.compile(r"^(?:(?:đơn vị|người|nhóm|bên) nào|ai) (?:đã |vừa )?(?=mời )")


def _locator(item, card, raw):
    if card.aspect == "origin" and _INVITATION.fullmatch(raw):
        # Normalize only the inviter. The existing invitation grammar still
        # requires the activity title twice and one unambiguous name tail.
        return _reading(item, card, _INVITER.sub("bên nào ", raw, count=1))
    if card.aspect != "indicator" or gate.field_hints(raw) != {"indicator"}:
        return None
    match = _SIGN.fullmatch(raw)
    if not match:
        return None
    if match["event"] and (
        item.row.stage != "done" or not _STOP.search(intent.nfc(card.title))
    ):
        return None
    if match["title"] and not _covered(match["title"], card, item.pool):
        return None
    # Retain the space consumed by the verb. Unmarked "thay" is ambiguous.
    text = raw[: match.start("place")] + "ở" + raw[match.end("place") :]
    return text.replace("thấy ", "nhìn ", 1)


def _title_boundary(raw):
    """Do not fuse the end of an accented title and a separate name lookup.

    Folding punctuation and accents can join a noun such as "đá" to "xem"
    across a comma. A real past-tense marker or an ambiguous "da" stays blocked.
    The caller will recheck the complete title, eligibility and citations.
    """
    match = _INVITATION.fullmatch(raw)
    if not match or not screen.is_name_location(match["tail"]):
        return None
    last = match["title"].split()[-1]
    if fold(last) != "da" or last in {"da", "đã"}:
        return None
    tail, n = re.subn(r"^(?:xem|coi) (?=(?:lại |họ )?tên\b)", "tra ", match["tail"])
    if not n:
        return None
    return raw[: match.start("tail")] + tail + raw[match.end("tail") :]


def checked(item, similarity, chosen):
    """Compare the recorded Q rule and the updated rule on the same proposal."""
    _, prior = paired(item, similarity, chosen)
    if item.row.work != "screen" or not chosen:
        return prior, prior
    raw = intent.nfc(item.row.probe)
    if _changing_time(raw, item.pool):
        if prior.topics:
            return prior, gate.Verdict("UNSUPPORTED_OPERATION")
        return prior, prior
    if (
        prior.reason == "WRONG_STAGE"
        and len(chosen) == 1
        and chosen[0].aspect == "origin"
    ):
        title_lookup = _title_boundary(raw)
        if title_lookup is None:
            return prior, prior
        raw = title_lookup
    elif len(chosen) != 1 or prior.reason not in {
        "UNSUPPORTED_INTENT",
        "UNSUPPORTED_OPERATION",
        "AMBIGUOUS_FOCUS",
        "UNBOUND_ASPECT",
    }:
        return prior, prior
    text = _locator(item, chosen[0], raw)
    if not text or screen.wrong_time(item, raw, chosen):
        return prior, prior
    revised = replace(item, row=replace(item.row, probe=text))
    _, result = paired(revised, similarity, chosen)
    if result.topics != (chosen[0].topic,):
        return prior, prior
    return prior, replace(result, stamp=gate.stamp(item, result.topics))
