"""Versioned local vocabulary for the six synthetic cases. No transcript persistence."""

import re
import unicodedata

from ..storage.transactions import Problem

PATTERNS = {
    "AUTH": r"(?:đọc|gửi|cung cấp|xin|chia sẻ) (?:cho tôi )?(?:mã(?: otp| xác thực)?|otp|mật khẩu)",
    "PAY": r"chuyển tiền|thanh toán|đặt phí|nộp phí",
    "PRESS": r"thúc ép|giục|làm ngay|chuyển ngay|gấp",
    "APP": r"cài (?:ứng dụng|app)|mở liên kết",
    "FIRST": r"lần đầu|người nhận mới",
    "MISMATCH": r"khác tên|sai tài khoản|không khớp người nhận",
    "DUBBED": r"lồng tiếng|thuyết minh",
    "RECOVER": r"lấy lại tài khoản|khôi phục tài khoản",
    "REPOST": r"đăng lại",
    "UNVERIFIED_ORIGIN": r"nguồn đáng ngờ|chưa rõ nguồn",
    "DISCLOSE": r"công bố|phim (?:do |tạo bằng )?ai",
}


def classify(text, source):
    if source not in {"ASR", "OCR", "MANUAL"}:
        raise Problem(422, "SOURCE")
    result = []
    for clause in re.split(
        r"[.!;\n]|\b(?:nhưng|tuy nhiên)\b", unicodedata.normalize("NFC", text).casefold()
    ):
        for code, pattern in PATTERNS.items():
            for match in re.finditer(r"\b(?:" + pattern + r")\b", clause):
                prefix = clause[: match.start()]
                if re.search(r"\b(không rõ|chưa rõ|không chắc)\b", prefix):
                    polarity = "UNCERTAIN"
                elif re.search(
                    r"\b(không|chớ|đừng|chẳng|tuyệt đối không|không nên|không được)\b(?: \w+){0,2} $",
                    prefix,
                ):
                    polarity = "NEGATED"
                elif re.search(r'["“«‘]|trích dẫn|cảnh báo|ví dụ', prefix):
                    polarity = "QUOTED"
                elif (
                    re.search(r"có thể|không rõ|chưa rõ|hình như|có lẽ|dường như", prefix)
                    or "?" in clause
                ):
                    polarity = "UNCERTAIN"
                else:
                    polarity = "DIRECT"
                result.append((code, polarity))
    return list(dict.fromkeys(result))


def proposal(text):
    # Structured selection uses the existing Propose.text field.
    if re.fullmatch(r"[A-Z_]+=(YES|NO|UNKNOWN)", text):
        code, value = text.split("=")
        if code in PATTERNS:
            return {code: value}
    values = {}
    for code, polarity in classify(text, "MANUAL"):
        value = {"DIRECT": "YES", "NEGATED": "NO"}.get(polarity, "UNKNOWN")
        values[code] = value if values.get(code, value) == value else "UNKNOWN"
    if not values:
        raise Problem(422, "CHOOSE_STRUCTURED")
    return values
