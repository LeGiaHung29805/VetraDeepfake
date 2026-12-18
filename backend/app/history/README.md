# Lịch sử hồ sơ

Mốc [backend/001-analysis-api](../../../specs/backend/001-analysis-api/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** User, cursor và bộ lọc của hợp đồng.
- **Xử lý:** Lọc theo chủ sở hữu trước khi phân trang, chỉ trả thông tin tóm tắt.
- **Bàn giao:** Page chứa Summary.
- **Nghiệm thu:** Hai trang liên tiếp không lặp hồ sơ trên cùng tập ổn định; hồ sơ người khác vắng mặt.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `GET /api/v1/deepfake/assessments` | user | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
