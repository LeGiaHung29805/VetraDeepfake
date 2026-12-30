"""Original unit examples, separate from the sealed study and receipt stores."""

from dataclasses import replace

import pytest

from . import owner_reading
from .evidence007 import gate, screen_context, study
from .provider import decode
from .test_screen_read_only import _subject

TOPIC = "tranh thêu viền dạ"


def subject(text, stage="done"):
    item = _subject(text.format(title=TOPIC), stage, TOPIC)

    def label(c):
        if c.aspect == "indicator" and stage == "done":
            title = f"Biểu tượng dừng chiếu bài {TOPIC}"
            return replace(
                c, title=title, lines=(title + " trong ô trái.", title + " ở đầu cột.")
            )
        return c

    return replace(item, pool=tuple(label(c) for c in item.pool))


def inspect(item, fields, confidence=0.88):
    selected = tuple(c for c in item.pool if c.aspect in fields)
    scores = {c.topic: confidence if c in selected else 0.61 for c in item.pool}
    previous, current = owner_reading.checked(item, scores, selected)
    assert previous == screen_context.checked(item, scores, selected)[1]
    if current.topics:
        assert current.topics == tuple(c.topic for c in selected)
        assert len(gate.render(item, current, item.policy)) == len(selected)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, current, item.policy, {selected[0].family})
        with pytest.raises(ValueError, match="STALE"):
            gate.render(
                replace(item, row=replace(item.row, probe="Câu mới")),
                current,
                item.policy,
            )
    return current


@pytest.mark.parametrize(
    "stage,probe,fields",
    [
        (
            "before",
            "Bên nào vừa mời em nói về cách tạo {title}, xem họ tên ở dòng nào?",
            ("origin",),
        ),
        (
            "preparing",
            "Ai mời cô giới thiệu cách tạo {title}, coi tên ở mục nào?",
            ("origin",),
        ),
        (
            "done",
            "Nhóm nào đã mời chị thuyết trình cách tạo {title}, xem tên ở đâu?",
            ("origin",),
        ),
        (
            "done",
            "Giờ kết thúc và danh sách người đã xem bài {title} ở đâu?",
            ("recipient", "history"),
        ),
        ("done", "Giờ kết thúc buổi chiếu {title} ở đâu?", ("history",)),
        (
            "preparing",
            "Mức âm thanh phần {title}, anh tra ở mục nào trước lúc chiếu?",
            ("sound",),
        ),
        (
            "before",
            "Âm lượng của bài {title}, tôi coi ở đâu trước khi chia sẻ?",
            ("sound",),
        ),
        ("done", "Biểu tượng dừng chiếu bài {title} ở góc nào vậy?", ("indicator",)),
    ],
)
def test_activity_is_not_a_second_request(stage, probe, fields):
    item = subject(probe, stage)
    reading = owner_reading.interpret(item)
    assert reading and reading.fields == set(fields)
    assert inspect(item, fields).topics
    assert not inspect(item, fields, 0.09).topics
    assert not inspect(item, ()).topics
    assert not inspect(
        replace(item, row=replace(item.row, state="revoked")), fields
    ).topics
    options = study.refs(item.pool[:5])
    body = decode(owner_reading.message(item, options))
    payload = decode(body["contents"][0]["parts"][0]["text"].encode())
    assert payload["question"] == item.row.probe
    assert {options[k].aspect for k in payload["subjects"]} == set(fields)
    assert all(options[x["id"]].title == x["title"] for x in payload["sources"])
    assert not inspect(item, (*fields, "selection")).topics
    assert not inspect(item, ("selection",)).topics


@pytest.mark.parametrize(
    "stage,probe",
    [
        (
            "before",
            "Ai mời bạn chia sẻ cách tạo {title}, xem tên ở đâu để gửi cho lớp?",
        ),
        (
            "before",
            "Ai mời anh chia sẻ cách tạo {title}, xem họ tên và quê quán ở đâu?",
        ),
        ("before", "Ai mời em chia sẻ cách làm {title}, xem tên ở đâu?"),
        ("preparing", "Ai mời chị chia sẻ cách tạo {title}, đã xem tên ở đâu?"),
        ("preparing", "Ai mời em chiếu cách tạo mẫu khác, xem tên ở đâu?"),
        ("done", "Âm lượng bài {title}, anh xem ở đâu trước khi chia sẻ?"),
        (
            "preparing",
            "Mức loa bài {title}, muốn tăng âm lượng trước lúc chiếu thì bấm đâu?",
        ),
        ("done", "Anh sửa giờ kết thúc của buổi chiếu {title} ở đâu?"),
        ("done", "Biểu tượng dừng chia sẻ {title} ở góc nào để tắt luôn?"),
        ("before", "Biểu tượng dừng chiếu bài {title} ở đâu?"),
        ("preparing", "Xem tên người đã xem xong bài {title} ở đâu?"),
        ("done", "Ai vừa mời con chia sẻ cách tạo {title}, xem tên, mật khẩu chỗ nào?"),
        (
            "before",
            "Ai mời em chia sẻ cách tạo {title}, xem tên ở đâu rồi chỉ em cách gửi tiền?",
        ),
        ("done", "Giờ kết thúc buổi chiếu {title} và số lần xem ở đâu?"),
    ],
)
def test_no_new_permission_when_stage_or_topic_is_unclear(stage, probe):
    item = subject(probe, stage)
    assert owner_reading.interpret(item) is None
    selected = tuple(c for c in item.pool if c.aspect == "origin")
    scores = {c.topic: 0.9 for c in item.pool}
    old, new = owner_reading.checked(item, scores, selected)
    assert old == new


def test_unrelated_or_stale_titles_do_not_authorize_a_reading():
    item = subject("Ai vừa mời bác nói về cách tạo {title}, xem tên ở đâu?")
    assert owner_reading.interpret(item)
    for problem in ("one", "line", "unaccented"):

        def change(c, problem=problem):
            if problem == "line":
                return replace(c, lines=("không còn tên.", "khác"))
            if problem == "one" and c.aspect != "origin":
                return replace(c, title="Lớp khác")
            return c

        revised = replace(item, pool=tuple(change(c) for c in item.pool))
        if problem == "unaccented":
            revised = replace(
                item,
                row=replace(
                    item.row, probe=item.row.probe.replace(TOPIC, "tranh theu vien da")
                ),
            )
        assert not owner_reading.interpret(revised)


def test_inviter_hint_does_not_fabricate_an_absent_option():
    item = subject("Ai mời bác trình bày cách tạo {title}, tra tên ở đâu?")
    options = study.refs([c for c in item.pool if c.aspect != "origin"])
    assert not owner_reading.hints(item, options)
    assert not inspect(item, ("origin", "history")).topics


def test_sensitive_question_is_rejected_before_matching():
    with pytest.raises(ValueError, match="UNSAFE_INPUT"):
        subject(
            "Ai mời anh chia sẻ cách tạo {title}, xem họ tên và số điện thoại ở đâu?",
            "before",
        )
