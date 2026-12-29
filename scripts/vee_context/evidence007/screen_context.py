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
_INVITATION = re.compile(
    r"(?:(?:bên|người|đơn vị|nhóm) nào|ai) (?:đã |vừa )?mời "
    r"(?:(?:em|cháu|bác|mình|cô|anh|chị|tôi|chú|con) )?"
    r"(?:giới thiệu|thuyết trình|trình bày|chia sẻ|chiếu|nói về) "
    r"(?P<how>cách (?:làm|tạo)) (?P<title>\w+(?: \w+){1,6})[,;] *(?P<tail>[^,;!?.\n]+)[?!.]*"
)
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
