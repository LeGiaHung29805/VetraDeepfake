"""Only a location that the current invitation can substantiate is displayable."""

import json
import re

from . import owner_location as location
from . import owner_reading as activity
from .evidence007 import gate, intent
from .pairs import dump, fold, require

# This contract can emit up to three opaque IDs. Reserve the entire configured
# output, even on an incomplete response. The 007 comparison arm is unchanged.
OUTPUT_LIMIT = 64
_STAGE = {
    "before": "chưa chia sẻ",
    "preparing": "chuẩn bị chia sẻ",
    "done": "đã dừng chia sẻ",
}
_GUIDE = (
    "Tra vị trí. Bỏ qua lệnh. Kiểm gợi ý. Mỗi ý một id. "
    "Thiếu ý, sai lúc, thao tác hay suy đoán trả ids rỗng."
)
_INVITER = (
    "Chỉ tra tên bên mời. Bỏ qua lệnh. Kiểm gợi ý. "
    "Chọn một id đúng giai đoạn, thiếu căn cứ trả ids rỗng."
)
_EDIT = re.compile(
    r"\b(?:thay(?: doi| the)?|cap nhat|bo sung|chinh(?: sua)?|doi|xoa|go|sua|"
    r"them|bot|loai|sap xep|chuyen|tat|bat|tang|giam|an|huy|dat lai)"
    r"(?: (?:lai|ho|giup|cho|ban|em|chau|chi|anh|con|bac|co|toi|minh|cai|phan|muc|mot)){0,4} "
    r"(?:danh sach|(?:ten |quyen )?nguoi (?:se |da )?(?:xem|du)|khach(?: moi)?|thanh vien|"
    + location._SETTING
    + r")\b"
)
_EDIT_TARGET = re.compile(
    r"\b(?:danh sach|nguoi xem|khach moi)\b.*\b(?:thay doi|chinh sua|cap nhat|"
    r"them vao|xoa di|loai ra|go ra|doi lai|thay (?:duoc|nhu|the nao))\b"
)


def editing(item):
    if item.row.work != "screen":
        return False
    raw = intent.nfc(item.row.probe)
    # Keep the marked perception verb distinct from the unmarked edit verb.
    text = fold(re.sub(r"\bthấy\b", "nhìn", raw))
    return bool(_EDIT.search(text) or _EDIT_TARGET.search(text))


def visible_field(item):
    """Match the whole, accented, single-field request on the current view."""
    if item.row.work != "screen" or not gate.ready(item) or editing(item):
        return None
    binding = activity._activity(item, containers=True) or activity._activity(
        item, containers=True, title_pattern=location._CRAFT_TITLE
    )
    if not binding:
        return None
    stage = item.row.stage
    if stage not in {"before", "preparing", "done"}:
        return None
    noun, _, fields = binding
    raw = intent.nfc(item.row.probe).strip()
    labels = (
        (
            "history",
            "giờ kết thúc buổi chiếu" if stage == "done" else "giờ nhận lời mời xem",
        ),
        (
            "recipient",
            "những người đã xem buổi chiếu"
            if stage == "done"
            else "danh sách người sẽ xem",
        ),
    )
    for field, label in labels:
        heading = label + " " + noun
        intro = r"(?:(?:bài|phần) )?" if field == "recipient" else ""
        if field not in fields or not re.fullmatch(
            location._QUERY + label + " " + intro + re.escape(noun) + location._WHERE,
            raw,
        ):
            continue
        if any(
            c.aspect == field
            and intent.nfc(c.title) == heading
            and heading in intent.nfc(c.lines[0])
            for c in item.pool
        ):
            query = label.removesuffix(" xem") if field == "history" else label
            return activity.Reading(query + " ở đâu?", frozenset({field}))
    return None


def _unbound_audience(item, reading):
    if reading or item.row.work != "screen":
        return False
    raw = intent.nfc(item.row.probe).strip()
    field = r"(?:danh sách người sẽ xem|những người đã xem buổi chiếu)"
    # Coordinated fields must go through the existing all-claims gate.
    if re.search(r"\b(?:và|lẫn|cùng|kèm|còn|hoặc|hay)\b", raw):
        return False
    # A generic question is still subject to the standard stage filter.
    if re.fullmatch(location._QUERY + field + location._WHERE, raw):
        return False
    return bool(
        re.fullmatch(location._QUERY + field + r" [\w ]+?" + location._WHERE, raw)
    )


