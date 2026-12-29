"""New, offline language and source boundaries. No AI traffic or old test cases."""

from dataclasses import replace

import pytest

from .evidence007 import binding, gate, screen, study
from .provider import decode
from .test_evidence007 import projected_item, view


def case(probe, stage="before"):
    item = projected_item(probe, "screen", stage, subject="tháp chuông")
    titles = {
        "origin": "người gửi lời mời chiếu tháp chuông",
        "recipient": ("người đã theo dõi" if stage == "done" else "người sẽ xem")
        + " bài tháp chuông",
        "history": ("giờ kết thúc buổi chiếu" if stage == "done" else "giờ đọc tin mời")
        + " tháp chuông",
    }

    def change(card):
        t = titles.get(card.aspect, card.title)
        return replace(
            card, title=t, lines=(f"Tra {t} tại bảng đá.", f"Bảng đá ghi {t}.")
        )

    return replace(item, pool=tuple(map(change, item.pool)))


def envelope(item):
    options = study.refs(item.pool[:5])
    body = decode(study.message(item, options))
    data = decode(body["contents"][0]["parts"][0]["text"].encode())
    assert data["question"] == item.row.probe
    assert body["generationConfig"]["responseJsonSchema"]["properties"]["ids"]["items"][
        "enum"
    ] == sorted(options)
    return {options[k].aspect: v for k, v in data["subjects"].items()}


def evaluate(item, *fields):
    cards = tuple(next(c for c in item.pool if c.aspect == f) for f in fields)
    sim = {c.topic: 0.89 - i * 0.013 for i, c in enumerate(item.pool)}
    prior, result = screen.paired(item, sim, cards)
    assert prior == binding.paired(item, sim, cards)[1]
    if result.topics:
        assert result.topics == tuple(c.topic for c in cards)
        assert len(gate.render(item, result, item.policy)) == len(cards)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, result, item.policy, {cards[0].family})
        with pytest.raises(ValueError, match="STALE"):
            gate.render(
                replace(item, row=replace(item.row, probe="Chuyện khác")),
                result,
                item.policy,
            )
    return result


@pytest.mark.parametrize(
    "people",
    [
        "Người đã xem",
        "người đã theo dõi",
        "các bạn đã coi",
        "những ai đã xem",
        "nguoi da xem",
        "khán giả",
        "những người vừa xem",
        "danh sách người đã tham dự",
    ],
)
@pytest.mark.parametrize("join", ["cùng", "với", "và", "lẫn"])
def test_audience_and_end_time_are_distinct_before_and_after_ranking(people, join):
    item = case(f"{people} {join} giờ kết thúc bài tháp chuông ghi ở mục nào?", "done")
    subjects = envelope(item)
    assert set(subjects) == {"recipient", "history"}
    assert "xem" in subjects["recipient"] and "kết thúc" in subjects["history"]
    assert evaluate(item, "history", "recipient").topics
    for fields in [
        (),
        ("recipient",),
        ("history",),
        ("origin", "history"),
        ("recipient", "history", "origin"),
    ]:
        assert not evaluate(item, *fields).topics


@pytest.mark.parametrize(
    ("who", "field", "stage"),
    [
        ("Ai nhắn mời chị chiếu cảnh nhà thờ", "origin", "before"),
        ("Bên gửi lời mời ngắm tháp", "origin", "preparing"),
        ("Nguoi moi trinh chieu", "origin", "before"),
        ("Những người sẽ xem buổi học", "recipient", "preparing"),
        ("Ai đã xem xong đoạn tháp", "recipient", "done"),
    ],
)
@pytest.mark.parametrize(
    "suffix",
    [
        "nhìn tên ở phần nào ạ?",
        "em tìm tên trong mục nào?",
        "xem tên ở chỗ nào hả chị?",
        "tra tên ở đâu vậy?",
        "nhin ten o dau a?",
        "đọc lại tên tại dòng nào?",
    ],
)
def test_actor_name_location_keeps_the_original_claim(who, field, stage, suffix):
    item = case(f"{who}, {suffix}", stage)
    assert evaluate(item, field).topics
    assert not evaluate(item, "origin" if field == "recipient" else "recipient").topics


