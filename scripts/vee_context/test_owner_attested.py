"""The activity method comes from a verified heading, never the caller alone."""

import json
from dataclasses import replace

import pytest

from . import owner_fields
from . import owner_location as loc
from .evidence007 import gate, study
from .test_owner_location import subject


def lesson(text, method="thêu", stage="preparing"):
    item = subject(text, stage, name="vỏ gối in lá đa")

    def adapt(card):
        if card.aspect != "origin":
            return card
        return replace(
            card,
            title=card.title.replace("cách tạo", "cách " + method),
            lines=tuple(
                line.replace("cách tạo", "cách " + method) for line in card.lines
            ),
        )

    return replace(item, pool=tuple(map(adapt, item.pool)))


def check(item, fields, strong=True):
    selected = tuple(card for card in item.pool if card.aspect in fields)
    scores = {
        c.topic: (0.91 if strong else 0.03) if c in selected else 0.52
        for c in item.pool
    }
    before, after = loc.attested(item, scores, selected)
    assert before == loc.verified(item, scores, selected)[1]
    if after.topics:
        assert tuple(c.topic for c in selected) == after.topics
        assert gate.render(item, after, item.policy)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, after, item.policy, {selected[0].family})
    return after


@pytest.mark.parametrize("verb", ["thêu", "đan", "may", "trang trí", "ghép"])
@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
def test_inviter_is_one_origin_with_an_attested_method(verb, stage):
    item = lesson(
        "Người nào mời em chia sẻ cách " + verb + " {title}, xem họ tên ở ô nào?",
        verb,
        stage,
    )
    assert loc.craft_reading(item).fields == {"origin"}
    assert check(item, ["origin"]).topics
    assert not check(item, ["origin"], False).topics
    for selected in ([], ["recipient"], ["origin", "history"]):
        assert not check(item, selected).topics
    options = study.refs(item.pool[:5])
    chosen = study.refs([c for c in item.pool if c.aspect != "sound"])
    request = json.loads(owner_fields.message(item, chosen))
    ids = request["generationConfig"]["responseJsonSchema"]["properties"]["ids"]
    assert ids["maxItems"] == 1 and ids.get("minItems", 0) == 0
    assert ids["items"]["enum"] == sorted(chosen)
    content = json.loads(request["contents"][0]["parts"][0]["text"])
    assert content["question"] == item.row.probe
    assert content["sources"] == {k: c.title for k, c in chosen.items()}
    omitted = study.refs([c for c in item.pool if c.aspect != "origin"])
    assert not owner_fields._single_inviter(item, omitted)
    assert not check(item, ["origin", "recipient"]).topics
    body = json.loads(loc.lookup_message(item, options))
    contents = json.loads(body["contents"][0]["parts"][0]["text"])
    assert contents["question"] == item.row.probe
    assert all(options[k].aspect == "origin" for k in contents["subjects"])
    assert {r["title"] for r in contents["sources"]} == {
        c.title for c in options.values()
    }


@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
def test_same_window_state_and_heading_are_required(stage):
    state = "đã chiếu" if stage == "done" else "được chọn cho"
    item = lesson("Em xem cửa sổ " + state + " bài {title} tại mục nào?", stage=stage)
    assert loc.craft_reading(item).fields == {"selection"}
    assert check(item, ["selection"]).topics
    assert not check(item, []).topics
    options = study.refs([c for c in item.pool if c.aspect != "origin"])
    hints = loc._bound_hints(item, options)
    assert len(hints) == 1 and options[next(iter(hints))].aspect == "selection"
    no_evidence = replace(
        item,
        pool=tuple(
            replace(c, lines=("Câu khác.",)) if c.aspect == "origin" else c
            for c in item.pool
        ),
    )
    assert not loc.craft_reading(no_evidence)
    assert not loc.craft_reading(replace(item, row=replace(item.row, state="revoked")))


@pytest.mark.parametrize(
    "text",
    [
        "Ai mời em chia sẻ cách lắp ráp {title}, xem tên ở đâu?",
        "Ai mời em chia sẻ cách thêu vỏ gối in lá tre, xem tên ở đâu?",
        "Ai mời em chia sẻ cách thêu {title}, xem tên ở đâu và họ sống ở đâu?",
        "Ai mời em chia sẻ cách thêu {title}, xem tên ở đâu rồi thay đổi mức loa?",
        "Chỉ em cách thêu {title} từ đầu đến cuối.",
        "Tìm cửa sổ đã chiếu bài {title} ở đâu?",
        "Em muốn đổi cửa sổ được chọn cho bài {title} thì vào đâu?",
        "Em xem cửa sổ được chọn cho bài {title} ở đâu và làm sao ghi hình?",
    ],
)
def test_mismatch_or_instructions_cannot_use_the_location_reading(text):
    item = lesson(text)
    assert not loc.craft_reading(item)
    options = study.refs([c for c in item.pool if c.aspect != "sound"])
    cfg = json.loads(owner_fields.message(item, options))["generationConfig"]
    assert cfg["responseJsonSchema"]["properties"]["ids"]["maxItems"] == 3
    for fields in (["selection"], ["origin"]):
        assert not check(item, fields).topics


def test_fallback_trace_needs_a_provider_failure_and_zero_sources():
    from scripts.vee_owner_audit import verify_order

    case = {"status": "FALLBACK", "reason": "UNAVAILABLE", "sources": []}
    phases = [
        "GATE",
        "EMBED",
        "EMBED",
        "EMBED",
        "DENSE",
        "SELECT",
        "SELECT",
        "SELECT",
        "EVIDENCE",
        "RESPONSE",
    ]
    reasons = [
        "RAG_ALLOWED",
        "RESERVED",
        "DISPATCHED",
        "RECORDED",
        "RAG_RETRIEVED",
        "RESERVED",
        "DISPATCHED",
        "RAG_PROVIDER",
        "RAG_PROVIDER",
        "RAG_FALLBACK",
    ]
    steps = [
        {"reason": r, "context": {"rag": {"phase": p, "sources": 0}}}
        for p, r in zip(phases, reasons, strict=True)
    ]
    verify_order(case, steps)
    with pytest.raises(ValueError, match="UNVERIFIED_FAILURE"):
        verify_order({**case, "sources": ["bad"]}, steps)
    steps[-3]["reason"] = "RECORDED"
    with pytest.raises(ValueError, match="UNVERIFIED_FAILURE"):
        verify_order(case, steps)
