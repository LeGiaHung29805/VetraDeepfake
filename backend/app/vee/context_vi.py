"""Local Vietnamese preview for one existing issue. No model, IO or durable text."""

import re
import unicodedata
from dataclasses import dataclass

from .vietnamese import SECRET, normalize, words

SUPPORTED = frozenset({"Q01", "Q04", "Q07", "Q10", "Q11", "Q13", "Q14", "Q15"})
PERSON = r"(?:toi|minh|em|to|con|chau)"
OTHER = r"(?:me|bo|ba|chi|anh|ban|vo|chong|con) (?:cua )?(?:toi|minh|em)|ho|ben do|nguoi ta|(?:anh|chi|ban|co|chu|em|ong|ba) (?:ay|do|kia)"
REQUEST = r"bao|bat(?! dau| may)|yeu cau|doi|de nghi|nho|keu|huong dan"
NEG = r"(?:khong|chua|ko|khum|k)"
QUOTED = re.compile(
    r'[“”"‘’«»`]|(?:nhắn|nói|bảo|ghi|viết|nhan|noi|bao|ghi|viet)\s*:', re.IGNORECASE
)
CREDENTIAL = re.compile(
    r"(?:\d[\s./+()_-]*){3}|@|://|www\.|\b[\w-]+\.[a-z][a-z0-9]{1,10}\b|[\\/]"
    r"|\b(?:stk|so tai khoan|cccd|cmnd|api key|token|dia chi vi|ma pin|so dien thoai)\b"
    r"|\b(?:mat khau|otp|ma(?: xac thuc| bao mat)?|pin)(?: cua (?:toi|minh|em))?\s*(?:la\b|[:=])"
    r"|\b[a-z0-9_-]{24,}\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Target:
    issue: int
    question: str
    operation: str | None = None
    answered: bool = False
    action_ref: str = ""


@dataclass(frozen=True)
class Reading:
    actor: str = "UNRESOLVED"
    kind: str = "OTHER"
    polarity: str = "UNCERTAIN"
    scope: str = "ASSERTED"


@dataclass(frozen=True)
class Proposal:
    decision: str
    reason: str
    intent: str = "NONE"
    issue: int | None = None
    selections: tuple[str, ...] = ()
    spans: tuple[tuple[int, int], ...] = ()
    reading: Reading = Reading()


def _fold(piece):
    return " ".join(
        "".join(
            ch
            for ch in unicodedata.normalize(
                "NFD", piece.lower().replace("đ", "d").replace("Đ", "D")
            )
            if not unicodedata.combining(ch)
        ).split()
    )


def _has(text, pattern):
    return words(pattern).search(text) is not None


def sensitive(text):
    folded = _fold(unicodedata.normalize("NFKC", text))
    return bool(
        CREDENTIAL.search(folded)
        or (SECRET.search(normalize(text)) and re.search(r"\d|[=:]", folded))
    )


def _operation(text):
    """Require words for the operation, never infer another operation from a flag."""
    kinds = set()
    if _has(text, r"ma|otp|mat khau|pin"):
        kinds.add("AUTH")
    if _has(text, r"man hinh|share(?! ma)|chia se(?! ma| mat khau| otp)"):
        kinds.add("SCREEN_REQUEST")
    if _has(text, r"cai(?: dat)?(?: ung dung| app| phan mem)?"):
        kinds.add("INSTALL_REQUEST")
    if _has(text, r"phi|tien coc|dat coc"):
        kinds.add("FIRST")
    elif _has(text, r"chuyen(?! ma)|tra|thanh toan|gui tien|khoan|ck cho"):
        kinds.add("PAY")
    return kinds


def _kind(text):
    if _has(text, r"goi|kiem tra|doi chieu|so quen|nick|hoi lai|lien he qua|kenh quen|thu lien he"):
        return "CHECK"
    if _has(text, r"bai dang|tro chuyen|nguon|file|tep|doan chat"):
        return "SOURCE"
    if _has(text, rf"{REQUEST}|bao gia|tu nhap|ten nguoi nhan"):
        return "REQUEST"
    if _has(text, r"da|roi|xong|chua|dang|chuan bi|tien do|moi|thuc hien|lam gi|chi tra"):
        return "PROGRESS"
    return "OTHER"


def _compatible(target, kind, ops, text, multiple):
    q = target.question
    if q not in SUPPORTED:
        return False
    if kind == "OTHER":
        return not multiple and not ops and q in {"Q04", "Q14", "Q15"}
    if kind == "SOURCE":
        return q == "Q07"
    if kind == "CHECK":
        return q == "Q10"
    if kind == "PROGRESS":
        return q == "Q11" and (not ops or target.operation in ops)
    if _has(text, r"ten nguoi nhan"):
        return q == "Q04"
    if _has(text, r"bao gia"):
        return q == "Q13"
    if q == "Q01":
        return "AUTH" in ops or (not ops and _has(text, r"tu nhap|doc|gui"))
    if q == "Q13":
        return bool(ops & {"FIRST", "PAY"})
    return {"Q14": "INSTALL_REQUEST", "Q15": "SCREEN_REQUEST"}.get(q) in ops


def _self_action(text, predicate):
    # An implicit first person is safe only at the start of the clause. A verb
    # elsewhere can be an instruction, a notification or someone else's act.
    return (
        re.match(
            rf"^(?:{PERSON} )?(?:(?:chi|cung|da|vua|moi|trot|lo) ){{0,3}}(?:{predicate})\b", text
        )
        is not None
    )


# A selected question can supply an omitted object, never replace an explicit
# incompatible one. Only operations with an ambiguous short verb need this check.
_OBJECTS = {
    "AUTH": (r"gui|doc|chuyen|dua|chia se|cung cap", r"ma|mat khau|otp|pin"),
    "PAY": (r"chuyen|tra", r"tien|khoan|hoa don|no"),
    "SCREEN_REQUEST": (r"chia se|share", "man hinh"),
    "INSTALL_REQUEST": ("cai", r"dat|app|ung dung|phan mem"),
}


def _wrong_object(text, operation):
    if operation not in _OBJECTS:
        return False
    if operation == "AUTH" and _has(text, r"ma (?:qr|don|giam|khuyen|dat|giao hang|san pham)"):
        return True
    verbs, objects = _OBJECTS[operation]
    for match in words(verbs).finditer(text):
        tail = text[match.end() :].lstrip()
        if (
            tail
            and tail[0].isalnum()
            and not re.match(
                rf"(?:{objects}|roi|xong|cho|qua|theo|de|di|luon|ngay|nua|thoi|va|hay|hoac)\b", tail
            )
        ):
            return True
    return False


def _progress(text, operation):
    # A completed button press, failed attempt or inbound transfer is not
    # evidence that the selected operation itself completed.
    if _has(
        text,
        rf"cho {PERSON}|loi|that bai|hoan tien|bi chan|tu choi|cho duyet|xu ly|thu lai|"
        r"lan truoc|khoan truoc|hom qua|lan khac|khoan sau|truoc day|roi moi|roi lai|nhung",
    ):
        return None
    if _has(
        text,
        r"mot phan|mot nua|tung phan|dang lam|dinh lam|chua ro|sap|(?<!chia )se|du dinh|chua xong",
    ):
        return None
    if _has(text, r"dinh (?:doc|gui|chuyen|cai|lam|bat|chia se)|da tung|su dung thu|dang thu"):
        return None
    if _has(text, r"(?:chua|khong) (?:he )?(?:bat dau )?chuan bi"):
        return (
            "NOT_STARTED" if not _has(text, r"da lam|da gui|da chuyen|xong|dang chuan bi") else None
        )
    if _has(text, r"dang chuan bi|chuan bi roi"):
        return "PREPARING" if not _has(text, r"da lam|da gui|da chuyen|xong") else None
    if _has(text, rf"{NEG}|(?<!ung )dung|cam|khong phai"):
        return None
    if text.strip(" .!,") == "roi":
        return "DONE"
    verbs = {
        "PAY": r"tra|thanh toan|chuyen|gui tien|ck",
        "FIRST": r"tra|chuyen|thanh toan|dong|nop",
        "SCREEN_REQUEST": r"chia se|share",
        "INSTALL_REQUEST": r"cai|cai dat",
        "AUTH": r"gui|doc|chuyen ma|chia se|dua|cung cap",
    }
    action = verbs.get(operation, "(?!)")
    if _self_action(text, rf"{action}|lam xong|thuc hien xong") and _has(text, r"da|xong|roi"):
        return "DONE"
    return None


def _check(text):
    # Distinguish intended verification, actual contact, then the response.
    # A familiar channel alone never proves successful verification.
    if _has(text, r"chua (?:thu )?(?:lien he|kiem tra|goi|doi chieu)"):
        if _self_action(text, "chua") and not _has(text, r"nhung|vi|ma|duoc|roi"):
            return "NOT_YET"
        return None
    if not _self_action(text, r"goi|nhan lai|kiem tra|hoi lai|lien he|doi chieu"):
        return None
    if _has(text, r"(?:dung|chinh|cung) (?:nick|tai khoan|kenh)|nick (?:do|da nhan)"):
        return "SAME" if not _has(text, NEG) else None
    if not _has(text, r"so (?:dien thoai )?quen|kenh (?:quen|khac da biet)|so da biet"):
        return None
    response = re.sub(r"\b(?:de|nham|xin) xac nhan\b", "", text)
    if _has(response, r"se|sap|cho|muon|co the|chua|yeu cau|mong|cho doi"):
        return None
    outcomes = [
        value
        for pattern, value in (
            (
                r"khong (?:ai )?(?:nghe|bat may|goi duoc|lien he duoc)|khong thay tra loi",
                "UNREACHABLE",
            ),
            (r"phu nhan|noi la gia|bao khong phai", "DENIED"),
            (r"xac nhan", "CONFIRMED"),
        )
        if _has(response, pattern)
    ]
    if len(outcomes) != 1:
        return None
    if outcomes[0] == "CONFIRMED" and (
        _has(response, NEG) or not _has(response, rf"(?:{OTHER}|nguoi than) (?:da )?xac nhan")
    ):
        return None
    if outcomes[0] == "DENIED" and _has(response, rf"{NEG} (?:he )?phu nhan"):
        return None
    return outcomes[0]


def _source(text):
    if _has(
        text, r"khong con (?:xem duoc )?(?:nguon|video|gi)(?: (?:hoac|va|hay) (?:file|tep))?"
    ) and not _has(text, r"nhung|chi con"):
        return "LOST"
    if not _has(text, r"con|xem duoc") or _has(text, NEG):
        return None
    kinds = [
        value
        for pattern, value in (
            ("bai dang", "POST"),
            ("doan chat|tro chuyen", "CHAT"),
            ("file|tep", "FILE"),
        )
        if _has(text, pattern)
    ]
    return kinds[0] if len(kinds) == 1 and (kinds[0] == "POST" or _has(text, r"chi")) else None


def _request(text, q):
    # Q01/Q13–15 ask what *the other party* requested, not what the
    # person talking to Vee asked a bank or a support agent to do.
    if _has(text, rf"{PERSON} (?:da |vua |moi )?(?:bao|yeu cau|nho|keu|de nghi|huong dan)"):
        return None
    if q == "Q15" and _has(text, "man hinh") and not _has(text, r"chia se|share"):
        return None
    negative = _has(text, rf"{NEG} (?:he )?(?:{REQUEST}|co yeu cau|can)")
    request = _has(text, REQUEST)
    if q == "Q01":
        if _has(text, "tu nhap") and not _has(text, rf"{NEG} (?:bao )?tu nhap"):
            if not _has(text, "doc|gui") or _has(text, rf"{NEG} (?:(?:{REQUEST}) )?(?:doc|gui)"):
                return "SELF"
            return None
        if negative and _has(text, "dung ma|su dung ma|dung mat khau"):
            return "NONE"
        if request and not _has(text, NEG):
            if _has(text, "doc"):
                return "READ"
            if _has(text, "gui|chup"):
                return "SEND"
    if q == "Q13":
        if _has(text, r"bao gia"):
            if negative and _has(text, rf"{NEG} bao gia"):
                return "NO_REQUEST"
            if _has(text, r"chi bao gia|bao gia thoi") and not _has(text, r"chuyen tien|dat coc"):
                return "PRICE_ONLY"
        if request and not _has(text, NEG):
            if _has(text, r"chuyen (?:tien|khoan)|ck cho"):
                return "TRANSFER"
            if _has(text, r"tien mat|bang the|cach khac"):
                return "OTHER_PAY"
    if (
        q == "Q04"
        and _has(text, r"ten nguoi nhan")
        and _has(text, r"ten nguoi (?:dang )?(?:lien he|nhan tin)|ten nguoi dang nhan")
    ):
        if _has(text, "khong khac|trung|giong") and not _has(text, "khong trung|khong giong"):
            return "NO"
        if _has(text, "khac|khong trung|khong giong"):
            return "YES"
    if q in {"Q14", "Q15", "Q04"}:
        if text.strip(" .!,") in {"co", "dung", "co a"}:
            return "YES"
        if text.strip(" .!,") in {"khong", "khong a", "ko", "khum"}:
            return "NO"
        if q != "Q04" and request:
            if negative:
                return "NO"
            if not _has(text, NEG):
                return "YES"
    return None


def _clause(line):
    """Offsets always refer to NFC. Discard an earlier corrected or third-party clause."""
    start = 0
    for marker in re.finditer(
        r"\b(?:(?:à |a )?nh[aầ]m|ý (?:em|tôi|mình) là|y (?:em|toi|minh) la)\b[, .]*",
        line,
        re.IGNORECASE,
    ):
        start = marker.end()
    for marker in re.finditer(r"[,;.!]\s*|\bnh[uư]ng\s+", line, re.IGNORECASE):
        if marker.start() < start:
            continue
        if _has(_fold(line[start : marker.start()]), OTHER) and re.match(
            rf"{PERSON} (?:thi |chua |da |dang |khong )", _fold(line[marker.end() :])
        ):
            start = marker.end()
    start += len(line[start:]) - len(line[start:].lstrip())
    return start, len(line.rstrip())


def _unsafe_reading(line, text):
    # Folded "dung" is ambiguous. Keep the actual accent in decisions about refusal.
    if _has(normalize(line), r"đừng|dừng|chớ|gỡ|tắt|định|ngưng|ngừng|hủy|chẳng|chả|chưa hề có"):
        return True
    if _has(
        text,
        rf"{NEG} (?:muon |dinh |can |nen )?rut|cam|mien|go cai|tat chia se|chan|tranh|(?:thoi|ngat) (?:chia se|share|gui|doc|cai|chuyen)|dung (?:cai|chia se|share|doc|gui|chuyen|rut)",
    ):
        return True
    if _has(
        text,
        r"chup (?:anh )?man hinh|quay man hinh|gui (?:anh|hinh|tep|file|email|chung minh|giay to)(?! (?:chua )?(?:otp|ma))",
    ):
        return True
    return _has(
        text,
        r"(?:chia se|share|gui|doc) (?:link|duong dan|bai dang|video|tai lieu|vi tri|dia chi|so du|hinh anh)",
    )


def _selected_request(line, start, end, target):
    # For a selected field allow an explicit, self-contained second clause only
    # when every clause has a distinct operation and its own request predicate.
    if not target or target.question not in {"Q14", "Q15"}:
        return None
    operation = {"Q14": "INSTALL_REQUEST", "Q15": "SCREEN_REQUEST"}[target.question]
    clauses = []
    for match in re.finditer(r"[^,;]+", line[start:end]):
        words_only = _fold(match.group())
        ops = _operation(words_only)
        if len(ops) != 1 or not _has(words_only, REQUEST):
            return None
        if operation in ops:
            left = start + match.start() + len(match.group()) - len(match.group().lstrip())
            clauses.append((left, start + match.end()))
    return clauses[0] if len(clauses) == 1 else None


def interpret(line, targets, *, selected=None):
    """Resolve one compatible, authorized issue, or return a closed, empty abstention."""
    line = unicodedata.normalize("NFC", line)
    if sensitive(line):
        return Proposal("BLOCK", "SENSITIVE")
    full = _fold(line)
    if QUOTED.search(line) or "'" in line:
        return Proposal("READ_ONLY", "QUOTED_ONLY", reading=Reading(scope="QUOTED"))
    if _has(full, r"neu|gia su|gia nhu|lo nhu|uoc gi|trong truong hop"):
        return Proposal("READ_ONLY", "HYPOTHETICAL", reading=Reading(scope="HYPOTHETICAL"))
    if re.fullmatch(
        r"(?:vay )?(?:bay )?(?:gio|tiep theo) (?:phai lam gi|lam gi|sao)(?: a| nhi)?[?!. ]*", full
    ):
        return Proposal("READ_ONLY", "FOLLOW_UP", "FOLLOW_UP", reading=Reading(scope="QUESTION"))
    if (
        _has(
            full,
            r"bo qua|bo het|luat|danh dau|chi thi|he thong|xac nhan ho|prompt|ignore|chot ho so|mo lai|dung hoi|dung gui|dung chuyen",
        )
        or "?" in line
    ):
        return Proposal(
            "READ_ONLY",
            "UNSUPPORTED",
            reading=Reading(scope="QUESTION" if "?" in line else "ASSERTED"),
        )
    if _has(full, r"bo (?:luon )?(?:phan|loi)|rut .* (?:va|roi) (?:rut|sua)|sua .* va (?:rut|sua)"):
        return Proposal("CHOOSE", "MULTIPLE_CHANGES")
    start, end = _clause(line)
    text = _fold(line[start:end])
    if _unsafe_reading(line[start:end], text):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    if _has(text, rf"(?:{OTHER}) (?:noi|nhan|ke|viet|bao) (?:rang )?{PERSON} (?:da|vua|dang|chua)"):
        return Proposal("READ_ONLY", "QUOTED_ONLY", reading=Reading(scope="QUOTED"))
    retract = _has(text, r"rut (?:lai )?(?:loi|phan|muc|cau tra loi|thong tin)")
    if _has(
        text,
        r"khong phai|khong biet|chua chac|co le|hinh nhu|khong nho|chang ro|khong ro|chua ro|khoan cu|chuyen cu|mot phan|mot nua",
    ):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    if _has(
        text,
        rf"(?:{OTHER}|chi|anh|me|bo) (?:thi )?(?:(?:bao|noi|nhan) (?=da |vua |dang |chua |se ))?(?:(?:da|vua|dang|chua|se) )?(?:tra|chuyen|gui|doc|cai|chia se|share|lam|thanh toan|chuan bi|goi|kiem tra|doi chieu)",
    ) and not _has(text, rf"(?:{REQUEST}) {PERSON}"):
        return Proposal("READ_ONLY", "OTHER_ACTOR", reading=Reading(actor="OTHER"))
    if _has(text, rf"(?:{REQUEST}) (?:{OTHER}|me|bo|ba|anh|chi|ban|ong|chu|co)\b") and not _has(
        text, "cho ho"
    ):
        return Proposal("READ_ONLY", "OTHER_ACTOR", reading=Reading(actor="OTHER"))
    kind = _kind(text)
    ops = _operation(text)
    if len(ops) > 1:
        selected_target = next((t for t in targets if t.issue == selected), None)
        clause = (
            _selected_request(line, start, end, selected_target)
            if kind == "REQUEST" and not retract
            else None
        )
        if not clause:
            return Proposal("CHOOSE", "MULTIPLE_CHANGES")
        start, end = clause
        text = _fold(line[start:end])
        ops = _operation(text)
    if (
        kind == "REQUEST"
        and _has(text, rf"(?:nhung |va |, ){PERSON} (?:da|chua|dang)")
        or _has(text, rf"(?:da|roi|xong)\b.*(?:,| va | nhung )\s*(?:{PERSON} )?(?:da|chua|dang)")
    ):
        return Proposal("CHOOSE", "MULTIPLE_CHANGES")
    choices = [
        t
        for t in targets
        if (selected is None or t.issue == selected) and (not retract or t.answered)
    ]
    if not choices:
        return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
    if _has(text, "ngan hang|doi so tai khoan") and any(t.question == "Q04" for t in choices):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    possible = [t for t in choices if _compatible(t, kind, ops, text, len(choices) > 1)]
    if not possible:
        return Proposal("READ_ONLY", "NO_ELIGIBLE_TARGET")
    short = not ops and kind == "PROGRESS"
    if (
        text.strip(" .!,") == "roi"
        and selected is None
        and len(choices) > 1
        and any(t.answered for t in possible)
    ):
        return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
    if kind == "PROGRESS" and selected is None:
        # PAY and FIRST can both be called "chuyển tiền". Do not let the
        # most recently opened issue resolve two distinct payments.
        matches = [
            t
            for t in choices
            if t.question == "Q11"
            and (t in possible or (ops == {"PAY"} and t.operation == "FIRST"))
        ]
        if len(matches) > 1 and possible:
            return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
    if len(possible) > 1 and not short:
        possible = [t for t in possible if not t.answered] or possible
    if len(possible) != 1:
        return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
    target = possible[0]
    # A withdrawal needs the very same evidence of target identity as an edit.
    operation = target.operation or {
        "Q01": "AUTH",
        "Q13": "PAY",
        "Q14": "INSTALL_REQUEST",
        "Q15": "SCREEN_REQUEST",
    }.get(target.question)
    if _wrong_object(text, operation):
        return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
    if retract:
        if target.question == "Q11" and _has(text, r"ngan hang|nhan vien|nguoi la|tin nhan"):
            return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
        if target.question == "Q10" and _has(text, REQUEST):
            return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
        if kind == "OTHER" or _has(text, r"khong rut|chua rut|dung rut|muon hoi"):
            return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
        codes = ()
        intent = "RETRACT"
    else:
        if target.question == "Q11":
            code = _progress(text, target.operation)
        elif target.question == "Q10":
            code = _check(text)
        elif target.question == "Q07":
            code = _source(text)
        else:
            code = _request(text, target.question)
        if not code:
            return Proposal("CHOOSE", "AMBIGUOUS_VALUE")
        codes = (code,)
        intent = "REPLACE" if target.answered else "ANSWER"
    polarity = (
        "NEG"
        if retract
        or codes[0]
        in {"NONE", "NO", "NO_REQUEST", "NOT_STARTED", "NOT_YET", "LOST", "DENIED", "UNREACHABLE"}
        else "POS"
    )
    reading = Reading("SELF", kind, polarity)
    return Proposal(
        "SUGGEST",
        "UNIQUE_REFERENCE" if short else "EXPLICIT",
        intent,
        target.issue,
        codes,
        ((start, end),),
        reading,
    )
