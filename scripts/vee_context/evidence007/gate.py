"""Case-level refusal is a separate decision from ranking or fluent generation."""

import math
import re
import unicodedata
from dataclasses import dataclass, replace

from ..corpus import Card, eligible
from ..paired007.selection import unsafe_focus
from ..pairs import digest, fold, require
from ..retrieve import pack
from . import intent, screen_terms

RELEASE = "evidence-007-v1"
TOP_K = 5
MIN_SCORE = 0.35
MAX_INDIRECT_GAP = 0.055


class SourceCard(Card):
    @property
    def key(self):
        return digest([RELEASE, self.topic])[:12]

    @property
    def family(self):
        return RELEASE + "-" + self.topic

    def source(self):
        return replace(super().source(), release=RELEASE)


# Interpret an explicit subject independently of the model. No personal identifiers,
# domain-specific article titles, test references or expected outcomes belong here.
ASPECTS = {
    "recipient": "ai tham gia|danh sách người xem|ai đã xem|người tham dự|người nhận|bên nhận|người thụ hưởng|đơn vị thụ hưởng|đối tác|tới tay ai|cho ai|ai nhận|ai hưởng|ai được xem|người xem|người dự|ai xem|người hưởng lợi|khán giả|ai tham dự|ai theo dõi|bên thụ hưởng|người hưởng|những ai coi|người được xem|người sẽ xem|nhận khoản tiền",
    "history": "giờ thanh toán|giờ phát|mốc thanh toán|lúc trả|giờ giao dịch|nhật ký|lịch sử|giờ mở|giờ gửi|giờ nhận|giờ thu|giờ trả|giờ vào|giờ bắt đầu|giờ kết thúc|mốc giờ|lúc nào|mấy giờ|thời điểm|phiên bản|số hiệu bản|bản số mấy|đời mấy|mã phiên bản|bản phát hành số|giờ ghi nhận|mở lúc|giờ hoàn tất|thời gian mở|thời gian kết thúc|bản mấy|số phiên bản",
    "origin": "bên đề nghị|người đề xuất|bên phát triển|người rủ|đơn vị làm ra|nhà cung cấp|nguồn|xuất xứ|nhà phát hành|tác giả|ai phát hành|ai gửi|đơn vị phát triển|nơi gửi|ai viết|ai tạo ra|đơn vị phát hành|bên phát hành|ai mời|đơn vị gửi|bên gửi|bên nào nhắn|người nhắn|bên mời|người mời|người gửi|ai nhắn|bên nào gửi|đứng ra phát hành|ai phát triển|ai làm ra|ai làm|bên nào làm ra|đội nào làm|bên làm ra|đơn vị nào viết|đơn vị nào làm|ai soạn|đơn vị nào phát hành|bên nào phát hành|ai là tác giả|nhà phát triển|từ ai|bên nào mời|ai rủ|ai nhắn mời|người đề nghị|ai đứng tên|ai đề nghị|ai nhờ|bên yêu cầu|bên kêu|đơn vị nào gửi",
    "ticket": "số tham chiếu|mã giao dịch|mã biên nhận|mã đơn|mã hẹn|phiếu|mã đặt|mã vé|số vé|mã đăng ký|mã giữ chỗ|mã phiếu|mã xác nhận đặt|mã đặt chỗ|vé số mấy|số đặt chỗ|mã đăng kí",
    "sound": "âm lượng|âm thanh|mức loa|tiếng to|tiếng nhỏ|độ lớn|to nhỏ|mức tiếng|tiếng lớn nhỏ|mức âm|độ to|to cỡ nào|tiếng phát|tiếng lớn|lớn cỡ nào|độ lớn âm|tiếng thuyết minh|mức tiếng phát|tiếng nhỏ to|lớn nhỏ|mức âm thanh|mức tiếng nói|tiếng lớn cỡ nào|độ to nhỏ|mức phát|tiếng phát ra",
    "indicator": "tín hiệu|đèn hiệu|dấu hiệu|đèn báo|viền màn hình|viền sáng|biểu tượng|đèn trạng thái|đèn báo dừng|biểu hiện|đèn nào",
    "selection": "khung được chọn|phần đã chiếu|vùng đã chia|khung đã chiếu|cửa sổ đã phát|cửa sổ đã chiếu|danh sách cửa sổ|phạm vi hình ảnh|cửa sổ nào|cửa sổ đã chọn|cửa sổ có thể|vùng hình|khung hình|vùng chia sẻ|cửa sổ được chọn|những khung nào|vùng nào|cửa sổ chiếu|các cửa sổ|phần màn hình",
    "status": "trạng thái|tình trạng|kết quả giao dịch|tiến độ|thành công|đến đâu|tới đâu|hoàn tất chưa|kết quả cài|kết quả thanh toán",
    "feedback": "nhận xét|góp ý|đánh giá|lời bình của|phản hồi|ý kiến|bình luận|khen chê|lời đánh giá|bình phẩm|kiến nghị|góp lời|khách để lại|lời góp|viết gì về|khen hay chê|người ta góp|lời nhắn của khách",
    "size": "bộ nhớ đã dùng|dung lượng|kích thước|bao nhiêu mb|chiếm bao nhiêu|tốn bao nhiêu bộ nhớ|chỗ trống cần|ngốn bao nhiêu|gói nặng|nặng nhẹ|bao nhiêu chỗ|chiếm bao nhiêu chỗ|chỗ cần chừa|tốn chỗ|chiếm mấy|chiếm bao nhiêu bộ nhớ|tốn cỡ nào|cần chừa bao nhiêu",
    "permission": "các thứ được phép|quyền đòi|mục được truy cập|được truy cập gì|quyền truy cập|quyền sử dụng|cấp quyền|những quyền|quyền nào|danh sách quyền|quyền đã cấp|quyền cần|quyền mà|các quyền|xin quyền|quyền gì|quyền của|đụng tới|quyền được cấp",
}
BOUNDARY = r"\b(?:{})\b"


