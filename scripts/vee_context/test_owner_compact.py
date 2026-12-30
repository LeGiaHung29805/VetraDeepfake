"""Pinned clock fields and a shorter instruction without shorter evidence."""

import json
from dataclasses import replace

import pytest

from . import owner_location as loc
from .evidence007 import gate, study
from .test_owner_location import subject


def clock_subject(text, stage="before", noun="sọt cỏ viền nâu"):
    item = subject(text, stage, noun)

    def label(c):
        if c.aspect != "history":
            return c
        event = "Giờ kết thúc buổi chiếu" if stage == "done" else "Giờ nhận lời mời xem"
        title = event + " " + noun
        return replace(
            c, title=title, lines=(f"{title} ở cột ngoài.", f"Cột ngoài ghi {title}.")
        )

    return replace(item, pool=tuple(label(c) for c in item.pool))


def check(item, fields, score=0.89):
    chosen = tuple(c for c in item.pool if c.aspect in fields)
    scores = {c.topic: score if c in chosen else 0.63 for c in item.pool}
    old, new = loc.observed(item, scores, chosen)
    assert old == loc.checked(item, scores, chosen)[1]
    if new.topics:
        assert new.topics == tuple(c.topic for c in chosen)
        assert len(gate.render(item, new, item.policy)) == len(fields)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, new, "other")
    return new


@pytest.mark.parametrize(
    "stage,text",
    [
        ("before", "Tra giờ nhận lời mời xem {title} tại vị trí nào nhỉ?"),
        ("preparing", "Anh tìm giờ nhận lời mời xem {title} ở mục nào?"),
        ("done", "Chú xem giờ kết thúc buổi chiếu {title} ở chỗ nào vậy?"),
    ],
)
@pytest.mark.parametrize("noun", ["tranh vẽ viền mực", "tô đựng sợi dạ"])
def test_one_attested_clock_field_requires_exact_event_and_scope(stage, text, noun):
    item = clock_subject(text, stage, noun)
    assert loc.time_location(item).fields == {"history"}
    assert check(item, ["history"]).topics
    for fields in ([], ["sound"], ["origin"], ["history", "indicator"]):
        assert not check(item, fields).topics
    assert not check(item, ["history"], score=0.01).topics
    stale = replace(item, row=replace(item.row, state="revoked"))
    assert not loc.time_location(stale) and not check(stale, ["history"]).topics
    without = replace(item, pool=tuple(c for c in item.pool if c.aspect != "history"))
    assert not loc.time_location(without)


@pytest.mark.parametrize(
    "text",
    [
        "Tôi tra giờ nhận lời mời xem {title} ở đâu để sửa giờ?",
        "Tra giờ nhận lời mời xem {title}, xem phí ở đâu?",
        "Tra giờ nhận lời mời xem {title} và tên người mời ở đâu?",
        "Đừng tra giờ nhận lời mời xem {title} ở đâu cả.",
        "Tìm giờ kết thúc buổi chiếu {title} ở mục nào?",
        "Tôi tra giờ đọc lời mời xem {title} ở đâu?",
        "Tra giờ nhận lời mời xem sổ khác ở mục nào?",
    ],
)
def test_name_and_clock_cannot_hide_other_requirements(text):
    item = clock_subject(text)
    assert not loc.time_location(item)
    assert not check(item, ["history"]).topics


def test_shorter_request_preserves_eligibility_all_options_and_generation_bounds():
    item = clock_subject("Tôi xem giờ nhận lời mời xem {title} ở đâu?")
    pool = study.refs(item.pool[:5])
    full = loc.message(item, pool)
    compact = loc.compact_message(item, pool)
    assert len(compact) + 1000 < len(full) and len(loc._SCREEN.encode()) < 720
    after = json.loads(compact)
    assert after["generationConfig"] == json.loads(full)["generationConfig"]
    parts = json.loads(after["contents"][0]["parts"][0]["text"])
    assert parts["question"] == item.row.probe
    assert parts["sources"] == [{"id": k, "title": c.title} for k, c in pool.items()]
    assert all(pool[k].aspect == "history" for k in parts["lexical_hints"])
    assert "referee" not in parts and "gold" not in parts
    assert loc.compact_message(item, pool) == compact
    with pytest.raises(ValueError):
        loc.compact_message(replace(item, row=replace(item.row, state="revoked")), pool)
    alias = next(iter(pool))
    with pytest.raises(ValueError):
        loc.compact_message(
            item,
            dict(pool, **{alias: replace(pool[alias], title="Không thuộc bảng này")}),
        )


@pytest.mark.parametrize(
    "phrase,field",
    [
        ("Em tra giờ nhận lời mời xem bài giới thiệu trà ở đâu?", "history"),
        ("Tìm cửa sổ được chọn cho bài vẽ con mèo ở mục nào?", "selection"),
        ("Ai mời chị trình bày cách tạo mô hình giấy, xem tên ở đâu?", "origin"),
    ],
)
def test_explicit_subject_mismatch_cannot_use_another_cards_heading(phrase, field):
    item = clock_subject(phrase)
    assert loc.other_subject(item)
    assert not loc._compact_hints(item, study.refs(item.pool[:5]))
    assert not check(item, [field]).topics


def test_generic_clock_location_does_not_imply_another_activity():
    assert not loc.other_subject(clock_subject("Tra giờ nhận lời mời xem ở đâu?"))
    assert not loc.other_subject(clock_subject("Giờ nhận lời mời xem nằm ở ô nào?"))


@pytest.mark.parametrize("intro", ["bài", "phần", "phần chiếu", "phần trình chiếu"])
def test_synonymous_heading_cannot_change_the_title_or_stage(intro):
    probe = f"Bác tra cửa sổ được chọn cho {intro} mũ len dạ ở ô nào?"
    item = clock_subject(probe, noun="mũ len dạ")
    assert not loc.other_subject(item)
    assert check(item, ["selection"]).topics
    assert loc.other_subject(clock_subject(probe, noun="mũ len nâu"))
    assert loc.other_subject(clock_subject(probe, stage="done", noun="mũ len dạ"))
