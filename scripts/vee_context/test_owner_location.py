"""Read-only field, complete request, live scope. All examples are unit fixtures."""

import unicodedata
from dataclasses import replace

import pytest

from . import owner_location as locate
from . import owner_reading
from .evidence007 import gate, study
from .test_screen_read_only import _subject

TITLE = "túi đựng vải dạ"


def subject(text, stage="before", name=TITLE):
    item = _subject(text.format(title=name), stage, name)

    def label(c):
        if c.aspect != "selection":
            return c
        title = (
            "Cửa sổ đã chiếu bài " if stage == "done" else "Cửa sổ được chọn cho bài "
        ) + name
        return replace(
            c, title=title, lines=(f"{title} ở ô nhỏ.", f"Tại ô nhỏ có {title}.")
        )

    return replace(item, pool=tuple(map(label, item.pool)))


def decision(item, *fields, strength=0.9):
    chosen = tuple(c for c in item.pool if c.aspect in fields)
    scores = {c.topic: strength if c in chosen else 0.5 for c in item.pool}
    previous, new = locate.checked(item, scores, chosen)
    assert previous == owner_reading.current(item, scores, chosen)[1]
    if new.topics:
        assert new.topics == tuple(c.topic for c in chosen)
        assert len(gate.render(item, new, item.policy)) == len(chosen)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, new, item.policy, {chosen[0].family})
        with pytest.raises(ValueError, match="STALE"):
            gate.render(
                replace(item, row=replace(item.row, probe="Câu khác")), new, item.policy
            )
    return new


@pytest.mark.parametrize("title", [TITLE, "kệ đựng bình đá", "kẹp đựng lá đa"])
@pytest.mark.parametrize(
    "text,stage,field",
    [
        (
            "Tôi cần tìm cửa sổ được chọn cho bài {title}, xem ở mục nào?",
            "before",
            "selection",
        ),
        (
            "Tra cửa sổ được chọn cho bài {title} ở dòng nào nhỉ?",
            "preparing",
            "selection",
        ),
        ("Xem cửa sổ đã chiếu bài {title} tại hàng nào?", "done", "selection"),
        (
            "Bên nào vừa mời chị chia sẻ cách tạo {title}, xem tên ở vị trí nào?",
            "before",
            "origin",
        ),
        (
            "Ai đã mời em trình bày cách tạo {title}, xem họ tên tại hàng nào vậy?",
            "done",
            "origin",
        ),
    ],
)
def test_locator_rechecks_scope_and_requires_the_same_opaque_id(
    title, text, stage, field
):
    item = subject(text, stage, title)
    assert locate.location(item).fields == {field}
    assert decision(item, field).topics
    assert decision(
        replace(
            item,
            row=replace(item.row, probe=unicodedata.normalize("NFD", item.row.probe)),
        ),
        field,
    ).topics
    assert not decision(item).topics
    assert not decision(item, field, "history").topics
    assert not decision(item, "sound").topics
    assert not decision(item, field, strength=0.01).topics
    assert not decision(
        replace(item, row=replace(item.row, state="revoked")), field
    ).topics


@pytest.mark.parametrize(
    "phrase",
    [
        "Hướng dẫn em đổi mức loa của phần {title} ngay nhé.",
        "Em giảm mức âm thanh của bài {title} ở đâu?",
        "Chỉnh lại âm lượng giúp bác nhé.",
        "Doi muc loa o dau vay?",
        "Tôi xem mức loa ở đâu, rồi tăng loa giúp tôi.",
        "Đổi giúp anh cửa sổ được chọn cho bài {title} ở ô nào?",
        "Tìm tên người mời ở vị trí nào để chuyển nguồn chiếu?",
        "Mức loa nhỏ đi một tí thì bấm đâu?",
        "Tiếng muốn tăng lên bấm chỗ nào?",
        "Giúp cháu chỉnh mức loa và xem danh sách người đã theo dõi ở đâu?",
        "Tôi muốn ẩn đèn báo của buổi chiếu.",
        "Thay đổi danh sách người xem ở phần nào?",
    ],
)
def test_locations_cannot_answer_mutations_even_beside_valid_lookups(phrase):
    item = subject(phrase, "done", "gấp giấy hoa")
    assert locate.changes_setting(item)
    assert not locate.hints(item, study.refs(item.pool[:5]))
    for f in ("origin", "selection", "recipient", "indicator", "sound"):
        assert not decision(item, f).topics


@pytest.mark.parametrize(
    "phrase",
    [
        "Ai mời em chia sẻ cách tạo {title}, xem tên ở vị trí nào và giờ kết thúc ở đâu?",
        "Ai mời em chia sẻ cách tạo {title}, xem tên ở vị trí nào để sửa?",
        "Cửa sổ được chọn cho bài {title}, xem ở mục nào hay bài khác?",
        "Đừng tra cửa sổ được chọn cho bài {title} ở dòng nào cả.",
        "Cửa sổ được chọn cho bài {title}, xem ở phần nào và học phí bao nhiêu?",
        "Cửa sổ đã chiếu bài {title}, xem ở vị trí nào?",
        "Chọn lại cửa sổ được chọn cho bài {title}, xem ở mục nào?",
        "Tôi cần tìm cửa sổ được chọn cho bài {title}, xem cả mật khẩu ở mục nào?",
    ],
)
def test_no_partial_recovery_or_wrong_stage(phrase):
    item = subject(phrase)
    assert not locate.location(item)
    for field in ("selection", "origin"):
        assert not decision(item, field).topics


def test_role_and_exact_title_must_be_attested_locally():
    item = subject("Tôi tra cửa sổ được chọn cho bài {title}, xem ở dòng nào?")
    assert locate.location(item)
    for changes in ({"title": "Bảng khác"}, {"lines": ("Một dòng không có tiêu đề.",)}):
        pool = tuple(
            replace(c, **changes) if c.aspect == "selection" else c for c in item.pool
        )
        assert not locate.location(replace(item, pool=pool))
    assert not locate.location(replace(item, row=replace(item.row, work="payment")))
    assert not locate.location(
        subject("Tôi tra cửa sổ được chọn cho bài lọ đựng đồ, xem ở dòng nào?")
    )


def test_viewers_are_not_a_request_to_change_the_sound():
    item = subject("Những người đã theo dõi bài {title} ở đâu?", "done")
    assert not locate.changes_setting(item)
    assert decision(item, "recipient").topics
    assert not locate.changes_setting(
        subject("Đội loa của lớp mời em đọc bài, xem tên ở đâu?")
    )
