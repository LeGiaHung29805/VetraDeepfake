# 003 · Ca duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M003](../metrics.md#m003)

Giữ PAY, đổi Q04 của ENG03 từ UNKNOWN sang YES. Kỳ vọng R06 chuyển R03. Rút Q04 trở về R06. Nếu còn PRESS trực tiếp thì R02 vẫn ưu tiên. Kiểm riêng nguồn PAY khác giao dịch.

**Phản ví dụ cần chạy thêm** · Tách yêu cầu chung khỏi yêu cầu cá nhân, đối chiếu các tổ hợp chồng luật và thiếu dữ liệu.

[Tra tình huống](../examples.md) · Chạy `python specs/agent/validate_review.py` từ gốc dự án để kiểm tra mẫu. Ghi kết quả quan sát riêng sau khi có triển khai.
