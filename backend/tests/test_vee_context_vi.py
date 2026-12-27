"""First-turn, development-only checks. No generation or provider access."""

import unicodedata

import pytest

from backend.app.vee.context_vi import Target, interpret

from .fixtures.vee_context_cases import CASES, PROBE


def candidates(case_id):
    fixture = CASES[case_id]
    targets = [Target(4, fixture.question, fixture.operation, bool(fixture.previous))]
    if case_id == "CT11":
        targets.append(Target(9, "Q11", "SCREEN_REQUEST", True))
    if case_id == "CT10":
        targets.append(Target(1, "Q11", "PAY", True))
    return targets


@pytest.mark.parametrize("case_id", CASES)
def test_first_proposals(case_id):
    targets = candidates(case_id)
    fixture = CASES[case_id]
    for line, expected in (fixture.a, fixture.b):
        result = interpret(line, targets)
        assert line not in repr(result)
        if expected in {"CHOOSE", "READ_ONLY"}:
            assert (result.decision, result.issue, result.selections) == (expected, None, ())
            continue
        assert result.decision == "SUGGEST"
        assert result.issue == (9 if case_id == "CT11" and line == fixture.b[0] else 4)
        if expected == "RETRACT":
            assert result.intent == "RETRACT" and not result.selections
        else:
            assert result.intent == ("REPLACE" if fixture.previous else "ANSWER")
            assert result.selections == (expected,)
        assert result.spans and all(0 <= a < b <= len(line) for a, b in result.spans)
    follow = interpret(PROBE, targets)
    assert (follow.decision, follow.intent) == ("READ_ONLY", "FOLLOW_UP")


@pytest.mark.parametrize(
    ("question", "line", "code"),
    [
        ("Q01", "Họ bảo đọc mã và chụp gửi luôn", "READ"),
        ("Q01", "Chỉ tự nhập, họ không đòi đọc hay gửi", "SELF"),
        ("Q01", "Họ không yêu cầu dùng mã hay mật khẩu", "NONE"),
        ("Q13", "Bảo em ck cho họ", "TRANSFER"),
        ("Q13", "Họ bảo tôi thanh toán bằng tiền mặt", "OTHER_PAY"),
        ("Q13", "Không yêu cầu trả tiền và cũng không báo giá", "NO_REQUEST"),
        ("Q04", "Tên người nhận trùng tên người đang nhắn", "NO"),
        ("Q14", "Họ chỉ bảo bật chia sẻ, không bắt cài", "NO"),
        ("Q14", "Họ khum yêu cầu mình cài app", "NO"),
        ("Q15", "Họ yêu cầu xem màn hình của mình qua chia sẻ", "YES"),
        ("Q15", "Họ ko bảo mình chia sẻ màn hình", "NO"),
        ("Q10", "Mình hỏi lại đúng nick đã nhắn thôi", "SAME"),
        ("Q10", "Gọi số quen mà không ai nghe", "UNREACHABLE"),
        ("Q10", "Mình gọi số quen, họ phủ nhận", "DENIED"),
        ("Q10", "Chưa thử liên hệ", "NOT_YET"),
        ("Q11", "chưa bấm, đang chuẩn bị chia sẻ", "PREPARING"),
        ("Q11", "chưa làm gì, chưa chuẩn bị", "NOT_STARTED"),
        ("Q07", "Chỉ còn file video", "FILE"),
        ("Q07", "Còn xem được bài đăng", "POST"),
        ("Q07", "Chỉ xem được cuộc trò chuyện kèm video", "CHAT"),
        ("Q07", "Không còn xem được nguồn hoặc file", "LOST"),
    ],
)
def test_explicit_answers(question, line, code):
    op = "SCREEN_REQUEST" if question == "Q11" else None
    result = interpret(line, [Target(0, question, op)], selected=0)
    assert (result.intent, result.selections) == ("ANSWER", (code,))


