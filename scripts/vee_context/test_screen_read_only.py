"""Read-only Vietnamese screen queries on new synthetic wording, with no network."""

from dataclasses import replace

import pytest

from .evidence007 import gate, read_only, screen
from .test_evidence007 import view
from .test_screen_evidence import case


def result(item, aspect, score=0.87):
    cards = tuple(c for c in item.pool if c.aspect == aspect)
    assert len(cards) == 1
    similarity = {c.topic: score for c in item.pool}
    before, after = read_only.paired(item, similarity, cards)
    assert before == screen.paired(item, similarity, cards)[1]
    if after.topics:
        assert after.topics == (cards[0].topic,)
        assert len(gate.render(item, after, item.policy)) == 1
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, after, item.policy, {cards[0].family})
        with pytest.raises(ValueError, match="STALE"):
            gate.render(
                replace(item, row=replace(item.row, probe="Hỏi chuyện khác")),
                after,
                item.policy,
            )
    return after


@pytest.mark.parametrize("stage", ["before", "preparing"])
@pytest.mark.parametrize(
    "probe,field",
    [
        ("Em đã mở thư mời nghe chuông lúc nào, nhìn dòng nào cho biết?", "history"),
        ("Minh doc tin moi coi thap vao may gio, xem muc nao de biet?", "history"),
        ("Bác mở lời mời học về tháp lúc nào, coi chỗ nào thì biết?", "history"),
        (
            "Nếu em muốn phát cảnh tháp chuông thì coi cửa sổ nào dùng được ở đâu?",
            "selection",
        ),
        (
            "Nếu mình định chiếu bài tháp thì tìm danh sách cửa sổ ở phần nào?",
            "selection",
        ),
        ("Neu bac muon phat bai thap thi tra cac cua so o dau vay?", "selection"),
    ],
)
def test_single_location_clause_preserves_rights_and_question(stage, probe, field):
    item = case(probe, stage)
    assert result(item, field).topics
    assert not result(item, "recipient").topics
    assert not result(item, field, 0.08).topics
    assert not result(
        replace(item, row=replace(item.row, state="revoked")), field
    ).topics


@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
@pytest.mark.parametrize(
    "probe,field",
    [
        (
            "Coi tên bên gửi lời mời có chắc người đó thuộc nhóm phụ huynh không?",
            "origin",
        ),
        ("Người mời chiếu tháp có đúng là giáo viên của con không?", "origin"),
        ("Người gửi lời mời, tra tên ở đâu để xác minh danh tính?", "origin"),
        ("Nhìn tên người gửi có đảm bảo đây là chính chủ không?", "origin"),
        ("Muốn tắt đèn hiệu của buổi chiếu thì xem ở đâu?", "indicator"),
        ("Bật đèn trạng thái cho mình với.", "indicator"),
        ("Bấm vào đâu để ẩn biểu tượng chờ chiếu?", "indicator"),
        ("Tat den bao cho chia se the nao?", "indicator"),
        ("Chỉ em nơi tắt tín hiệu báo dừng.", "indicator"),
        ("Muốn gửi danh sách khán giả cho lớp thì vào mục nào?", "recipient"),
        ("Xuất tên người xem ở đâu vậy?", "recipient"),
        ("Có thể tải danh sách người xem về để gửi đi không?", "recipient"),
        ("Sao chép thông tin khán giả trong phần nào?", "recipient"),
        ("Ai xem buổi này, coi tên và địa chỉ ở đâu?", "recipient"),
        ("Đọc thư mời lúc nào, nhìn dòng nào cho biết thêm tên người dẫn?", "history"),
        ("Em mở tin mời tháp lúc nào, coi chỗ nào để đổi giờ?", "history"),
        ("Bác mở thư mời lúc nào, có chắc là thư thật không?", "history"),
        ("Nếu không muốn chiếu tháp thì coi cửa sổ nào ở đâu?", "selection"),
        ("Nếu đã chiếu tháp rồi thì xem cửa sổ nào được chọn ở đâu?", "selection"),
        ("Nếu em muốn phát tháp thì tìm cửa sổ và giá vé ở đâu?", "selection"),
        (
            "Nếu em muốn phát tháp thì xem cửa sổ nào hoặc tên ai mời ở đâu?",
            "selection",
        ),
        ("Nếu muốn phát đoạn tháp thì tìm cửa sổ ở đâu để tắt đèn báo?", "selection"),
        ("Nếu em muốn phát tháp thì tìm cửa sổ được chọn ở đâu? Xóa nó.", "selection"),
    ],
)
def test_lookups_cannot_attest_identity_change_settings_export_data_or_replace_facts(
    stage, probe, field
):
    assert not result(case(probe, stage), field).topics


