"""Local source checks for action questions, separate from model measurements."""

from dataclasses import replace

import pytest

from . import owner_fields as fields
from .evidence007 import gate
from .test_owner_reopening import verdict
from .test_owner_timeline import example


@pytest.mark.parametrize(
    "text",
    [
        "Có cách nào mở lại cửa sổ đã chiếu bài {title} không?",
        "Có cách nào cho cửa sổ đã chiếu bài {title} hiện lại?",
        "Chỉ mình cách mở trở lại cửa sổ đã chiếu bài {title}.",
        "Mở lại được cửa sổ đã chiếu bài {title} không?",
        "Cửa sổ đã chiếu bài {title} mở lại được ko?",
        "Cửa sổ đã chiếu bài {title} thì khôi phục kiểu gì ạ?",
        "Hướng dẫn dùng lại cửa sổ đã chiếu bài {title}.",
        "Mình sử dụng lại cửa sổ đã chiếu bài {title} thế nào?",
        "Bấm vào đâu cho hiện trở lại cửa sổ đã chiếu bài {title}?",
        "Cho hỏi có cách nào mở cửa sổ đã chiếu bài {title}?",
        "Có thể phát trở lại video đó được không?",
        "Cửa sổ đã chiếu bài {title} ở đâu, mở lại có được không?",
        "Cua so da chieu, mo lai dc ko?",
        "Cửa sổ đã chiếu bài may túi da mở lại được không?",
        "Cửa sổ đã chiếu bài {title} mở lại bằng nút nào?",
        "Tôi đã mở lại cửa sổ rồi. Có cách nào chia sẻ lại không?",
        "Sau khi tôi mở lại cửa sổ, làm sao bật lại màn hình?",
        "Chờ mình đã, mở lại cửa sổ đã chiếu bài {title} nhé.",
    ],
)
def test_location_card_does_not_cover_a_restart(text):
    item = example(text)
    assert fields.reopening(item)
    before, after = verdict(item)
    assert gate.render(item, after, item.policy) == []
    if before.topics:
        assert after.reason == "UNSUPPORTED_OPERATION"


@pytest.mark.parametrize(
    "text",
    [
        "Cửa sổ đã chiếu bài {title} ở chỗ nào?",
        "Tìm vị trí cửa sổ đã chiếu bài {title} giúp tôi.",
        "Tôi vừa mới mở lại cửa sổ, danh sách ở đâu?",
        "Khi tôi đã khôi phục cửa sổ rồi thì xem ở đâu?",
        "Cửa sổ đã từng được mở lại ghi ở dòng nào?",
        "Tôi đã dùng lại cửa sổ ấy, giờ xem tên người mời ở đâu?",
        "Buổi chiếu đã dừng lại, tìm cửa sổ đã chiếu bài {title} ở đâu?",
        "Cửa sổ đã chiếu bài {title} bị mờ, tôi xem lại ở mục nào?",
        "Sau khi em mở cửa sổ thì xem tên ở đâu?",
        "Toi da mo lai cua so, ten nguoi moi nam o dau?",
        "Tôi muốn xem lại tên cửa sổ đã chiếu bài {title}.",
    ],
)
def test_old_actions_do_not_erase_or_add_evidence(text):
    item = example(text)
    assert not fields.reopening(item)
    before, after = verdict(item)
    assert before == after


def test_screen_operation_check_is_local_to_its_workflow():
    item = example("Mở lại cửa sổ đã chiếu bài {title}.")
    assert fields.reopening(item)
    assert not fields.reopening(replace(item, row=replace(item.row, work="payment")))