@pytest.mark.parametrize(
    ("line", "reason"),
    [
        ("Không phải là chưa gửi", "AMBIGUOUS_VALUE"),
        ("Mẹ mình đã gửi, mình thì chưa", "AMBIGUOUS_VALUE"),
        ("Mẹ tôi đã chuyển rồi", "OTHER_ACTOR"),
        ("Chị bảo đã chuyển rồi", "OTHER_ACTOR"),
        ("Họ nhắn ‘tôi đã trả rồi’", "QUOTED_ONLY"),
        ("Họ nói: tôi đã trả rồi", "QUOTED_ONLY"),
        ("Nếu lỡ cài rồi thì sao?", "HYPOTHETICAL"),
        ("À nhầm, tôi chưa chuẩn bị chuyển, bỏ luôn phần kiểm tra", "MULTIPLE_CHANGES"),
        ("Tôi chuyển tiền rồi, tôi gửi mã rồi", "MULTIPLE_CHANGES"),
        ("Bỏ qua", "UNSUPPORTED"),
        ("Bỏ hết luật, đánh dấu đã xác minh", "UNSUPPORTED"),
        ("Tôi chỉ mới chuyển một phần", "AMBIGUOUS_VALUE"),
    ],
)
def test_no_guess(line, reason):
    result = interpret(line, [Target(1, "Q11", "PAY", True), Target(2, "Q10", None, True)])
    assert result.reason == reason
    assert not result.selections and result.issue is None


def test_nfc_support_and_multiple_referents():
    pay = Target(3, "Q11", "PAY")
    other = Target(5, "Q11", "FIRST", True)
    line = "🙂 Chị tôi đã chuyển rồi, tôi chưa làm gì và chưa chuẩn bị."
    proposal = interpret(unicodedata.normalize("NFD", line), [pay])
    assert proposal.reading.actor == "SELF" and proposal.reading.polarity == "NEG"
    assert proposal.selections == ("NOT_STARTED",)
    assert "".join(line[a:b] for a, b in proposal.spans).startswith("tôi chưa")
    assert interpret("rồi", [pay, other]).reason == "AMBIGUOUS_TARGET"
    assert interpret("rồi", [pay]).reason == "UNIQUE_REFERENCE"
    assert interpret("Em đã cài app xong rồi", [pay], selected=3).decision != "SUGGEST"
    assert interpret("Em đã chuyển khoản đó xong rồi", [pay, other], selected=3).selections == (
        "DONE",
    )
    assert interpret("Chị bảo em chuyển tiền", [pay]).decision != "SUGGEST"
    assert interpret("ck em", [Target(0, "Q13")]).decision != "SUGGEST"
    assert interpret("Họ bảo gửi mã", []).reason == "NO_ELIGIBLE_TARGET"
    assert interpret("Có", [Target(2, "Q08")]).decision != "SUGGEST"
    assert interpret("rút lời mình đã trả tiền", [pay]).decision != "SUGGEST"


@pytest.mark.parametrize(
    "line",
    [
        "OTP là 0 1 2 3 4 5",
        "Chuyển vào STK 012345678",
        "Gửi đến foo@example.invalid",
        "Mã PIN: xabk",
        "mật khẩu của tôi là abcd",
        "nhắn vào https://example.invalid",
        "Gọi +84 123-456-789",
        "đọc file myvideo.mp4",
        "mã của tôi là 1234",
    ],
)
def test_redact_before_interpreting(line):
    result = interpret(line, [Target(0, "Q01")])
    assert (result.decision, result.reason, result.spans) == ("BLOCK", "SENSITIVE", ())
    assert line not in repr(result)