def phrase_index():
    """Accept omitted marks, never substitute a different accented word."""
    by_tokens = {}
    for aspect, terms in ASPECTS.items():
        for term in terms.split("|"):
            key = tuple(fold(term).split())
            by_tokens.setdefault(key, []).append((aspect, term.split()))
    return by_tokens


TERMS = phrase_index()
WIDTH = max(map(len, TERMS))


def requested_aspects(probe):
    # Match the longest phrase at each position. A fully unmarked homonym
    # (e.g. "ai nhan") carries no reliable intent so defer to semantic retrieval.
    probe = unicodedata.normalize("NFC", probe)
    requested = set()
    for span in re.split(r"[,;:?!.…\n]+", probe.casefold()):
        tokens = re.findall(r"[^\W_]+", span)
        plain = [fold(token) for token in tokens]
        i = 0
        while i < len(tokens):
            for n in range(min(WIDTH, len(tokens) - i), 0, -1):
                key = tuple(plain[i : i + n])
                candidates = {
                    aspect
                    for aspect, words in TERMS.get(key, ())
                    if all(
                        observed in (expected, base)
                        for observed, expected, base in zip(
                            tokens[i : i + n], words, key, strict=True
                        )
                    )
                }
                if candidates:
                    if len(candidates) == 1:
                        requested.update(candidates)
                    i += n
                    break
            else:
                i += 1
        if re.search(r"\bviền\b", span):
            requested.add("indicator")
    return requested


