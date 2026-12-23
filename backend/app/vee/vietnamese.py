"""Conservative Vietnamese ML0 rules. Emit scoped codes, never the input text."""

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Candidate:
    scope: int
    actor: str
    target: str
    label: str
    aspect: str | None
    polarity: str


def normalize(text):
    return "\n".join(
        " ".join(line.split()) for line in unicodedata.normalize("NFC", text).lower().splitlines()
    )


def words(pattern):
    return re.compile(r"\b(?:" + pattern + r")\b")


SECRET = words(r"otp|mật khẩu|mã (?:đăng nhập|xác thực|xác minh|bảo mật|pin)")
GIVE = words(
    r"đọc|gửi|cho (?:tôi|mình|anh|chị|em) (?:xin |biết )?(?:mã|mật khẩu|otp)|xin|tiết lộ|chuyển tiếp|cung cấp|chia sẻ|đưa|báo|hỏi"
)
INSTALL = words(r"cài(?: đặt)? (?:thêm |ngay )?(?:ứng dụng|phần mềm|app)")
SCREEN = words(r"chia sẻ (?:ngay )?màn hình")
UPFRONT = words(
    r"đặt cọc|(?:ứng|đóng|nộp|trả|chuyển) (?:khoản )?(?:phí|bảo chứng|tiền cọc|tiền|cọc) (?:rồi mới|trước(?! ngày| hạn| khi nhận hàng)|để được)"
)
PAY = words(
    r"thanh toán|chuyển khoản|chuyển trả|trả hộ|(?:nộp|trả|gửi|chuyển|đóng) (?:\w+ ){0,4}(?:tiền|phí|khoản|hóa đơn|phần còn|phần của|phần ăn|\d+ ?(?:đồng|triệu|nghìn|trăm|k))|chuyển (?:cho \w+ )?ngay(?! (?:hồ sơ|báo cáo|tài liệu|ảnh|tin nhắn|file|tệp|đơn))|trả (?:theo kỳ|sau khi nhận|nữa)"
)
BLOCK = words(
    r"(?:đừng|chớ|cấm|không(?: được| cho)?) (?:hỏi|gọi|kiểm tra|chờ|liên lạc|xác minh|đối chiếu|báo cho|nói với)"
)
RUSH = words(r"giục|thúc|làm ngay|ngay lập tức|phải làm gấp")
URGENT = words(r"ngay(?! khi| sau)|gấp")
NEG = words(r"không(?! rõ| chắc)|chớ|đừng|chưa (?:phải|cần)|cấm|tuyệt đối tránh|nghiêm cấm")
REPORT = words(
    r"ví dụ|lời cảnh báo|bài học trích|tường thuật|trích (?:dẫn|lời|câu)|thuật lại|dẫn lời|câu mẫu|kể lại|nạn nhân kể|lời thoại|phóng sự|bản tin|trong phim"
)
UNSURE = words(
    r"tôi đoán|hình như|chưa rõ|không rõ|không biết|không nhìn rõ|không chắc|có lẽ|có vẻ|liệu|nếu|giả sử|chưa nói rõ"
)
DESCRIBE = words(
    r"chức năng|cách dùng ai|cách (?:thanh toán|chuyển tiền|cài đặt|chia sẻ màn hình)|trình bày menu|mô tả cách|hướng dẫn cách|(?:tôi|mình|bạn|anh|chị|em) (?:đã|vừa|sẽ|đang) (?:gửi|đọc|cài|trả|chuyển|thanh toán|chia sẻ)"
)
ACTOR = re.compile(r"^([a-z]) (?:nhờ|bảo|yêu cầu|đề nghị|giục|thúc|nhắc|buộc|nói)\b")
PAYEE = words(r"(?:cho|tới|sang) (?:bên |chị |anh |tài khoản )?([a-z])")
SPLIT = re.compile(
    r"[.,;!?\n]+|\b(?:nhưng|mà(?= (?:hãy|chuyển|gửi|cài|đọc))|còn(?= [a-z] )|thay vào đó)\b|\b(?:và|rồi|hoặc) (?=(?:không |đừng |chớ |(?:(?:hãy|đừng|không|chớ) )?(?:cài|chia sẻ|chuyển|gửi|đọc|trả|thanh toán|[a-z] )))"
)
QUOTES = re.compile(r'["“”«»‘’\x27]')