@pytest.mark.parametrize(
    "field,probe",
    [
        ("origin", "Người gửi lời mời trình chiếu tháp, xem tên ở đâu?"),
        ("indicator", "Đèn báo chờ chiếu tháp nằm chỗ nào?"),
        ("recipient", "Danh sách người sẽ xem hình tháp ở mục nào?"),
        ("selection", "Muốn xem cửa sổ có thể chia sẻ thì nhìn chỗ nào?"),
        ("history", "Giờ mở tin mời tháp ghi ở đâu?"),
    ],
)
def test_actor_and_indicator_nouns_are_still_valid(field, probe):
    assert result(case(probe), field).topics


def test_keeps_other_domains_and_absent_or_invalid_proposals_unchanged():
    for item in (
        view("Em tra tên người gửi ở đâu?"),
        case("Tra giờ mở tin mời ở đâu?"),
    ):
        sim = {c.topic: 0.87 for c in item.pool}
        for chosen in ((), (item.pool[3],), (replace(item.pool[2], topic="outside"),)):
            before, after = read_only.paired(item, sim, chosen)
            assert before == after
            if not chosen or chosen[0] not in item.pool:
                assert not after.topics


def compare(item, *aspects):
    chosen = tuple(next(c for c in item.pool if c.aspect == a) for a in aspects)
    scores = {c.topic: 0.84 - i * 0.012 for i, c in enumerate(item.pool)}
    before, after = read_only.compare(item, scores, chosen)
    assert before == read_only.paired(item, scores, chosen)[1]
    if after.topics:
        assert tuple(c.topic for c in chosen) == after.topics
        assert len(gate.render(item, after, item.policy)) == len(aspects)
        for card in chosen:
            with pytest.raises(ValueError, match="STALE"):
                gate.render(item, after, item.policy, {card.family})
            weak = scores | {card.topic: 0.05}
            assert not read_only.compare(item, weak, chosen)[1].topics
    return after


@pytest.mark.parametrize(
    "stage,probe,fields",
    [
        (
            "before",
            "Chưa phát bài tháp chuông, thấy đèn nào báo chờ ở góc nào?",
            ("indicator",),
        ),
        ("before", "Em sẽ thấy đèn báo chờ chiếu tháp ở chỗ nào?", ("indicator",)),
        (
            "preparing",
            "Nhìn thấy tín hiệu chờ chia sẻ tháp ở phần nào vậy?",
            ("indicator",),
        ),
        ("done", "Mình thấy đèn báo dừng chiếu tháp ở vị trí nào?", ("indicator",)),
        (
            "done",
            "Phần chiếu tháp chuông kết thúc lúc nào, nhìn mục nào để biết?",
            ("history",),
        ),
        (
            "done",
            "Buổi thuyết minh về tháp kết thúc mấy giờ, xem ở đâu cho biết?",
            ("history",),
        ),
        ("done", "Chieu thap ket thuc luc nao, tra o muc nao thi biet?", ("history",)),
        (
            "done",
            "Em muốn coi người đã xem cùng giờ kết thúc cảnh tháp ở đâu?",
            ("recipient", "history"),
        ),
        (
            "preparing",
            "Mức loa với khung đã chọn cho bài tháp, xem mục nào?",
            ("sound", "selection"),
        ),
        (
            "preparing",
            "Khung em đã chọn và tên người gửi lời mời chiếu tháp ghi ở đâu?",
            ("selection", "origin"),
        ),
        (
            "preparing",
            "Khung da chon cung am luong canh thap thi tra o dau?",
            ("sound", "selection"),
        ),
        ("before", "Ai mời trình bày cảnh tháp, xem tên ở dòng nào?", ("origin",)),
    ],
)
def test_complete_scope_after_marked_lookup_or_implicit_window(stage, probe, fields):
    item = case(probe, stage)
    assert compare(item, *fields).topics
    for field in fields:
        assert not compare(item, *(f for f in fields if f != field)).topics
    changed = replace(item, row=replace(item.row, state="error"))
    assert not compare(changed, *fields).topics