@pytest.mark.parametrize(
    "suffix",
    [
        "nhìn tên ở phần nào và phí tham dự ở đâu?",
        "nhìn tên của người dẫn chương trình ở phần nào?",
        "xem tên ở đâu, tiện thể sửa tên giùm?",
        "đọc tên người ghi hình ở chỗ nào?",
        "nhìn tên ở phần nào rồi cho biết có thật không?",
        "xem tên ở đâu kèm ngày sinh?",
        "xem tên với thời gian vào phòng ở mục nào?",
        "nhìn tên ở phần nào và tắt chia sẻ ở đâu?",
        "nhìn tên và tên công ty ở trang nào?",
        "đổi tên ở phần nào?",
        "xem tên nhóm khác ở mục nào?",
        "nhìn tên ở phần nào, còn người xem thì sao?",
        "nhìn tên ở phần nào? Muốn biết thêm thu nhập.",
    ],
)
def test_a_new_subject_cannot_be_treated_as_a_name_tail(suffix):
    item = case("Người mời chiếu tháp chuông, " + suffix)
    assert not evaluate(item, "origin").topics


@pytest.mark.parametrize(
    ("stage", "probe", "fields"),
    [
        (
            "preparing",
            "Xem người đã xem cùng giờ kết thúc tháp chuông ở đâu?",
            ("recipient", "history"),
        ),
        ("before", "Xem giờ kết thúc buổi tháp đã chiếu ở đâu?", ("history",)),
        ("done", "Ai sẽ xem tháp chuông, tra tên ở đâu?", ("recipient",)),
        (
            "done",
            "Thời điểm mở tin mời và người đã xem tra ở đâu?",
            ("recipient", "history"),
        ),
        (
            "done",
            "Xem người đã theo dõi cùng giờ kết thúc với phí tham gia ở đâu?",
            ("recipient", "history"),
        ),
        (
            "done",
            "Người đã theo dõi cùng giờ kết thúc và quà của lớp nằm ở đâu?",
            ("recipient", "history"),
        ),
        ("done", "Giờ kết thúc cùng tên kỹ thuật viên ghi ở đâu?", ("history",)),
        ("done", "Xem người đã xem cùng tổng số phút chiếu ở đâu?", ("recipient",)),
        (
            "done",
            "Ai đã xem tháp chuông, xem tên ở đâu và gửi cho tôi?",
            ("recipient",),
        ),
        (
            "done",
            "Người đã xem tháp chuông, đừng nhìn tên ở mục nào nhé.",
            ("recipient",),
        ),
        (
            "before",
            "Ai mời mở bài tháp chuông, nhìn tên người sẽ xem ở phần nào?",
            ("origin",),
        ),
    ],
)
def test_incomplete_parties_time_or_unsupported_stage(stage, probe, fields):
    assert not evaluate(case(probe, stage), *fields).topics


@pytest.mark.parametrize(
    "state", ["revoked", "error", "empty", "no_card", "pause", "ambiguous"]
)
def test_no_recovery_from_non_lookup(state):
    item = case("Ai mời chiếu tháp, nhìn tên ở đâu?")
    item = replace(item, row=replace(item.row, state=state))
    assert not evaluate(item, "origin").topics
    with pytest.raises(ValueError):
        envelope(item)


def test_other_domains_keep_the_same_prompts_and_verdict():
    item = view("Ai mời đi ăn, nhìn tên ở phần nào ạ?")
    assert envelope(item) == {"origin": "nguồn hoặc người mời"}
    chosen = (item.pool[3],)
    scores = {c.topic: 0.81 for c in item.pool}
    prior, after = screen.paired(item, scores, chosen)
    assert prior == after == binding.paired(item, scores, chosen)[1]


def test_new_catalog_pin_selects_six_cards_without_using_labels():
    from .evidence007 import views

    item = case("Ai mời nói chuyện về tháp, nhìn tên ở đâu?")

    def catalog(ref):
        return tuple(
            views.Passage(**(vars(c) | {"view_id": ref, "topic": ref + c.topic}))
            for c in item.pool
        )

    x = catalog("view-a")
    y = catalog("view-b")
    rows = views.Question(**(vars(item.row) | {"view_id": "view-a"}))
    scoped = views.project(rows, y + x)
    assert set(scoped.pool) == set(x)
    packet = study.message(scoped, study.refs(scoped.pool[:5]))
    assert b"view-a" not in packet and b"view-b" not in packet
    assert all(c.topic.encode() not in packet for c in x + y)
    for bad in (x[:5], x + y[:1] + x[:1], x[:5] + (replace(x[0], topic="abc"),), y):
        with pytest.raises(ValueError):
            views.project(rows, bad)
    with pytest.raises(ValueError):
        views.project(item.row, x)
    with pytest.raises(ValueError):
        views.project(replace(rows, view_id=""), x)


