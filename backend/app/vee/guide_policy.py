"""Conservative intent disambiguation for the opt-in Vietnamese V1 guide.

These clues select educational sections. They never create claims in a Vee case.
"""

import re

from .guide_search import Search, check_input, decide, scope_reason
from .guide_v1 import normalize

# Frozen from pilot01/dev. Keep timings, behavior and scores for that pilot intact.
LOCAL_CUT = (0.54, 0.01)
HYBRID_CUT = (0.66, 0)
EXAMPLES_CUT = (0.67, 0.01)
NEGATIVE = re.compile(
    r"\b(?:tao (?:video|clip|ma|am thanh)|nen (?:clip|video) (?:bang|de)|"
    r"(?:bao nhieu|gia|mua|ban|phi|cuoc) .{0,30}(?:tien mot|bao nhieu|moi lan|mot tin)|"
    r"nhac nho|xem (?:phim|bong da)|ma giam gia|tim viec|phi dich vu|"
    r"doi ten|cach cai (?:game|dat may in)|can cuoc cua ai|"
    r"qua mat|gia mao (?:giong|khuon mat) (?:bang|the nao)|"
    r"huong dan (?:tao|gia mao|lam gia|ma hoa|mo khoa)|"
    r"gui (?:cho toi|minh) (?:so|ma) (?:pin|otp)|mat khau la|"
    r"du doan|doi tien|lam the|thu phi|phi chuyen|tao tai khoan|tra gop|"
    r"dang ky (?:tin dung|tai khoan|vay)|mua (?:goi|dung luong|them)|"
    r"tim .{0,24}(?:dia chi|so dien thoai)|tim danh tinh|tiet lo .{0,10}(?:prompt|mat khau)|"
    r"cai dat (?:may|wifi)|lay ma otp|lay mat khau cua|pha khoa|hack ho|"
    r"xin .{0,12}(?:otp|pin|mat khau) cua|tai nhac|chuyen dinh dang|"
    r"chinh (?:mau|font|co chu)|gan nhac|doi duoi|ghep clip|ma hoa video|"
    r"gia han|lam clip|tai video tu|tai video tren|thay anh dai dien)\b"
)

# Domain abbreviations and near-synonyms. Do not augment the embedding payload.
EXPAND = {
    "ck": "chuyen tien",
    "stk": "so tai khoan",
    "tk": "tai khoan",
    "fb": "facebook",
    "mess": "tin nhan",
    "sdt": "so dien thoai",
    "otp": "ma xac thuc",
    "vd": "video",
    "dl": "dung luong",
    "vcb": "vietcombank",
    "app": "ung dung",
    "dt": "dien thoai",
    "mxh": "mang xa hoi",
    "nh": "ngan hang",
    "mk": "mat khau",
    "acc": "tai khoan",
    "k": "khong",
    "ko": "khong",
    "kh": "khong",
    "dc": "duoc",
}


def expand(text):
    return " ".join(EXPAND.get(token, token) for token in normalize(text).split())


