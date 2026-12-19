# Trace và chỉ số vận hành

[Backend/006](../../../specs/backend/006-case-investigation/spec.md) đã có bốn thao tác đọc trong [routes.py](routes.py). [cases.py](cases.py) tách truy vấn danh sách, chi tiết và xuất tóm tắt. Phiên nhân viên, vai trò và tổ chức do 004 kiểm tra. Mã hồ sơ và mã người dùng lấy từ máy chủ. Không trả khóa nội bộ hay dữ liệu người dùng nhập.

- Lọc trước khi giới hạn kết quả. Lấy dư một dòng để báo `truncated`. Mốc mở và request_id sắp giảm dần theo chỉ mục org_history. Chưa cấp cursor.
- Danh sách người dùng đếm lượt mở độc lập với các lần chốt. Kiểm lỗi quá thời gian bằng EXISTS để nhiều sự kiện không nhân số hồ sơ.
- Đường mẫu xác định tình huống từ danh mục digest đã đăng ký của 001. Khi bổ sung nguồn khác, cần có mã tình huống đã xác minh hoặc để trống. Gói và bản phát hành lấy từ ku_pins. Mẫu cố định của 002 có 0 lượt gọi. Khi có thêm phương thức, đọc nguồn đo số lần gọi đã duyệt trước khi hiển thị.
- Mở rộng riêng theo [T004–T006](../../../specs/backend/006-case-investigation/tasks.md) khi cần cố định tập ID và cấp cursor gắn quyền.

## Giám sát backend/008

Đã triển khai [008](../../../specs/backend/008-system-monitoring/integration.md), gồm bộ đo nội bộ, dashboard và trace đã lược. [Bằng chứng](../../../reports/backend-008.md). Operations/001 còn nghiệm thu tải, promote và rollback.

- `telemetry.py` ghi sự kiện có kiểu và heartbeat; savepoint bảo vệ nghiệp vụ. `metrics.py` khử lặp, tính phân vị nearest-rank và mẫu số.
- `overview.py` lọc tổ chức/nguồn/lứa hồ sơ trước khi ghép, giới hạn kết quả, trả partial khi thiếu đo. `ops_routes.py` giữ JSON v4.4 và thêm media type ops-v2.
- `models.py` dùng tên Ops* riêng, không sửa component gốc hoặc quyền đọc của 006. Hợp đồng máy đọc tại [monitoring.openapi.json](../../../specs/backend/008-system-monitoring/contracts/monitoring.openapi.json).
- Hai GET `/api/v1/admin/monitoring/overview` và `/api/v1/admin/monitoring/traces/{trace_id}` cần STAFF operator. Lớp `/web` dùng cookie cùng nguồn; UI opt-in ops-v2.
- Đo hiện tại: một worker CPU giải mã video mẫu, RSS tiến trình cha; chưa đo 2/4 worker, GPU hoặc 010 IN07.
