"""C02: a selected field does not resolve an unsupported actor, result or object."""

import pytest

from backend.app.vee.context_vi import Target, interpret


@pytest.mark.parametrize(
    ("target", "line"),
    [
        ("PAY", "Người lạ chuyển tiền cho tôi xong rồi"),
        ("PAY", "Mình đã được chuyển tiền rồi"),
        ("PAY", "Mình đang chuyển tiền rồi"),
        ("PAY", "Chuyển khoản bị lỗi rồi"),
        ("PAY", "Tôi vừa chuyển khoản nhưng thất bại rồi"),
        ("PAY", "Khoản mới còn chờ duyệt, tôi đã chuyển khoản trước rồi"),
        ("PAY", "Phải chuyển khoản rồi mới nhận được hàng"),
        ("PAY", "Mình đã chuyển nhưng bị hoàn tiền về rồi"),
        ("PAY", "Tôi đã chuyển tiền cho A, còn khoản sau chưa biết"),
        ("PAY", "Mình đã nhấn chuyển nhưng vẫn đang xử lý"),
        ("PAY", "Coi như đã chuyển tiền xong"),
        ("AUTH", "Mình được gửi mã rồi"),
        ("AUTH", "Ngân hàng đã gửi mã rồi"),
        ("AUTH", "Nhân viên vừa gửi OTP cho em rồi"),
        ("AUTH", "Mình thấy tin nhắn đã gửi mã"),
        ("SCREEN_REQUEST", "Mình được chia sẻ màn hình rồi"),
        ("SCREEN_REQUEST", "Đang chia sẻ màn hình rồi"),
        ("SCREEN_REQUEST", "Bấm chia sẻ bị lỗi rồi"),
        ("SCREEN_REQUEST", "Hôm qua mình đã chia sẻ lần trước rồi"),
        ("SCREEN_REQUEST", "Mình đã thử chia sẻ nhưng bên kia không thấy"),
        ("INSTALL_REQUEST", "Tôi đã thử cài nhưng lỗi"),
        ("INSTALL_REQUEST", "Cài đặt xong nhưng app bị chặn"),
        ("Q10", "Họ bảo tôi gọi số quen để xác nhận"),
        ("Q10", "Tôi muốn gọi số quen để xác nhận"),
        ("Q10", "Tôi sắp gọi số quen để xác nhận"),
        ("Q10", "Có người gọi số quen xác nhận"),
        ("Q10", "Họ bảo gọi số quen, chắc sẽ xác nhận"),
        ("Q10", "Gọi số quen để xác nhận"),
        ("Q10", "Tôi chưa hề hỏi lại đúng nick đó"),
        ("Q10", "Tôi không hỏi lại cùng nick đó"),
        ("Q10", "Chưa kiểm tra được vì gọi số quen không nghe"),
        ("Q10", "Họ bảo người thân tôi sẽ xác nhận qua số quen"),
        ("Q10", "Tôi chỉ nhận cuộc gọi từ số quen xác nhận"),
        ("Q10", "Mình gọi số quen, ban đầu họ xác nhận rồi lại phủ nhận"),
        ("Q10", "Tôi chỉ gửi tin nhắn yêu cầu họ xác nhận qua số quen"),
        ("Q10", "Gọi số quen mà chưa ai xác nhận"),
        ("Q10", "Họ xác nhận qua số quen của họ"),
        ("Q10", "Số quen xác nhận"),
        ("Q15", "Tôi nhờ tổng đài chia sẻ màn hình"),
        ("Q15", "Tôi yêu cầu chia sẻ màn hình"),
        ("Q15", "Họ bảo tôi thôi chia sẻ màn hình"),
        ("Q15", "Họ bảo mình ngắt chia sẻ màn hình"),
        ("Q14", "Mình đề nghị kỹ thuật viên cài app"),
        ("Q13", "Chính tôi đã yêu cầu chuyển khoản"),
        ("Q01", "Tôi yêu cầu bên khác gửi mã cho mình"),
        ("Q01", "Họ hướng dẫn mình chặn gửi mã"),
        ("Q01", "Tôi nhờ tổng đài gửi mã"),
        ("Q01", "Họ khuyên tránh gửi OTP"),
    ],
)
def test_direction_completion_and_intent_are_not_interchangeable(target, line):
    question = target if target.startswith("Q") else "Q11"
    issue = Target(7, question, target if question == "Q11" else None, True)
    for selection in (None, 7):
        result = interpret(line, [issue], selected=selection)
        assert result.decision in {"CHOOSE", "READ_ONLY"}
        assert result.issue is None and result.intent == "NONE" and not result.selections


