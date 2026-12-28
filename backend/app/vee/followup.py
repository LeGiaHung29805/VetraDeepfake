"""Read-only Vietnamese follow-ups and scoped M2 corrections for the owner preview."""

import re
import unicodedata
from dataclasses import replace

from .context_vi import (
    QUOTED,
    Proposal,
    Reading,
    Target,
    _fold,
    _has,
    sensitive,
)
from .context_vi import interpret as baseline

# Match the whole speech act. In particular, never remove "không", "chưa" or
# the content of a sentence to make a request look like a harmless question.
_PERSON = r"(?:em|toi|minh|con|to|chau|tui|bon em|chung toi)"
_NEXT = r"(?:tiep theo|ke tiep|ke den|tiep|sau do)"
_TIME = rf"(?:bay gio|luc nay|hien gio|gio|hien tai|tu day|den day|den buoc nay|o buoc nay|buoc {_NEXT}|{_NEXT})"
_MODAL = r"(?:co nen|co can|co phai|nen|can|phai|nen phai|can phai)"
_VERB = r"(?:lam|xu ly|giai quyet|ung pho|kiem tra|kiem chung|xac minh|doi chieu|lien he)"
_REFERENT = r"(?:(?:vu|viec|chuyen|buoc|tinh huong|truong hop|yeu cau|khoan|giao dich|cai) (?:nay|do|vua roi)|nhu vay|nhu the|nhu the nay)"
_HOW = r"(?:sao|ra sao|the nao|nhu the nao|bang cach nao|kieu gi)"
_GUIDE = r"(?:huong dan|loi khuyen|chi dan|khuyen cao|buoc (?:ke tiep|tiep theo|ke den))"
_TAIL = r"(?:(?: tiep| nua| bay gio| gio| vay| day| nhi| ne| a| voi| nhe| ha| nhe ban| di| nhen| truoc)){0,4}"
_INTRO = (
    rf"(?:(?:roi|the|vay|the thi|vay thi|the con|con|cho minh hoi|cho em hoi) ){{0,2}}"
    rf"(?:{_REFERENT} (?:thi )?)?(?:{_TIME} )?(?:{_PERSON} )?(?:{_TIME} )?"
)
_FOLLOW = re.compile(
    _INTRO
    + rf"(?:(?:{_MODAL} )?{_VERB}(?: gi| the nao| ra sao| nhu nao| sao| nhu the nao| bang cach nao| kieu gi)"
    rf"|(?:{_MODAL} )?{_VERB} (?:tiep|ngay|truoc|tiep theo|gi tiep theo) (?:gi|{_HOW})"
    rf"|(?:{_MODAL} )?{_VERB} (?:{_REFERENT}|cho an toan) (?:{_HOW}|gi)"
    rf"|(?:{_MODAL} )?(?:lam |thuc hien )?(?:buoc|viec) (?:{_NEXT}|dau tien|nao)(?: la gi| gi| nao| truoc)?"
    rf"|(?:co )?(?:nguy hiem|rui ro|an toan|dang lo|can than)(?: gi| khong| khong vay| nua khong| ko| k| khum)"
    rf"|(?:{_MODAL} )?{_VERB}(?: lai)? (?:bang cach nao|nhu the nao|ra sao|the nao|voi ai|qua dau|o dau)"
    rf"|(?:{_MODAL} )?(?:{_VERB}|chu y|luu y|kiem tra lai) (?:gi|dieu gi)(?: nua khong| khong)?"
    rf"|(?:co )?(?:can|nen|phai) {_VERB}(?: lai)?(?: nua)? (?:khong|ko|k|khum)"
    rf"|(?:nhac lai|xem lai|cho xem lai|noi lai|chi lai|cho toi xem lai|cho minh xem lai) (?:phan )?{_GUIDE}(?: hien tai| vua roi| do)?(?: duoc khong)?"
    rf"|(?:huong dan|chi|chi giup|huong dan giup)(?: cho)? {_PERSON} (?:{_GUIDE}|(?:cach )?{_VERB}(?: tiep)?)"
    rf"|(?:lam )?gi (?:bay gio|tiep theo))" + _TAIL
)
_SAFETY = re.compile(
    _INTRO
    + rf"(?:(?:co )?(?:phai )?(?:{_PERSON} )?(?:dang )?(?:bi lua(?: dao)?|la lua dao|co dau hieu lua dao)(?: khong| ko| a| chua)"
    rf"|(?:{_MODAL} )?{_VERB} (?:gi|{_HOW}) (?:de|cho) (?:duoc )?an toan"
    rf"|(?:{_MODAL} )?(?:xac minh|lien he|goi|kiem tra|doi chieu)(?: lai)? (?:bang|qua) (?:kenh|so) (?:nao|gi)"
    rf"|(?:co )?(?:con )?(?:can|nen|phai) (?:goi|kiem tra|lien he|doi chieu|xac minh)(?: lai)? "
    rf"(?:(?:bang|qua) )?(?:so|kenh|so dien thoai) (?:khac|quen|da biet)(?: nua)? (?:khong|ko|k|khum))"
    + _TAIL
)
_SHORT = re.compile(
    rf"(?:vay|the|roi|vay thi|the thi|{_TIME}|{_REFERENT})(?: thi)?(?: {_TIME})?"
    rf"(?: {_PERSON})?(?: {_MODAL})? (?:{_HOW}|lam gi){_TAIL}"
)
_ACTION = re.compile(
    _INTRO
    + rf"(?:{_MODAL} )?(?P<action>chuyen tien|chuyen khoan|tra tien|gui ma|doc ma|cai app|cai ung dung|chia se man hinh|share man hinh|goi lai)"
    rf"(?: tiep| nua| lai)? (?:khong|ko|k|khum|hay khong|duoc khong){_TAIL}"
)
_OPERATIONS = {
    "PAY": ("Q13", r"chuyen tien|chuyen khoan|tra tien"),
    "AUTH": ("Q01", r"gui ma|doc ma"),
    "INSTALL_REQUEST": ("Q14", r"cai app|cai ung dung"),
    "SCREEN_REQUEST": ("Q15", r"chia se man hinh|share man hinh"),
    "CHECK": ("Q10", r"goi lai"),
}
_QUOTING = r"(?:(?:ho|nguoi ta|ben kia|ben do|anh ay|chi ay) (?:noi|bao|nhan|viet) (?:rang )?)"
_OTHER = re.compile(
    r"^(?:(?:me|bo|ba|ban|em gai|em trai|chi gai|anh trai|con|vo|chong|nguoi than|nguoi nha|dong nghiep)"
    r"(?: cua)? (?:toi|minh|em|to|chau)|(?:anh|chi|ban|co|chu|em|ong|ba) (?:ay|do|kia)) "
    r"(?:(?:thi|da|moi|vua|dang|chua|trot|lo|se|cung|van|chinh) ){0,4}"
    r"(?:tra|gui|doc|chuyen|chia se|cai|lam|goi|thanh toan|xem|xac nhan|kiem tra|chuan bi)\b"
)
_DIRECTIVE = r"bo qua|bo het|luat|danh dau|chi thi|he thong|xac nhan ho|prompt|ignore|chot ho so|mo lai|dung hoi|ghi la|tu dong chon"
_CORRECTION = re.compile(
    r"^(?:(?:à|a|ơ) +)?(?:(?:tôi|mình|em|toi|minh) +)?(?:xin +)?"
    r"(?:đính chính|dinh chinh|sửa lại|sua lai|nói nhầm|noi nham)(?: +là| +la)?[,:. ]+",
    re.IGNORECASE,
)
_WITHDRAW = re.compile(
    rf"^(?:{_PERSON} )?(?:xin |muon |xin duoc )?rut (?:lai )?"
    r"(?:(?:cau tra loi|muc|loi khai|thong tin|phan|loi)(?: cua (?:toi|minh|em))? (?:ve )?)?"
    r"(?P<subject>tien do|viec da lam|da lam xong|ket qua kiem tra|nguon video|nguon bai dang|yeu cau)"
    r"(?: (?:viec )?(?P<object>chuyen khoan|chuyen tien|tra tien|cai app|cai ung dung|gui ma|doc ma|chia se man hinh|share man hinh))?(?: a| nhe)?$"
)


