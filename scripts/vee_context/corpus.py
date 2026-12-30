"""Original, fictional practice interface. No 005/V1 text or real-world guidance.

The index is built only from this frozen catalogue. No existing publication or
right to display the answers in Vee follows from a laboratory grant.
"""

from dataclasses import asdict, dataclass
from datetime import UTC, datetime

from backend.app.vee.retrieval import Source

from .pairs import digest, require, safe_text

RELEASE = "atelier-1"
UNTIL = datetime(2026, 12, 31, 23, 59, 59, tzinfo=UTC)
GRANTS = frozenset({"local", "index", "embed", "generate"})
STOP = frozenset(
    {"pause", "revoked", "ambiguous", "rule", "outside", "error", "no_card"}
)
WORK = {"screen": "chia sẻ màn hình", "install": "cài ứng dụng", "pay": "thanh toán"}
STAGE = {
    "before": "chưa bắt đầu",
    "preparing": "đang chuẩn bị",
    "done": "đã thực hiện",
    "unspecified": "chưa có thông tin tiến độ",
}


# Additional sections are indexable context only. They are never licensed answer clauses.
DETAILS = {
    "installer": "Trang thông tin ứng dụng còn ghi dung lượng từng gói.",
    "indicator_after": "Thời lượng trình chiếu nằm ở cạnh dưới của khung.",
    "indicator_before": "Bảng minh họa còn có sơ đồ cửa sổ được chọn.",
    "screen_window": "Mỗi cửa sổ trong danh sách có một hình thu nhỏ.",
    "recipient": "Danh sách sắp tên người tham gia theo bảng chữ cái.",
    "ticket": "Khung giờ nằm ở cột thứ hai trong lượt đặt.",
    "paid": "Danh sách kết quả được sắp theo ngày.",
    "pending": "Bộ lọc bản ghi hiển thị tuần hiện tại.",
    "pay_log": "Mỗi dòng nhật ký tương ứng với một lượt mở màn hình.",
    "pay_dispute": "Biểu mẫu đóng góp ý kiến có một ô dành cho tiêu đề.",
}


@dataclass(frozen=True)
class Card:
    topic: str
    work: str
    stages: frozenset[str]
    aspect: str
    title: str
    lines: tuple[str, str]
    priority: int
    grants: frozenset[str] = GRANTS
    until: datetime = UNTIL

    @property
    def key(self):
        return digest([RELEASE, self.topic])[:12]

    @property
    def family(self):
        return "atelier-" + self.aspect

    @property
    def context(self):
        phase = " hoặc ".join(STAGE[x] for x in sorted(self.stages))
        return f"Bài tập giả định. Bạn được đề nghị {WORK[self.work]}. Chỉ áp dụng khi {phase}."

    def permit(self, purpose, denied=()):
        return (
            self.family not in denied
            and purpose in self.grants
            and "local" in self.grants
            and self.until.tzinfo is not None
            and datetime.now(UTC) < self.until
        )

    @property
    def sections(self):
        first = " ".join(self.lines)
        return (first, DETAILS[self.topic]) if self.topic in DETAILS else (first,)

    def source(self):
        return Source(
            RELEASE,
            self.key,
            self.topic,
            "1",
            "section-1",
            digest([self.context, self.lines]),
            self.family,
            self.grants,
            self.until,
        )

    def frozen(self):
        return asdict(self) | {
            "key": self.key,
            "stages": sorted(self.stages),
            "grants": sorted(self.grants),
            "family": self.family,
            "until": self.until.isoformat(),
            "context": self.context,
            "sections": self.sections,
        }


