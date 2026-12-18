# Tiếp nhận phản hồi

Mốc [backend/002-verification-policy](../../../specs/backend/002-verification-policy/spec.md) · [xử lý phản hồi](service.py) cho bản hướng dẫn cụ thể.

- **Đầu vào:** Feedback có liên kết hồ sơ.
- **Xử lý:** Kiểm quyền và mã phản hồi, lưu biên nhận để hàng đợi người duyệt đọc được.
- **Bàn giao:** Receipt cho lần gửi.
- **Nghiệm thu:** Gửi phản hồi trên hồ sơ ngoài quyền bị từ chối.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/deepfake/feedback` | user | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
