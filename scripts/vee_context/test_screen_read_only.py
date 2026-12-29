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
