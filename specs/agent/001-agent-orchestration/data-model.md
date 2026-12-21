# 001 · Dữ liệu và ràng buộc

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M001](../metrics.md#m001) · [Hợp đồng điều phối](contracts/orchestration.md)

Hồ sơ R có một kết quả kỹ thuật, nhiều revision hướng dẫn và một ngân sách dùng chung mọi phiên, thiết bị, lần chốt. Session.version kiểm ghi đồng thời, revision định danh hướng dẫn, technical_ref bất biến. explain_used là số chỗ đã đặt, dispatches là số lần giao yêu cầu cho bộ sinh. R0 minh họa một phiên hỏi. R1–R4 trong budget là bốn hồ sơ giả lập độc lập. R1 có một lời giải thích rồi sửa, R2 timeout, R3 MATCH và R4 mất tiến trình sau đặt chỗ.

## Cặp mẫu và JSON Schema 2020-12

| Tập | Số dòng | Hợp đồng |
|---|---:|---|
| [session](samples/session.json) | 7 | [session.schema.json](contracts/session.schema.json) |
| [eligibility](samples/eligibility.json) | 30 | [eligibility.schema.json](contracts/eligibility.schema.json) |
| [budget](samples/budget.json) | 18 | [budget.schema.json](contracts/budget.schema.json) |

Gói vee-review/0.4 chỉ dùng duyệt nội bộ. Không đưa trực tiếp vào API. Kiểm thêm điều kiện liên tệp, tính duy nhất và nguồn tại [bộ kiểm tĩnh](../validate_review.py).

## Điều kiện đặt chỗ

[Hợp đồng](contracts/orchestration.md) định nghĩa 30 ca gồm một ca cho phép, 14 ca tắt từng cờ, 3 hành động khác, 5 kết quả tra cứu khác, 2 luồng bị chặn và 5 thao tác khác. simulated_dispatches là kỳ vọng khi mô phỏng thành công đến bước gửi. reserved và dispatches là bộ đếm tích lũy theo request, external_calls luôn bằng 0 trong bộ mẫu. Một lượt đã giữ có thể kết thúc mà chưa gửi. Lần đọc lại không cộng bộ đếm.
