# Trace và chỉ số vận hành

[Backend/006](../../../specs/backend/006-case-investigation/spec.md) đã có bốn thao tác đọc trong [routes.py](routes.py). [cases.py](cases.py) tách truy vấn danh sách, chi tiết và xuất tóm tắt. Phiên nhân viên, vai trò và tổ chức do 004 kiểm tra. Mã hồ sơ và mã người dùng lấy từ máy chủ. Không trả khóa nội bộ hay dữ liệu người dùng nhập.

- Lọc trước khi giới hạn kết quả. Lấy dư một dòng để báo `truncated`. Mốc mở và request_id sắp giảm dần theo chỉ mục org_history. Chưa cấp cursor.
- Danh sách người dùng đếm lượt mở độc lập với các lần chốt. Kiểm lỗi quá thời gian bằng EXISTS để nhiều sự kiện không nhân số hồ sơ.
- Đường mẫu xác định tình huống từ danh mục digest đã đăng ký của 001. Khi bổ sung nguồn khác, cần có mã tình huống đã xác minh hoặc để trống. Gói và bản phát hành lấy từ ku_pins. Mẫu cố định của 002 có 0 lượt gọi. Khi có thêm phương thức, đọc nguồn đo số lần gọi đã duyệt trước khi hiển thị.
- Mở rộng riêng theo [T004–T006](../../../specs/backend/006-case-investigation/tasks.md) khi cần cố định tập ID và cấp cursor gắn quyền.

## Chỉ số ở bước sau

Mốc [operations/001-operations-acceptance](../../../specs/operations/001-operations-acceptance/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Các sự kiện job, phiên, giải thích và release.
- **Xử lý:** Tổng hợp attempts, calls, dups, lỗi và độ trễ theo cửa sổ. Rút gọn dữ liệu nhận diện khi lưu trace.
- **Bàn giao:** Monitoring và Trace có as_of, partial.
- **Nghiệm thu:** Mất một phần telemetry phải ghi partial; trace không chứa raw media.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `GET /api/v1/admin/monitoring/traces/{trace_id}` | operator | 200 |
| `GET /api/v1/admin/monitoring/overview` | operator | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
