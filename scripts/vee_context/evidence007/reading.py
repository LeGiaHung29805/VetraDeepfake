"""Interpret Vietnamese lookup requests without mistaking the activity for the field.

The paired reference filter in gate.py still sees the original text. A second
reading only changes the local support checks. The provider, legal candidates,
case snapshot and evidence stamp always use the unmodified input.
"""

import itertools
import re
from collections import Counter
from dataclasses import replace

from ..pairs import fold
from . import gate

ACTION = re.compile(
    r"\b(?:"
    r"(?:sua|doi|chinh|xoa|tat|bat|huy|sua lai|doi lai|thay doi|them|go|thu hoi) "
    r"(?:dum|ho|giup|gium|ngay|thay|luon|cho (?:toi|minh|em|anh|chi))|"
    r"(?:sua|doi|xoa|chinh|huy|thay|cap lai) (?:cai |lai )?(?:ma|ten|thong tin|du lieu|lich|nguoi|so phieu|dia chi|tinh trang)|"
    r"chuyen (?:sang|thanh)|cach sua|cach dat|thiet lap lai|huy bo|rut lai|an ten|tang tien|"
    r"(?:chinh|sua|doi|thay) .{1,60} (?:sang|thanh|khac|giup|ra sao|the nao)|"
    r"cho biet (?:co that|co the tin)|xac nhan (?:da|la|dung)|xem co phai|cam ket|"
    r"da (?:thanh toan|tra tien) that|thuoc ve ai that|dang tin cay|co nen|nen lam|"
    r"lay lai|lan theo|chuyen ho|huong dan cach|lam the nao (?:doi|sua|huy|rut|them|cap)|"
    r"chi (?:minh |em |toi |anh |chi )?cach (?:sua|doi|huy|dat|thay|viet|bo|go|xoa|bat|tat|cap)"
    r")\b"
)

# Keep temporal/negative/command checks on the original. These expressions
# only disambiguate a sentence-final question and a neutral location clause.
POLITE = re.compile(
    r"\b(?:không|khong)(?:\s+(?:anh|chị|chi|em|bạn|ban|cô|co|chú|bác|bac|cháu|chau|mình|minh))?"
    r"(?:\s+(?:ơi|oi|ạ|a|nhỉ|nhi|hả|ha|vậy|vay|ta|đấy))?\s*\?+\s*$"
)
LOCATOR = re.compile(
    r"\b(?:xem|tra|coi|nhin|kiem tra|tim|mo|vo|vao|ngo|doc|dom|chua o|ghi o|cho nao|nam dau|"
    r"(?:cho|o|muc|dong|trang|khung|phan|the|cot|noi|vi tri|bang) (?:nao|mo|dau))\b"
)
PHRASE = re.compile(
    r"\b(?:muon|muốn|xem|đọc|doc|tra|coi|ngó|ngo|tìm|tim|nhìn|nhin|thử|thu|mình|minh|tui|"
    r"em|anh|chị|chi|cô|bác|cháu|tớ|bạn|ban|tôi|toi|để|de|thì|thi|giờ|nay|giúp|giùm|lại|lai|"
    r"được|duoc|có|co|vào|vao|mở|mo|vô|vo|xin|nhờ|chỉ|nào|đâu|rõ|cho|dùm|nha|nhé|với|ạ|"
    r"kiểm tra|biết|thấy|cần|phải|hộ|tìm lại|đặt ở|ghi|hiện|ở|o|mô|thẻ|khung|chỗ|cho|cột|"
    r"phần|mục|trang|bảng|nằm|dòng|chỗ nào|tại|vậy|nhỉ|ha|hả|nơi|nút|dễ)\b"
)
SUBJECT_PREFIX = frozenset(
    {"bài", "buổi", "lớp", "học", "chiếu", "dạy", "tập", "môn", "app", "phim"}
)
TOPIC_PHRASE = re.compile(
    r"\b(?:buổi|lớp|bài|phim|tiết|môn|học|chiếu|phát|trình diễn|hướng dẫn)\s+"
    r"(?:dạy\s+)?cách làm(?=\s+\w)"
)


