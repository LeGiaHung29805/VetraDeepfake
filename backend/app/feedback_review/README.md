# Rà phản hồi

Mốc [backend/003-knowledge-release](../../../specs/backend/003-knowledge-release/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Phản hồi đã nhận và quyền reviewer.
- **Xử lý:** Ghi kết quả rà, lý do và liên kết phản hồi nguồn.
- **Bàn giao:** Biên nhận thao tác review.
- **Nghiệm thu:** Người gửi feedback không có quyền reviewer bị từ chối khi duyệt.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/admin/feedback/review` | reviewer | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
