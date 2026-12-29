"""Only an independently attested title can separate a noun from a name locator."""

import unicodedata

import pytest

from .evidence007.intent import nfc
from .test_screen_read_only import _checked, _subject


@pytest.mark.parametrize(
    "topic", ["tranh ghép đá", "lá cây đa", "mô hình cầu đá", "ví vải dạ"]
)
@pytest.mark.parametrize(
    "stage,verb,marker", [("preparing", "xem", ","), ("before", "coi", ";")]
)
@pytest.mark.parametrize("norm", ["NFC", "NFD"])
def test_title_suffix_is_not_past_audience(topic, stage, verb, marker, norm):
    text = f"Người nào đã mời cô chia sẻ cách tạo {topic}{marker} {verb} tên ở mục nào?"
    written = unicodedata.normalize(norm, text)
    if norm == "NFD":
        # Reject a noncanonical wire input before resolving the local reading.
        with pytest.raises(ValueError, match="UNSAFE_INPUT"):
            _subject(written, stage, topic)
    item = _subject(nfc(written), stage, topic)
    assert _checked(item, "origin").reason == "SUPPORTED"
    assert not _checked(item, "recipient").topics
    assert not _checked(item, "origin", confidence=0.09).topics


@pytest.mark.parametrize(
    "text",
    [
        "Ai mời chị chia sẻ cách tạo tranh ghép đá, xem tên và địa chỉ ở đâu?",
        "Ai mời chị chia sẻ cách tạo tranh ghép đá, xem tên người đã xem bài ở đâu?",
        "Ai mời chị chia sẻ cách tạo tranh ghép đá, đã xem tên ở đâu?",
        "Ai mời chị chia sẻ cách tạo tranh ghép đá, xem tên ở đâu để sửa?",
        "Ai mời chị chia sẻ cách tạo tranh ghép đá, xem tên ở đâu và sửa giờ kết thúc?",
        "Ai mời chị chia sẻ cách tạo tranh ghép đá, xem tên ở đâu, còn giá?",
        "Ai mời chị chia sẻ cách tạo tranh ghép đá xem tên ở đâu?",
        "Ai mời chị chia sẻ cách tạo đồ gốm đá, xem tên ở đâu?",
        "Ai mời chị chia sẻ cách tạo tranh ghép da, xem tên ở đâu?",
        "Ai mời chị chia sẻ cách tạo tranh ghép đã, xem tên ở đâu?",
        "Những người đã xem tranh ghép đá, xem tên ở đâu?",
        "Tôi tìm số khách đã tham gia chiếu tranh ghép đá ở đâu?",
        "Nguoi nao da moi chi chia se cach tao tranh ghep da, xem ten o dau?",
    ],
)
def test_title_exception_does_not_cover_another_intent(text):
    item = _subject(text, "preparing", "tranh ghép đá")
    assert not _checked(item, "origin").topics
