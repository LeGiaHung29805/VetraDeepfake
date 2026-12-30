"""Match the full signed title before parsing a trailing Vietnamese locator."""

from dataclasses import replace

import pytest

from .evidence007 import gate
from .test_owner_reopening import _select
from .test_owner_timeline import example, wire


@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
@pytest.mark.parametrize("field", ["selection", "history", "recipient"])
@pytest.mark.parametrize("suffix", ["tra ở đâu nhỉ?", "nằm chỗ nào?"])
def test_locating_a_field_preserves_only_the_selected_evidence(stage, field, suffix):
    card = next(c for c in example("Tên", stage).pool if c.aspect == field)
    text = f"{card.title} {suffix}"
    item = example(text, stage)
    other = "history" if field == "selection" else "selection"
    before, after = _select(item, field)
    assert before.reason == "UNBOUND_ASPECT"
    assert after.topics == (card.topic,)
    assert gate.render(item, after, item.policy)[0]["text"] == card.lines[0]
    # Keep the original wire format. A hint is neither required nor sufficient.
    assert wire(item) == (([field], 1) if suffix.startswith("tra") else ([], 3))
    for choices in ((), (other,), (field, other)):
        assert not _select(item, *choices)[1].topics
    assert not _select(item, field, strength=0.01)[1].topics
    with pytest.raises(ValueError, match="STALE"):
        gate.render(item, after, item.policy, {card.family})
    with pytest.raises(ValueError, match="STALE"):
        gate.render(example(text + " Và tên khác?", stage), after, item.policy)


@pytest.mark.parametrize(
    ("field", "text"),
    [
        ("selection", "Cửa sổ đã chiếu bài khác tra ở đâu?"),
        ("selection", "Cửa sổ được chọn cho bài {title} tra ở đâu?"),
        ("selection", "Cửa sổ đã chiếu bài {title} nằm chỗ nào để mở lại?"),
        ("selection", "Cửa sổ đã chiếu bài {title} và mức loa tra ở đâu?"),
        ("history", "Giờ kết thúc buổi chiếu {title} khác nằm chỗ nào?"),
        ("history", "Giờ nhận lời mời xem {title} tra ở đâu?"),
        ("history", "Giờ kết thúc buổi chiếu {title} và ngày sinh tra ở đâu?"),
        ("recipient", "Những người đã xem buổi chiếu {title} khác nằm chỗ nào?"),
    ],
)
def test_location_suffix_cannot_repair_a_wrong_subject_or_a_second_request(field, text):
    assert not _select(example(text), field)[1].topics


@pytest.mark.parametrize("field", ["history", "selection"])
def test_selection_checks_the_whole_live_source(field):
    card = next(c for c in example("Tên").pool if c.aspect == field)
    item = example(f"{card.title} tìm ở đâu?")
    assert _select(item, field)[1].topics == (card.topic,)
    changed = tuple(
        replace(c, lines=("Nội dung đã đổi.",)) if c.aspect == field else c
        for c in item.pool
    )
    assert not _select(replace(item, pool=changed), field)[1].topics
    stale = replace(item, row=replace(item.row, state="revoked"))
    assert not _select(stale, field)[1].topics


@pytest.mark.parametrize("stage", ["before", "preparing"])
@pytest.mark.parametrize("field", ["selection", "history", "recipient", "sound"])
def test_exact_title_does_not_change_stage(stage, field):
    card = next(c for c in example("Tên", stage).pool if c.aspect == field)
    assert card.title.endswith(" dạ")
    item = example(f"{card.title} xem ở chỗ nào?", stage)
    before, after = _select(item, field)
    assert before.reason == "WRONG_STAGE"
    assert after.topics == (card.topic,)
    assert gate.render(item, after, item.policy)[0]["text"] == card.lines[0]
    assert not _select(item, field, strength=0.02)[1].topics
    assert not _select(item)[1].topics
    assert not _select(item, field, "indicator")[1].topics
    assert not _select(item, "indicator")[1].topics
    with pytest.raises(ValueError, match="STALE"):
        gate.render(item, after, item.policy, {card.family})
    other = replace(item, row=replace(item.row, probe=card.title + " ở đâu?"))
    with pytest.raises(ValueError, match="STALE"):
        gate.render(other, after, item.policy)


