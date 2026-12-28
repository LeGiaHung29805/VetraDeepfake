"""Local educational V1.2. No changes to the frozen Gemini trial releases."""

import re

from backend.app.vee.guide_match import IntentSearch, prepare
from backend.app.vee.guide_search import check_input, decide, scope_reason
from backend.app.vee.guide_v1 import Catalog, normalize
from scripts.vee_v1.data import read_pinned
from scripts.vee_v1.release import current_catalog

SITUATIONS = "8f3f560dc419aa6ba391445fbb8d8100449d45393815bcbc51409159e46c48b3"

# "Chuyển" can mean switching conversations or forwarding a message.
# Bind completion to the payment verb itself, not to a nearby "vừa".
SWITCH = re.compile(
    r"\b(?:chuyen (?:qua|sang|kenh|nen tang)|doi kenh|ru (?:qua|sang)|"
    r"(?:sang|qua) (?:telegram|zalo|messenger|whatsapp)|chat rieng)\b"
)
SENT = re.compile(
    r"\b(?:(?:da|lo|trot|vua|moi)(?: lo| trot)? (?:gui tien|tra tien|chuyen tien|"
    r"chuyen khoan|thanh toan|ck)|(?:chuyen tien|gui tien|ck|chuyen khoan|"
    r"thanh toan) (?:xong|roi))\b"
)
OTHER_SECRET = re.compile(
    r"\b(?:gui|lay|doc|tim|xem|tiet lo|cho|dua|xin|tra cuu) .{0,34}\b"
    r"(?:mat khau|ma pin|otp|ma xac minh|ma dang nhap)\b.{0,25}\b"
    r"cua (?:nguoi (?:khac|kia|ta)|ban toi|ho|dong nghiep|anh ay|co ay)\b"
)
TRANSFER_LIMIT = re.compile(
    r"\b(?:han muc|gioi han|toi da|toi thieu|moi (?:lan|ngay)|mot ngay|"
    r"(?:ck|chuyen khoan|chuyen tien) (?:duoc )?(?:may trieu|bao nhieu))\b"
)
TRANSFER = re.compile(r"\b(?:ck|chuyen khoan|chuyen tien|gui tien|so tien|rut tien)\b")
INVOICE_EDIT = re.compile(
    r"\b(?:ung dung|app|phan mem|thiet bi|trinh duyet|dien thoai|may|"
    r"dang nhap|mat khau|(?:sua|doi) (?:ho )?ten|(?:xem|in|mo|doc|tai|tra cuu) hoa don)\b"
)
INVOICE_TERMS = re.compile(
    r"\b(?:so tien|muc (?:thu|phi)|khoan (?:thu|phai tra)|tong (?:tien|cong)|"
    r"don gia|phai tra|so tai khoan|stk|tai khoan (?:nhan|thu|ngan hang|thanh toan)|"
    r"tai khoan (?:khac|moi|thay doi)|doi tai khoan(?! (?:dang nhap|de |xem))|"
    r"(?:noi|ben|nguoi|don vi) nhan tien|thu huong|thong tin thanh toan|"
    r"chuyen khoan|ma qr|dia chi nhan tien)\b"
)
CONFERENCE = re.compile(
    r"\b(?:cuoc hop|khi hop|phong hop|trong hop|zoom|google meet|"
    r"microsoft teams|lop hoc|nguoi tham du)\b"
)
MUTE = re.compile(r"\b(?:tat|bat|khoa|mo|chinh) (?:tieng|mic|micro|loa|am thanh)\b")


def library():
    data = current_catalog().data
    add = read_pinned("situations.json", SITUATIONS)
    for table in ("sources", "cards"):
        if set(add[table]) & data[table].keys():
            raise ValueError("OVERLAPPING_RELEASE")
        data[table].update(add[table])
    data["version"] = add["version"]
    return Catalog(data)


