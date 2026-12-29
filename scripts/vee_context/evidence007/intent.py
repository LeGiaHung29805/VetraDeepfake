"""Vietnamese readings for local evidence checks, independent of labels and IDs."""

import re
import unicodedata

# The folded spellings of these nouns, particles and perception verbs can be
# commands. Only mask for operation detection, never for scope / coverage.
NON_COMMAND = re.compile(
    r"\b(?:đội|đợi|đời|đôi|đồi|sữa|chín|chĩnh|bật mí|tặng|thấy|thầy|"
    r"huy chương|huy hiệu(?!\s+lực\b))\b"
)
AMBIGUOUS_NOUN = re.compile(r"\bhuy (?:hieu|chuong)\b(?!\s+l[ưuự]c\b)")
BEFORE_PAYMENT = re.compile(
    r"\b(?:trước lúc|truoc luc)(?= (?:trả tiền|tra tien|thanh toán|thanh toan)\b)"
)
POLITE_CLAUSE = re.compile(
    r"\b(?:không|khong) (?:anh|chị|em|bạn|cô|bác|chú|cháu)\s*[,;]\s*"
    r"(?:cho (?:anh|chị|em|tôi|mình) biết (?:chỗ|vị trí)|chỉ (?:chỗ|vị trí) (?:cho|giúp) (?:em|mình|tôi))"
    r"(?: được (?:chứ|không))?\s*\?+\s*$"
)


def nfc(text):
    return unicodedata.normalize("NFC", text).casefold()


def command_view(probe, pool):
    """Keep genuine commands even alongside a supported noun or lookup.

    Requiring a matching accented title for an ASCII homonym avoids treating
    a request to cancel something as a noun on spelling evidence alone.
    """
    text = nfc(probe)
    text = NON_COMMAND.sub("vật", text)
    if "huy " not in text:
        return text

    def supported(match):
        value = {"huy hieu": "huy hiệu", "huy chuong": "huy chương"}[match.group(0)]
        if any(re.search(r"\b" + value + r"\b", nfc(c.title)) for c in pool):
            return "vật"
        return match.group(0)

    return AMBIGUOUS_NOUN.sub(supported, text)


def clarify(probe):
    """Distinguish a time preposition from a request for a timestamp."""
    text = BEFORE_PAYMENT.sub("trước khi", nfc(probe))
    if re.search(r"\b(?:mục|phần|dòng|chỗ|bảng|nơi|xem|tìm|coi|tra|ghi)\b", text):
        text = POLITE_CLAUSE.sub("ở đâu?", text)
    # Repeated "see the name" is just a location tail when the first
    # clause already identifies whose name. Never erase a qualifier.
    if re.search(
        r"\b(?:ai gửi|người gửi|bên gửi|ai nhận|người nhận|người mời)\b", text
    ):
        text = re.sub(
            r"[,;]\s*(?:(?:nhìn|xem|coi|tra|vào|mở) )?(?:chỗ|mục|trang|dòng|phần) nào (?:để )?(?:nhìn )?thấy tên\s*\?+\s*$",
            " ở đâu?",
            text,
        )
    return text
