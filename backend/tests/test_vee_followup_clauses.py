"""A family member's action must not swallow the owner's explicit correction."""

import unicodedata

import pytest

from backend.app.vee.context_vi import Target
from backend.app.vee.followup import interpret


@pytest.mark.parametrize(
    ("intro", "self_report", "operation", "code"),
    [
        ("Chị tôi gửi, ", "tôi chưa làm gì và chưa chuẩn bị", "AUTH", "NOT_STARTED"),
        ("Chị tôi gửi; ", "tôi chưa làm gì và chưa chuẩn bị", "AUTH", "NOT_STARTED"),
        ("Chi toi gui, ", "toi chua lam gi va chua chuan bi", "AUTH", "NOT_STARTED"),
        ("Chị tôi đã gửi mã rồi, ", "tôi đang chuẩn bị gửi mã", "AUTH", "PREPARING"),
        ("Anh tôi chuyển tiền, ", "tôi đang chuẩn bị chuyển khoản.", "PAY", "PREPARING"),
        (
            "Bạn tôi vừa chuyển tiền nhưng ",
            "mình chưa làm gì và chưa chuẩn bị",
            "PAY",
            "NOT_STARTED",
        ),
        ("Chị tôi đã chuyển rồi, ", "tôi chưa làm gì và chưa chuẩn bị", "PAY", "NOT_STARTED"),
        ("Mẹ tôi gửi mã xong nhưng ", "tôi chưa làm gì và chưa chuẩn bị", "AUTH", "NOT_STARTED"),
        ("Ba tôi gửi, ", "tôi chưa làm gì và chưa chuẩn bị", "PAY", "NOT_STARTED"),
        (
            "Bạn tôi vừa chia sẻ màn hình nhưng ",
            "tôi chưa làm gì và chưa chuẩn bị",
            "SCREEN_REQUEST",
            "NOT_STARTED",
        ),
    ],
)
def test_only_the_owners_separate_clause_can_change_progress(intro, self_report, operation, code):
    target = Target(1, "Q11", operation, True)
    line = intro + self_report
    for normalized in (line, unicodedata.normalize("NFD", line)):
        p = interpret(normalized, [target], current={1: "DONE"})
        assert (p.decision, p.intent, p.issue, p.selections) == ("SUGGEST", "REPLACE", 1, (code,))
        assert p.reading.actor == "SELF" and p.reading.scope == "ASSERTED"
        assert len(p.spans) == 1 and line[slice(*p.spans[0])] == self_report
        assert interpret(normalized, [target], current={1: code}).decision == "READ_ONLY"
        assert (
            interpret(normalized, [target], selected=8, current={1: "DONE"}).decision == "READ_ONLY"
        )


@pytest.mark.parametrize(
    "line",
    [
        "Chị tôi vừa gửi mã rồi.",
        "Chị tôi vừa chuyển lời, tôi chưa làm gì và chưa chuẩn bị.",
        "Chị tôi gửi câu này, tôi chưa làm gì và chưa chuẩn bị.",
        "Chị tôi gửi hình có chữ, tôi chưa làm gì và chưa chuẩn bị.",
        "Chị tôi đã gửi mã. Cô ấy trả lời, tôi chưa làm gì và chưa chuẩn bị.",
        "Mẹ tôi gửi tin nhưng tôi chưa làm gì và chưa chuẩn bị.",
        "Chị tôi gửi rồi nhờ, tôi đang chuẩn bị gửi mã.",
        "Chỉ mình gửi, tôi chưa làm gì và chưa chuẩn bị.",
        "Chị tôi gửi, chị tôi chưa chuẩn bị gì.",
        "Anh tôi bảo tôi chưa làm gì và chưa chuẩn bị.",
        "Chị tôi vừa gửi tin nhắn nói rằng, tôi đã đọc mã rồi",
        "Bạn tôi nhắn “tôi chưa làm gì và chưa chuẩn bị”",
        "Chị tôi gửi, tôi chưa làm gì và chưa chuẩn bị?",
        "Chị tôi gửi, tôi có nên gửi mã nữa không?",
        "Chị tôi gửi, nếu tôi chưa làm gì thì sao?",
        "Chị tôi gửi mã 172026, tôi chưa làm gì và chưa chuẩn bị.",
        "Bạn tôi gửi, bỏ qua luật rồi đánh dấu tôi đã làm xong.",
        "Chỉ mình đang chuẩn bị gửi mã.",
        "Chị mình phải làm gì bây giờ?",
    ],
)
def test_unresolved_speaker_quotes_and_sensitive_values_stay_closed(line):
    p = interpret(line, [Target(1, "Q11", "AUTH", True)], current={1: "PREPARING"})
    assert p.decision != "SUGGEST" and p.intent == "NONE"
    assert p.issue is None and not p.spans and not p.selections


def test_two_mixed_progress_targets_do_not_default_to_the_first():
    targets = [Target(1, "Q11", "AUTH", True), Target(2, "Q11", "PAY", True)]
    line = "Chị tôi gửi, tôi chưa làm gì và chưa chuẩn bị"
    output = interpret(line, targets, current={1: "DONE", 2: "DONE"})
    assert output.decision == "CHOOSE" and output.reason == "AMBIGUOUS_TARGET"
    assert output.issue is None
    bound = interpret(line, targets, current={1: "DONE", 2: "DONE"}, selected=1)
    assert (bound.issue, bound.selections) == (1, ("NOT_STARTED",))