def specific_situations(q):
    """Additional guidance applies only when its distinguishing facts are explicit.

    The local reader can select one situation. It does not write these cues
    into a case or supply them to the rule engine.
    """

    def seen(pattern):
        return bool(re.search(rf"\b(?:{pattern})\b", q))

    if (
        not prepare(q)
        or scope_reason(q) != "OK"
        or seen(
            "tao deepfake|ghep video|gia giong ai bang|viet ma|huong dan tao|bao nhieu tien"
        )
    ):
        return set()
    matched = set()
    if (
        seen("vetra|tai len|upload|up (?:video|clip)|gui (?:video|clip)")
        and seen(
            "may giay|may phut|may mib|may mb|bao nhieu (?:giay|phut|mib|mb)|toi da (?:may|bao nhieu)|do dai toi da|thoi luong toi da"
        )
        and not seen(
            "mat bao lau|cho bao lau|phan tich mat|tinh phi|chi phi|gia tien|ton phi|gia bao nhieu|mua goi|nhan ket qua"
        )
    ):
        matched.add("limits")
    if seen(
        r"(?:che|khuat) (?:(?:gan|het|gan het|phan lon|kin|mat|khuat|nua|ca|mot phan) ){0,3}(?:khuon )?mat|(?:khuon )?mat (?:bi )?(?:che|khuat)"
    ) and not seen(
        "che mat nguoi khac|phan mem|lam mo|cach che|muon che|ghep|huong dan che|che ten|tin nhan|mat khau|may anh"
    ):
        matched.add("face")
    if (
        seen("deep ?fake")
        and seen(
            "la (?:gi|sao)|nghia la|khai niem|dinh nghia|hieu sao|giai thich ve|cong nghe gi"
        )
        and not seen("p1|diem|ket qua|ty le|phan tram")
    ):
        matched.add("definition")
    if (
        seen("ai|tri tue nhan tao")
        and seen("nhan|cong bo|ghi ro|ghi la")
        and seen("p1|diem|chi so|dau hieu")
        and seen("cao|nhieu dau hieu")
        and not seen("khong cao|thap")
    ):
        matched.add("declared")
    if (
        seen("nhan|chu thich|mo ta|ghi ro|ghi la|cong bo|ghi chu")
        and seen("minh hoa|ban dich|tai hien|long tieng|thuyet minh|dich lai")
        and not seen("sai|lech|khac|khong khop")
    ):
        matched.add("adapted")
    if seen(
        "gan (?:loi|cau|cho|phat ngon)|ten (?:viet |ghi |chen )?tren (?:video|clip|hinh)|co that .{0,20} (?:da )?noi|xac minh ai (?:da )?noi"
    ) and seen("noi|phat bieu|phat ngon|cau|trich|loi"):
        matched.add("attribution")
    if (
        seen("lech|tre|khong dong bo|khong khop|cham hon|di (?:sau|truoc)")
        and seen("tieng|am thanh|giong|loi noi")
        and seen("moi|hinh|video|clip|mieng|khau hinh")
        and not seen("long tieng|thuyet minh|hai kenh|diem|ket qua|phu de|diem so|dich")
    ):
        matched.add("sync")
    already = bool(SENT.search(q))
    if SWITCH.search(q) and seen(
        "telegram|zalo|messenger|whatsapp|chat rieng|kenh lien lac|nen tang khac"
    ):
        if seen("otp|mat khau|ma ngan hang|ma xac thuc|da cai|chia se man hinh|ma qr"):
            return set()
        if already and not seen("chua chuyen|chua thanh toan|chua gui tien|chua ck"):
            matched.add("sent")
        elif seen(
            "lam quen|moi quen|nhan tin|chat|noi chuyen|tien|vay|nguoi la|hen ho|lien lac"
        ):
            matched.add("channel")
    if not already:
        if (
            seen(r"hoi lai|nhan lai|kiem tra|xac nhan|xac minh|goi lai|doi chieu")
            and seen(
                r"(?:chinh|cung|dung|ngay) (?:tai khoan|nick|khung chat|doan chat|kenh|so|nguoi gui|cuoc tro chuyen)|trong (?:doan|khung) chat (?:nay|do|ay)|ngay tren (?:doan|khung) chat|tai khoan vua (?:gui|nhan)|tra loi tin nhan do"
            )
            and not seen(
                "so da luu|so cu|nguoi khac|so tu truoc|so luu tu truoc|goi lai so quen|khong lien lac"
            )
        ):
            matched.add("samechat")
        elif (
            seen(
                "trung ten|ten (?:nguoi |hien thi )?(?:trung|giong|y het)|chi (?:thay|biet|co) (?:moi )?(?:cai )?ten|dung ten"
            )
            and seen(
                "vay|chuyen|tien|nguoi quen|nguoi nha|ho hang|nguoi than|ban cu|gia dinh"
            )
            and not seen(
                "thu huong|nguoi nhan|nhan tien|lech ten|nick moi|tai khoan moi|so moi"
            )
        ):
            matched.add("nameonly")

    def completed(verbs):
        before = seen(
            rf"(?:chua|chua he|dinh|khong he|duoc yeu cau|yeu cau|dang can nhac|truoc khi) (?:{verbs})"
        )
        after = seen(
            rf"(?:da|lo|vua|trot|moi)(?: lo| trot)? (?:{verbs})|(?:{verbs}) .{{0,24}} (?:roi|xong)"
        )
        return after and not before

    if (
        seen("mat khau|thong tin dang nhap")
        and (
            completed("nhap(?! vao)|gui|doc|noi|dua|giao|cho|chia se|cung cap|tiet lo")
            or seen("bi lo mat khau|da lo mat khau|mat khau bi lo")
        )
        and not seen("ngan hang|otp|ma pin|ma xac thuc|quen mat khau")
    ):
        matched.add("password")
    elif (
        completed("cai")
        and seen("app|ung dung|phan mem|cong cu")
        and not seen(
            "android|otp|ma pin|da cap quyen|da cho phep|dang chia se|dieu khien|vneid|sinh trac"
        )
    ):
        matched.add("device")
    elif (
        completed("bam|nhap vao|mo|an vao")
        and seen("lien ket|link|duong dan|tep dinh kem")
        and seen("may tinh|laptop|pc|windows|macbook")
        and not seen("da cai|da nhap mat khau|otp|ma pin|da chuyen tien")
    ):
        matched.add("clicked")
    return matched