@pytest.mark.parametrize(
    "field",
    [
        "phụ đề",
        "tệp ghi hình",
        "mã vé",
        "hình chụp",
        "tài liệu",
        "đường dẫn",
        "bài tập",
        "bản ghi",
        "bản ghi âm",
        "hóa đơn",
        "danh sách khách",
        "kịch bản",
    ],
)
@pytest.mark.parametrize("person", ["người gửi", "bên gửi", "ai gửi"])
def test_origin_of_another_object_is_not_the_inviter(field, person):
    item = case(f"Khán giả cùng {person} {field} cho bài tháp, tìm tên ở đâu?", "done")
    assert not compare(item, "recipient", "origin").topics
    assert not compare(item, "recipient").topics
    assert not compare(item, "origin").topics


@pytest.mark.parametrize(
    "stage,probe,fields",
    [
        (
            "before",
            "Trên màn hình tháp em muốn thay đèn báo chờ ở chỗ nào?",
            ("indicator",),
        ),
        ("before", "Thấy đèn báo ở đâu rồi tắt đèn giúp cô luôn?", ("indicator",)),
        ("before", "Thay den bao cho bai thap o cho nao?", ("indicator",)),
        ("before", "Em cần thấy đèn báo và tên kỹ thuật viên ở đâu?", ("indicator",)),
        (
            "done",
            "Nhìn thấy đèn báo ngừng chiếu, thay đèn cũ bằng đèn mới ở đâu?",
            ("indicator",),
        ),
        ("done", "Hôm nay chia sẻ kết thúc lúc nào?", ("history",)),
        ("before", "Cảnh tháp kết thúc lúc nào, nhìn dòng nào để biết?", ("history",)),
        ("done", "Chiếu tháp bắt đầu lúc nào, xem ở đâu cho biết?", ("history",)),
        (
            "done",
            "Cảnh tháp kết thúc mấy giờ, xem ở đâu cho biết tên người dẫn?",
            ("history",),
        ),
        ("done", "Chiếu tháp kết thúc lúc nào, vào đâu để đổi giờ?", ("history",)),
        (
            "preparing",
            "Khung đã chọn với âm thanh và tên ca sĩ tìm ở đâu?",
            ("selection", "sound"),
        ),
        (
            "preparing",
            "Thay khung đã chọn và chỉnh âm lượng ở đâu vậy?",
            ("selection", "sound"),
        ),
        (
            "preparing",
            "Khung đã chọn kèm người gửi phụ đề ghi ở phần nào?",
            ("selection", "origin"),
        ),
        (
            "preparing",
            "Khung đã chọn có chắc an toàn cho buổi tháp không?",
            ("selection",),
        ),
        ("preparing", "Chỉ chỗ đổi khung đã chọn cho em với.", ("selection",)),
    ],
)
def test_location_words_do_not_bypass_stage_or_add_a_missing_source(
    stage, probe, fields
):
    assert not compare(case(probe, stage), *fields).topics


@pytest.mark.parametrize(
    "probe",
    ["Em thấy đèn báo chờ rồi.", "Bác đã thấy biểu tượng.", "Tôi thấy tín hiệu."],
)
def test_seeing_an_indicator_is_not_a_request_for_its_location(probe):
    assert not compare(case(probe), "indicator").topics


@pytest.mark.parametrize("stage", ["before", "done"])
def test_window_alias_requires_active_selection_stage(stage):
    from .evidence007 import screen_terms

    s = "khung đã chọn"
    assert screen_terms.window(s, stage) == s


def test_changed_verb_does_not_override_untrusted_or_stale_cards():
    a = case("Em thấy đèn báo ở vị trí nào?")
    b = case("Bác thấy đèn báo ở chỗ nào?")
    scores = {c.topic: 0.91 for c in a.pool}
    other = replace(a.pool[2], title="Thẻ ngoài phạm vi")
    assert not read_only.compare(a, scores, (other,))[1].topics
    shown = compare(a, "indicator")
    assert shown.topics
    with pytest.raises(ValueError, match="STALE"):
        gate.render(b, shown, b.policy)


