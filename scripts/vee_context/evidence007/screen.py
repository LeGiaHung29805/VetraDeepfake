"""Screen sharing in the isolated 007 lab.

Resolve the audience and the time of an event before asking Lite. After Lite,
require the same complete, authorized set. A location question may repeat the
actor already named, but cannot introduce a second actor or another operation.
"""

import re
from dataclasses import replace

from ..pairs import fold
from . import binding, gate, headings, intent, lookup, reading, screen_terms

# One complete tail about the location of a name, after a single actor.
# Unmatched words, conjunctions, punctuation, and additional roles survive.
_NAME_PLACE = re.compile(
    r"(?:(?:em|anh|chi|toi|minh|chau|co|chu|bac|tui|con|thi|muon|can|xin|phai) )*"
    r"(?:xem|nhin|tra|doc|coi|tim|ngo|kiem tra)(?: lai)? (?:ho )?ten"
    r"(?: (?:nguoi|ben|don vi) (?:do|ay))? "
    r"(?:(?:o|tai|trong|nam o|ghi o|hien o) )?"
    r"(?:dau|mo|(?:muc|phan|o|the|trang|dong|cho|cot|khung|bang|noi|goc) (?:nao|mo))"
    r"(?: (?:the|vay|a|nhi|ha|nhe|nha|day|ta|em|anh|chi|bac|co|chu|chau|oi))*"
)
_END = re.compile(
    r"\b(?:ket thuc|ngung chieu|gio dung|luc dung|moc dung|thoi diem dung)\b"
)
_READ = re.compile(r"\b(?:mo|doc|xem) (?:thu|loi moi|tin|thong bao|phieu moi)\b")
_START = re.compile(r"\b(?:bat dau|mo dau|gio vao|gio ra|tham gia luc|gio phat)\b")
_MAIL = re.compile(r"\b(?:gui|nhan) (?:thu|loi moi|tin|thong bao|phieu moi)\b")


def time_events(text):
    return {p for p in (_READ, _END, _START, _MAIL) if p.search(text)}


_CLOCK = re.compile(r"\b(?:gio|nhat ky|thoi diem|luc nao|moc thoi gian)\b")
# Another request after two coordinated fields may have no matching name
# in the local vocabulary. Unknown is not evidence of coverage.
_CONJ = re.compile(
    r"\b(?:cùng với|cũng như|đồng thời|ngoài ra|lẫn|và|với|kèm|cùng|va|kem|lan|voi|cung)\b"
)
_TAIL = re.compile(r"^(?:a|nhe|nha|ta|nhi|anh|chi|em|giup toi|minh)?$")
_ACTION = re.compile(
    r"\b(?:phi tham (?:du|gia)|phi xem|gia tham (?:du|gia)|hoc phi|tong so phut|"
    r"thoi luong|so phut|may phut|dai bao lau|thoi gian keo dai|gui cho (?:toi|minh|em)|ten cong ty|ten nhom khac|danh tinh|chac chan|cam ket)\b"
)


def is_name_location(tail):
    return bool(_NAME_PLACE.fullmatch(fold(tail)))


def _name_location(text):
    pair = re.fullmatch(r"([^,;!?….\n]+)[,;]\s*([^,;!?.…\n]+)[?!.]*", text.strip())
    if not pair or not is_name_location(pair[2]):
        return text
    head = pair[1].strip()
    if gate.field_hints(head) not in ({"origin"}, {"recipient"}):
        return text
    if gate.minimum_parts(head) != 1 or reading.conjunction_deficit(head, 1):
        return text
    return head + " ở đâu?"


def _reading(item):
    # No text mutation in the original input, network query or stored proof.
    raw = intent.nfc(item.row.probe)
    return _name_location(screen_terms.canonical(raw))


def _fields(item):
    text = _reading(item)
    changed = replace(item, row=replace(item.row, probe=text))
    return gate.field_hints(reading.focus(lookup.normalize_lookup(changed), item.pool))


