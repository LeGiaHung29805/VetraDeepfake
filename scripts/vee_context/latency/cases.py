"""Original, fictional Vietnamese exercises. The passage set is fixed before generation."""

from dataclasses import dataclass
from random import Random

from ..corpus import Card, eligible
from ..generation import aliases, pack_data
from ..pairs import digest, fingerprint, require, safe_text

# No operator data or V1/005 content. A topic names a field on a toy interface.
# A two-field question must carry both sources. The field request never changes
# between arms; fresh phrasings are used for the three confirmation rounds.
PILOT = (
    ("install", "before", "dung lượng gói", "Cân nhỏ"),
    ("screen", "done", "thời điểm ngắt", "Cờ đích"),
    ("pay", "preparing", "số thứ tự phiếu", "Vé chờ"),
    ("install", "done", "ngôn ngữ đã chọn", "Chữ xanh", "phông mặc định", "Mẫu chữ"),
    ("screen", "preparing", "nguồn thu tiếng", "Nốt nhạc"),
    ("pay", "done", "đợt đối chiếu", "Mốc", "màu biên nhận", "Bút màu"),
    ("screen", "before", "độ sáng dự kiến", "Mặt trời"),
    ("install", "preparing", "loại bộ cài", "Hộp gỗ", "trang mô tả", "Tờ gấp"),
)
CONFIRM = (
    ("pay", "done", "số lượt in", "Máy in"),
    ("install", "before", "bố cục bàn phím", "Phím chữ"),
    ("screen", "preparing", "vùng trình chiếu", "Khung tím"),
    ("pay", "preparing", "ký hiệu đơn vị", "Góc phải", "nhóm phiếu", "Tập hồ sơ"),
    ("install", "done", "danh sách tiện ích", "Ngăn kéo"),
    ("screen", "before", "kích thước ô xem", "Thước kẻ"),
    ("pay", "before", "lịch mở quầy", "Tờ lịch"),
    ("screen", "done", "số khung đã phát", "Cuộn phim", "khoảng ngắt", "Dấu nghỉ"),
    ("install", "preparing", "chế độ khởi động", "Nút tròn"),
    ("pay", "done", "nhãn lượt thực hành", "Nhãn giấy"),
    ("screen", "preparing", "tỉ lệ phóng", "Kính lúp", "kiểu đường viền", "Đường nét"),
    ("install", "before", "mức bộ nhớ cần dùng", "Thanh đo"),
    ("pay", "preparing", "tên mẫu phiếu", "Vở nháp"),
    ("install", "done", "số tệp đã tạo", "Thư mục", "ngày cài xong", "Bìa sổ"),
    ("screen", "done", "tên cảnh cuối", "Bảng cảnh"),
    ("pay", "before", "thứ tự các quầy", "Sơ đồ"),
    ("screen", "before", "hướng xoay ảnh", "La bàn", "màu nền", "Bảng pha"),
    ("install", "preparing", "hàng đợi cài", "Hộp thư"),
    ("pay", "done", "số điểm thực hành", "Huy hiệu", "cấp độ bài", "Bậc thang"),
    ("screen", "preparing", "kiểu con trỏ", "Mũi tên"),
)
PHRASINGS = (
    "Trên giao diện thực hành, mình tìm {fields} ở đâu nhỉ?",
    "Cho em hỏi chỗ nào trong bài tập hiển thị {fields} vậy ạ?",
    "Mình muốn kiểm tra {fields} trong phần mô phỏng, xem mục nào?",
    "Vậy còn {fields} thì mình xem ở phần nào của bài thực hành?",
)


@dataclass(frozen=True)
class Case:
    step = "G4a"

    @property
    def required(self):
        return len(self.cards)

    group: str
    turn: int
    query: str
    work: str
    stage: str
    cards: tuple[Card, ...]

    @property
    def signals(self):
        return frozenset((self.work, self.stage))

    @property
    def identity(self):
        return digest([self.group, self.turn, self.query, self.work, self.stage])

    def pack(self, current, denied=()):
        require(self.signals == current, "STALE")
        require(eligible(self.cards, current, denied) == self.cards, "DENIED")
        return pack_data(safe_text(self.query), aliases(self.cards))


def case(prefix, n, row, turn):
    work, stage, *data = row
    cards = []
    group = f"{prefix}{n:02d}"
    for i, (field, panel) in enumerate(zip(data[::2], data[1::2], strict=True)):
        topic = f"lt-{group}-{i}"
        cards.append(
            Card(
                topic,
                work,
                frozenset({stage}),
                topic,
                field,
                (
                    safe_text(f"Trong bài tập, mục {panel} hiển thị {field}."),
                    safe_text(f"Bạn xem {field} ở mục {panel} của bài tập."),
                ),
                10,
                grants=frozenset({"index", "local", "generate"}),
            )
        )
    text = PHRASINGS[turn].format(fields=" và ".join(data[::2]))
    return Case(group, turn, safe_text(text), work, stage, tuple(cards))


def exercises():
    pilot = [case("p", i, row, 0) for i, row in enumerate(PILOT, 1)]
    confirm = []
    for num in (1, 2, 3):
        group = [case("v", i, row, num) for i, row in enumerate(CONFIRM, 1)]
        Random(29122026 + num).shuffle(group)
        confirm.extend(group)
    items = pilot + confirm
    require(
        len({fingerprint(r.query) for r in items}) == len(items) == 68,
        "DUPLICATE_INPUT",
    )
    return items