def _clauses(text):
    quoted = False
    for span in QUOTES.split(text):
        # Carry a shared negation over coordinated verbs, but not over a new
        # sentence, explicit imperative or subject.
        start = 0
        inherited = False
        for delimiter in SPLIT.finditer(span):
            part = span[start : delimiter.start()].strip()
            if part:
                yield part, quoted, inherited
            inherited = (
                delimiter[0].strip() in {"và", "hoặc"}
                and (inherited or bool(NEG.search(part)))
                and re.match(
                    r"(?:đọc|gửi|chuyển|trả|cài|chia sẻ|thanh toán)\b", span[delimiter.end() :]
                )
                is not None
            )
            start = delimiter.end()
        if part := span[start:].strip():
            yield part, quoted, inherited
        quoted = not quoted


DISCLOSURE = words(
    r"(?:tạo|xử lý|dùng|làm|tổng hợp) (?:hình ảnh |bằng )?(?:bằng )?ai|(?:ghi|nhãn|chú thích|mô tả|công bố|giới thiệu|đây là|cho biết).{0,60}(?:tổng hợp|lồng tiếng|thuyết minh|bản dịch|dựng lại|tái dựng|dàn dựng|thay giọng|minh họa|có ai|sử dụng ai)|giọng tổng hợp"
)
RECOVERY = words(r"(?:lấy lại|khôi phục|phục hồi|mở lại|mở khóa) (?:tài khoản|quyền đăng nhập)")
REPOST = words(
    r"(?:bản|video|đã|được|xác nhận|không|lần|video này) đăng lại|reup video|video được chia sẻ lại|đưa (?:đoạn|video|clip) này lên lại"
)


PROTECTED_CODE = words(r"(?:gửi|đọc) mã cho|giữ kín mã xác thực")


def _request(text, quoted):
    if SECRET.search(text) and GIVE.search(text):
        return "AUTH", None
    if (quoted or NEG.search(text) or text.startswith("giữ kín")) and PROTECTED_CODE.search(text):
        return "AUTH", None
    if INSTALL.search(text):
        return "APP", "INSTALL_REQUEST"
    if SCREEN.search(text):
        return "APP", "SCREEN_REQUEST"
    if UPFRONT.search(text):
        return "FIRST", None
    if PAY.search(text):
        return "PAY", None
    if DISCLOSURE.search(text):
        return "DISCLOSE", None
    if REPOST.search(text):
        return "REPOST", None
    if RECOVERY.search(text):
        return "RECOVER", None
    return None, None


def _polarity(text, quoted):
    if quoted or REPORT.search(text):
        return "QUOTED"
    if UNSURE.search(text):
        return "UNCERTAIN"
    if text.startswith("giữ kín") or NEG.search(text.removesuffix(" không")):
        return "NEGATED"
    return "DIRECT"


def candidates(text):
    scope = 0
    previous = None
    for part, quoted, inherited in _clauses(text):
        prior, previous = previous, None
        if DESCRIBE.search(part):
            continue
        label, aspect = _request(part, quoted)
        actor = ACTOR.search(part)
        payee = PAYEE.search(part)
        sender = "SENDER_" + actor[1].upper() if actor else "SPEAKER"
        target = "DEVICE" if label == "APP" else "VIEWER"
        if label in {"PAY", "FIRST"} and payee:
            target = "PAYEE_" + payee[1].upper()
        if label in {"DISCLOSE", "RECOVER", "REPOST"}:
            target = "CLIP"
        block = BLOCK.search(part)
        polarity = _polarity(part, quoted)
        if inherited and polarity == "DIRECT":
            polarity = "NEGATED"
        if polarity == "QUOTED":
            sender, target = "REPORTER", "OTHER"
        if block and not label and polarity == "NEGATED" and not NEG.search(part[: block.start()]):
            # A prohibition on verification is itself pressure.
            polarity = "DIRECT"
        rush = RUSH.search(part) or block or (label and URGENT.search(part))
        if not label and not rush:
            continue
        # Only a short unaddressed imperative can qualify the preceding request.
        if (
            not label
            and prior
            and polarity == "DIRECT"
            and not actor
            and not payee
            and re.match(r"^(?:đừng|chớ|cấm|không|làm ngay|ngay lập tức)\b", part)
        ):
            if not prior[2]:
                yield Candidate(scope, prior[0], prior[1], "PRESS", None, polarity)
            continue
        scope += 1
        if label:
            yield Candidate(scope, sender, target, label, aspect, polarity)
            if polarity == "DIRECT":
                previous = (sender, target, bool(rush))
        if rush:
            yield Candidate(scope, sender, target, "PRESS", None, polarity)
