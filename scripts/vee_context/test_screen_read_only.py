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