def inventory():
    def item(topic, work, stages, aspect, title, one, two, priority=20):
        return Card(
            topic, work, frozenset(stages.split()), aspect, title, (one, two), priority
        )

    return (
        item(
            "installer",
            "install",
            "before preparing unspecified",
            "origin",
            "Xuất xứ gói cài đặt",
            "Trong bài tập, ngăn Thư viện ghi xuất xứ của gói ứng dụng.",
            "Ở bài tập này, thông tin nguồn bộ cài nằm trong ngăn Thư viện.",
        ),
        item(
            "setup_done",
            "install",
            "done",
            "history",
            "Lịch sử cài đặt",
            "Trong bài tập, mục Thành phần liệt kê phiên bản đã cài.",
            "Phiên bản đã cài xuất hiện ở mục Thành phần trong bài tập.",
        ),
        item(
            "indicator_after",
            "screen",
            "done",
            "indicator",
            "Nhận biết cửa sổ đang được chia sẻ",
            "Trong bài tập, viền tím quanh cửa sổ cho biết nội dung đang được phát.",
            "Khi đang phát trong bài tập, cửa sổ có viền tím.",
        ),
        item(
            "indicator_before",
            "screen",
            "before preparing",
            "indicator",
            "Xem trước tín hiệu trình chiếu",
            "Trong bài tập, bảng Xem trước minh họa viền tím của cửa sổ đang phát.",
            "Bảng Xem trước của bài tập có hình mẫu viền tím khi cửa sổ đang phát.",
        ),
        item(
            "screen_window",
            "screen",
            "done",
            "selection",
            "Phạm vi hình ảnh đã chia sẻ",
            "Trong bài tập, danh mục Khung hình liệt kê các cửa sổ đã chọn.",
            "Các cửa sổ đã chọn được ghi ở danh mục Khung hình của bài tập.",
            10,
        ),
        item(
            "screen_audio",
            "screen",
            "before preparing",
            "sound",
            "Âm thanh trước buổi chia sẻ màn hình",
            "Trong bài tập, bảng Loa hiển thị mức âm lượng dự kiến.",
            "Mức âm lượng dự kiến nằm ở bảng Loa của bài tập.",
            10,
        ),
        item(
            "recipient",
            "pay",
            "before preparing",
            "recipient",
            "Kiểm tra bên nhận",
            "Trong bài tập, mục Đối tác cho biết tên bên nhận dự kiến.",
            "Tên người nhận dự kiến nằm ở mục Đối tác trong bài tập.",
        ),
        item(
            "ticket",
            "pay",
            "before preparing",
            "ticket",
            "Đối chiếu phiếu đặt chỗ",
            "Trong bài tập, mục Đặt chỗ ghi số phiếu của lượt đặt.",
            "Số phiếu của lượt đặt nằm tại mục Đặt chỗ trong bài tập.",
        ),
        item(
            "paid",
            "pay",
            "done",
            "status",
            "Trạng thái giao dịch đã thực hiện",
            "Trong bài tập, bảng Kết quả ghi trạng thái giao dịch vừa thực hiện.",
            "Tình trạng giao dịch vừa thực hiện nằm trong bảng Kết quả của bài tập.",
        ),
        item(
            "pending",
            "pay",
            "unspecified",
            "status",
            "Tra cứu tình trạng khi thiếu tiến độ",
            "Khi chưa rõ tiến độ, mục Tra cứu trong bài tập cho xem tình trạng giao dịch.",
            "Trong bài tập, mục Tra cứu dành cho việc xem trạng thái giao dịch khi chưa rõ tiến độ.",
        ),
        item(
            "pay_log",
            "pay",
            "done before preparing unspecified",
            "history",
            "Nhật ký thao tác thanh toán",
            "Trong bài tập, mục Đồng hồ ghi thời gian mở màn hình thanh toán.",
            "Thời điểm mở màn hình thanh toán hiện tại mục Đồng hồ của bài tập.",
            10,
        ),
        item(
            "pay_dispute",
            "pay",
            "done",
            "feedback",
            "Góp ý về giao dịch",
            "Trong bài tập, mục Góp ý lưu nhận xét sau giao dịch.",
            "Lời nhận xét sau giao dịch nằm ở mục Góp ý trong bài tập.",
            15,
        ),
    )


def eligible(cards, signals, denied=()):
    facts = set(signals)
    work, phase = facts & WORK.keys(), facts & STAGE.keys()
    if facts & STOP or len(work) != 1 or len(phase) != 1:
        return ()
    return tuple(
        c
        for c in cards
        if c.permit("index", denied) and c.work in work and phase & c.stages
    )


def chunks(cards, mode):
    require(mode in {"K0", "K1", "K2"}, "UNKNOWN_SPLIT")
    result = []
    for card in cards:
        require(card.permit("index"), "RIGHTS_DENIED")
        prefix = card.context
        if mode == "K2":
            prefix = f"Người thực hành tra cứu {card.title.lower()} cho yêu cầu {WORK[card.work]}. {prefix}"
        parts = card.sections if mode == "K1" else [" ".join(card.sections)]
        for part in parts:
            result.append(
                (card.key, safe_text(card.title), safe_text(prefix + " " + part))
            )
    return result