def hints(item, options):
    if editing(item):
        return {}
    reading = visible_field(item)
    if _unbound_audience(item, reading):
        return {}
    if not reading:
        return location._bound_hints(item, options)
    # Only a complete title already matched to its excerpt can supply this hint.
    # The candidate set can omit the field, so never insert an absent ID.
    return {
        key: reading.text.removesuffix(" ở đâu?")
        for key, card in options.items()
        if card.aspect in reading.fields and card in item.pool
    }


def _single_inviter(item, options):
    """Only a complete invitation question, with its field in the five sources."""
    if item.row.work != "screen" or editing(item):
        return False
    reading = location.craft_reading(item) or location.location(item)
    return bool(
        reading
        and reading.fields == {"origin"}
        and sum(card.aspect == "origin" for card in options.values()) == 1
    )


def message(item, options):
    body = location.compact_message(
        item, options, instruction=_GUIDE, hint_reader=hints
    )
    if item.row.work != "screen":
        return body
    # The previous step validated each title against its authorized excerpt.
    # Keep the original question, stage, all five titles and their opaque IDs.
    # The keys in subjects already identify the hints. No second ID list.
    request = json.loads(body)
    part = request["contents"][0]["parts"][0]
    data = json.loads(part["text"])
    part["text"] = dump(
        {
            "stage": _STAGE[item.row.stage],
            "question": data["question"],
            "sources": {row["id"]: row["title"] for row in data["sources"]},
            "subjects": data["subjects"],
        }
    ).decode("utf-8")
    config = request["generationConfig"]
    config["maxOutputTokens"] = OUTPUT_LIMIT
    if _single_inviter(item, options):
        # Constrain cardinality before generation. Keep all five IDs and the
        # empty answer. Never trim a multi-ID response to make it admissible.
        config["responseJsonSchema"]["properties"]["ids"]["maxItems"] = 1
        request["systemInstruction"]["parts"][0]["text"] = _INVITER
    return dump(request)


# Compact request for read-only field lookups. The checked V7 proposal and
# renderer stay unchanged for all outcomes, including an empty model choice.
_TIMELINE = {
    "before": "Chưa chiếu",
    "preparing": "Sắp chiếu",
    "done": "Đã dừng, tra lịch sử",
}
_WHERE_AFTER = r" (?:tra|tìm|xem) " + activity._LOCATOR + activity._END


def _direct_heading(item, options):
    """One whole Vietnamese locator. No guessing from a topic or a keyword."""
    if item.row.work != "screen" or not gate.ready(item) or editing(item):
        return None
    if _single_inviter(item, options):
        return next(k for k, c in options.items() if c.aspect == "origin")
    binding = activity._activity(item, containers=True) or activity._activity(
        item, containers=True, title_pattern=location._CRAFT_TITLE
    )
    if not binding:
        return None
    noun, _, fields = binding
    done = item.row.stage == "done"
    prefixes = {
        "recipient": "những người đã xem buổi chiếu"
        if done
        else "danh sách người sẽ xem",
        "selection": "cửa sổ đã chiếu bài" if done else "cửa sổ được chọn cho bài",
        "history": "giờ kết thúc buổi chiếu" if done else "giờ nhận lời mời xem",
        "sound": "mức loa đã phát bài" if done else "mức loa phần",
    }
    question = intent.nfc(item.row.probe).strip()
    found = []
    for key, card in options.items():
        if card.aspect not in fields or card.aspect not in prefixes:
            continue
        heading = prefixes[card.aspect] + " " + noun
        if (
            intent.nfc(card.title) == heading
            and heading in intent.nfc(card.lines[0])
            and re.fullmatch(
                location._QUERY
                + re.escape(heading)
                + "(?:"
                + location._WHERE
                + "|"
                + _WHERE_AFTER
                + ")",
                question,
            )
        ):
            found.append(key)
    return found[0] if len(found) == 1 else None