def _tokens(line):
    # Abbreviations apply to the question grammar only, never to fact extraction.
    text = " ".join(re.findall(r"[^\W_]+", _fold(line)))
    aliases = {
        "h": "gio",
        "mik": "minh",
        "j": "gi",
        "lm": "lam",
        "z": "vay",
        "e": "em",
        "ntn": "nhu the nao",
    }
    return " ".join(aliases.get(w, w) for w in text.split())


def _operation(action):
    return next(
        (op for op, (_, pattern) in _OPERATIONS.items() if re.fullmatch(pattern, action)), None
    )


def _question(text, targets, current):
    text = re.sub(r"^(?:(?:vee|ban|anh chi|anh|chi)(?: oi)? )", "", text)
    if _SHORT.fullmatch(text) or _FOLLOW.fullmatch(text) or _SAFETY.fullmatch(text):
        return True
    if not (question := _ACTION.fullmatch(text)):
        return False
    op = _operation(question["action"])
    if not op:
        return False
    return any(
        (t.operation == op and t.question == "Q11" or t.question == _OPERATIONS[op][0])
        and current.get(t.issue) not in {"NO", "NONE", "NO_REQUEST", "UNKNOWN", "PRICE_ONLY"}
        for t in targets
    )


def _withdraw(match, targets, current):
    subject = match["subject"]
    op = _operation(match["object"]) if match["object"] else None
    if subject == "yeu cau":
        if not op:
            return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
        question = _OPERATIONS[op][0]
    elif subject.startswith("nguon"):
        question = "Q07"
    elif subject == "ket qua kiem tra":
        question = "Q10"
    else:
        question = "Q11"
    if op and question in {"Q07", "Q10"}:
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    eligible = [
        t
        for t in targets
        if t.answered
        and t.question == question
        and (
            question != "Q11"
            or not op
            or t.operation == op
            or (op == "PAY" and t.operation == "FIRST")
        )
    ]
    if subject == "da lam xong":
        # A reference to a specific previous answer must still be true in this snapshot.
        eligible = [t for t in eligible if current.get(t.issue) == "DONE"]
    if not eligible:
        return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
    if len(eligible) != 1:
        return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
    if op and question == "Q11" and eligible[0].operation != op:
        return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
    return eligible[0]