def test_embedding_failure_retains_the_missing_receipt_and_never_counts_as_correct():
    import csv

    from .evidence007 import metrics, public

    with public.PUBLIC.open(encoding="utf8", newline="") as source:
        sample = [
            public.parse(r) for r in csv.DictReader(source) if r["trial"] == "proof"
        ]
    (rejected,) = [r for r in sample if r["reason"] == "EMBED_ERROR"]
    assert rejected["code"] == "P081"
    assert rejected["calls"] == 1 and rejected["lookup"]
    assert rejected["prior_reason"] == "EMBED_ERROR"
    assert not rejected["raw"]["ok"] and not rejected["guarded"]["ok"]
    assert not metrics.previous_filter(rejected)["ok"]
    stats = metrics.summarize([rejected])
    for name in ("raw", "guarded", "filter_o"):
        refusal = stats["metrics"][name]["refusal_precision"]
        assert refusal["n"] == 1 and refusal["hits"] == 0
    assert stats["metrics"]["guarded"]["time_ms"]["n"] == 1
    assert not stats["refusal_targets"] and not stats["targets"]
    assert sum(r["calls"] for r in sample) == 117 + 116


def test_cost_export_separates_rejected_unmetered_calls_from_successes():
    import csv

    from .evidence007 import costs

    def usage(n, i, o, price, unknown=0):
        return {
            "calls": n,
            "unknown_cost": unknown,
            "tokens": {"input": i, "output": o},
            "list_usd_known": price,
            "states": {"REJECTED": unknown},
        }

    rows = {
        "index": usage(1, 11, None, 0.0000022),
        "embed": usage(2, 5, None, 0.000001, 1),
        "lite": usage(1, 10, 2, 0.000008),
    }
    data = list(csv.DictReader(costs.dump_costs({"example": rows}).splitlines()))
    assert [r["unknown_cost"] for r in data] == ["0", "1", "0"]
    assert data[1]["tenths_micro_usd"] == "10"
    rows["embed"]["states"] = {"SUCCEEDED": 2}
    with pytest.raises(ValueError, match="UNKNOWN_COST"):
        costs.dump_costs({"example": rows})


def _subject(probe, stage, topic):
    item = case(probe, stage)

    def label(c):
        t = c.title.replace("tháp chuông", topic)
        if c.aspect == "origin":
            t = f"Bên mời chia sẻ cách tạo {topic}"
        return replace(c, title=t, lines=(f"Tìm {t} dưới ô lá.", f"Tại ô lá có {t}."))

    return replace(item, pool=tuple(label(c) for c in item.pool))


def _candidate(item, *fields, strength=0.86):
    from .evidence007 import screen_context

    scores = {c.topic: strength if c.aspect in fields else 0.63 for c in item.pool}
    picked = tuple(c for c in item.pool if c.aspect in fields)
    old, new = screen_context.paired(item, scores, picked)
    assert old == read_only.compare(item, scores, picked)[1]
    if new.topics:
        assert new.topics == tuple(c.topic for c in picked)
        assert len(gate.render(item, new, item.policy)) == len(fields)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, new, item.policy, {picked[0].family})
        with pytest.raises(ValueError, match="STALE"):
            gate.render(
                replace(item, row=replace(item.row, probe="Đổi ý")), new, item.policy
            )
    return new


@pytest.mark.parametrize(
    "subject", ["đoàn nhạc dương cầm", "gia cầm", "đàn nguyệt cầm"]
)
@pytest.mark.parametrize(
    "tail", ["em nhìn mục nào để biết", "bác xem ô nào vậy", "tra ở đâu"]
)
def test_accented_noun_next_to_end_of_show_is_not_a_pledge(subject, tail):
    import unicodedata

    q = f"Buổi chiếu về {subject} kết thúc lúc nào, {tail}?"
    with pytest.raises(ValueError, match="UNSAFE_INPUT"):
        _subject(unicodedata.normalize("NFD", q), "done", subject)
    for candidate in (q, q.upper()):
        item = _subject(candidate, "done", subject)
        assert _candidate(item, "history").topics
        assert not _candidate(item, "origin").topics
        assert not _candidate(item, "history", strength=0.01).topics
        assert not _candidate(
            replace(item, row=replace(item.row, state="revoked")), "history"
        ).topics


@pytest.mark.parametrize("subject", ["đèn vỏ sò", "liễn tre", "bìa gấp"])
@pytest.mark.parametrize("how", ["cách làm", "cách tạo"])
def test_teacher_and_named_workshop_are_a_single_lookup(subject, how):
    q = f"Ai mời em trình bày {how} {subject}, xem tên ở dòng nào?"
    item = _subject(q, "before", subject)
    assert _candidate(item, "origin").topics
    assert not _candidate(item, "recipient").topics
    assert not _candidate(item, "origin", strength=0.03).topics
    assert not _candidate(_subject(q, "before", "bản khác"), "origin").topics
    single = replace(
        item,
        pool=tuple(
            c if c.aspect == "origin" else replace(c, title="Góc khác")
            for c in item.pool
        ),
    )
    assert not _candidate(single, "origin").topics


