"""Require evidence of the requested action, not just a shared noun.

This matcher is for the standalone guide, never for inferring Vee case facts.
Only an eligible, unambiguous top answer may be displayed.
"""

import re

from .guide_policy import FilteredSearch, expand, filtered_hybrid
from .guide_search import check_input, decide
from .guide_v1 import normalize

# One term from each group is needed. "Ngân hàng" alone is not an inbound
# call. "Ảnh đại diện" alone is not an unsolicited contact. Empty evidence
# means we cannot recommend that section, even with a high embedding score.
CONTACT = r"nguoi la|nhan vien|tu xung|lien he|xung la|goi|tong dai|nhan danh|cuoc goi|mao danh|gia danh|gia ngan hang"
ACCOUNT = r"tai khoan|nick|facebook|zalo|email|mang xa hoi|instagram|google|gmail"
SECRET = r"otp|ma (?:xac (?:minh|thuc)|pin|sms|bao mat|dang nhap|dung mot lan|ngan hang)|thong tin the|mat khau"
APP = r"ung dung|app|phan mem|apk|cong cu"
MONEY = r"tien|chuyen khoan|thanh toan|tra ho|vien phi|nop phi|vay|muon|tra gap|chuyen gap|hoc phi"
CRITERIA = {
    "family": (
        MONEY,
        r"nguoi nha|nguoi than|gia dinh|bo|ba|cha|me|con|anh trai|anh chi|chi gai|em trai|em gai|chau|ban than",
    ),
    "newcontact": (
        r"nguoi quen|ban|ho hang|nick|tai khoan|anh dai dien|ten|nguoi nha",
        r"moi|doi so|trung ten|la|khac|mao danh|tu xung|gia danh",
    ),
    "voice": (r"giong|thoai|ghi am", r"giong het|giong|gia|bat chuoc|quen|y het|nhai|tin|xac thuc"),
    "urgent": (MONEY, r"gap|phut|giay|ep|giuc|thuc|ngay|voi|dem nguoc|thoi han|khan cap"),
    "verified": (
        MONEY,
        r"xac (?:minh|nhan)|da goi|trung khop|da hen|thoa thuan|doi chieu|kiem tra lai",
    ),
    "sent": (
        MONEY,
        r"nham|trot|da (?:chuyen|gui|tra|thanh toan|ck)|lo (?:chuyen|gui|tra|thanh toan|ck)|vua|mat tien|xong|roi",
    ),
    "refund": (
        r"thu hoi|lay lai|hoan (?:lai |tra )?tien|doi lai|chuoc",
        r"phi|nop|coc|doi|dong them|tra truoc|luat su|hua|dich vu",
    ),
    "bank": (r"ngan hang|the|vietcombank", CONTACT),
    "otp": (
        SECRET,
        r"yeu cau|doi|xin|gui|doc|cung cap|nhap|bat|hoi|cho|chia se|bao (?!mat)|dua|goi|tiet lo",
    ),
    "leaked": (SECRET, r"lo|da|trot|ro ri|vua|xong|roi"),
    "recover": (
        ACCOUNT,
        r"khoi phuc|khong (?:the )?(?:dang nhap|vao)|mat (?:quyen|nick|tai khoan)|mo khoa|lay lai|quen mat khau|khong con truy cap",
    ),
    "hijack": (
        ACCOUNT,
        r"bi hack|bi chiem|tu gui|tu nhan|khong gui|khong phai toi|tin nhan la|trom|chiem quyen|gui tin la",
    ),
    "install": (APP, r"cai|tai|apk|link|nguon|phat hanh|xac minh"),
    "installed": (APP, r"cai|ma doc|nhiem", r"da|lo|trot|vua|moi|xong|roi|nhiem|dinh"),
    "permissions": (r"quyen|truy cap", r"android|ung dung|camera|danh ba|vi tri|micro|may anh|app"),
    "screen": (
        r"man hinh|share screen",
        r"chia se|share|trinh chieu|ho tro|cho .{0,25} xem|gui|yeu cau|doi xem",
    ),
    "shared": (
        r"man hinh|share screen",
        r"chia se|share|dang (?:phat|chieu)|trinh chieu|cho .{0,25} xem",
    ),
    "subtitles": (
        r"phu de|chu chay|chu dich|loi dich|ban dich|caption",
        r"khac|dich|sai|lech|khop|doi chieu|goc|khong giong|dung|xuyen tac",
    ),
    "high": (r"cao|nhieu dau hieu|nghi ngo manh", r"p1|diem|dau hieu|ky thuat|deepfake|chi so"),
    "low": (
        r"thap|it dau hieu|gan khong|rat nho|that van lua",
        r"p1|diem|dau hieu|ky thuat|deepfake|chi so|video",
    ),
    "score": (r"p1|diem|chi so|dau hieu ky thuat|ty le phan tram|xac suat lua dao",),
    "expiry": (r"ho so|vetra|video|tep|ket qua", r"xoa|het han|het thoi gian|thoi han luu"),
    "busy": (
        r"vetra|video|gui lai|ho so|tep|loi 429|hang doi",
        r"mang|ban|doi|trung|qua tai|429|gui lai|chap chon|loi",
    ),
    "format": (r"mp4|webm|mov|dinh dang|duoi (?:file|tep)|loai (?:file|tep|video)|loi 415",),
    "limits": (
        r"video|clip|tep|vetra|file|tai len|mib",
        r"giay|dai|gioi han|dung luong|nhieu|mb|mib|kich thuoc|thoi luong|qua lon|toi da",
    ),
}
REQUIRES = {
    k: tuple(re.compile(rf"\b(?:{s})\b") for s in patterns) for k, patterns in CRITERIA.items()
}