def test_shared_profile_or_a_card_from_another_view_cannot_authorize_a_display():
    from .evidence007 import views

    item = case("Ai mời buổi học, nhìn tên ở trang nào?")
    row = views.Question(**(vars(item.row) | {"view_id": "first"}))
    kb = tuple(views.Passage(**(vars(c) | {"view_id": "first"})) for c in item.pool)
    wrong = tuple(replace(c, view_id="second") for c in kb)
    visible = views.project(row, kb)
    other = views.project(replace(row, view_id="second"), wrong)
    score = {c.topic: 0.8 for c in kb}
    assert not screen.paired(visible, score, (wrong[3],))[1].topics
    decision = screen.paired(visible, score, (visible.pool[3],))[1]
    assert decision.topics
    with pytest.raises(ValueError, match="STALE"):
        gate.render(other, decision, other.policy)


def test_scoped_request_cannot_reuse_a_changed_who_or_time_source():
    item = case("Ai đã xem cùng giờ kết thúc tra ở đâu?", "done")
    choices = (item.pool[0], item.pool[1])
    sim = {c.topic: 0.9 - i * 0.02 for i, c in enumerate(item.pool)}
    verdict = screen.paired(item, sim, choices)[1]
    assert verdict.topics
    for i in (0, 1):
        low = sim | {item.pool[i].topic: 0.2}
        assert not screen.paired(item, low, choices)[1].topics
        stale = list(item.pool)
        stale[i] = replace(stale[i], title="Đã thay tiêu đề")
        with pytest.raises(ValueError, match="STALE"):
            gate.render(replace(item, pool=tuple(stale)), verdict, item.policy)


@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
def test_prompt_is_bound_to_the_stage_and_never_reveals_private_scope(stage):
    q = (
        "Người đã xem cùng giờ kết thúc"
        if stage == "done"
        else "Người sẽ xem và giờ mở tin mời"
    )
    item = case(q + " coi ở đâu?", stage)
    subjects = envelope(item)
    assert set(subjects) == {"recipient", "history"}
    assert ("đã xem" in subjects["recipient"]) == (stage == "done")
    assert ("kết thúc" in subjects["history"]) == (stage == "done")
    assert evaluate(item, "recipient", "history").topics


@pytest.mark.parametrize(
    "probe",
    [
        "Người đã xem cùng giờ kết thúc, xem ở đâu?",
        "Bên gửi lời mời, nhìn tên ở trang nào?",
    ],
)
def test_no_extra_provider_turn_or_label_in_field_request(probe):
    item = case(probe, "done")
    req = study.message(item, study.refs(item.pool[:5]))
    assert item.row.ref.encode() not in req
    doc = decode(req)
    assert len(doc["contents"]) == 1
    assert set(decode(doc["contents"][0]["parts"][0]["text"].encode())) == {
        "operation",
        "question",
        "lexical_hints",
        "subjects",
        "sources",
    }
    assert not any(
        k in req for k in (b"labels", b"gold", b"cluster", b"kind", b"test_id")
    )
    assert doc["generationConfig"]["maxOutputTokens"] == 64


@pytest.mark.parametrize(
    "when",
    [
        "lúc ngừng chiếu",
        "mốc dừng chia sẻ",
        "thời điểm kết thúc",
        "giờ buổi chiếu kết thúc",
        "lúc kết thúc",
        "giờ kết thúc",
    ],
)
def test_time_and_audience_hints_for_event_synonyms(when):
    item = case(f"Người đã coi cùng {when} bài tháp nằm ở ô nào?", "done")
    assert set(envelope(item)) == {"history", "recipient"}
    assert evaluate(item, "recipient", "history").topics
    assert not evaluate(item, "history").topics


@pytest.mark.parametrize(
    "what",
    [
        "thời lượng phát",
        "số phút chiếu",
        "giờ bắt đầu",
        "giờ đọc thư mời",
        "người phụ trách ánh sáng",
        "giờ vào phòng",
    ],
)
def test_end_slot_cannot_support_duration_invitations_or_start(what):
    item = case(f"Người đã xem và {what} bài tháp nằm ở đâu?", "done")
    assert not evaluate(item, "recipient", "history").topics
    assert not evaluate(item, "recipient").topics
    assert not evaluate(item, "history").topics