def hints(item, options):
    if item.row.work != "screen":
        return binding.hints(item, options)
    end = item.row.stage == "done"
    labels = {
        "history": "giờ kết thúc chia sẻ" if end else "giờ đọc lời mời",
        "recipient": "người đã xem" if end else "người sẽ xem",
        "origin": "người gửi lời mời",
        "indicator": "dấu hiệu dừng" if end else "dấu hiệu chờ",
        "selection": "cửa sổ chia sẻ",
        "sound": "âm lượng",
    }
    fields = _fields(item)
    return {
        k: labels[c.aspect]
        for k, c in options.items()
        if c.aspect in fields
        and c.aspect in labels
        and (
            c.aspect != "history"
            or time_events(fold(c.title)) == ({_END} if end else {_READ})
        )
    }


def wrong_time(item, text, chosen):
    done = item.row.stage == "done"
    if gate.conflicts(item.row.stage, fold(text), "screen") or any(
        screen_terms.past(m["phase"]) != done
        for m in screen_terms.AUDIENCE.finditer(text)
    ):
        return True
    # A time for reading an invite does not say when sharing ended.
    q = fold(screen_terms.canonical(text))
    if not _CLOCK.search(q):
        return False
    for c in chosen:
        if c.aspect != "history":
            continue
        events = time_events(q)
        # A single card can attest to one event only. Do not infer what
        # a generic “time” field represents from the stage alone.
        if events and (len(events) != 1 or events != time_events(fold(c.title))):
            return True
    return False


def _extra_clause(text, fields):
    if len(fields) != 2:
        return False
    with_subject = 0
    for m in _CONJ.finditer(text):
        if not gate.field_hints(text[: m.start()]):
            continue
        tail = fold(text[m.end() :])
        if not _TAIL.fullmatch(tail) and not re.match(
            r"^(?:nhau|mot muc|xem|doc|tim|tra|coi)\b", tail
        ):
            with_subject += 1
    return with_subject >= 2


def paired(item, similarity, chosen):
    """Compare M and the revised screen check using one immutable proposal."""
    _, prior = binding.paired(item, similarity, chosen)
    if (
        item.row.work != "screen"
        or not chosen
        or prior.reason
        not in {
            "SUPPORTED",
            "PARTIAL",
            "UNBOUND_ASPECT",
            "MISSING_ASPECT",
            "UNSUPPORTED_INTENT",
            "AMBIGUOUS_FOCUS",
        }
    ):
        return prior, prior
    original = intent.nfc(item.row.probe)
    if (
        item.row.stage != "done" and screen_terms.END_TIME.search(original)
    ) or wrong_time(item, original, chosen):
        return prior, gate.Verdict("WRONG_STAGE")
    if _ACTION.search(fold(original)):
        return prior, gate.Verdict("UNSUPPORTED_OPERATION")
    fields = _fields(item)
    offered = {c.aspect for c in chosen}
    if fields and fields != offered:
        return prior, gate.Verdict("PARTIAL" if fields - offered else "UNBOUND_ASPECT")
    text = _reading(item)
    if _extra_clause(headings.bind_title(text, item.pool), fields):
        return prior, gate.Verdict("PARTIAL")
    if prior.topics or text == original or fields != offered:
        return prior, prior
    # Re-evaluate only the two supported grammatical changes. Never turn an
    # unapproved original ID, weak score, correction, or known action into proof.
    if (
        not gate.field_hints(original) <= offered
        or gate.ambiguous(
            screen_terms.END_TIME.sub("giờ kết thúc", original), item.row.stage
        )
        or gate.unsupported_operation(intent.command_view(original, item.pool))
        or reading.ACTION.search(fold(intent.command_view(original, item.pool)))
    ):
        return prior, prior
    revised = replace(item, row=replace(item.row, probe=text))
    _, decision = binding.paired(revised, similarity, chosen)
    if not decision.topics or decision.topics != tuple(c.topic for c in chosen):
        return prior, prior
    return prior, replace(decision, stamp=gate.stamp(item, decision.topics))
