# Nguồn và tác vụ quét

Mốc [backend/003-knowledge-release](../../../specs/backend/003-knowledge-release/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Nguồn đăng ký, quyền thu thập và phiên bản.
- **Xử lý:** Kiểm quyền, đưa scan vào hàng đợi, khử trùng và cung cấp tiến trình theo job_id.
- **Bàn giao:** ScanResult và tài liệu ứng viên.
- **Nghiệm thu:** Quét S03 hai lần chỉ sinh một ứng viên; S04 thiếu quyền bị chặn.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/admin/knowledge/sources` | editor | 200 |
| `POST /api/v1/admin/knowledge/scan` | editor | 202 |
| `GET /api/v1/admin/knowledge/scan/{job_id}` | editor | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