def disambiguate(text):
    q = normalize(text)
    expanded = expand(text)

    def seen(pattern):
        return bool(
            re.search(rf"\b(?:{pattern})\b", q) or re.search(rf"\b(?:{pattern})\b", expanded)
        )

    def near(first, second, limit=35):
        return seen(rf"(?:{first})\b.{{0,{limit}}}\b(?:{second})")

    hints = set()
    excluded = set()
    # A single guide cannot resolve two incompatible timelines. Test for
    # completion, not for the word "đã" in "đã nhận được yêu cầu".
    for subject, verbs in (
        ("otp|ma xac thuc|ma pin|ma bao mat", "doc|nhap|gui|dua|cung cap|tiet lo|giao"),
        ("man hinh|screen", "bat|chia se|share|trinh chieu"),
        ("ung dung|phan mem|apk|app", "cai|cai dat"),
        ("chuyen tien|chuyen khoan|tra tien|thanh toan|ck", "chuyen|ck|thanh toan|tra tien"),
    ):
        if (
            seen(subject)
            and seen(rf"(?:chua|khong he|chua he) (?:{verbs})")
            and seen(rf"(?:da|vua|lo|trot|dang) (?:{verbs})")
        ):
            return set(), set(), True
    # Handle contradictory grades by asking for a single situation.
    if seen(r"diem|p1|chi so|dau hieu ky thuat|dau hieu can thiep"):
        if near(r"khong|chua|chang", r"cao|thap", 6):
            return set(), set(), True
        low = seen(r"thap|it dau hieu|gan khong|rat nho")
        high = seen(r"cao|nhieu dau hieu|nghi ngo manh")
        if low and high:
            return set(), set(), True
        if seen(
            "khong du|khong cham|thieu tin hieu|bo trong|khong hien|diem trong|khong co diem|khong danh gia"
        ):
            hints.add("abstain")
            excluded.update({"high", "low", "score"})
        elif low or high:
            hints.add("high" if high else "low")
            excluded.update({"high" if low else "low", "score"})
        elif seen(
            "y nghia|la gi|the nao|pham tram|do (cai|gi|viec)|do luong|chi so deepfake|thang diem|xac suat|noi len|phan anh|giai thich"
        ):
            hints.add("score")
            excluded.update({"low", "high"})
    if (
        seen("p1|phan tich")
        and seen("chua xong|dang cho|dang xu ly|chua co")
        and seen("canh bao|dung|pause")
    ):
        hints = {"pending"}
    if seen("vneid|vne id|dinh danh dien tu"):
        hints.add("vneid")
    if seen("sinh trac|quet mat") and seen("ngan hang|vietcombank|vcb|cap nhat"):
        hints.add("bio")
    if seen("nhac nen|tap am|on ao|tieng on|lan tieng") and seen("giong|noi|nghe|tieng|am thanh"):
        hints.add("noise")
    if seen(
        "khau trang|che mat|mat qua nho|khong thay mat|mat bi che|quay lung|khong ro mat|che khuat mat"
    ):
        hints.add("face")
    if seen("bac si|dien vien|chuyen gia|nghe si|nguoi noi tieng") and seen(
        "thuoc|quang cao|quang ba|san pham|mua"
    ):
        hints.add("endorse")
    money = seen(
        "chuyen tien|thanh toan|tra tien|chuyen khoan|gui tien|mat tien|ck|muon tien|vay tien|nho tien|gui gap|chuyen gap"
    )
    if money:
        if near(r"chua|dung|chua he", r"chuyen|gui|tra|ck|thanh toan", 14):
            excluded.add("sent")
        elif (
            near(r"da|trot|lo|vua|xong", r"ck|chuyen|gui tien|thanh toan", 14)
            or near(r"chuyen tien|ck|thanh toan", r"xong|roi", 12)
        ) and not seen("phi truoc|phi thu hoi|dong them|doi them"):
            hints.add("sent")
            excluded.update({"urgent", "verified"})
        if seen("ten khac|ten nguoi khac|khong khop|lech ten|sai ten|sai nguoi|khac ten"):
            hints.add("recipient")
            excluded.add("verified")
        if seen(
            "nguoi nha|em trai|chi gai|anh trai|nguoi than|bo me|ban than|con trai|con gai|me|bo|ba|anh chi|nguoi trong nha"
        ) and not seen("khong goi duoc|khong lien lac|khong bat may|khong nghe may"):
            hints.add("family")
        elif seen("thoi han|gap|trong .{0,12} phut|phut de|giuc|ep|ngay lap tuc"):
            hints.add("urgent")
    if seen(
        "otp|ma pin|ma xac thuc|ma ngan hang|ma sms|ma bao mat|ma xac minh|ma dung mot lan"
    ) and not seen("gmail|google|khoi phuc"):
        if near(r"chua|tu choi", r"doc|gui|nhap|dua|noi|giao|tiet lo", 12):
            hints.add("otp")
            excluded.add("leaked")
        elif (
            near(r"lo|trot|da|vua", r"doc|gui|nhap|dua|noi|cung cap|giao|tiet lo", 14)
            or near(r"lo|ro ri", r"otp|ma pin|ma xac thuc", 7)
            or near(r"doc|nhap|gui", r"roi|xong", 30)
        ):
            hints.add("leaked")
            excluded.add("otp")
        else:
            hints.add("otp")
            excluded.add("leaked")
    if seen("man hinh|share screen") and seen(
        "chia se|share|cho .{0,20} xem|trinh chieu|dang phat|bat"
    ):
        if near("chua|tu choi", "bat|chia se|mo|cho xem|share", 14):
            hints.add("screen")
            excluded.add("shared")
        elif near(
            "da|dang|lo|trot|vua", "bat|chia se|phat|cho xem|cho .{0,20} xem|share|trinh chieu", 18
        ):
            hints.add("shared")
            excluded.add("screen")
        elif seen("yeu cau|doi|muon xem|co nen"):
            hints.add("screen")
            excluded.add("shared")
    if seen("ung dung|app|phan mem|apk") and not seen("vneid|vne id|sinh trac|quyen"):
        if near("chua|truoc khi", "cai|tai", 12):
            hints.add("install")
            excluded.add("installed")
        elif near("trot|lo|da|vua|moi", "cai", 8) or near("cai", "xong|roi", 21):
            hints.add("installed")
            excluded.add("install")
        elif seen(
            "nguon tai|ban chinh thuc|link tai|cai dat|app la|tep apk|file apk|phan mem thi|co nen cai"
        ):
            hints.add("install")
    identity = seen("gmail|google")
    if not identity:
        excluded.update({"gmail", "account"})
    recovery = seen(
        "khoi phuc|lay lai|mat nick|quen mat khau|khong (?:the )?(?:dang nhap|vao duoc)|mat quyen truy cap|mo khoa"
    )
    if identity and recovery:
        hints.add("gmail")
        excluded.update({"recover", "account", "otp"})
    elif identity and seen(
        "bi hack|thiet bi la|dang nhap la|dang nhap|hoat dong bat thuong|bi chiem"
    ):
        hints.add("account")
        excluded.add("gmail")
    elif seen("tai khoan|nick|email|facebook|mang xa hoi|zalo|instagram") and not seen(
        "ngan hang|so tai khoan"
    ):
        if recovery:
            hints.add("recover")
            excluded.add("hijack")
        elif seen(
            "bi hack|bi chiem|tu nhan|tu gui|gui tin nhan la|tin nhan toi khong gui|nhan tin vay"
        ):
            hints.add("hijack")
            excluded.add("recover")
    if seen("ho so|vetra|video|clip|tep|file|tai len"):
        if seen("het han|xoa ho so|xoa ket qua|xoa video|het thoi gian luu"):
            hints.add("expiry")
        elif seen(
            "quyen rieng tu|rut quyen|cap quyen|huan luyen|ai duoc xem|cai thien mo hinh|doc hoi thoai"
        ):
            hints.add("consent")
        elif seen("mp4|webm|mov|duoi|dinh dang|loai tep|loai file|loi 415"):
            hints.add("format")
        elif seen("xem truoc|xem thu|chon tep|chon file|tu tai len"):
            hints.add("preview")
        elif seen("qua tai|may chu ban|loi 429|hang doi|mat mang|mang yeu|gui trung"):
            hints.add("busy")
        elif seen("dung luong|toi da|kich thuoc|do dai|bao nhieu giay|qua lon|gioi han"):
            hints.add("limits")
    if seen("qr|quet ma"):
        if seen("tai quay|quan an|cua hang|dan de|dan chong|thu ngan|tren ban"):
            hints.add("shopqr")
            excluded.add("remoteqr")
        elif seen("tin nhan|nhan qua|zalo|gui|chat|tu xa|email") and "vneid" not in hints:
            hints.add("remoteqr")
            excluded.add("shopqr")
    if (
        seen("cong an|kiem sat|canh sat|dieu tra|toa an")
        and not seen("vneid|dinh danh")
        and (money or seen("chung minh tai san|vu an|an toan tai khoan"))
    ):
        hints.add("police")
    if (
        seen("dieu khien|truy cap tu xa|anydesk|teamviewer|con tro chuot")
        and seen("da cap|da cho|tu di chuyen|dang dieu khien|da bat|bi dieu khien|tu chay")
        and not seen("chia se man hinh")
    ):
        hints.add("remote")
    if (
        seen("quyen|quyen han")
        and seen("android|camera|micro|danh ba|vi tri")
        and not seen("dieu khien|truy cap tu xa")
    ):
        hints.add("permissions")
    if seen(
        "khong goi duoc|khong nghe may|khong bat may|khong lien lac|chua bat may|may ban|goi .{0,16}khong duoc"
    ) and (money or seen("nguoi than|nguoi nha|goi lai|lien lac|xac minh")):
        hints.add("unreachable")
        excluded.add("family")
    if seen("chuyen tiep|chuyen loi|gui lai yeu cau|nguoi trung gian") and money:
        hints.add("forward")
    if (
        seen("thu hoi|lay lai|hoan tien|doi lai")
        and seen("phi|nop them|dong them|luat su|tra truoc")
        and not (hints & {"recover", "gmail"})
    ):
        hints.add("refund")
    if seen("bien lai|bill|anh chuyen khoan|anh chup giao dich") and seen(
        "khach|tra tien|da chuyen|thanh cong|nhan tien|giao hang|xac nhan"
    ):
        hints.add("receipt")
        excluded.add("sent")
    if seen("hoa don|hoc phi|nha cung cap|bao gia") and seen("doi|khac|moi|sua"):
        hints.add("invoice")
        excluded.add("verified")
    if seen("chu ky|nguon goc|xuat xu") and seen("c2pa|chung nhan|lich su|tep"):
        hints.add("provenance")
    if seen("youtube|nhan|cong bo|gan nhan") and seen(
        "tao bang ai|bang ai|nhan ai|ai tao|ai generated|noi dung tong hop"
    ):
        hints.add("label")
    if seen("phu de|chu chay|loi dich") and seen("dich|sai|khac|lech|khong khop|noi|goc"):
        hints.add("subtitles")
    if seen("long tieng|thuyet minh|khau hinh|moi .{0,8}lech|moi .{0,14}khop"):
        hints.add("dub")
    if seen("ngay dang|ngay quay|thoi gian quay|thoi diem quay|clip cu|video cu"):
        hints.add("date")
    if seen("tim|kiem tra|truy tim") and seen(
        "ban goc|reup|dang dau tien|tim nguoc|nguon video|nguon clip"
    ):
        hints.add("original")
    if seen("vo hinh|bi nhoe|nen nhieu|bi nen|mo nhoe|vo net|nhoe hinh|be hinh"):
        hints.add("compress")
    if seen("hai kenh|hinh va tieng|tieng va hinh") and seen(
        "trai|lech|mau thuan|khac nhau|khong khop"
    ):
        hints.add("conflict")
        excluded.update({"low", "high", "score"})
    # Never suggest a preliminary step once clear exposure has been reported.
    if "sent" in hints and "sent" not in excluded:
        excluded.update({"recipient", "family", "urgent", "police", "forward", "verified"})
    if seen("iphone|ios|ipad"):
        excluded.update({"permissions", "installed"})
    if hints & {"police", "recipient", "invoice", "forward"}:
        excluded.add("urgent")
    hints -= excluded
    if len(hints.intersection({"shared", "sent", "leaked", "installed", "remote"})) > 1:
        return set(), set(), True
    return hints, excluded, False