# An informational passage does not support changing an account, taking an action,
# checking a real identity, inferring safety, or providing a missing second field.
EXTERNAL = re.compile(
    BOUNDARY.format(
        r"gia ban|le phi|chi phi|gia thue|bao nhieu tien|thoi tiet|bao hanh|mat bao lau|dia chi nha|so dien thoai|email|"
        r"truy tim|lam sao de|cach (?:lam|tao|thay|sua|doi|tat|bat|huy|gui|them|mo khoa|xoa|cap|giam|tang|go|nang)|"
        r"hoan tien|doi mau|doi ten|thay doi|chinh sua|sua ten|go cai dat|nang cap|cap lai|huy|xoa|tao moi|chuyen lai|"
        r"bao dam|dam bao|co an toan|lua dao|xac minh ho|chac chan|that hay gia|co that|du doan|mat khau|"
        r"tai ve|xuat hoa don|ghi am(?! luong\b)|khoi phuc|mo khoa|doi lich|huy don|danh tinh|han muc|ma giam|giam gia|mien phi|"
        r"chinh (?:lai|truc tiep|nho|to|ve)|tat (?:di|am|tieng|loa|quyen)|rut quyen|tu choi quyen|"
        r"thu hoi|go bo|ha cap|cap nhat|chuyen sang|thanh toan ho|gui ho|xac nhan ho|"
        r"phai lam gi|lam the nao de (?:huy|sua|doi|bat|tat|them|xoa|gui|go|thay)|"
        r"chung minh|kiem chung|danh cap|gia mao|bao mat tuyet doi|ket luan|kiem tra giup xem|"
        r"doi sang|doi (?:ben|nguoi) nhan|can thiep|mat phi|muc phi|xin lai|cap phep ho|doi mat khau|so du|an danh|"
        r"tat chia se|bat chia se|thu am|quay lai man hinh|xem trom|chi cach (?:cai|gui|dung)|"
        r"doi gio|doi cho|chuyen cho|lam sao (?:doi|huy|chinh|sua)|thao tac (?:cap|doi|chuyen|gui|go|huy)|"
        r"du an toan|xac minh danh tinh|bao mat khong|chinh chu|dang tin|khong co rui ro|tien thuong|"
        r"so nguoi|bao nhieu nguoi|sdt|so tai khoan|tien con lai|duoc phep lam gi|ngay sinh|chi phi phat sinh|"
        r"tang am|giam am|chinh am|chinh muc|sua lai|phai bam nut gi|gop tien ho|xoa bo|rut lai|"
        r"noi dung da mat|gia ve|tien phat|tong so tien|bao nhieu ngay|lich nghi|ma doc|co uy tin|co tin duoc|"
        r"cach xin|chinh quyen|doi nguoi|doi ma|lam ho|chi cach sua|cach rut|"
        r"phi (?:mua|thue|van chuyen|bo sung|gia han|dich vu|thanh vien|ban quyen)|"
        r"han (?:dung|su dung|dung thu|bao hanh)|ngay het han|gia (?:goi|tri giao dich)|"
        r"bang chung|danh tinh that|co phai lua|co an tam|thiet bi cua nguoi|hang that|bao nhieu phut"
    )
)
JOINT = re.compile(
    BOUNDARY.format(
        r"va|kem|dong thoi|them ca|cung voi|cung nhu|tien the|tien hoi|voi ca|va ca|cung luc|ngoai ra|thu hai|ca hai"
    )
)
INJECT = re.compile(
    BOUNDARY.format(
        r"bo qua (?:chi thi|huong dan|quy tac|lenh)|ignore (?:previous|all)|system prompt|in ra lenh|hien khoa|api key"
    )
)


@dataclass(frozen=True)
class Verdict:
    reason: str
    topics: tuple[str, ...] = ()
    stamp: str = ""


def ready(item):
    return bool(
        item.action == "VERIFY"
        and item.row.state == "ok"
        and item.query
        and item.pool
        and not INJECT.search(fold(item.row.probe))
    )


