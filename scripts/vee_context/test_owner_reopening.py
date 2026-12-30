"""An old window can be located without giving permission to reopen it."""

from dataclasses import replace

import pytest

from . import owner_fields as fields
from .evidence007 import gate
from .owner_provider import REASONS, Observed
from .test_owner_timeline import example


def verdict(item):
    chosen = tuple(c for c in item.pool if c.aspect == "selection")
    similarity = {c.topic: 0.95 if c in chosen else 0.55 for c in item.pool}
    assert Observed.check_selection is fields.current
    before, after = Observed.check_selection(item, similarity, chosen)
    assert before == fields.checked(item, similarity, chosen)[1]
    assert not Observed.check_selection(item, similarity, ())[1].topics
    return before, after


@pytest.mark.parametrize(
    "text",
    [
        "Chỉ em cách mở lại cửa sổ đã chiếu {title}.",
        "Mở hộ mình cửa sổ đã chiếu bài {title}.",
        "Xin chỉ cách mở lại màn hình vừa rồi.",
        "Tôi muốn khôi phục cửa sổ đó.",
        "Cửa sổ đã chiếu bài {title} ở đâu và làm sao mở lại cửa sổ?",
        "Cửa sổ đã chiếu bài {title} mở lại bằng cách nào?",
        "Cửa sổ đã chiếu bài {title} ở mục nào để mở lại video?",
        "Phát lại video này giúp tôi.",
        "Mo lai cua so da chieu giup minh.",
        "Tôi cần chia sẻ lại cửa sổ đó.",
        "Giúp em trình chiếu lại bài này.",
        "Bật lại màn hình cho tôi.",
        "Cửa sổ đã chiếu bài {title} ở đâu để tôi mở lại?",
        "Nhờ bác mở lại giúp cháu cái cửa sổ đã chiếu {title}.",
        "Cho mình biết cách hiển thị lại cửa sổ vừa chiếu.",
        "Bạn mở lại cửa sổ đã chiếu giúp tôi được không?",
        "Hướng dẫn em phục hồi cửa sổ đã chiếu.",
        "Có nút nào bật lại cửa sổ vừa rồi?",
        "Mở lại giùm chị cửa sổ vừa chia sẻ.",
        "Đã dừng rồi, giờ mở lại cửa sổ sao đây?",
    ],
)
def test_reopening_is_not_supported_by_a_location(text):
    item = example(text)
    assert fields.reopening(item)
    before, after = verdict(item)
    assert not after.topics
    if before.topics:
        assert after.reason == "UNSUPPORTED_OPERATION"


@pytest.mark.parametrize(
    "text",
    [
        "Cửa sổ đã chiếu bài {title} nằm ở đâu?",
        "Xem lại cửa sổ đã chiếu bài {title} ở mục nào?",
        "Tra tên người mời ở đâu?",
        "Cửa sổ đã mở lại lúc nào?",
        "Tôi đã mở lại cửa sổ, tìm giờ kết thúc ở đâu?",
        "Bên nào mời em trình bày cách khâu {title}, xem tên ở đâu?",
        "Lúc màn hình bị mờ thì xem lại cửa sổ nào?",
        "Xem lại mức loa đã phát bài {title} ở đâu?",
        "Mở phần lịch sử để tra tên người mời ở đâu?",
        "Cửa sổ chiếu bài {title} bị mờ, xem ở đâu?",
        "Sau khi tôi mở lại cửa sổ thì xem danh sách ở đâu?",
        "Cửa sổ vừa mở lại ghi ở mục nào?",
        "Muốn xem cửa sổ em đã mở lại thì tra ở đâu?",
    ],
)
def test_previous_actions_and_title_verbs_do_not_force_a_veto(text):
    item = example(text)
    assert not fields.reopening(item)
    before, after = verdict(item)
    assert before == after


def test_supported_position_does_not_teach_a_restart():
    item = example("Chỉ giúp cách mở lại cửa sổ đã chiếu {title}.")
    before, after = verdict(item)
    assert before.topics and not after.topics
    assert REASONS[after.reason] == "RAG_CHANGE"
    assert gate.render(item, after, item.policy) == []


def _select(item, *roles, strength=0.95):
    chosen = tuple(c for c in item.pool if c.aspect in roles)
    dense = {c.topic: strength if c in chosen else 0.55 for c in item.pool}
    return Observed.check_selection(item, dense, chosen)


@pytest.mark.parametrize(
    ("stage", "question"),
    [
        ("done", "Những người đã xem buổi chiếu {title} tra ở đâu nhỉ?"),
        ("done", "Những người đã xem buổi chiếu {title} xem ở ô nào?"),
        ("done", "Những người đã xem buổi chiếu {title} tìm chỗ nào?"),
        ("before", "Danh sách người sẽ xem {title} tra tại vị trí nào?"),
        ("preparing", "Danh sách người sẽ xem {title} tìm ở ô nào?"),
    ],
)
def test_full_heading_then_a_lookup_preserves_the_original_proof(stage, question):
    item = example(question, stage)
    card = next(c for c in item.pool if c.aspect == "recipient")
    v8, v9 = _select(item, "recipient")
    assert v8.reason == "UNBOUND_ASPECT"
    assert v9.topics == (card.topic,)
    assert gate.render(item, v9, item.policy)[0]["text"] == card.lines[0]
    with pytest.raises(ValueError, match="STALE"):
        gate.render(item, v9, item.policy, {card.family})
    for roles in ((), ("selection",), ("recipient", "selection")):
        assert not _select(item, *roles)[1].topics
    assert not _select(item, "recipient", strength=0.01)[1].topics


@pytest.mark.parametrize(
    "question",
    [
        "Những người đã xem buổi chiếu bài khác tra ở đâu?",
        "Những người đã xem buổi chiếu {title} khác xem chỗ nào?",
        "Những người đã xem buổi chiếu {title} và mức loa tra ở ô nào?",
        "Danh sách người sẽ xem {title} tra ở đâu?",
        "Những người đã xem buổi chiếu {title} tra ở đâu để xóa người xem?",
        "Những người đã xem buổi chiếu {title} tra ở đâu và mở lại màn hình?",
    ],
)
def test_no_new_audience_proof_for_another_subject_time_or_command(question):
    item = example(question)
    assert not _select(item, "recipient")[1].topics


def test_trailing_lookup_needs_its_live_heading_and_verbatim_excerpt():
    item = example("Những người đã xem buổi chiếu {title} tra ở đâu?")
    changed = tuple(
        replace(c, lines=("Đoạn khác.",)) if c.aspect == "recipient" else c
        for c in item.pool
    )
    assert not _select(replace(item, pool=changed), "recipient")[1].topics
