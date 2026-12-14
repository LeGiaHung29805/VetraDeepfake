# Tiếp nhận phản hồi

Mốc [007-verification-policy](../../../specs/007-verification-policy/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Feedback có liên kết hồ sơ.
- **Xử lý:** Kiểm quyền và mã phản hồi, lưu biên nhận để hàng đợi người duyệt đọc được.
- **Bàn giao:** Receipt cho lần gửi.
- **Nghiệm thu:** Gửi phản hồi trên hồ sơ ngoài quyền bị từ chối.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/deepfake/feedback` | user | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