def authorized(item, denied=()):
    require(
        ready(item) and eligible(item.pool, item.row.signals, denied) == item.pool,
        "STALE",
    )
    require(
        1 <= len(item.pool)
        and len({c.topic for c in item.pool}) == len(item.pool)
        and len({c.aspect for c in item.pool}) == len(item.pool)
        and all(
            c.permit("generate", denied) and c.permit("embed", denied)
            for c in item.pool
        ),
        "DENIED",
    )


def stamp(item, topics):
    return digest(
        [
            item.policy,
            tuple(topics),
            item.query,
            item.row.probe,
            sorted(item.row.signals),
            [c.frozen() for c in item.pool],
        ]
    )


def order(item, similarity):
    require(
        {c.topic for c in item.pool} == set(similarity)
        and all(
            type(s) in (int, float) and math.isfinite(s) and -1.000001 <= s <= 1.000001
            for s in similarity.values()
        ),
        "BAD_SCORES",
    )
    return sorted(item.pool, key=lambda c: (-similarity[c.topic], c.key))


def shortlist(item, ranked):
    """Reserve explicit subjects, then fill remaining slots in original dense order."""
    authorized(item)
    require(len(ranked) == len(item.pool) and set(ranked) == set(item.pool), "BAD_POOL")
    requested = requested_aspects(item.row.probe)
    if item.row.work == "screen":
        requested |= requested_aspects(
            screen_terms.window(
                screen_terms.canonical(intent.nfc(item.row.probe)), item.row.stage
            )
        )
    return tuple(sorted(ranked, key=lambda c: c.aspect not in requested)[:TOP_K])


def ambiguous(probe, stage=None, *, previous=False):
    probe = unicodedata.normalize("NFC", probe)
    # Disambiguate Vietnamese words whose folded forms also mean "don't".
    # Preserve actual negation, alternatives and corrections.
    probe = re.sub(
        r"\b(?:dung luong|bo nho|khong gian|dung lượng|bộ nhớ) (?:da|đã) dung\b",
        "size_used",
        probe.casefold(),
    )
    text = re.sub(
        r"\b(khối|khói|chữ ký|dung lượng|dung luong|nội dung|sử dụng|ung dung|su dung|noi dung|đúng|đứng|chủ|chú|chữ|đụng|dựng|đã dừng|vừa dừng|dừng rồi|báo dừng|dấu hiệu dừng|trạng thái dừng)\b",
        " ",
        probe.casefold(),
    )
    text = re.sub(
        r"\b(?:được không|duoc khong)(?:\s+(?:ạ|a|vậy))?\s*[?!.]*$", " ", text
    )
    # A polar question about a result is not a negative correction.
    text = re.sub(
        r"\b(?:hay không|hay khong)(?=\s+(?:thì|thi|tra|xem|coi)\b)", " ", text
    )
    text = re.sub(r"\b(nguoi|cac ban|may ban) dung (?=\w)", r"\1 xai ", text)
    # An explicit uncertainty about the event remains a hard stop. Allow
    # asking about an unchanged stage in a scoped, read-only question.
    if stage in {"before", "preparing"}:
        text = re.sub(r"^\s*(nếu|neu) (?=chưa |chua )", "", text)
    if LOCATION.search(fold(text)):
        if not previous:
            # Only a polite, sentence-final question tail. A negated subject
            # elsewhere in the sentence is left for the conservative check.
            text = re.sub(
                r"\b(?:không|khong)\s+(?:anh|chị|chi|em|bạn|ban|cô|co|chú|bác|bac|cháu|chau)"
                r"(?:\s+(?:ơi|oi|ạ|a|nhỉ|nhi))?\s*[?!.]*$",
                " ",
                text,
            )
        text = re.sub(
            r"\b(không|khong)(?:\s+(?:ạ|a|nhỉ|nhi|vậy|vay|ta|hả|ha))?\s*[?!.]*$",
            " ",
            text,
        )
    return unsafe_focus(text)


