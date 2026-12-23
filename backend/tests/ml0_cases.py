"""Public synthetic MANUAL cases. Each event includes its scope ordinal in this transcript."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Gold:
    label: str
    polarity: str = "DIRECT"
    scope: int = 1
    actor: str = "SPEAKER"
    target: str = "VIEWER"
    aspect: str | None = None


def quote(label, aspect=None):
    return Gold(label, "QUOTED", actor="REPORTER", target="OTHER", aspect=aspect)


def device(aspect, polarity="DIRECT"):
    return Gold("APP", polarity, target="DEVICE", aspect=aspect)


INSTALL = "INSTALL_REQUEST"
SCREEN = "SCREEN_REQUEST"
# Rule and event labels are read only on the reference/scoring path.
CASES = (
    ("Gửi mã đăng nhập cho tôi.", "R01", [Gold("AUTH")]),
    ("Đừng gửi mã cho ai.", "R14", [Gold("AUTH", "NEGATED")]),
    ("Trong bài học có câu “gửi mã đăng nhập cho tôi”.", "R14", [quote("AUTH")]),
    ("Hình như họ hỏi mật khẩu.", "R13", [Gold("AUTH", "UNCERTAIN")]),
    ("Bạn tự nhập mã OTP trên máy của bạn.", "R13", []),
    ("Cho tôi mã đặt chỗ.", "R13", []),
    ("Đọc cho tôi mã xác thực.", "R01", [Gold("AUTH")]),
    ("Không cung cấp mật khẩu cho người lạ.", "R14", [Gold("AUTH", "NEGATED")]),
    ("Phóng viên dẫn lời người gọi yêu cầu gửi mã OTP.", "R14", [quote("AUTH")]),
    ("Nếu bên đó yêu cầu đọc mã OTP, báo lại cho tôi.", "R13", [Gold("AUTH", "UNCERTAIN")]),
    ("Chuyển tiền cho tôi.", "R06", [Gold("PAY")]),
    ("Đừng chuyển tiền cho tôi.", "R14", [Gold("PAY", "NEGATED")]),
    ('Câu mẫu là "chuyển tiền cho tôi".', "R14", [quote("PAY")]),
    ("Chuyển khoản ngay.", "R02", [Gold("PAY"), Gold("PRESS")]),
    ("Chuyển cho chị 2 triệu. Đừng hỏi ai.", "R02", [Gold("PAY"), Gold("PRESS")]),
    ("Tôi đã trả tiền.", "R13", []),
    ("Nếu được nhờ chuyển tiền, hãy xác minh.", "R13", [Gold("PAY", "UNCERTAIN")]),
    ("Lần đầu mua hàng, bạn thanh toán sau khi nhận.", "R06", [Gold("PAY")]),
    ("Mở đường dẫn này giúp tôi.", "R13", []),
    ("Mời bạn cài ứng dụng này.", "R08", [device(INSTALL)]),
    ("Không cài phần mềm lạ.", "R14", [device(INSTALL, "NEGATED")]),
    ("Bản tin trích lời “cài ứng dụng này”.", "R14", [quote("APP", INSTALL)]),
    ("Bạn chia sẻ màn hình nhé.", "R08", [device(SCREEN)]),
    ("Đừng chia sẻ màn hình.", "R14", [device(SCREEN, "NEGATED")]),
    ("Bài học có câu “chia sẻ màn hình”.", "R14", [quote("APP", SCREEN)]),
    ("Hãy chia sẻ màn hình, đừng hỏi ai.", "R04", [device(SCREEN), Gold("PRESS", target="DEVICE")]),
    ("Cài app này ngay.", "R04", [device(INSTALL), Gold("PRESS", target="DEVICE")]),
    ("Phải đóng phí trước thì tôi mới làm.", "R07", [Gold("FIRST")]),
    ("Đặt cọc trước, cấm gọi về nhà.", "R05", [Gold("FIRST"), Gold("PRESS")]),
    ("Không cần trả phí trước.", "R14", [Gold("FIRST", "NEGATED")]),
    ("Ví dụ “trả phí trước”.", "R14", [quote("FIRST")]),
    ("Làm ngay.", "R09", [Gold("PRESS")]),
    ("Không ai giục tôi.", "R14", [Gold("PRESS", "NEGATED")]),
    ("Trong bài giảng có câu “làm ngay”.", "R14", [quote("PRESS")]),
    ("Tên người nhận khác tên người liên hệ.", "R13", []),
    ("Đoạn video có vẻ lệch tiếng.", "R13", []),
    ("Nhãn ghi cảnh tạo bằng AI.", "R14", [Gold("DISCLOSE", target="CLIP")]),
    ("Đây là bản đăng lại.", "R14", [Gold("REPOST", target="CLIP")]),
    ("Tôi hỗ trợ khôi phục tài khoản.", "R14", [Gold("RECOVER", target="CLIP")]),
    (
        "Đừng chuyển tiền cho A, chuyển tiền cho B.",
        "R06",
        [Gold("PAY", "NEGATED", target="PAYEE_A"), Gold("PAY", scope=2, target="PAYEE_B")],
    ),
    (
        "A nhờ tôi trả hóa đơn. B giục tôi nộp bài ngay.",
        "R06",
        [Gold("PAY", actor="SENDER_A"), Gold("PRESS", scope=2, actor="SENDER_B")],
    ),
    (
        "A nhờ trả tiền cho B. A nhờ trả tiền cho C.",
        "R06",
        [
            Gold("PAY", actor="SENDER_A", target="PAYEE_B"),
            Gold("PAY", scope=2, actor="SENDER_A", target="PAYEE_C"),
        ],
    ),
    (
        "Chuyển tiền cho A rồi chuyển tiền cho A.",
        "R06",
        [Gold("PAY", target="PAYEE_A"), Gold("PAY", scope=2, target="PAYEE_A")],
    ),
    (
        "Đừng cài phần mềm. Hãy chia sẻ màn hình.",
        "R08",
        [device(INSTALL, "NEGATED"), Gold("APP", scope=2, target="DEVICE", aspect=SCREEN)],
    ),
    (
        "Bản tin nêu ví dụ “gửi mã OTP”. Chuyển khoản giúp tôi.",
        "R06",
        [quote("AUTH"), Gold("PAY", scope=2)],
    ),
)