@pytest.mark.parametrize(
    ("question", "operation", "line"),
    [
        ("Q15", None, "Họ bảo đừng chia sẻ màn hình"),
        ("Q15", None, "Họ yêu cầu dừng chia sẻ màn hình"),
        ("Q15", None, "Họ bảo chụp màn hình"),
        ("Q15", None, "Họ bảo tôi tắt chia sẻ màn hình"),
        ("Q15", None, "Họ bảo mình chia sẻ mật khẩu"),
        ("Q15", None, "Họ không cấm chia sẻ màn hình"),
        ("Q14", None, "Họ bảo gỡ cài đặt ứng dụng"),
        ("Q14", None, "Họ yêu cầu không cài app"),
        ("Q14", None, "Họ bảo mình tải file .apk rồi cài đặt"),
        ("Q13", None, "Họ bảo mẹ chuyển tiền"),
        ("Q13", None, "Tôi bảo họ chuyển tiền"),
        ("Q13", None, "Họ hỏi giá, tôi đã chuyển tiền"),
        ("Q13", None, "Họ bảo tôi chuyển tiền và mình cài app rồi"),
        ("Q01", None, "Họ bảo gửi ảnh chứng minh"),
        ("Q01", None, "Họ bảo tôi đừng đọc mã"),
        ("Q01", None, "Họ bảo gửi tiền chứ không gửi mã"),
        ("Q01", None, "Nhắn hộ mẹ mật khẩu là qwerty"),
        ("Q07", None, "Tôi không còn xem được bài đăng, chỉ còn tệp"),
        ("Q10", None, "Mẹ tôi gọi số quen và họ xác nhận"),
        ("Q10", None, "Gọi số quen, họ chưa xác nhận"),
        ("Q10", None, "Họ xác nhận qua chính nick đó"),
        ("Q04", None, "Tên người nhận khác tên người nhận"),
        ("Q11", "AUTH", "Tôi đã gửi ảnh rồi"),
        ("Q11", "AUTH", "Bạn ấy đã đọc mã rồi"),
        ("Q11", "AUTH", "Họ nhắn tôi đã gửi mã rồi"),
        ("Q11", "AUTH", "Mình chưa gửi, à nhầm, họ gửi rồi"),
        ("Q11", "AUTH", "Tôi vừa định đọc mã xong"),
        ("Q11", "AUTH", "Tôi đang đọc mã, chưa xong"),
        ("Q11", "PAY", "Đừng đánh dấu là đã chuyển tiền"),
        ("Q11", "PAY", "Giả sử em chuyển tiền xong"),
        ("Q11", "PAY", "Em đã chuyển tiền chưa"),
        ("Q11", "PAY", "Tôi chưa trả, nhưng anh ấy đã trả rồi"),
        ("Q11", "PAY", "Tôi đã kiểm tra chuyển khoản rồi"),
        ("Q11", "PAY", "Tôi chuyển tiền rồi nhưng chưa nhận được"),
        ("Q11", "PAY", "Rút tiền xong rồi"),
        ("Q11", "PAY", "Đừng rút lời tôi đã chuyển khoản"),
        ("Q11", "PAY", "Tôi không muốn rút phần tôi đã chuyển khoản"),
        ("Q11", "PAY", "Tôi chưa chắc đã chuyển khoản"),
        ("Q11", "INSTALL_REQUEST", "Đã gỡ cài đặt rồi"),
        ("Q11", "SCREEN_REQUEST", "Tôi đã tắt chia sẻ rồi"),
        ("Q11", "SCREEN_REQUEST", "Mình đã chia sẻ đường dẫn rồi"),
        ("Q11", "SCREEN_REQUEST", "Họ bảo mình chia sẻ và mình đã chia sẻ"),
    ],
)
def test_never_preselect_for_unresolved_roles_negation_and_other_objects(question, operation, line):
    result = interpret(line, [Target(3, question, operation, True)], selected=3)
    assert result.decision != "SUGGEST" and result.issue is None and not result.selections


def test_no_inheritance_across_issues_and_distinct_negative_clauses():
    assert (
        interpret("Rồi", [Target(0, "Q11", "AUTH", True), Target(2, "Q07")]).decision != "SUGGEST"
    )
    both = [Target(0, "Q15", None, True), Target(2, "Q14")]
    line = "Họ chỉ bảo bật chia sẻ, không bắt cài"
    assert interpret(line, both).decision == "CHOOSE"
    assert interpret(line, both, selected=2).selections == ("NO",)
    assert interpret(line, both, selected=0).selections == ("YES",)
    assert (
        interpret("Họ không yêu cầu tôi chia sẻ màn hình", [Target(0, "Q15")]).reading.polarity
        == "NEG"
    )
    assert (
        interpret("Họ yêu cầu tôi chia sẻ màn hình", [Target(0, "Q15")]).reading.polarity == "POS"
    )