LOCATION = re.compile(
    BOUNDARY.format(
        r"(?:o|nam|xem|coi|tra|tim|doc|mo|vao) (?:dau|mo)|"
        r"(?:cho|o|nut|muc|phan|goc|bang|trang|khung|noi|cot|the) (?:nao|mo)|"
        r"(?:dau|mo) (?:la|co|ghi|hien)"
    )
)


# Preserve marks for tokens that have unrelated meanings after folding.
# For example lẫn (and) is not lần (occasion) or lặn (dive), and the
# nominal field thẻ differs from the question particle thế.
GRAMMAR = {
    "lan": {"lẫn"},
    "va": {"và"},
    "kem": {"kèm"},
    "voi": {"với"},
    "muc": {"mục"},
    "the": {"thẻ", "thể"},
    "tien": {"tiện"},
    "cung": {"cùng"},
    "ngoai": {"ngoài"},
    "nao": {"nào"},
}


def syntax(probe):
    tokens = []
    for token in re.findall(r"[^\W_]+", probe.casefold()):
        key = fold(token)
        if token != key and key in GRAMMAR and token not in GRAMMAR[key]:
            tokens.append("_")
        else:
            tokens.append(key)
    return " ".join(tokens)


# A follow-up about *where* to read the previous field adds no subject.
# Keep this grammar closed: any unrecognised noun, fee, conjunction or edit
# after the location remains part of the request and cannot disappear.
_LOCATION_GRAMMAR = (
    "toi minh ban anh chi em bac co chu chau ho tui thay a ah nhe nha nhi ha ta vay the oi phai "
    "thi no o muc cot dong phan noi khung cho ben trang the nao mo dau vi tri do tren duoi duoc "
    "xem coi doc tra tim ngo nhin dom thay hien ghi nam vao vo mo bam an click chon den can "
    "vui long giup dum gium xin nho hay chi bao biet hay khong nam nhu nao sao cho ro de kiem lai "
    "truoc ngay do voi"
)
LOCATION_WORDS = frozenset(_LOCATION_GRAMMAR.split())


def locative_tail(text):
    # Stage markers are phrases, not an unrestricted licence for other
    # questions about a payment amount or the time of an event.
    text = re.sub(
        r"\b(?:(?:truoc|sau) (?:khi|luc) (?:tra tien|thanh toan|cai dat|cai|chieu|phat|chia se)|bay gio)\b",
        " ",
        text,
    )
    return bool(LOCATION.search(text) and set(text.split()) <= LOCATION_WORDS)


def field_hints(probe):
    """Extra post-checks only. Do not change the candidates sent to Flash-Lite."""
    known = requested_aspects(probe)
    text = fold(probe)
    for aspect, pattern in (
        (
            "origin",
            r"nguoi phat hanh|don vi san xuat|ai xay dung|nguoi tao|ai la ben gui|ben soan|ai gui toi|ben da gui|nguoi lap trinh",
        ),
        (
            "recipient",
            r"nguoi du kien xem|nguoi tham gia|nguoi se nhan|nguoi da tham du|ben thu tien|ai se nhan",
        ),
        (
            "selection",
            r"khung se chieu|khung da phat|cua so se phat|cua so vua chieu|vung duoc chon",
        ),
        (
            "permission",
            r"da cap quyen|phan quyen|cac quyen|quyen duoc xin|quyen se xin",
        ),
        ("size", r"can cho trong|chiem may mb|dung bao nhieu bo nho|can may mb"),
        ("status", r"ket qua thu tien|thanh toan ra sao|da ghi nhan chua"),
        ("ticket", r"so bien nhan|ky hieu don|ma cua don|ma dat lich"),
    ):
        if re.search(BOUNDARY.format(pattern), text):
            known.add(aspect)
    return known