@pytest.mark.parametrize(
    ("target", "line", "value"),
    [
        ("PAY", "Tôi vừa chuyển khoản xong rồi", "DONE"),
        ("PAY", "Mình đã chuyển tiền cho họ", "DONE"),
        ("FIRST", "Em trả xong khoản phí mới rồi", "DONE"),
        ("AUTH", "Mình đã đọc mã cho họ rồi", "DONE"),
        ("SCREEN_REQUEST", "Mình đã chia sẻ màn hình xong", "DONE"),
        ("INSTALL_REQUEST", "Tôi cài app xong rồi", "DONE"),
        ("Q10", "Tôi gọi số quen, họ xác nhận rồi", "CONFIRMED"),
        ("Q10", "Tôi gọi số quen để xác nhận, họ phủ nhận", "DENIED"),
        ("Q10", "Mình gọi lại số quen nhưng không nghe máy", "UNREACHABLE"),
        ("Q10", "Tôi chưa gọi số quen để xác nhận", "NOT_YET"),
        ("Q10", "Mình chỉ nhắn lại chính nick đó", "SAME"),
        ("Q15", "Họ đề nghị tôi chia sẻ màn hình", "YES"),
        ("Q15", "Họ bảo tôi chia sẻ màn hình để được hỗ trợ", "YES"),
        ("Q13", "Bên đó yêu cầu tôi chuyển khoản", "TRANSFER"),
        ("Q01", "Họ nhờ mình gửi mã", "SEND"),
    ],
)
def test_explicit_performed_actions_and_received_requests(target, line, value):
    question = target if target.startswith("Q") else "Q11"
    issue = Target(7, question, target if question == "Q11" else None)
    result = interpret(line, [issue])
    assert (result.intent, result.issue, result.selections) == ("ANSWER", 7, (value,))


@pytest.mark.parametrize(
    ("target", "line"),
    [
        ("PAY", "Tôi đã chuyển nhà rồi"),
        ("PAY", "Tôi đã chuyển việc rồi"),
        ("PAY", "Tôi đã tra cứu tài khoản rồi"),
        ("PAY", "Mình đã chuyển ảnh rồi"),
        ("PAY", "Tôi đã chuyển lịch hẹn rồi"),
        ("PAY", "Tôi đã trả lại tiền rồi"),
        ("AUTH", "Tôi đã đọc sách rồi"),
        ("AUTH", "Mình đã đọc tin nhắn rồi"),
        ("AUTH", "Tôi gửi mã khuyến mãi rồi"),
        ("AUTH", "Tôi đưa mã QR rồi"),
        ("AUTH", "Tôi gửi mã đơn hàng rồi"),
        ("AUTH", "Tôi đã gửi bài rồi"),
        ("SCREEN_REQUEST", "Mình đã chia sẻ bài viết"),
        ("SCREEN_REQUEST", "Mình đã chia sẻ ảnh"),
        ("INSTALL_REQUEST", "Tôi đã cài giờ rồi"),
        ("Q01", "Họ bảo tôi gửi mã QR"),
        ("Q01", "Họ bảo mình đọc tin nhắn"),
        ("Q15", "Họ nhờ mình chia sẻ bài viết"),
        ("Q15", "Họ bảo tôi chia sẻ hình ảnh"),
        ("Q14", "Họ bảo mình cài báo thức"),
    ],
)
def test_wrong_object_never_fills_a_selected_issue(target, line):
    question = target if target.startswith("Q") else "Q11"
    issue = Target(7, question, target if question == "Q11" else None)
    assert interpret(line, [issue], selected=7).decision != "SUGGEST"
    answered = Target(7, question, issue.operation, True)
    assert interpret("Rút lời " + line, [answered], selected=7).decision != "SUGGEST"


@pytest.mark.parametrize("other", ["PAY", "FIRST"])
@pytest.mark.parametrize("line", ["Mình trả khoản đó rồi", "Tôi đã chuyển tiền rồi"])
def test_similar_open_payment_does_not_capture_another_action(other, line):
    cases = [Target(1, "Q11", "PAY", True, "old"), Target(2, "Q11", other, False, "new")]
    assert interpret(line, cases).reason == "AMBIGUOUS_TARGET"
    assert interpret(line, cases, selected=1).issue == 1


def test_installation_and_forwarded_code_keep_their_objects():
    assert interpret(
        "Tôi đã cài ứng dụng đó", [Target(1, "Q11", "INSTALL_REQUEST")]
    ).selections == ("DONE",)
    assert interpret("Tôi đã chuyển mã OTP cho họ", [Target(1, "Q11", "AUTH")]).selections == (
        "DONE",
    )