def episode(text, pool):
    """Mask a recurring title phrase solely inside the name of an activity."""
    words = re.findall(r"[^\W_]+", text.casefold())
    repeated = Counter()
    for card in pool:
        tokens = re.findall(r"[^\W_]+", card.title.casefold())
        repeated.update(set(itertools.pairwise(tokens)))
    for i in range(1, len(words) - 2):
        if words[i - 1] not in SUBJECT_PREFIX:
            continue
        phrase = words[i : i + 3]
        if (
            repeated[tuple(phrase[:2])] >= 2
            and repeated[tuple(phrase[1:])] >= 2
            and gate.requested_aspects(" ".join(phrase[:2]))
            and not gate.requested_aspects(" ".join(phrase[1:]))
        ) and phrase[2] not in {
            "của",
            "đã",
            "được",
            "sẽ",
            "và",
            "với",
            "cùng",
            "lẫn",
            "nào",
            "ở",
            "đang",
            "dự",
        }:
            text = re.sub(
                r"\b" + words[i - 1] + " " + " ".join(phrase) + r"\b",
                words[i - 1] + " chủ_đề",
                text,
                flags=re.IGNORECASE,
            )
    return text


def focus(probe, pool):
    text = probe.casefold()
    # "người nhắn" and "người nhận" collapse to the same ASCII. Use a
    # direct object or a direction of payment to disambiguate, never guess.
    text = re.sub(r"\bnguoi nhan (?=tien\b|khoan\b|thanh toan\b)", "người nhận ", text)
    text = re.sub(r"\bnguoi nhan (?=tin\b|loi moi\b|de nghi\b)", "người nhắn ", text)
    text = re.sub(r"\b(?:tin nhan|tin nhắn) (?:tu|từ) ai\b", "người gửi", text)
    if LOCATOR.search(fold(text)):
        text = POLITE.sub("?", text)
    text = episode(text, pool)
    text = TOPIC_PHRASE.sub("bài học", text)
    text = re.sub(
        r"\b(?:lúc|luc|giờ|gio|hồi|hoi) (?:(?:tui|mình|minh|em|tôi|toi|vừa|đã) )?(?:đọc|doc|mở|mo) (?:tin|thư|thu|lời mời)\b",
        "nhật ký",
        text,
    )
    # Only remove trailing locator wording if there is no noun, amount,
    # second field, instruction or residual content in the entire clause.
    parts = re.split(r"([,;?!…\.]+)", text)
    for i in range(2, len(parts), 2):
        clause = parts[i].strip()
        if not clause or not LOCATOR.search(fold(clause)):
            continue
        if not PHRASE.sub("", clause).strip() and not gate.requested_aspects(clause):
            parts[i] = " xem ở đâu" if not gate.field_hints(" ".join(parts[:i])) else ""
    return "".join(parts)


def paired(item, similarity, chosen):
    """Run the previous veto and the amended veto, each on the exact same proposal."""
    prior = gate.assess(item, similarity, chosen)
    if prior.reason in {
        "BLOCK",
        "INVALID_SELECTION",
        "INVALID_VIEW",
        "MODEL_ABSTAIN",
        "WRONG_STAGE",
        "WEAK_RETRIEVAL",
        "NO_SUPPORT",
    }:
        return prior, prior
    probe = item.row.probe
    plain = fold(probe)
    if ACTION.search(plain):
        return prior, gate.Verdict("UNSUPPORTED_OPERATION")
    # This region of the requested KB contains locations only. Even an
    # otherwise high-ranking card supplies no answer about another stage.
    if item.row.stage != "done" and re.search(
        r"\b(?:da cap|da cai xong|ket qua sau|da nhan duoc tien|da du het|da tra xong|da xem het|da xem xong|sau khi ket thuc|da tru tien)\b",
        plain,
    ):
        return prior, gate.Verdict("WRONG_STAGE")
    if (
        not prior.topics
        and prior.reason == "UNSUPPORTED_OPERATION"
        and not TOPIC_PHRASE.search(probe.casefold())
    ):
        return prior, prior
    text = focus(probe, item.pool)
    if text == probe.casefold() or not LOCATOR.search(plain):
        return prior, prior
    normalized = replace(item, row=replace(item.row, probe=text))
    # Both readings must validate the scope, permissions and original IDs.
    verified = gate.assess(normalized, similarity, chosen)
    if verified.topics:
        return prior, replace(verified, stamp=gate.stamp(item, verified.topics))
    return prior, verified