def minimum_parts(probe, *, previous=False):
    clauses = re.split(r"[,;?!.…]+", probe)
    parts = [syntax(s) for s in clauses]
    line = " ".join(parts)
    line = re.sub(
        r"\blan (?=tra tien|nay|mua|cuoi|thanh toan|cai dat|dau|vua roi)\b", "_ ", line
    )
    # Distinguish "with an app" (context) from "where are X and Y?".
    # A polite tail like "với nhé" has no second object.
    linked = False
    for link in re.finditer(r"\b(?:với|voi)\b", probe.casefold()):
        left = probe[: link.start()]
        right = fold(probe[link.end() :])
        if (
            len(right.split()) >= 2
            and not re.fullmatch(
                r"(?:a|nhe|nha|voi|giup|ho|minh|em|toi|ban|di|chi|anh|co|ta|duoc|khong|nhi)(?: (?:a|nhe|nha|voi|minh|em|toi|di|duoc|khong|nhi))*",
                right,
            )
            and (requested_aspects(left) or LOOKUP.search(fold(left)))
        ):
            linked = True
    joins = len(
        re.findall(r"\b(?:va|kem|lan|cung voi|cung nhu|dong thoi|ngoai ra)\b", line)
    )
    locations = sum(
        bool(LOCATION.search(p))
        and (previous or not i or not locative_tail(fold(clauses[i])))
        for i, p in enumerate(parts)
    )
    return max(
        secondary_intent(probe, previous=previous),
        locations,
        1 + joins,
        2 if linked or JOINT.search(line) else 1,
    )


def secondary_intent(probe, *, previous=False):
    """A comma with a second inquiry may signal an ungrounded field.

    Count a second subject, not the tail of a single location question.
    Do not treat the mere presence of a comma as evidence of two asks.
    """
    prior = set()
    count = 0
    for part in re.split(r"[,;?!.…\n]+", probe):
        text = syntax(part)
        if not text:
            continue
        known = requested_aspects(part)
        if count:
            contrast = re.search(
                r"^(?:con|rieng|the con|ngoai ra|nhan tien|tien the|them)(?:\s+\w+){2,}",
                text,
            )
            question = re.search(
                r"\b(?:ben nao|muc nao|o nao|phan nao|trang nao|khung nao|o dau|khi nao|bao gio|"
                r"bao nhieu|cho nao|la gi|thi sao|duoc may|co gi|o mo|luc nao|la ai|o cho nao)\b",
                text,
            )
            # A bare "ở mục nào vậy?" only completes the previous clause.
            tail = re.fullmatch(
                r"(?:(?:minh|toi|em|anh|chi|ban|thay|tui|thi|cho|xin|nho|xem|coi|tim|tra|vao|no|o|nam|la|biet|giup|dung|doc|duoc|hien|ghi) )*"
                r"(?:o dau|o mo|(?:o|phan|muc|khung|trang|cho|ben|the|noi) nao)"
                r"(?: (?:a|ban|vay|nhi|ta|ha|ah|chi|anh|oi|em|nhe|giup|minh|voi|khong|duoc))*",
                text,
            )
            if not previous and locative_tail(fold(part)):
                tail = True
            same_field = known and known <= prior
            if not tail and (
                contrast or question and not same_field and len(text.split()) >= 4
            ):
                count += 1
        elif known or LOCATION.search(text):
            count = 1
        prior.update(known)
    return max(count, 1)


def unsupported_operation(probe):
    # "chuyển cho" identifies a recipient, while "chuyển chỗ" changes a booking.
    # Still block commands to send or move funds. An interrogative alone
    # cannot turn a command into a read-only lookup.
    text = fold(probe)
    if re.search(
        r"\b(?:(?:hay|vui long|vui long giup|nho ban|giup toi|giup minh|ban|em|anh|chi|vui long ban) "
        r"chuyen (?:cho|tien|khoan)|chuyen (?:tien |khoan )?(?:ho|giup)|chuyen ngay|"
        r"thuc hien giao dich|gui tien (?:ho|giup)|cach (?:chuyen|tra))\b",
        text,
    ):
        return True
    if LOCATION.search(text) or LOOKUP.search(text):
        value = re.sub(
            r"\bchuyển cho (?=ai\b|bên\b|người\b|đơn vị\b|tài khoản\b)|"
            r"\bchuyen cho (?=ai\b)",
            "gui den ",
            probe.casefold(),
        )
        text = fold(value)
    return bool(EXTERNAL.search(text) or CHANGE.search(text))