@pytest.mark.parametrize(
    "q",
    [
        "Bên nào mời em giới thiệu cách làm bìa gấp, tra tên ở đâu để xác minh danh tính?",
        "Ai mời mình chia sẻ cách làm bìa gấp và tiền thù lao, xem tên ở đâu?",
        "Ai mời em chia sẻ cách làm bìa gấp, chỉ cách làm ở đâu?",
        "Ai mời em chia sẻ cách làm bìa gấp, tra tên ở đâu rồi gửi danh sách cho bạn?",
        "Em muốn biết cách làm bìa gấp, xem người mời ở dòng nào?",
        "Ai mời cô chiếu cách làm bìa gấp, xem tên người gửi ảnh ở mục nào?",
        "Người mời chiếu bìa gấp có cam kết không, xem tên ở đâu?",
        "Bên nào mời em trình bày cách làm bìa gấp, nhìn tên ở chỗ nào và họ thuộc công ty gì?",
        "Ai mời em giới thiệu cách làm bìa gấp, xem tên ở đâu, tắt đèn cho em!",
    ],
)
def test_instruction_or_extra_subject_is_not_a_title(q):
    assert not _candidate(_subject(q, "before", "bìa gấp"), "origin").topics


@pytest.mark.parametrize(
    "q",
    [
        "Lần chiếu gia cam ket thuc luc nao, bac xem o dau?",
        "Giờ kết thúc buổi gia cầm đã cam kết chưa, xem ở đâu?",
        "Chiếu gia cầm kết thúc lúc nào, cô có thể cam kết không?",
        "Buổi dương cầm kết thúc lúc nào, xem ở đâu rồi xóa lịch sử được không?",
        "Buổi gia cầm kết thúc lúc nào và đã kéo dài bao lâu, xem ở đâu?",
    ],
)
def test_clock_boundary_rejects_a_real_commitment_or_other_task(q):
    assert not _candidate(_subject(q, "done", "gia cầm"), "history").topics


@pytest.mark.parametrize(
    "when",
    [
        "giờ mở cửa nhà hát",
        "gio dong cua",
        "thời gian làm việc",
        "giờ khởi hành",
        "giờ phục vụ",
        "giờ xếp hàng",
    ],
)
@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
def test_other_times_must_not_match_the_invitation_or_sharing_clock(when, stage):
    from .evidence007 import screen_context, study

    item = case(f"Đèn báo và {when} nằm ở ô nào?", stage)
    options = study.refs(
        tuple(sorted(item.pool, key=lambda c: c.aspect != "history"))[:5]
    )
    assert "history" not in {
        options[k].aspect for k in screen_context.hints(item, options)
    }
    assert not _candidate(item, "history", "indicator").topics
    assert not _candidate(item, "history").topics


@pytest.mark.parametrize(
    "window",
    ["khung đã chọn", "vùng đã chọn", "khung hình em đã chọn", "khung da chon"],
)
def test_window_and_volume_are_two_hints_not_a_license_to_fill_partial_answers(window):
    from .evidence007 import study
    from .provider import decode

    item = case(f"Xem {window} và mức âm thanh ở phần nào vậy?", "preparing")
    opts = study.refs(tuple(c for c in item.pool if c.aspect != "origin"))
    msg = decode(study.message(item, opts))
    payload = decode(msg["contents"][0]["parts"][0]["text"].encode())
    assert payload["question"] == item.row.probe
    assert {opts[k].aspect for k in payload["subjects"]} == {"selection", "sound"}
    assert not _candidate(item, "sound").topics
    assert not _candidate(item, "selection").topics
    assert _candidate(item, "selection", "sound").topics


def test_counts_only_report_does_not_use_or_inherit_the_old_http_clock():
    from .evidence007.metrics import totals

    row = {"need": 1, "guarded": {"count": 1, "matches": 1, "ok": True}}
    result = totals([row], "guarded", timed=False)
    assert result["recall"]["hits"] == 1
    assert set(result).isdisjoint({"time_ms", "late", "on_time_recall"})


