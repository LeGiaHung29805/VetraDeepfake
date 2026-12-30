"""A word in a title cannot negate a request or grant a new operation."""

from dataclasses import replace

import pytest

from . import owner_reading
from .evidence007 import gate
from .test_screen_read_only import _subject

NAME = "giỏ đựng hoa vải dạ"


def decide(item, aspects, confidence=0.86):
    chosen = tuple(c for c in item.pool if c.aspect in aspects)
    scores = {c.topic: confidence if c in chosen else 0.61 for c in item.pool}
    previous, now = owner_reading.current(item, scores, chosen)
    assert previous == owner_reading.checked(item, scores, chosen)[1]
    if now.topics:
        assert now.topics == tuple(c.topic for c in chosen)
        assert len(gate.render(item, now, item.policy)) == len(chosen)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, now, item.policy, {chosen[0].family})
        with pytest.raises(ValueError, match="STALE"):
            gate.render(
                replace(item, row=replace(item.row, probe="Lịch khác")),
                now,
                item.policy,
            )
    return now


@pytest.mark.parametrize("title", [NAME, "hộp đựng cườm đá", "bao đựng lá đa"])
@pytest.mark.parametrize(
    "phrase,stage,aspects",
    [
        (
            "Nhóm nào mời con chia sẻ cách tạo {title}, xem tên ở đâu?",
            "preparing",
            ("origin",),
        ),
        ("Tìm cửa sổ được chọn cho bài {title} ở đâu?", "before", ("selection",)),
        (
            "Tra danh sách người sẽ xem và mức loa phần {title} ở đâu?",
            "before",
            ("recipient", "sound"),
        ),
        ("Giờ kết thúc buổi chiếu {title} ghi ở đâu?", "done", ("history",)),
    ],
)
def test_literal_container_names_keep_source_binding(title, phrase, stage, aspects):
    text = phrase.format(title=title)
    item = _subject(text, stage, title)
    assert gate.ambiguous(text, stage)
    reading = owner_reading.interpret(item, containers=True)
    assert reading is not None and reading.fields == set(aspects)
    assert decide(item, aspects).topics
    assert item.row.probe == text
    assert not decide(item, aspects, 0.01).topics
    assert not decide(item, ()).topics
    assert not decide(item, ("indicator",)).topics
    if len(aspects) == 2:
        assert not decide(item, aspects[:1]).topics
    assert not decide(
        replace(item, row=replace(item.row, state="revoked")), aspects
    ).topics


@pytest.mark.parametrize(
    "phrase",
    [
        "Đừng tìm cửa sổ được chọn cho bài {title} ở đâu cả.",
        "Đừng cho em xem mức loa phần {title} ở đâu nhé.",
        "Bạn sửa giờ kết thúc phần {title} ở đâu được?",
        "Vừa chuẩn bị, xem danh sách người đã xem bài {title} ở đâu?",
        "Ai mời cô tạo {title}, xem tên và địa chỉ nhà ở đâu?",
        "Tắt loa của bài {title} trước khi chiếu ở đâu?",
        "Muốn đổi cửa sổ đang chọn cho bài {title} thì vào đâu?",
        "Ai mời con chiếu cách tạo {title}, xem họ tên ở đâu để sửa?",
        "Đừng xem tên người mời chiếu bài {title}, tìm mức loa ở đâu?",
        "Tìm mức loa của bài {title} hay phần khác ở đâu?",
        "Tra mức loa phần khác hay của bài {title} ở đâu?",
        "Mức loa của bài {title}, còn mật khẩu phòng ở đâu?",
        "Xem mức loa của bài {title} tại đâu để tải tập tin?",
    ],
)
def test_title_reading_cannot_hide_an_operation_or_negation(phrase):
    item = _subject(phrase.format(title=NAME), "preparing", NAME)
    for aspects in (
        ("origin",),
        ("sound",),
        ("recipient",),
        ("selection",),
        ("history",),
    ):
        assert not decide(item, aspects).topics


@pytest.mark.parametrize("word", ["dung", "đừng", "dừng", "dưng"])
def test_unmarked_or_negative_word_is_not_a_container(word):
    changed = NAME.replace("đựng", word)
    for title in (NAME, changed):
        item = _subject(f"Tra mức loa phần {changed} ở đâu?", "before", title)
        assert not decide(item, ("sound",)).topics


def test_container_lexeme_must_be_inside_a_complete_attested_title():
    for other in ("đồ đựng hoa vải dạ", "giỏ đựng hoa vải", "giỏ đựng hoa vải dạkhác"):
        item = _subject(f"Cửa sổ được chọn cho phần {other} ở đâu?", "before", NAME)
        assert not decide(item, ("selection",)).topics
    item = _subject(f"Mức loa bài {NAME} ở đâu?", "before", NAME)
    item = replace(
        item,
        pool=tuple(
            c if c.aspect == "sound" else replace(c, title="Bài khác")
            for c in item.pool
        ),
    )
    assert not decide(item, ("sound",)).topics