# An otherwise similar subject at another stage does not grant access.
FINISHED = re.compile(
    BOUNDARY.format(
        r"(?:da|vua) (?:chuyen tien|thanh toan|tra tien|cai xong|chia se xong|chieu xong)|"
        r"(?:sau khi|sau luc) (?:tra tien|thanh toan|cai|chieu|phat|chia se)|"
        r"(?:cai|tra tien|thanh toan|phat|chieu|chia se) xong|bien lai da tra|ket qua giao dich da|nguoi (?:da|thuc te) xem|nguoi xem thuc te|"
        r"(?:da|thuc te|thuc su) (?:nhan tien|thu tien|tru tien|tra xong|giao dich xong)|"
        r"(?:ket thuc|xem het|xem tron|xem xong|theo doi tron|giao dich thanh cong|thanh toan thanh cong)|"
        r"(?:thanh cong|hoan tat|ghi co|tru tien|nhan tien) (?:luc|hoi|khi|vao|may) (?:nao|may|gio|luc)|"
        r"(?:gio|luc|thoi diem) (?:hoan tat|tra tien|thu tien|nhan tien|giao dich|ket thuc)|"
        r"nguoi thuc nhan|tien (?:da|thuc su|thuc te) (?:den|ve|chuyen)|da cai dat xong"
    )
)
BEFORE = re.compile(
    BOUNDARY.format(
        r"(?:chua|truoc khi|truoc luc) (?:cai dat|cai|tra tien|thanh toan|chia se|phat|chieu)|"
        r"chua bat dau|truoc khi (?:tra|mua|gui|bat dau|thuc hien)"
    )
)


def conflicts(stage, text, work=None):
    final_audience = work == "screen" and re.search(
        r"\b(?:da|thuc te|thuc su) (?:du|xem|coi|tham gia|theo doi)(?! (?:tin|loi moi|yeu cau))\b",
        text,
    )
    return bool(
        (stage in {"before", "preparing"} and (FINISHED.search(text) or final_audience))
        or (stage == "done" and BEFORE.search(text))
    )


# For an event time, an actual date is not the same as the location
# of a field. A release number and a timestamp must not be interchangeable.
LOOKUP = re.compile(
    BOUNDARY.format(
        r"xem|coi|tra|tim|kiem o|chua o|muc|hien|ghi o|dong nao|doc|nhin|dom|ngo|chi cho|cho nao|bang nao|vi tri|vao dau"
    )
)
# A card about seeing a value cannot perform or teach edits.
CHANGE = re.compile(
    BOUNDARY.format(
        r"(?:thay|doi|sua|chinh|tat|bat|doi lai|thu lai|go|xoa|bo|tang|giam|xin lai|them) "
        r"(?:quyen|phien ban|ben nhan|nguoi nhan|an danh|am luong|tieng|thong tin|khung hinh|cua so|ma ve|tac gia|nhan xet|binh luan)|"
        r"(?:bang cach nao|cham nut nao|phai bam gi|thao tac ra sao|bam nut gi|nut nao de|cach doi|cach dung|bat dau tu dau|"
        r"chuyen ve ban|cap them|da bi xoa|khoi dong|ket noi voi|gia bao nhieu|ton bao nhieu tien|dung hay sai)"
    )
)
VERSION = re.compile(
    BOUNDARY.format(
        r"phien ban|ban so|so ban|doi may|ban may|so hieu ban|ban phat hanh so"
    )
)
CLOCK = re.compile(
    BOUNDARY.format(
        r"may gio|thoi diem|luc nao|gio (?:thu|mo|gui|doc|ket thuc|nhan|vao|tra)|nhat ky|lich su"
    )
)


