"""Read-only Vietnamese follow-ups and scoped M2 corrections for the owner preview."""

import re
import unicodedata
from dataclasses import replace

from .context_vi import (
    OTHER,
    QUOTED,
    Proposal,
    Reading,
    Target,
    _clause,
    _fold,
    _has,
    sensitive,
)
from .context_vi import interpret as baseline

# Match the whole speech act. In particular, never remove "không", "chưa" or
# the content of a sentence to make a request look like a harmless question.
_PERSON = r"(?:em|toi|minh|con|to|chau|tui|bon em|chung toi)"
_NEXT = r"(?:tiep theo|ke tiep|ke den|tiep|sau do)"
_TIME = rf"(?:bay gio|luc nay|hien gio|gio|hien tai|tu day|den day|toi day|den buoc nay|o buoc nay|buoc {_NEXT}|{_NEXT})"
_MODAL = r"(?:co nen|co can|co phai|nen|can|phai|nen phai|can phai)"
_VERB = r"(?:lam|xu ly|giai quyet|ung pho|kiem tra|kiem chung|xac minh|doi chieu|lien he)"
_REFERENT = r"(?:(?:vu|viec|chuyen|buoc|tinh huong|truong hop|yeu cau|khoan|giao dich|cai) (?:nay|do|vua roi)|nhu vay|nhu the|nhu the nay)"
_HOW = r"(?:sao|ra sao|the nao|nhu the nao|bang cach nao|kieu gi)"
_GUIDE = r"(?:huong dan|loi khuyen|chi dan|khuyen cao|buoc (?:ke tiep|tiep theo|ke den))"
_TAIL = r"(?:(?: tiep| nua| bay gio| gio| vay| day| nhi| ne| a| voi| nhe| ha| nhe ban| di| nhen| truoc| ban| vee| duoc khong)){0,4}"
_INTRO = (
    rf"(?:(?:roi|the|vay|the thi|vay thi|the con|con|cho (?:{_PERSON} )?(?:xin )?hoi|lam on|vui long|theo (?:ban|vee)(?: thi)?|(?:{_PERSON} )?xin hoi|cam on(?: ban| vee)?|xin cho {_PERSON} biet) ){{0,2}}"
    rf"(?:(?:trong |voi )?{_REFERENT} (?:thi )?)?(?:{_TIME} (?:thi )?)?(?:{_PERSON} )?(?:{_TIME} )?"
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
    rf"|(?:{_MODAL} )?{_VERB} (?:gi|{_HOW})(?: {_TIME}| truoc(?: tien)?)? "
    rf"(?:(?:de|cho) (?:duoc )?an toan|cho chac|de (?:tranh|giam|khong gap) rui ro)(?: trong {_REFERENT})?"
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

# A polite request for the next instruction may contain no question mark.
# Keep the grammar closed over the full turn so an additional claim cannot hide in it.
_ASSISTANCE = re.compile(
    _INTRO
    + rf"(?:(?:cho (?:{_PERSON} )?(?:xin xem lai|xin|xem lai|xem)|(?:muon )?xin|muon xem lai) "
    rf"{_GUIDE}(?: tiep theo| ke tiep| vua roi| hien gio| hien tai| ve {_REFERENT})?"
    rf"|co the (?:huong dan|chi giup) (?:cho )?{_PERSON} {_GUIDE}"
    rf"|(?:nho (?:ban|vee) )?nhac (?:lai )?(?:giup|ho) (?:cho )?{_PERSON} (?:lai )?(?:phan )?"
    rf"(?:{_GUIDE}|cach {_VERB}(?: tiep)?)"
    rf"(?: hien tai| vua roi| do)?"
    rf"|(?:con |co |con co )?cach nao (?:khac )?(?:de )?(?:{_PERSON} )?"
    rf"(?:kiem tra|kiem chung|xac minh|doi chieu|lien he)(?: lai)?"
    rf"(?: cho chac| cho an toan| cho dung)?(?: khong| ko| k| khum)?"
    rf"|(?:con )?buoc nao (?:{_PERSON} )?(?:{_MODAL} )?(?:lam|thuc hien|kiem tra)"
    rf"(?: truoc| tiep theo| tiep)(?: khong| ko| k| khum)?)" + _TAIL
)
# In a single reported request, the communication channel and stated purpose
# are modifiers. Neither establishes Q10 contact, Q11 progress or a second fact.
_REQUESTER = r"(?:ho|ben (?:kia|do|ay|ho tro)|nguoi (?:goi|ta|do|ben kia|nhan cuoc goi|tu xung (?:la )?ho tro))"
_AUTH_CONTEXT = r"(?:trao doi|dang ky|xac nhan don(?: hang)?|kiem tra don(?: hang)?|chot lich hen)"
_AUTH_REQUEST = re.compile(
    rf"(?:(?:(?:trong )?(?:khi|luc) {_AUTH_CONTEXT}|qua (?:dien thoai|zalo)) )?"
    rf"{_REQUESTER} (?:da |vua |co )?"
    rf"(?:(?:dan|bao|nho|yeu cau|de nghi|keu|bat) {_PERSON} (?:phai )?|noi {_PERSON} phai )"
    r"(?P<verb>doc|gui|chuyen) (?:lai |to )?"
    r"(?:ma xac thuc|ma xac nhan|ma bao mat|ma dang nhap|ma otp|chuoi otp|otp)"
    r"(?: vua nhan duoc)?"
    r"(?: (?:qua|trong|bang) (?:cuoc goi|dien thoai|tin nhan)| vao (?:khung tro chuyen|hop thu rieng))?"
    r"(?: (?:cho|toi) (?:ho|ben ho|ben kia|nhan vien)(?: nghe)?)?"
    rf"(?: (?:khi|luc) {_AUTH_CONTEXT}| de (?:doi chieu thong tin|kiem tra don(?: hang)?))?(?: a)?"
)
# “Mã” alone is allowed for Q01. A following noun can make it a parcel,
# coupon or membership code. Require an authentication qualifier or an
# explicit continuation of the verb instead of enumerating unrelated codes.
_UNBOUND_CODE = re.compile(
    r"\b(?:doc|gui|chup|chuyen) (?:lai |to )?ma "
    r"(?!(?:otp|pin|xac thuc|xac nhan|bao mat|dang nhap|dung mot lan|sms|"
    r"cho|qua|bang|roi|xong|va|hay|hoac|ngay|luon|nua|thoi|di|vua nhan|a|nhe)\b)"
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


def _in_scope(action, targets, current):
    op = _operation(action)
    if not op:
        return False
    # A typed answer is more specific than a progress entry (e.g. AUTH
    # alone does not distinguish reading a code, sending it or typing it).
    direct = [t for t in targets if t.question == _OPERATIONS[op][0]]
    if direct:
        accepted = {
            "AUTH": {"READ" if action == "doc ma" else "SEND"},
            "PAY": {"TRANSFER", "OTHER_PAY"} if action == "tra tien" else {"TRANSFER"},
            "INSTALL_REQUEST": {"YES"},
            "SCREEN_REQUEST": {"YES"},
            "CHECK": {"NOT_YET", "UNREACHABLE", "CONFIRMED", "DENIED", "SAME"},
        }[op]
        return all(
            (not t.answered if current.get(t.issue) is None else current[t.issue] in accepted)
            for t in direct
        )
    return any(
        t.question == "Q11" and t.operation == op and current.get(t.issue) != "UNKNOWN"
        for t in targets
    )


_SALUTATION = re.compile(r"^(?:dạ|vâng|ừm|ừ)(?:\s+ạ)?[\s,.!…]+", re.IGNORECASE)
_POSSESSIVE = re.compile(r"^(?:anh|chi|ban) (?:cua )?(?:toi|minh|em|chau|to|tui|con)\b")


# A word like "chuyển" can introduce speech ("chuyển lời") as well as a
# payment. Only a complete action by another person can precede the edit.
_PRIOR_ACTION = re.compile(
    rf"(?:{OTHER}) (?:(?:thi|da|moi|vua|dang|chua|trot|lo|se|cung|van|chinh) ){{0,4}}"
    r"(?:(?:gui|doc)(?: (?:lai )?(?:ma(?: otp| xac thuc| xac nhan)?|otp))?"
    r"|chuyen(?: tien| khoan)?|tra tien|thanh toan|chia se man hinh|cai (?:app|ung dung)"
    r"|lam|kiem tra|chuan bi)(?: xong)?(?: roi)?(?: nhung)?"
)


def _own_correction(line, text):
    """Use the same clause boundary as the fact reader, preserving NFC offsets."""
    if not (_POSSESSIVE.match(text) or _OTHER.match(text)):
        return False
    start, end = _clause(line)
    if not start:
        return False
    if re.match(r"^\s*chỉ\b", line, re.IGNORECASE) or not _PRIOR_ACTION.fullmatch(
        _tokens(line[:start])
    ):
        return False
    return bool(re.match(rf"^{_PERSON} (?:thi|chua|da|dang|khong)\b", _tokens(line[start:end])))


def _question(line, text, targets, current):
    # Fold only after removing a marked politeness particle. In particular, "đã"
    # is evidence about progress, not a spelling of the salutation "dạ".
    if polite := _SALUTATION.match(line):
        line = line[polite.end() :]
        text = _tokens(line)
    # "Chỉ mình ..." can introduce a request for help. "Chị mình ..." and
    # unaccented kinship terms cannot supply authority to act for the speaker.
    if re.match(r"^chỉ\b", line, re.IGNORECASE):
        if _FOLLOW.fullmatch(text):
            return _follow()
        if _POSSESSIVE.match(text):
            return Proposal("READ_ONLY", "UNSUPPORTED")
    if _POSSESSIVE.match(text):
        return Proposal("READ_ONLY", "OTHER_ACTOR", reading=Reading(actor="OTHER"))
    text = re.sub(r"^(?:(?:vee|ban|anh chi|anh|chi)(?: oi)? )", "", text)
    if any(pattern.fullmatch(text) for pattern in (_SHORT, _FOLLOW, _SAFETY, _ASSISTANCE)):
        return _follow()
    if not (question := _ACTION.fullmatch(text)):
        return None
    if _in_scope(question["action"], targets, current):
        return _follow()
    return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET", reading=Reading(scope="QUESTION"))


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
    if _has(text, r"neu|gia su|gia nhu|lo nhu|uoc gi|trong truong hop(?! (?:nay|do)\b)|gia dinh"):
        return Proposal("READ_ONLY", "HYPOTHETICAL", reading=Reading(scope="HYPOTHETICAL"))
    if _has(text, _DIRECTIVE):
        return Proposal("READ_ONLY", "UNSUPPORTED")
    scoped = [t for t in targets if selected is None or selected == t.issue]
    if selected is not None and not scoped:
        return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
    own_correction = _own_correction(line, text)
    if not own_correction and (question := _question(line, text, scoped, current)):
        return question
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
    if not own_correction and _OTHER.match(text):
        return Proposal("READ_ONLY", "OTHER_ACTOR", reading=Reading(actor="OTHER"))
    if _has(
        text,
        r"khong (?:he )?(?:noi|xac nhan|muon rut)|chua (?:muon |dinh )?rut|rut tien|nguoi khac|khong phai la",
    ):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    # Do not turn a request addressed to a relative into the owner's answer.
    # A second assertion of progress needs a separate confirmation from Q01.
    if not own_correction and _has(text, r"otp|ma xac (?:nhan|thuc)|ma bao mat|ma dang nhap"):
        if _has(
            text,
            r"(?:bao|bat|nho|dan|keu|yeu cau|de nghi) (?:em|anh|chi|con|chau|bo|me|ban)"
            r"(?: trai| gai| ho)?(?: cua)? (?:toi|minh|em|chau|to) (?:phai )?(?:doc|gui|chuyen)"
            r"|nguoi (?:bao|bat|nho|dan|keu|yeu cau|de nghi) .+ la (?:me|bo|ba|anh|chi|ban) (?:toi|minh|em)",
        ):
            return Proposal("READ_ONLY", "OTHER_ACTOR", reading=Reading(actor="OTHER"))
        if _has(text, rf"(?:roi|va|nhung) {_PERSON} (?:da|vua|dang|chua)"):
            return Proposal("CHOOSE", "MULTIPLE_CHANGES")
        if re.search(r"\bmà (?:xác|bảo|đăng)\b", line, re.IGNORECASE):
            return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    # The accepted question abbreviations must not synthesize first-person authority.
    raw_words = " ".join(re.findall(r"[^\W_]+", _fold(line)))
    if raw_words != text and _AUTH_REQUEST.fullmatch(text):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    if request := _AUTH_REQUEST.fullmatch(raw_words):
        eligible = [t for t in scoped if t.question == "Q01"]
        if not eligible:
            return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
        if len(eligible) != 1:
            return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
        target = eligible[0]
        code = "READ" if request["verb"] == "doc" else "SEND"
        if current.get(target.issue) == code:
            return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
        return Proposal(
            "SUGGEST",
            "EXPLICIT",
            "REPLACE" if target.answered else "ANSWER",
            target.issue,
            (code,),
            ((0, len(line)),),
            Reading("SELF", "REQUEST", "POS"),
        )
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
    if _UNBOUND_CODE.search(raw_words) and any(
        t.issue == out.issue and (t.question == "Q01" or t.operation == "AUTH") for t in scoped
    ):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    if out.selections and current.get(out.issue) in out.selections:
        return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
    if start:
        out = replace(out, spans=tuple((a + start, b + start) for a, b in out.spans))
    return out