@pytest.mark.parametrize(
    ("field", "text"),
    [
        ("recipient", "Những người đã xem buổi chiếu {title} xem ở chỗ nào?"),
        ("recipient", "Danh sách người sẽ xem {title} đã xem ở đâu?"),
        ("recipient", "Danh sách người sẽ xem búp sen đã xem ở đâu?"),
        ("recipient", "Danh sách người sẽ xem búp sen da xem ở đâu?"),
        ("selection", "Cửa sổ đã chiếu bài {title} xem ở đâu?"),
        ("selection", "Cửa sổ được chọn cho bài {title} xem ở đâu và ai đã xem?"),
        ("history", "Giờ kết thúc buổi chiếu {title} xem ở chỗ nào?"),
        ("sound", "Mức loa đã phát bài {title} xem ở đâu?"),
    ],
)
def test_real_stage_conflict_is_not_a_title_boundary(field, text):
    assert not _select(example(text, "before"), field)[1].topics


@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
@pytest.mark.parametrize("suffix", ["tra ở đâu?", "nằm chỗ nào?"])
def test_named_volume_needs_the_right_lesson_and_quote(stage, suffix):
    card = next(c for c in example("Tên", stage).pool if c.aspect == "sound")
    question = f"{card.title} {suffix}"
    item = example(question, stage)
    _, accepted = _select(item, "sound")
    assert accepted.topics == (card.topic,)
    assert gate.render(item, accepted, item.policy)[0]["text"] == card.lines[0]
    for name in ("búp sen dạ khác", "búp sen", "búp súng dạ", "bup sen da"):
        wrong = example(question.replace("búp sen dạ", name), stage)
        assert not _select(wrong, "sound")[1].topics
    bad = replace(card, lines=("Mức loa dành cho bài khác.",))
    altered = replace(item, pool=tuple(bad if c == card else c for c in item.pool))
    assert not _select(altered, "sound")[1].topics


@pytest.mark.parametrize("stage", ["before", "preparing"])
@pytest.mark.parametrize(
    "text",
    [
        "Muốn xem mức loa của bài {title} thì tìm ở đâu?",
        "Cháu tra âm lượng của bài {title} thì nhìn ở vị trí nào vậy?",
    ],
)
def test_named_volume_accepts_an_attested_alias_only_for_the_same_lesson(stage, text):
    item = example(text, stage)
    assert _select(item, "sound")[1].topics
    assert not _select(example(text.replace("{title}", "bài khác"), stage), "sound")[
        1
    ].topics


@pytest.mark.parametrize(
    ("stage", "phrase"),
    [
        ("done", "Mức loa phần {title} tra ở đâu?"),
        ("before", "Mức loa đã phát bài {title} nằm chỗ nào?"),
        ("preparing", "Âm lượng bài khác ở ô nào?"),
        ("done", "Mức loa đã phát bài {title} khác xem ở đâu?"),
    ],
)
def test_named_volume_refuses_a_different_stage_or_activity(stage, phrase):
    assert not _select(example(phrase, stage), "sound")[1].topics


@pytest.mark.parametrize(
    ("field", "text"),
    [
        ("sound", "Muc loa phan bai khac o dau?"),
        ("sound", "Muc loa phan bup sen da o dau?"),
        ("selection", "Cua so duoc chon cho bai khac tra o dau?"),
        ("history", "Gio nhan loi moi xem bai khac tim o dau?"),
        ("recipient", "Danh sach nguoi se xem bai khac nam cho nao?"),
    ],
)
def test_unmarked_named_lookups_cannot_prove_a_lesson_title(field, text):
    assert not _select(example(text, "before"), field)[1].topics


@pytest.mark.parametrize(
    "text",
    [
        "Mức loa phần nào?",
        "Mức loa ở phần nào?",
        "Muc loa phan nao?",
        "Muc loa o phan nao?",
    ],
)
def test_generic_volume_position_does_not_require_a_lesson_title(text):
    before, after = _select(example(text, "before"), "sound")
    assert before.topics and before == after


def test_two_field_location_requires_both_matching_sources_in_either_order():
    for text in [
        "Mức loa phần {title} và danh sách người sẽ xem ở đâu?",
        "Danh sách người sẽ xem và mức loa phần {title} ở đâu?",
    ]:
        item = example(text, "before")
        before, after = _select(item, "sound", "recipient")
        assert len(before.topics) == 2 and before == after
        assert not _select(item, "sound")[1].topics
        assert not _select(item, "recipient")[1].topics
        other = example(text.replace("{title}", "bài khác"), "before")
        assert not _select(other, "sound", "recipient")[1].topics
