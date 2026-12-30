"""Read-only history: one explicit field or the wider, unmodified question."""

import json
from dataclasses import replace

import pytest

from . import owner_fields as fields
from .evidence007 import study
from .test_owner_fields import check, view

NOUN = "búp sen dạ"


def example(text, stage="done"):
    item = view(text, stage, noun=NOUN)
    title = ("Mức loa đã phát bài " if stage == "done" else "Mức loa phần ") + NOUN

    def adapt(c):
        if c.aspect != "sound":
            return c
        return replace(c, title=title, lines=(title + " ở thẻ Âm.", "Bảng Mây."))

    return replace(item, pool=tuple(map(adapt, item.pool)))


def wire(item, omit="indicator"):
    opts = study.refs([c for c in item.pool if c.aspect != omit])
    msg = json.loads(fields.lookup_message(item, opts))
    cfg = msg["generationConfig"]
    choices = cfg["responseJsonSchema"]["properties"]["ids"]
    assert sorted(choices["items"]["enum"]) == sorted(opts)
    assert choices.get("minItems", 0) == 0 and cfg["maxOutputTokens"] == 64
    state, question, *rows = msg["contents"][0]["parts"][0]["text"].splitlines()
    assert question == item.row.probe
    assert state == fields._TIMELINE[item.row.stage]
    assert [x.removeprefix("*") for x in rows] == [
        f"{k} {v.title}" for k, v in opts.items()
    ]
    selected = [opts[x.split()[0][1:]].aspect for x in rows if x.startswith("*")]
    return selected, choices["maxItems"]


@pytest.mark.parametrize(
    ("text", "aspect"),
    [
        ("Ai mời em trình bày cách khâu {title}, xem tên ở ô nào?", "origin"),
        ("Bác xem những người đã xem buổi chiếu {title} ở đâu?", "recipient"),
        ("Cửa sổ đã chiếu bài {title} ở mục nào vậy?", "selection"),
        ("Mức loa đã phát bài {title} tìm ở đâu?", "sound"),
        ("Giờ kết thúc buổi chiếu {title} tại mục nào?", "history"),
    ],
)
def test_history_hints_keep_all_options_including_no_choice(text, aspect):
    item = example(text)
    assert wire(item) == ([aspect], 1)
    assert wire(item, omit=aspect) == ([], 3)
    assert not check(item, []).topics
    assert not check(item, [aspect], 0.04).topics
    assert not check(item, ["indicator"]).topics
    assert check(item, [aspect]).topics


@pytest.mark.parametrize(
    "text",
    [
        "Danh sách người sẽ xem {title} ở đâu?",
        "Mức loa đã phát bài {title} và thời lượng ở đâu?",
        "Thay mức loa đã phát bài {title} ở đâu?",
        "Tôi muốn thêm người xem {title} ở đâu?",
        "Giờ nhận lời mời xem {title} ở đâu?",
        "Cửa sổ đã chiếu bài khác tìm ở đâu?",
        "Ai mời mình khâu {title}, xem tên và tuổi ở đâu?",
        "Tìm mức loa đã phát bài {title} ở đâu để tăng?",
        "Muc loa da phat bai bup sen da tim o dau?",
    ],
)
def test_partial_other_stage_or_command_never_gets_single_hint(text):
    assert wire(example(text)) == ([], 3)


@pytest.mark.parametrize("stage", ["before", "preparing"])
def test_done_is_not_projected_into_current_offer(stage):
    assert wire(example("Những người đã xem buổi chiếu {title} ở đâu?", stage)) == (
        [],
        3,
    )
    assert wire(example("Tìm mức loa phần {title} ở đâu?", stage)) == (["sound"], 1)


def test_heading_requires_live_excerpt_and_scope():
    item = example("Giờ kết thúc buổi chiếu {title} ở đâu?")
    changed = tuple(
        replace(c, lines=("Đoạn khác.",)) if c.aspect == "history" else c
        for c in item.pool
    )
    with pytest.raises(ValueError, match="UNSUPPORTED_TITLE"):
        wire(replace(item, pool=changed))
    for forged in ("*s4", "ghi\ns0", "nội dung\u2028"):
        with pytest.raises(ValueError, match="UNSAFE_LINE"):
            wire(replace(item, row=replace(item.row, probe=forged)))
    stale = replace(item, row=replace(item.row, state="revoked"))
    assert not fields._direct_heading(stale, study.refs(item.pool[:5]))
    with pytest.raises(ValueError):
        wire(stale)
