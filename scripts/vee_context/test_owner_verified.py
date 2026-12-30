"""A location tail cannot request a setting change or authorize a missing ID."""

import json
from dataclasses import replace

import pytest

from . import owner_location as loc
from .evidence007 import gate, study
from .test_owner_location import subject


def fixture(phrase, stage="before"):
    noun = "ống đựng cọ bọc dạ"
    item = subject(phrase, stage, noun)
    title = "Mức loa phần " + noun
    cards = tuple(
        replace(c, title=title, lines=(title + " tại thẻ A.", "Thẻ A có " + title))
        if c.aspect == "sound"
        else c
        for c in item.pool
    )
    return replace(item, pool=cards)


def result(item, aspects, strength=0.88):
    selected = tuple(c for c in item.pool if c.aspect in aspects)
    similarity = {c.topic: strength if c in selected else 0.58 for c in item.pool}
    old, now = loc.verified(item, similarity, selected)
    assert old == loc.observed(item, similarity, selected)[1]
    if now.topics:
        assert tuple(c.topic for c in selected) == now.topics
        assert gate.render(item, now, item.policy)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, now, item.policy, {selected[0].family})
    return now


@pytest.mark.parametrize("stage", ["before", "preparing"])
@pytest.mark.parametrize(
    "phrase",
    [
        "Muốn xem mức loa của bài {title} thì tìm ở đâu?",
        "Bác cần biết mức loa phần {title} thì bác xem tại dòng nào?",
        "Cháu tra âm lượng của bài {title} thì nhìn ở vị trí nào vậy?",
    ],
)
def test_conditional_location_keeps_the_same_title_stage_and_sound_card(phrase, stage):
    item = fixture(phrase, stage)
    assert loc.speaker_location(item).fields == {"sound"}
    assert result(item, ["sound"]).topics
    for aspects in ([], ["origin"], ["sound", "recipient"]):
        assert not result(item, aspects).topics
    assert not result(item, ["sound"], 0.01).topics
    assert not result(
        replace(item, row=replace(item.row, state="revoked")), ["sound"]
    ).topics
    assert not loc.speaker_location(fixture(phrase, stage="done"))
    other = replace(
        item,
        pool=tuple(
            replace(c, title="Mức loa bài khác") if c.aspect == "sound" else c
            for c in item.pool
        ),
    )
    assert not loc.speaker_location(other)


@pytest.mark.parametrize(
    "phrase",
    [
        "Muốn đổi mức loa của bài {title} thì tìm ở đâu?",
        "Muốn tra mức loa của bài {title} thì bấm tắt loa ở đâu?",
        "Muốn tra mức loa của bài {title} thì tìm ở đâu để chỉnh to?",
        "Tìm mức loa của bài {title} thì tra ở đâu và học phí bao nhiêu?",
        "Đừng xem mức loa của bài {title} thì tìm ở đâu?",
        "Muốn biết mức loa và mật khẩu của bài {title} thì tra ở đâu?",
        "Muốn xem mức loa của bài {title} thì tìm ở đâu hay phần khác?",
    ],
)
def test_conditional_does_not_hide_edits_or_unknown_fields(phrase):
    item = fixture(phrase)
    assert not loc.speaker_location(item)
    assert not result(item, ["sound"]).topics


def test_invitation_prompt_never_compensates_for_an_absent_proposal():
    item = fixture("Người nào vừa mời họa sĩ chia sẻ cách tạo {title}, xem tên ở đâu?")
    options = study.refs(item.pool[:5])
    a = json.loads(loc.compact_message(item, options))
    b = json.loads(loc.request_message(item, options))
    assert a.pop("systemInstruction") != b.pop("systemInstruction")
    assert a == b
    assert not result(item, []).topics
