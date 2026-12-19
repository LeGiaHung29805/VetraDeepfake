# Biên tập và kiểm thử thẻ

Mốc [backend/003-knowledge-release](../../../specs/backend/003-knowledge-release/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Draft, phiên bản và ca dương/âm.
- **Xử lý:** Tạo proposal, chạy test, rà riêng tư rồi ghi quyết định reviewer kèm expected_version.
- **Bàn giao:** Card đã duyệt và báo cáo kiểm thử.
- **Nghiệm thu:** K05 thiếu ca phủ định hoặc có xung đột phiên bản chưa đủ điều kiện publish.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/admin/knowledge/proposals` | editor | 200 |
| `GET /api/v1/admin/knowledge/proposals` | reviewer | 200 |
| `POST /api/v1/admin/knowledge/review` | reviewer | 200 |
| `POST /api/v1/admin/knowledge/test` | reviewer | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