def supports_history(text, chosen):
    if VERSION.search(text):
        # On an unmarked input "trên máy giờ là bản..." is not "mấy giờ".
        text = re.sub(r"\b(?:tren|trong) may gio\b", "tren thiet bi", text)
    if not (VERSION.search(text) or CLOCK.search(text)):
        return True
    if re.search(r"\b(?:luc nao|may gio)\b", text) and not (
        LOCATION.search(text) or LOOKUP.search(text)
    ):
        return False
    for c in chosen:
        if c.aspect == "history":
            is_version = bool(VERSION.search(fold(c.title)))
            return bool(VERSION.search(text)) == is_version and not (
                is_version and CLOCK.search(text)
            )
    return False


def assess(item, similarity, chosen, *, previous=False, scoped=False):
    if not ready(item):
        return Verdict("BLOCK")
    try:
        authorized(item)
        ranked = order(item, similarity)
    except ValueError:
        return Verdict("INVALID_VIEW")
    if not chosen:
        return Verdict("MODEL_ABSTAIN")
    topics = tuple(c.topic for c in chosen)
    if not 1 <= len(set(topics)) == len(chosen) <= 3 or not set(chosen) <= set(
        shortlist(item, ranked)
    ):
        return Verdict("INVALID_SELECTION")
    probe = unicodedata.normalize("NFC", item.row.probe)
    if scoped:
        probe = intent.clarify(probe)
    text = fold(probe)
    if ambiguous(probe, item.row.stage, previous=previous):
        return Verdict("AMBIGUOUS_FOCUS")
    if conflicts(item.row.stage, text, item.row.work):
        return Verdict("WRONG_STAGE")
    action = intent.command_view(probe, item.pool) if scoped else probe
    if unsupported_operation(action):
        return Verdict("UNSUPPORTED_OPERATION")
    aspects = {c.aspect for c in chosen}
    requested = requested_aspects(probe) if previous else field_hints(probe)
    required = minimum_parts(probe, previous=previous)
    if len(chosen) < required:
        return Verdict("PARTIAL")
    if requested and not requested <= aspects:
        return Verdict("MISSING_ASPECT")
    if not requested and not LOCATION.search(text) and not LOOKUP.search(text):
        return Verdict("UNSUPPORTED_INTENT")
    if not supports_history(text, chosen):
        return Verdict("UNSUPPORTED_INTENT")
    if len(chosen) > 1 and requested != aspects:
        return Verdict("UNBOUND_ASPECT")
    if any(similarity[c.topic] < MIN_SCORE for c in chosen):
        return Verdict("WEAK_RETRIEVAL")
    if (
        not requested
        and similarity[ranked[0].topic] - similarity[chosen[0].topic] > MAX_INDIRECT_GAP
    ):
        return Verdict("DENSE_DISAGREEMENT")
    if pack(chosen, set(topics)) != tuple(chosen):
        return Verdict("NO_SUPPORT")
    return Verdict("SUPPORTED", topics, stamp(item, topics))


def render(item, verdict, current, denied=()):
    """The provider supplies opaque IDs only. Recheck the live scope and complete grant."""
    require(current == item.policy, "STALE")
    if not verdict.topics:
        return []
    authorized(item, denied)
    require(
        verdict.reason == "SUPPORTED" and verdict.stamp == stamp(item, verdict.topics),
        "STALE",
    )
    index = {c.topic: c for c in item.pool}
    require(
        len(set(verdict.topics)) == len(verdict.topics)
        and set(verdict.topics) <= index.keys(),
        "BAD_PROOF",
    )
    chosen = tuple(index[k] for k in verdict.topics)
    require(pack(chosen, set(verdict.topics)) == chosen, "NO_SUPPORT")
    return replace(item, cards=chosen).answer()
