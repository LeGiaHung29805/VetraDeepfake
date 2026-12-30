"""Phase and operation tests for the final read-only field gate."""

import json
from dataclasses import replace

import pytest

from . import owner_fields, owner_location
from .evidence007 import gate, study
from .test_owner_compact import clock_subject


def view(text, stage="preparing", noun="sổ tay viền dạ"):
    item = clock_subject(text, stage, noun)

    def label(card):
        if card.aspect == "origin":
            heading = "Người mời trình bày cách khâu " + noun
        elif card.aspect == "recipient":
            event = (
                "Những người đã xem buổi chiếu"
                if stage == "done"
                else "Danh sách người sẽ xem"
            )
            heading = event + " " + noun
        else:
            return card
        return replace(
            card,
            title=heading,
            lines=(heading + " tại thẻ Phụ.", "Ô bên cạnh ghi " + heading),
        )

    return replace(item, pool=tuple(map(label, item.pool)))


def check(item, names, strength=0.93):
    chosen = tuple(c for c in item.pool if c.aspect in names)
    scores = {c.topic: strength if c in chosen else 0.52 for c in item.pool}
    before, after = owner_fields.checked(item, scores, chosen)
    assert before == owner_location.attested(item, scores, chosen)[1]
    if after.topics:
        assert tuple(c.topic for c in chosen) == after.topics
        assert gate.render(item, after, item.policy)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, after, item.policy, {chosen[0].family})
    return after


@pytest.mark.parametrize("field", ["history", "recipient"])
@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
def test_full_field_on_verified_screen(field, stage):
    if field == "history":
        title = "giờ kết thúc buổi chiếu" if stage == "done" else "giờ nhận lời mời xem"
    else:
        title = (
            "những người đã xem buổi chiếu"
            if stage == "done"
            else "danh sách người sẽ xem"
        )
    item = view("Cháu xem " + title + " {title} ở mục nào?", stage)
    assert owner_fields.visible_field(item).fields == {field}
    assert check(item, [field]).topics
    for wrong in ([], [field, "origin"], ["indicator"]):
        assert not check(item, wrong).topics
    assert not check(item, [field], 0.04).topics
    options = study.refs([c for c in item.pool if c.aspect != "origin"])
    msg = json.loads(owner_fields.message(item, options))
    cfg = msg["generationConfig"]
    assert cfg["maxOutputTokens"] == owner_fields.OUTPUT_LIMIT == 64
    assert cfg["responseJsonSchema"]["properties"]["ids"]["items"]["enum"] == sorted(
        options
    )
    data = json.loads(msg["contents"][0]["parts"][0]["text"])
    assert data["question"] == item.row.probe
    assert {options[k].aspect for k in data["subjects"]} == {field}
    assert len(data["sources"]) == len(options) == 5
    assert data["sources"] == {k: c.title for k, c in options.items()}
    assert data["stage"] == owner_fields._STAGE[stage]
    assert set(data) == {"question", "sources", "stage", "subjects"}
    assert len(owner_fields.message(item, options)) < len(
        owner_location.lookup_message(item, options)
    )
    missing = study.refs([c for c in item.pool if c.aspect != field])
    assert owner_fields.hints(item, missing) == {}


@pytest.mark.parametrize(
    "text",
    [
        "Con muốn thay danh sách người sẽ xem {title}, chỉ cách nhé.",
        "Bổ sung thêm người xem {title} thế nào?",
        "Cập nhật danh sách khách xem {title} ra sao?",
        "Danh sách người sẽ xem {title} ở đâu và thay đổi thế nào?",
        "Đổi danh sách người sẽ xem {title} giúp cháu.",
        "Thay hộ cô danh sách người xem {title}.",
        "Tôi muốn thay tên người xem trong danh sách người sẽ xem {title}.",
        "Xem tên ở đâu và làm sao xóa người xem khỏi danh sách?",
    ],
)
def test_edit_is_not_a_location_even_if_a_source_is_selected(text):
    item = view(text)
    assert owner_fields.editing(item)
    assert not owner_fields.hints(item, study.refs(item.pool[:5]))
    assert not check(item, ["recipient"]).topics


def test_marked_perception_is_not_an_edit():
    assert not owner_fields.editing(view("Bác thấy danh sách người xem {title} ở đâu?"))


@pytest.mark.parametrize(
    "text",
    [
        "Xem giờ kết thúc buổi chiếu {title} tại đâu?",
        "Những người đã xem buổi chiếu {title} ở chỗ nào?",
        "Em xem danh sách người sẽ xem bài khác ở đâu?",
        "Xem danh sách người sẽ xem {title} và thông tin cá nhân tại mục nào?",
    ],
)
def test_no_binding_for_wrong_subject_phase_or_additional_requests(text):
    item = view(text)
    assert not owner_fields.visible_field(item)
    for field in ("history", "recipient"):
        assert not check(item, [field]).topics


@pytest.mark.parametrize("intro", ["bài", "phần"])
def test_audience_intro_does_not_change_a_verified_title(intro):
    item = view("Danh sách người sẽ xem " + intro + " {title} nằm tại ô nào?")
    assert owner_fields.visible_field(item).fields == {"recipient"}
    assert check(item, ["recipient"]).topics


def test_coordinated_request_is_not_a_single_title():
    item = view("Danh sách người sẽ xem và mức loa phần {title} nằm ở đâu?")
    assert owner_fields.visible_field(item) is None
    assert not owner_fields._unbound_audience(item, None)
    assert not check(item, ["recipient"]).topics


def test_incomplete_output_cannot_be_misread_as_a_late_selection():
    from scripts.vee_owner_audit import verify_order

    case = {"reason": "UNAVAILABLE", "status": "FALLBACK", "sources": []}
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
        "RAG_MALFORMED",
        "RAG_PROVIDER",
        "RAG_FALLBACK",
    ]
    steps = [
        {"reason": r, "context": {"rag": {"phase": p, "sources": 0}}}
        for p, r in zip(phases, reasons, strict=True)
    ]
    verify_order(case, steps)
    steps[-3]["reason"] = "RAG_LATE"
    with pytest.raises(ValueError, match="UNVERIFIED_FAILURE"):
        verify_order(case, steps)