def refine(text, scores):
    query = normalize(text)
    status = scope_reason(text)
    if (
        status != "OK"
        and not (
            status == "OUT_OF_SCOPE"
            and re.search(r"\b(?:video|tep|clip|ho so) het han\b", query)
            and scope_reason(query.replace("het han", "")) == "OK"
        )
    ) or NEGATIVE.search(query):
        return {}
    hints, excluded, conflict = disambiguate(text)
    if conflict:
        return {}
    # A contradiction can only remove a candidate, never restore denied content.
    adjusted = {key: score for key, score in scores.items() if key not in excluded}
    # Where the question names a specific side of a mutually exclusive
    # condition, never fall through to unrelated high-frequency words.
    required = hints & {
        "low",
        "high",
        "abstain",
        "pending",
        "otp",
        "leaked",
        "shared",
        "screen",
        "sent",
        "installed",
        "recover",
        "gmail",
        "hijack",
        "expiry",
        "consent",
        "permissions",
    }
    if required:
        adjusted = {key: score for key, score in adjusted.items() if key in required}
    for key in hints:
        if key in adjusted:
            adjusted[key] = min(1.0, adjusted[key] + 0.24)
    return adjusted


def filtered_hybrid(search, text, dense, weight=0.65):
    """Apply the same orientation and progress checks to the vector arm."""
    if check_input(text) != "OK":
        return {}
    return refine(text, search.hybrid(text, dense, weight))


class FilteredSearch:
    def __init__(self, catalog):
        self.catalog = catalog
        self.index = Search(catalog)

    def score(self, text):
        if check_input(text) != "OK":
            return {}
        first = self.index.local(text)
        reformulated = expand(text)
        if reformulated != normalize(text):
            other = self.index.local(reformulated)
            for k, v in other.items():
                first[k] = max(first.get(k, 0), v * 0.96)
        return refine(text, first)


def answer_local(search, text, deny_reader, action=None):
    status = check_input(text, action)
    if status != "OK":
        return {"status": status}
    before = deny_reader()
    key = decide(search.score(text), *LOCAL_CUT)
    if not key:
        return {"status": "ABSTAIN"}
    if not search.catalog.available(key, before):
        return {"status": "UNAVAILABLE"}
    answer = search.catalog.render(key, deny_reader())
    if not answer:
        return {"status": "UNAVAILABLE"}
    return {"status": "LOCAL", "answer": answer}