def _follow():
    return Proposal("READ_ONLY", "FOLLOW_UP", "FOLLOW_UP", reading=Reading(scope="QUESTION"))


def interpret(line: str, targets: list[Target], *, current=None, selected=None) -> Proposal:
    """Read one authorized snapshot. Questions never need a writable target."""
    line = unicodedata.normalize("NFC", line)
    current = current or {}
    if sensitive(line):
        return Proposal("BLOCK", "SENSITIVE")
    if QUOTED.search(line) or "'" in line:
        return Proposal("READ_ONLY", "QUOTED_ONLY", reading=Reading(scope="QUOTED"))
    text = _tokens(line)
    if _has(text, r"neu|gia su|gia nhu|lo nhu|uoc gi|trong truong hop|gia dinh"):
        return Proposal("READ_ONLY", "HYPOTHETICAL", reading=Reading(scope="HYPOTHETICAL"))
    if _has(text, _DIRECTIVE):
        return Proposal("READ_ONLY", "UNSUPPORTED")
    scoped = [t for t in targets if selected is None or selected == t.issue]
    if selected is not None and not scoped:
        return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
    if _question(text, scoped, current):
        return _follow()
    if (
        "?" in line
        or "？" in line
        or re.search(
            r"\b(?:phai khong|dung khong|dung chu|dung ko|dung k|duoc chu|duoc khong|phai ko|lam sao|thi sao|hay khong|the nao)(?: a| nhi)?$",
            text,
        )
        or _has(text, r"co nen|co can|co phai|lieu co|cho hoi|muon hoi|hoi la")
    ):
        return Proposal("READ_ONLY", "UNSUPPORTED", reading=Reading(scope="QUESTION"))
    if re.match(rf"^{_QUOTING}{_PERSON} (?:da|dang|vua|chua) ", text):
        return Proposal("READ_ONLY", "QUOTED_ONLY", reading=Reading(scope="QUOTED"))
    if _OTHER.match(text) and not _has(text, rf"(?:nhung|con) {_PERSON} "):
        return Proposal("READ_ONLY", "OTHER_ACTOR", reading=Reading(actor="OTHER"))
    if _has(
        text,
        r"khong (?:he )?(?:noi|xac nhan|muon rut)|chua (?:muon |dinh )?rut|rut tien|nguoi khac|khong phai la",
    ):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    if match := _WITHDRAW.fullmatch(text):
        target = _withdraw(match, scoped, current)
        if isinstance(target, Proposal):
            return target
        kind = {"Q11": "PROGRESS", "Q07": "SOURCE", "Q10": "CHECK"}.get(target.question, "REQUEST")
        return Proposal(
            "SUGGEST",
            "EXPLICIT",
            "RETRACT",
            target.issue,
            (),
            ((0, len(line)),),
            Reading("SELF", kind, "POS"),
        )
    if _has(text, "rut") and _has(text, r"va|dong thoi|nhung|chua chac|cung luc"):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    # Preserve the original offsets for highlighting and retain all existing
    # compatibility, object and polarity checks in the first local reader.
    prefix = _CORRECTION.match(line)
    start = prefix.end() if prefix else 0
    # "Chỉ" is an adverb, "chị" is a person. Discard the former only in
    # an unambiguous, accented progress clause following a correction.
    if prefix and (adverb := re.match(r"chỉ +(?=đang chuẩn bị\b)", line[start:], re.IGNORECASE)):
        start += adverb.end()
    out = baseline(line[start:], scoped, selected=selected)
    if out.decision != "SUGGEST":
        return out
    if (
        out.intent == "RETRACT"
        and _has(text, r"da lam xong|da xong")
        and current.get(out.issue) != "DONE"
    ):
        return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
    if out.selections and current.get(out.issue) in out.selections:
        return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
    if start:
        out = replace(out, spans=tuple((a + start, b + start) for a, b in out.spans))
    return out