# Exclude creative work, account operations, quotes and service commitments.
# These cannot be answered by source-backed fraud guidance.
UNSUPPORTED = re.compile(
    r"\b(?:bao gio|khi nao .{0,30}(?:nhan|hoan)|muc phi|bao lau|tra lai|tiet kiem|"
    r"khuyen mai|hoan tien trong|phi giao dich|phi dich vu|chi phi|"
    r"lam (?:mot |doan )*(?:phim|clip)|tao (?:tai khoan|email|phim)|viet (?:phan mem|chuong trinh)|"
    r"(?:chinh|sua|doi|thay|chen|them|xoa) (?:anh dai dien|nhac|giong|phu de|nhan ai|avatar)|"
    r"quay man hinh|choi game|karaoke|so sanh gia|tra cuu|tinh lai|rut tien|"
    r"tuy chinh|chep nhac|tai ho|gui ho minh|cong cu de tao|hoi nghi|co nen dau tu)\b"
)
MINIMUM = (0.64, 0.015)
EMBEDDED_MINIMUM = (0.66, 0.01)


def prepare(text):
    """Resolve lexical ambiguity before applying the frozen pilot guard."""
    if check_input(text) != "OK":
        return None
    q = normalize(text)
    if UNSUPPORTED.search(q):
        return None
    # 'làm thế nào' asks how, 'làm thẻ' requests a banking operation.
    q = re.sub(r"\blam the nao\b", "cach", q)
    q = re.sub(r"\b(?:nguoi|ho|ke la) xin (?=(?:ma )?otp cua (?:toi|minh|em)\b)", "yeu cau gui ", q)
    q = re.sub(r"\bba (?=phut|giay|gio|ngay|lan|trieu|tram|chuc|nguoi|thang)", "3 ", q)
    q = re.sub(r"\bbo (?=qua|phan|sung|nho|tui|loc)", "", q)
    q = re.sub(r"\bda (?:nhan duoc |duoc )?(?:yeu cau|de nghi|moi|bao phai)\b", "yeu cau", q)
    return q


def supported(scores, query):
    """Remove all weak explanations. Do not fall through to another intent."""
    winner = decide(scores, 0, 0)
    if not winner:
        return {}
    expanded = expand(query)
    if not all(group.search(query) or group.search(expanded) for group in REQUIRES.get(winner, ())):
        return {}
    return scores


class IntentSearch(FilteredSearch):
    def score(self, text):
        query = prepare(text)
        if not query:
            return {}
        return supported(super().score(query), query)

    def hybrid(self, text, dense):
        query = prepare(text)
        if not query:
            return {}
        return supported(filtered_hybrid(self.index, query, dense), query)


def answer(search, text, deny_reader, *, action=None):
    status = check_input(text, action)
    if status != "OK":
        return {"status": status}
    before = deny_reader()
    key = decide(search.score(text), *MINIMUM)
    if not key:
        return {"status": "ABSTAIN"}
    if not search.catalog.available(key, before):
        return {"status": "UNAVAILABLE"}
    card = search.catalog.render(key, deny_reader())
    return {"status": "LOCAL", "answer": card} if card else {"status": "UNAVAILABLE"}
