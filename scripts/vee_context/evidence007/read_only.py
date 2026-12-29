"""Only display evidence for a lookup. Screen location cards grant no actions.

The comparison is post-selection. Both decisions consume a single set of IDs
proposed by the model. Never splice multiple partial responses together.
"""

import re
from dataclasses import replace

from ..pairs import fold
from . import gate, intent, reading, screen

# These are capabilities the six location fields cannot establish, even if the
# utterance also asks where to look. An actor "người gửi lời mời" is a noun.
_UNSUPPORTED = re.compile(
    r"\b(?:co chac|lieu co phai|co phai la|co dung la|chac la|xac minh|chung minh|chinh chu|"
    r"chung thuc|dam bao|that su la|la that|mao danh|gia danh|danh tinh|co dang tin|co an toan|"
    r"thuoc (?:nhom|truong|cong ty|co quan|don vi)|"
    r"(?:gui|chuyen|xuat|tai|in|chia se|sao chep|luu|dang|copy|phat tan) "
    r"(?:(?:lai|di|ho|giup|ve|cho toi|ra|ca|file|toan bo) )*"
    r"(?:danh sach|ten|du lieu|thong tin|ho ten|nhat ky|bang ten|lich su|tep|danh ba)|"
    r"(?:gui|chuyen) (?:sang|qua|cho|di|den) (?:lop|ca|nhom|nguoi|ben|ho|ban)|"
    r"(?:tat|bat|an|tat bot|vo hieu hoa|xoa|chinh|doi|thay|gan|go|lam mo|che) "
    r"(?:(?:cai|het|di|luon|lai|mau|cho|ho|giup|bot) )*"
    r"(?:den|bieu tuong|tin hieu|dau hieu|vien|cham|bao hieu|thong bao|mau sac|bao dong|nut|che do)|"
    r"lam sao (?:de )?(?:doi|tat|bat|gui|chuyen|sua|luu|tai|chan|xoa|huy)|"
    r"(?:cach|muon|can|thu|de) (?:khoa|ngan|xuat|chan|tat|bat|gui di|giu kin)|"
    r"(?:gia ve|phi vao|so tuoi|que quan|chuc vu|tien cong|dia chi|gioi tinh|noi lam viec))\b"
)
# Only a preamble expressing planned presentation, with a read-only question
# about the available window. Preserve every token after "nếu", including
# negations, other actors, stage markers and proper names.
_PLAN = re.compile(
    r"neu (?:(?:toi|minh|em|anh|chi|bac|chau|co|chu|con|tui) )?"
    r"(?:muon|tinh|dinh|sap) (?:chieu|phat|chia se|trinh bay|gioi thieu) "
    r".{1,80}? thi (?:[a-z]+ ){0,4}(?:xem|coi|tra|tim|nhin|doc) .+"
)
_LOCATION = re.compile(
    r"(?:(?:em|minh|toi|bac|co|chi|anh|chau|thi|can|phai|vao|trong|o|tai|nhin|tim|tra|doc|coi|xem|mo) )*"
    r"(?:dau|(?:cho|cot|muc|dong|trang|khung|phan|o|bang|the) nao)"
    r"(?: (?:thi|de|cho|moi|se|biet|thay|ro|duoc|vay|nhi|a|ha|the|nhe|em|anh|chi|bac|chau|co|chu))*"
)
_READ_AT = re.compile(
    r"(?:(?:toi|minh|em|anh|chi|bac|chau|co|chu|con|tui|da|vua) )*"
    r"(?:doc|mo|xem) (?:thu|tin|loi moi|thong bao)(?: [a-z]+){0,18} "
    r"(?:luc nao|vao may gio|may gio)"
)


def _location_reading(item, field):
    """Two closed, one-field forms. Neither permits a new subject or operation."""
    raw = intent.nfc(item.row.probe).strip()
    if item.row.stage not in {"before", "preparing"}:
        return None
    if gate.field_hints(raw) != {field} or reading.conjunction_deficit(raw, 1):
        return None
    text = fold(raw)
    if field == "selection" and _PLAN.fullmatch(text) and gate.LOCATION.search(text):
        if re.search(r"[,;….\n!]", raw.rstrip("?!.")) or not re.search(
            r"\b(?:cua so|khung|phan man hinh|vung hinh)\b", text
        ):
            return None
        return re.sub(r"^(nếu|neu)\s+", "", raw)
    pair = re.fullmatch(r"([^,;!?….\n]+)[,;]\s*([^,;!?.…\n]+)[?!.]*", raw)
    if (
        field == "history"
        and pair
        and _READ_AT.fullmatch(fold(pair[1]))
        and _LOCATION.fullmatch(fold(pair[2]))
        and not gate.field_hints(pair[2])
        and gate.minimum_parts(pair[1]) == 1
    ):
        return pair[1] + " ở đâu?"
    return None


def paired(item, similarity, chosen):
    """Keep the previous gate verbatim for the counterfactual on this proposal."""
    _, prior = screen.paired(item, similarity, chosen)
    if item.row.work != "screen" or not chosen:
        return prior, prior
    original = intent.nfc(item.row.probe)
    if _UNSUPPORTED.search(fold(original)):
        if prior.topics:
            return prior, gate.Verdict("UNSUPPORTED_OPERATION")
        return prior, prior
    if len(chosen) != 1 or prior.reason not in {
        "UNSUPPORTED_INTENT",
        "AMBIGUOUS_FOCUS",
    }:
        return prior, prior
    command = intent.command_view(original, item.pool)
    if (
        gate.unsupported_operation(command)
        or reading.ACTION.search(fold(command))
        or screen.wrong_time(item, original, chosen)
    ):
        return prior, prior
    text = _location_reading(item, chosen[0].aspect)
    if not text or text == original:
        return prior, prior
    changed = replace(item, row=replace(item.row, probe=text))
    _, result = screen.paired(changed, similarity, chosen)
    if result.topics != (chosen[0].topic,):
        return prior, prior
    return prior, replace(result, stamp=gate.stamp(item, result.topics))