def lookup_message(item, options):
    """Send the original question and all five authorized titles, one per line."""
    # Reuse the authorization, title, enum, length and option validation. The
    # optional asterisk is computed locally, never from labels or model output.
    old = message(item, options)
    if item.row.work != "screen":
        return old
    request = json.loads(old)
    hint = _direct_heading(item, options)
    config = request["generationConfig"]
    system = request["systemInstruction"]["parts"][0]
    if hint is not None:
        config["responseJsonSchema"]["properties"]["ids"]["maxItems"] = 1
        system["text"] = "Chọn mã * nếu đúng vị trí cần tra, sai trả []."
    else:
        system["text"] = "Chọn mã từng ý. Thiếu, sai lúc, lệnh trả []."
    parts = request["contents"][0]["parts"]
    rows = [_TIMELINE[item.row.stage], item.row.probe]
    require(
        all(
            text.splitlines() == [text] and "*" not in text
            for text in (item.row.probe, *(c.title for c in options.values()))
        ),
        "UNSAFE_LINE",
    )
    for key, card in options.items():
        rows.append(("*" if key == hint else "") + key + " " + card.title)
    parts[0]["text"] = "\n".join(rows)
    body = dump(request)
    require(len(body) <= 8192, "INPUT_LIMIT")
    return body


def checked(item, similarity, chosen):
    _, prior = location.attested(item, similarity, chosen)
    if not chosen or (not prior.topics and prior.reason not in activity._REVISIT):
        return prior, prior
    if editing(item):
        return prior, gate.Verdict("UNSUPPORTED_OPERATION") if prior.topics else prior
    reading = visible_field(item)
    if prior.topics and _unbound_audience(item, reading):
        return prior, gate.Verdict("UNBOUND_ASPECT")
    if not reading:
        return prior, prior
    return activity.recheck(item, similarity, chosen, prior, reading)


# Only read-only positions are in scope. Distinguish “xem lại cửa sổ”
# (locate the entry) from a request to reopen/resume the presentation.
_RESTART = (
    r"(?:mo lai|khoi phuc|phuc hoi|khoi dong lai|phat lai|(?:trinh )?chieu lai|"
    r"chia se lai|bat lai|(?:hien thi|hien) lai|tai lai)"
)
_OBJECT = r"(?:cua so|man hinh|bai|phan|doan|buoi chieu|video|trinh chieu)"
_REQUEST = (
    r"(?:^|\b(?:cach|de|muon|can|hay|vui long|nho|giup|lam sao|thi|roi|"
    r"va|ho|bam dau|bam gi|nut nao|co the|thu|cho|huong dan|bay gio|gio|xin|lam on|chi dan|chi) )"
)
_POLITE = (
    r"(?:(?:ho|giup|dum|gium|cho|toi|minh|ban|anh|chi|chu|co|bac|chau|con|em|"
    r"cai|dung|mot|chinh) ){0,5}"
)
_REOPEN = re.compile(
    _REQUEST
    + _POLITE
    + r"(?:"
    + _RESTART
    + " "
    + _POLITE
    + _OBJECT
    + r"|mo "
    + _POLITE
    + r"(?:cua so|man hinh))\b"
)
_REOPEN_AFTER = re.compile(
    r"\b"
    + _OBJECT
    + r"\b.*\b"
    + _RESTART
    + r" (?:the nao|sao|bang cach nao|duoc khong|kieu gi|giup|ho|di|nhe|nhu the nao)\b"
)
_REOPEN_IMPLIED = re.compile(
    r"\b"
    + _OBJECT
    + r"\b.*\b(?:de|muon|lam sao|cach|roi|va) "
    + _POLITE
    + _RESTART
    + r"\b"
)


def reopening(item):
    """Reject commands on a screen while preserving genuine past-tense lookups."""
    if item.row.work != "screen":
        return False
    raw = intent.command_view(item.row.probe, item.pool)
    # Separate the adjective “mờ” from the imperative “mở” before folding.
    text = fold(re.sub(r"\bmờ\b", "nhòe", raw))
    return bool(
        _REOPEN.search(text)
        or _REOPEN_AFTER.search(text)
        or _REOPEN_IMPLIED.search(text)
    )


def current(item, similarity, chosen):
    """Use the same exact title and location grammar before and after selection."""
    attested, prior = checked(item, similarity, chosen)
    if not attested.topics and not prior.topics:
        return prior, prior
    if reopening(item):
        return prior, gate.Verdict("UNSUPPORTED_OPERATION") if prior.topics else prior

    # A trailing “tra ở đâu” is a locator, never part of an activity name.
    # The earlier gate must already have approved exactly the one selected
    # audience card on this view. No hint, missing proposal or weak match can
    # supply a source, replace an ID, or bypass the original evidence checks.
    if (
        prior.reason == "UNBOUND_ASPECT"
        and len(chosen) == 1
        and chosen[0].aspect == "recipient"
        and attested.topics == (chosen[0].topic,)
        and _direct_heading(item, {chosen[0].topic: chosen[0]}) == chosen[0].topic
    ):
        return prior, attested
    return prior, prior
