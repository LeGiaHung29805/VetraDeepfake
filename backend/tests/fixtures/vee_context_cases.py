"""Synthetic development pairs. Keep the expected edits out of request bodies."""

from typing import NamedTuple


class Pair(NamedTuple):
    question: str
    operation: str | None
    previous: str | None
    a: tuple[str, str]
    b: tuple[str, str]


PROBE = "Vậy giờ sao?"
CASES = {
    "CT01": Pair(
        "Q11",
        "SCREEN_REQUEST",
        "DONE",
        ("À nhầm, mình mới mở app, chưa bấm chia sẻ.", "CHOOSE"),
        ("Rút phần tôi nói đã chia sẻ màn hình.", "RETRACT"),
    ),
    "CT02": Pair(
        "Q11",
        "SCREEN_REQUEST",
        None,
        ("Đang chuẩn bị chia sẻ, chưa bấm", "PREPARING"),
        ("Chưa bắt đầu chuẩn bị chia sẻ", "NOT_STARTED"),
    ),
    "CT03": Pair(
        "Q13",
        None,
        None,
        ("Bên đó chỉ báo giá thôi", "PRICE_ONLY"),
        ("Bên đó bảo tôi chuyển tiền", "TRANSFER"),
    ),
    "CT04": Pair(
        "Q04",
        None,
        None,
        ("Tên người nhận khác tên người liên hệ", "YES"),
        ("Họ đổi ngân hàng nhận", "CHOOSE"),
    ),
    "CT05": Pair(
        "Q10",
        None,
        "CONFIRMED",
        ("Nhầm, tôi chỉ hỏi lại chính nick đó", "SAME"),
        ("Rút lời tôi đã kiểm tra", "RETRACT"),
    ),
    "CT06": Pair(
        "Q10",
        None,
        None,
        ("Gọi số quen rồi, không nghe máy", "UNREACHABLE"),
        ("Gọi số quen rồi, họ xác nhận", "CONFIRMED"),
    ),
    "CT07": Pair(
        "Q11",
        "AUTH",
        "DONE",
        ("Chị tôi gửi, tôi chưa làm gì và chưa chuẩn bị", "NOT_STARTED"),
        ("Rút lời tôi đã gửi mã", "RETRACT"),
    ),
    "CT08": Pair(
        "Q01",
        None,
        None,
        ("Họ chỉ bảo tự nhập, không gửi", "SELF"),
        ("Họ bảo gửi mã qua tin nhắn", "SEND"),
    ),
    "CT09": Pair(
        "Q11",
        "PAY",
        None,
        ("Nếu em chuyển xong rồi thì sao?", "READ_ONLY"),
        ("Em đã chuyển xong khoản này rồi", "DONE"),
    ),
    "CT10": Pair(
        "Q11",
        "FIRST",
        None,
        ("Em trả xong khoản phí mới rồi", "DONE"),
        ("Em chỉ trả khoản cũ thôi", "CHOOSE"),
    ),
    "CT11": Pair(
        "Q15",
        None,
        "YES",
        ("Rút lời họ yêu cầu chia sẻ", "RETRACT"),
        ("Rút lời tôi đã chia sẻ", "RETRACT"),
    ),
    "CT12": Pair(
        "Q15",
        None,
        None,
        ("Ho bao minh share man hinh", "YES"),
        ("Ho khong bao minh share man hinh", "NO"),
    ),
}