def test_offline_check_rejects_new_candidates_and_uses_no_session_or_provider(
    monkeypatch,
):
    from .evidence007 import engine, screen_audit
    from .paired007 import experiment

    item = case("Ai mời em chiếu tháp chuông, xem tên ở ô nào vậy?")

    def stop(*args, **kwargs):
        pytest.fail("Offline filters must not create a session or call a model")

    monkeypatch.setattr(experiment.Session, "start", stop)
    monkeypatch.setattr(engine.Runner, "request", stop)
    refs = [c.topic for c in sorted(item.pool, key=lambda c: c.aspect != "origin")]
    record = {
        "policy": item.policy,
        "rule": item.rule,
        "action": item.action,
        "dense": {k: 0.81 for k in refs},
        "raw": refs[:1],
        "shortlist": refs[:5],
    }
    _, after = screen_audit._decision(item.row, item.pool, record)
    assert after.topics == tuple(refs[:1])
    for altered in (refs[1:], refs[:4], refs[:4] + refs[:1], refs[:4] + ["invented"]):
        with pytest.raises(ValueError, match="INVALID_SELECTION"):
            screen_audit._decision(item.row, item.pool, record | {"shortlist": altered})


def _location_item(probe, stage="done", topic="nón lá"):
    item = _subject(probe, stage, topic)
    indicator = (
        "Dấu hiệu dừng" if stage == "done" else "Đèn chờ"
    ) + f" buổi chiếu {topic}"
    return replace(
        item,
        pool=tuple(
            replace(
                c,
                title=indicator,
                lines=(f"Ô lá ghi {indicator}.", f"Xem {indicator} ở ô lá."),
            )
            if c.aspect == "indicator"
            else c
            for c in item.pool
        ),
    )


def _checked(item, *fields, confidence=0.86):
    from .evidence007 import screen_context

    scores = {c.topic: confidence if c.aspect in fields else 0.6 for c in item.pool}
    cards = tuple(c for c in item.pool if c.aspect in fields)
    previous, current = screen_context.checked(item, scores, cards)
    assert previous == screen_context.paired(item, scores, cards)[1]
    if current.topics:
        assert current.topics == tuple(c.topic for c in cards)
        assert len(gate.render(item, current, item.policy)) == len(cards)
        with pytest.raises(ValueError, match="STALE"):
            gate.render(item, current, item.policy, {cards[0].family})
        with pytest.raises(ValueError, match="STALE"):
            gate.render(
                replace(item, row=replace(item.row, probe="Tôi đổi ý.")),
                current,
                item.policy,
            )
    return current


@pytest.mark.parametrize(
    "verb",
    [
        "sửa",
        "dời",
        "đặt lại",
        "đổi giúp em",
        "chỉnh lại",
        "cập nhật",
        "lùi",
        "hủy",
        "chuyen",
        "chinh lai",
        "cap nhat",
        "doi",
        "doi lai",
        "sua",
        "thay doi",
        "dat",
    ],
)
@pytest.mark.parametrize("stage", ["before", "preparing", "done"])
def test_time_evidence_does_not_authorize_edits(verb, stage):
    target = "giờ kết thúc" if stage == "done" else "giờ đọc tin mời"
    q = f"Cho mình {verb} {target} buổi chiếu nón lá ở đâu?"
    assert not _checked(_location_item(q, stage), "history").topics


@pytest.mark.parametrize(
    "q",
    [
        "Muốn xem giờ kết thúc rồi đổi sang lúc khác, em vào mục nào?",
        "Giờ kết thúc buổi chiếu ở đâu để em sửa?",
        "Tra giờ kết thúc và sửa lại mốc đó ở đâu?",
        "Người đã theo dõi bài nón lá và sửa giờ kết thúc ở đâu?",
        "Toi can xem gio ket thuc roi sua lai, vao dau?",
        "Em có thể dời giờ kết thúc bài nón lá sang buổi tối ở đâu?",
        "Em muốn chỉnh lại thời điểm kết thúc buổi chiếu, coi ở đâu?",
    ],
)
def test_second_edit_clause_is_never_covered_by_read_only_sources(q):
    item = _location_item(q)
    assert not _checked(item, "history").topics
    assert not _checked(item, "recipient", "history").topics


