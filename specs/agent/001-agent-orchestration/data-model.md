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

## Ràng buộc điều phối lần 3

| Trường | Nguồn chuẩn và miền giá trị |
|---|---|
| Session.explain_mode, Session.explain_format | Ghim AUTO_MISS và FLEX_V1 cùng nhau cho phiên thử mới. Pilot cũ và phiên tắt đọc theo bản cũ. [Quy tắc tương thích](contracts/orchestrator-local.md#phiên-bản-và-tương-thích). |
| Session.asked_count | Số nguyên 0–3 theo câu chủ động đã phát. |
| Decision.action | PAUSE, VERIFY, INSUFFICIENT, NO_MATCH từ [003](../003-agent-rule-base/data-model.md), theo action_ref. |
| Lookup.status, Lookup.reason | [Trạng thái tra cứu KB](contracts/orchestrator-local.md#trạng-thái-tra-cứu-kb). Chỉ MISS với NO_CARD có thể đặt tự động. |
| Attempt.state, Attempt.guidance_revision, Attempt.evidence_revision | Trạng thái theo [vòng đời 001](explain.md#thao-tác-của-người-dùng-và-vòng-đời-lượt) với thời điểm kích hoạt mới. Tại tối đa một lần RESERVED, ghim hai revision từ cùng giao dịch. Khi đổi căn cứ liên quan, kết quả cũ mất hiệu lực. |

## Risk Policy v1.0

[Đặc tả điểm](risk-score.md) · [Schema kiểm tĩnh](contracts/risk_policy.schema.json) · [36 đầu vào và đáp án](samples/risk_policy.json) · [Bộ kiểm](../check_risk_policy.py)

| Trường trong Shadow v1.0 | Ý nghĩa và giới hạn |
|---|---|
| RiskSnapshot.policy, RiskSnapshot.mode | VETRA_RISK_1.0, SHADOW. Phiên cũ thiếu policy không tự gắn bản mới. |
| RiskSnapshot.action_ref, RiskSnapshot.evidence_revision | Lấy từ bản chụp đã kiểm quyền cùng khóa tổ chức, hồ sơ và bản ghim 003. Ghi một lần cho từng thao tác chuẩn hóa và revision. |
| RiskSnapshot.operation | AUTH, PAY, FIRST, INSTALL_REQUEST, SCREEN_REQUEST hoặc NONE khi thiếu loại. Khi PAY và FIRST cùng một khoản, chọn FIRST để mô tả khoản trả trước, dùng luật thắng của 003. |
| RiskSnapshot.progress | Q11 hiệu lực cùng thao tác. NOT_STARTED, PREPARING, DONE, UNKNOWN, SKIP, UNASKED. PARTIAL chỉ ở ca hợp đồng được phép chia phần. NONE đi cùng UNASKED. |
| RiskResult.rule, RiskResult.band, RiskResult.base | Mã luật thắng R01–14. HIGH và 70 cho PAUSE, MEDIUM và 35 cho VERIFY. Cả band và base trống cho R13–14. |
| RiskResult.status | EXACT, RANGE, BASE_ONLY, CONFLICT hoặc NA theo thứ tự ưu tiên ở [bảng trạng thái](risk-score.md#ngưỡng-và-trường-hợp-thiếu-dữ-kiện). Trạng thái tính điểm tách khỏi hành động. |
| RiskResult.low, RiskResult.high | Hai số nguyên 0–100 bằng nhau khi EXACT, chênh 10 khi RANGE, cùng null ở ba trạng thái khác. Lưu lý do và tham chiếu dữ kiện được phép trong báo cáo nội bộ. |

Mẫu kiểm tĩnh chứa policy và mode ở cấp tệp. Mỗi dòng dùng id đại diện một ảnh chụp, description chỉ để đọc, signals là mã cùng việc sau chuẩn hóa. QUOTE_ONLY mô phỏng chỉ có lời trích dẫn, không tạo tín hiệu dương. divisible biểu diễn quyền dùng PARTIAL cho mẫu chia được. expected là đáp án để kiểm, tách khỏi đầu vào. Hợp đồng mẫu đóng để loại P1, text thô của người dùng, score do client cung cấp, thẻ, số dư và kết quả LLM. [H01–H12](../../../reports/vee-risk-shadow.md) kiểm vòng đời ở lõi phiên và trên HTTP. Xem [m18 và cách xác định revision](contracts/orchestrator-local.md#bản-chiếu-shadow).
