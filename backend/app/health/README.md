# Health và readiness

Mốc [backend/001-analysis-api](../../../specs/backend/001-analysis-api/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Trạng thái tiến trình, DB và gói inference.
- **Xử lý:** Tách kiểm tra tiến trình sống khỏi kiểm tra phụ thuộc sẵn sàng nhận job.
- **Bàn giao:** Health, HTTP 200 hoặc 503.
- **Nghiệm thu:** Mất DB hoặc thiếu model làm readiness trả 503.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `GET /api/v1/deepfake/health` | user | 200 |
| `GET /api/v1/deepfake/ready` | user | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