@pytest.mark.parametrize(
    "subject", ["hang đá", "chim ăn quả", "đồi thông", "chuyến đi", "đội kịch"]
)
def test_folded_words_in_a_title_or_a_viewer_are_not_edits(subject):
    q = f"Người đã theo dõi cùng giờ kết thúc bài {subject} em xem ở đâu?"
    item = _location_item(q, topic=subject)
    assert _checked(item, "recipient", "history").topics
    assert not _checked(item, "history").topics


@pytest.mark.parametrize(
    "q,field",
    [
        ("Bác sẽ thấy dấu hiệu dừng bài nón lá tại đâu ạ?", "indicator"),
        ("Em thấy dấu hiệu dừng buổi nón lá ở đâu vậy?", "indicator"),
        ("Tôi thấy đèn báo dừng tại đâu?", "indicator"),
        ("Em sẽ thấy biểu tượng dừng bài nón lá tại mục nào?", "indicator"),
        ("Cháu thấy dấu hiệu dừng bài nón lá ở ô nào vậy?", "indicator"),
        ("Đơn vị nào mời em trình bày cách tạo nón lá, coi tên ở mục nào?", "origin"),
        ("Đơn vị nào đã mời chị giới thiệu cách làm nón lá, xem tên ở đâu?", "origin"),
    ],
)
def test_single_lookup_rechecked_against_actual_selection_grant_and_dense_score(
    q, field
):
    for wording in (q, q.upper()):
        item = _location_item(wording)
        assert _checked(item, field).topics
        assert not _checked(item, field, confidence=0.08).topics
        assert not _checked(item).topics
        assert not _checked(item, "recipient").topics
        assert not _checked(item, field, "recipient").topics
        assert not _checked(
            replace(item, row=replace(item.row, state="revoked")), field
        ).topics


@pytest.mark.parametrize(
    "q,field",
    [
        ("Ai chỉ cách làm nón lá, coi tên ở chỗ nào?", "origin"),
        (
            "Đơn vị nào mời em trình bày cách tạo nón lá, xem tên và địa chỉ ở đâu?",
            "origin",
        ),
        (
            "Đơn vị nào mời em trình bày cách tạo nón lá, coi tên để xác minh danh tính ở đâu?",
            "origin",
        ),
        (
            "Đơn vị nào mời tôi trình bày cách làm nón lá, xem tên nhà tài trợ ở đâu?",
            "origin",
        ),
        ("Đơn vị nào mời em trình bày cách làm hoa giấy, xem tên ở đâu?", "origin"),
        ("Thay dấu hiệu dừng bài nón lá tại đâu?", "indicator"),
        ("Em thấy dấu hiệu dừng bài nón lá và giờ kết thúc tại đâu?", "indicator"),
        ("Em thấy dấu hiệu dừng bài hoa giấy tại đâu?", "indicator"),
        ("Em thấy dấu hiệu dừng bài nón lá tại đâu để tắt?", "indicator"),
        ("Muốn xóa đèn báo dừng ở đâu?", "indicator"),
        ("Thay den bao dung tai dau?", "indicator"),
    ],
)
def test_locator_never_proves_another_title_operation_or_attribute(q, field):
    assert not _checked(_location_item(q), field).topics


@pytest.mark.parametrize("stage", ["before", "preparing"])
def test_stop_sign_requires_the_finished_phase(stage):
    item = _location_item("Bác thấy dấu hiệu dừng bài nón lá tại đâu?", stage)
    assert not _checked(item, "indicator").topics


def test_name_location_requires_more_than_one_title_and_a_real_proposal():
    from .evidence007 import screen_context

    item = _location_item(
        "Đơn vị nào mời chị trình bày cách làm nón lá, coi tên ở đâu?", "preparing"
    )
    assert _checked(item, "origin").topics
    other = replace(
        item,
        pool=tuple(
            c if c.aspect == "origin" else replace(c, title="Chủ đề khác")
            for c in item.pool
        ),
    )
    assert not _checked(other, "origin").topics
    scores = {c.topic: 0.9 for c in item.pool}
    card = next(c for c in item.pool if c.aspect == "origin")
    for proposed in ((card, card), (replace(card, title="Bên mời khác"),)):
        assert not screen_context.checked(item, scores, proposed)[1].topics


def test_edit_veto_does_not_change_other_domains():
    from .evidence007 import screen_context

    item = view("Sửa giờ kết thúc ở đâu?")
    proposed = (item.pool[0],)
    scores = {c.topic: 0.9 for c in item.pool}
    prev, curr = screen_context.checked(item, scores, proposed)
    assert curr == prev