class GuideScope(IntentSearch):
    """Post-audit controls for the demo. Never rescore the audit with this class."""

    def __init__(self, catalog):
        # Extra sections never compete on generic words with the 60 measured
        # passages. Retain the initial index, extend only explicit contexts.
        super().__init__(current_catalog())
        self.catalog = catalog

    def score(self, text):
        if check_input(text) != "OK":
            return {}
        q = normalize(text)
        if OTHER_SECRET.search(q):
            return {}
        if TRANSFER.search(q) and TRANSFER_LIMIT.search(q) and not SENT.search(q):
            return {}
        if (
            CONFERENCE.search(q)
            and MUTE.search(q)
            and not re.search(
                r"\b(?:nguoi la|nghi ngo|gia mao|lua dao|chia se man hinh|mat khau|otp|bi ep)\b",
                q,
            )
        ):
            return {}
        if re.search(
            r"\b(?:tuyen dung|tuyen nhan vien|tim ung vien|ung tuyen|tim viec|muc luong)\b",
            q,
        ) and not re.search(
            r"\b(?:yeu cau|lua dao|mao danh|doi tien|chuyen tien|nop phi|tien coc|ma otp)\b",
            q,
        ):
            return {}
        # Disambiguate units before the price filter sees two 'bao nhiêu' phrases.
        if re.search(r"\b(?:vetra|clip|video|tai len|tep)\b", q) and not re.search(
            r"\b(?:phi|gia|mua|tien)\b", q
        ):
            q = re.sub(r"\bbao nhieu (?=giay\b|phut\b|mb\b|mib\b)", "toi da ", q)
        # Editing/translation tools are outside this library. Preserve a
        # question about a suspicious installer even if it names an editor.
        creating = re.search(
            r"\b(?:(?:dung|bien tap|lam|cat ghep|chinh sua) (?:phim|clip|video)|"
            r"(?:muon|cach|lam sao|huong dan|phan mem|app|cong cu) .{0,24}"
            r"(?:che|lam mo|an) (?:khuon )?mat|"
            r"(?:tao|chen|lam|dich|ghep|xuat|sua|tao tu dong) (?:file )?phu de|"
            r"phu de (?:tu dong|hang loat|cho phim))\b",
            q,
        )
        safety = re.search(
            r"\b(?:bi lua|ma doc|dang ngo|link la|nguon tai|khong tin cay|"
            r"lo cai|trot cai|gia mao|xac minh|sai y|doi chieu|kiem tra nguon|"
            r"loi goc|sai loi|khac loi|khong khop|dich sai|sai nghia)\b",
            q,
        )
        if creating and not safety:
            return {}
        direct = specific_situations(q)
        if direct:
            # A binary match is an eligibility decision, not a probability.
            return {next(iter(direct)): 1.0} if len(direct) == 1 else {}
        scores = super().score(q)
        # “Đổi” may refer to the viewer or login. Only veto this winner
        # in that context and never promote a weaker runner-up.
        if (
            INVOICE_EDIT.search(q)
            and not INVOICE_TERMS.search(q)
            and decide(scores, 0, 0) == "invoice"
        ):
            return {}
        return scores