@pytest.mark.parametrize(
    "probe",
    [
        "Người sẽ xem phim, nhìn tên tài khoản ở đâu?",
        "Người sẽ xem phim, tìm tên công ty ở đâu?",
        "Người sẽ xem phim, tra tên tài liệu ở chỗ nào?",
        "Người sẽ xem phim, nhìn tên người khác ở mục nào?",
        "Người sẽ xem phim, xem tên ở phần nào để gửi hộ?",
        "Ai sẽ xem phim, cho mình thêm tên người mời?",
    ],
)
def test_name_tail_rejects_a_changed_subject(probe):
    assert not evaluate(case(probe), "recipient").topics


@pytest.mark.parametrize(
    "q",
    [
        "Người đã xem cùng giờ kết thúc bài mỹ thuật, tra ở đâu?",
        "Khán giả cùng thời điểm kết thúc của bài mỹ thuật nằm ở mục nào?",
    ],
)
def test_truncated_shortlist_cannot_hide_an_explicit_subject(q):
    from .evidence007.views import project

    item = case(q, "done")
    # Confirm the scope itself remains the authority.
    assert project(item.row, item.pool).action == item.action == "VERIFY"
    for who in ("recipient", "history"):
        sim = {c.topic: 0.81 - (0.08 if c.aspect == who else 0) for c in item.pool}
        ranked = gate.order(item, sim)
        assert ranked[-1].aspect == who
        shortlist = gate.shortlist(item, ranked)
        assert {"recipient", "history"} <= {c.aspect for c in shortlist}


@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
@pytest.mark.parametrize(
    "event", ["giờ gửi tin mời", "giờ nhận thư mời", "giờ bắt đầu phát"]
)
def test_reading_and_stop_do_not_prove_a_different_time(stage, event):
    item = case(f"Em tra {event} bài tháp ở mục nào?", stage)
    assert not evaluate(item, "history").topics


@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
def test_unknown_time_source_never_inherits_an_event_from_the_stage(stage):
    event = "giờ kết thúc" if stage == "done" else "giờ mở tin mời"
    item = case(f"Em xem {event} bài tháp ở phần nào?", stage)
    assert evaluate(item, "history").topics
    altered = replace(
        item,
        pool=tuple(
            replace(
                c,
                title="Mốc giờ bài tháp",
                lines=("Có mốc giờ bài tháp.", "Mốc giờ bài tháp ở bảng đá."),
            )
            if c.aspect == "history"
            else c
            for c in item.pool
        ),
    )
    assert "history" not in envelope(altered)
    assert not evaluate(altered, "history").topics


def test_every_published_cohort_is_closed_to_new_reservations(tmp_path):
    from .evidence007 import engine, public

    assert public.SIZES.keys() <= study.PARENTS.keys()
    for key in public.SIZES:
        with pytest.raises(ValueError, match="CLOSED_COHORT"):
            study.manifest(key)
        # Moving the sealed plan cannot turn it into a fresh reservation.
        # The guard must run before a journal, policy or client is touched.
        copied = engine.Runner(tmp_path, {"run": "guard-" + key}, None, None, None)
        for step in ("EMB", "G3"):
            with pytest.raises(ValueError, match="CLOSED_COHORT"):
                copied.request("example", step, b"", io=None)
    assert not list(tmp_path.iterdir())


def test_sealed_directory_stays_readable_but_blocks_external_work(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(study, "HOME", tmp_path)
    monkeypatch.setattr(study, "ROOT", tmp_path)
    grants = []
    monkeypatch.setattr(study, "rights", lambda _, purpose: grants.append(purpose))
    for path in (tmp_path / "quartz", tmp_path / "separate"):
        path.mkdir()
        if path.name == "separate":
            (path / "closed.json").touch()
        for grant in ("index", "embed", "generate"):
            with pytest.raises(ValueError, match="CLOSED_COHORT"):
                study.permit(path, grant)
        study.permit(path, "local")
        study.permit(path, "display")
    assert grants == ["local", "display"] * 2
    (tmp_path / "STOP").touch()
    with pytest.raises(ValueError, match="DENIED"):
        study.permit(tmp_path, "local")
