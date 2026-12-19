# Ra quyết định và OneCall

Mốc [backend/002-verification-policy](../../../specs/backend/002-verification-policy/spec.md) · [luật cho hồ sơ mẫu](rules.py). Diễn giải dùng mẫu, chưa bật OneCall.

- **Đầu vào:** P1 đã lưu, polarity, facts được xác nhận và policy version.
- **Xử lý:** Tính PAUSE/VERIFY/INSUFFICIENT/NO_MATCH; ưu tiên hướng dẫn đã duyệt. Kiểm ngân sách trước lượt diễn giải.
- **Bàn giao:** Decision có revision, reasons và nguồn hướng dẫn.
- **Nghiệm thu:** Ca 01 thêm/rút PRESS đổi khuyến nghị; P1 giữ 0,79. Timeout không tiêu thêm lượt khi retry.
