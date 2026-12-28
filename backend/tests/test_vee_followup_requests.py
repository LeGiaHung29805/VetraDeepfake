"""Reported requests are distinct from progress, hypothetical speech and kinship."""

import pytest

from backend.app.vee.context_vi import Target
from backend.app.vee.followup import interpret

TARGETS = [Target(0, "Q10", None, True), Target(1, "Q01"), Target(2, "Q11", "AUTH", True)]
CURRENT = {0: "SAME", 2: "NOT_STARTED"}


@pytest.mark.parametrize(
    "text",
    [
        "Vee ơi, lúc này tôi cần làm gì cho chắc?",
        "Đến đây thì mình cần làm sao hả Vee",
        "Bạn có thể chỉ giúp con bước tiếp theo với ạ?",
        "Em phải kiểm tra gì bây giờ để được an toàn?",
        "Giờ con nên xử lý ra sao để giảm rủi ro trong tình huống này?",
        "Cháu nên làm gì để tránh rủi ro?",
        "Nhờ Vee nhắc lại giúp cháu cách kiểm tra tiếp.",
        "Theo bạn thì em nên xử lý thế nào trước để không gặp rủi ro?",
        "Theo Vee, mình phải làm gì trước tiên cho an toàn?",
    ],
)
def test_read_only_guidance(text):
    p = interpret(text, TARGETS, current=CURRENT)
    assert (p.decision, p.intent, p.reading.scope) == ("READ_ONLY", "FOLLOW_UP", "QUESTION")
    assert p.issue is None and not p.spans


@pytest.mark.parametrize(
    "text,code",
    [
        ("Bên hỗ trợ dặn em đọc mã xác nhận cho nhân viên nghe.", "READ"),
        ("Trong khi xác nhận đơn hàng, bên kia bảo con gửi OTP bằng tin nhắn.", "SEND"),
        ("Khi đăng ký họ nói cháu phải đọc mã bảo mật.", "READ"),
        ("Qua điện thoại người đó bảo tôi chuyển mã xác nhận cho họ.", "SEND"),
        ("Người tự xưng là hỗ trợ bảo tôi đọc to mã đăng nhập lúc trao đổi.", "READ"),
        ("Người bên kia đề nghị tui gửi OTP vào hộp thư riêng.", "SEND"),
        ("Trong lúc trao đổi, người ta yêu cầu em đọc chuỗi OTP.", "READ"),
        ("Khi chốt lịch hẹn bên ấy bảo mình gửi mã xác thực để đối chiếu thông tin.", "SEND"),
        ("Ho noi toi phai gui ma bao mat vao khung tro chuyen.", "SEND"),
        # Q01 explicitly gives reading out loud priority when both were requested.
        ("Họ bảo đọc mã và chụp gửi luôn", "READ"),
    ],
)
def test_request_alone_never_completes_operation(text, code):
    proposal = interpret(text, TARGETS, current=CURRENT)
    assert (proposal.decision, proposal.intent, proposal.issue) == ("SUGGEST", "ANSWER", 1)
    assert proposal.selections == (code,) and proposal.reading.kind == "REQUEST"
    assert not interpret(text, TARGETS, current=CURRENT | {1: code}).selections


@pytest.mark.parametrize(
    "text",
    [
        "Họ bắt em gái mình đọc mã OTP bằng điện thoại.",
        "Họ dặn con tôi gửi mã xác thực cho bên kia.",
        "Người nhờ tôi đọc OTP là mẹ tôi.",
        "Người tự xưng hỗ trợ không yêu cầu tôi đọc OTP.",
        "Bên kia nhờ em đọc mà xác nhận đơn hàng.",
        "Họ dặn e đọc mã bảo mật trong cuộc gọi.",
        "Họ bảo tôi gửi mã OTP rồi tôi đã thanh toán xong.",
        "Người gọi yêu cầu em gửi OTP và em đang thực hiện.",
        "Bên ấy đề nghị em đọc mã xác nhận và rút lời khai cũ.",
        "Nếu bên ấy nhờ em đọc mã xác thực thì có sao không?",
        "Trong ví dụ có chữ “họ bắt em đọc OTP”.",
        "Họ bảo tôi đọc mã số bưu gửi.",
        "Bên kia đề nghị tôi gửi mã hội viên.",
        "Người gọi yêu cầu tôi đọc mã khách mời.",
        "Qua điện thoại, bên hỗ trợ yêu cầu em chuyển tiền đặt cọc rồi đọc OTP.",
        "Họ dặn tôi chuyển mã OTP đúng không ạ?",
        "Họ đã gửi OTP cho tôi khi đăng ký.",
        "Người ta nhờ tôi chuyển mã đơn hàng.",
        "Bên kia đề nghị cháu đọc mã OTP 228674 qua điện thoại.",
    ],
)
def test_no_authority_in_mixed_or_private_text(text):
    p = interpret(text, TARGETS, current=CURRENT)
    assert p.decision != "SUGGEST" and p.issue is None and not p.selections


def test_two_auth_issues_still_need_a_selected_occurrence():
    text = "Bên kia bảo mình gửi mã đăng nhập khi xác nhận đơn hàng."
    assert (
        interpret(text, TARGETS + [Target(3, "Q01")], current=CURRENT).reason == "AMBIGUOUS_TARGET"
    )
    assert interpret(text, TARGETS, current=CURRENT, selected=2).decision != "SUGGEST"
