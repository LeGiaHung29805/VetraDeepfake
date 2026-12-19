# Điều phối phiên xác minh

Mốc [backend/002-verification-policy](../../../specs/backend/002-verification-policy/spec.md) · [tích hợp trên hồ sơ mẫu](../../../specs/backend/002-verification-policy/integration.md).

- **Đầu vào:** Assessment ghim release_id và sự kiện từ người dùng.
- **Xử lý:** Start, đề xuất, xác nhận, thu hồi, bỏ qua và finalize theo expected_version. Ghi client_event_id và kết quả trong giao dịch.
- **Bàn giao:** Session cùng version, revision và receipt.
- **Nghiệm thu:** Gửi lại cùng event trả kết quả cũ; sửa payload với cùng ID gây xung đột.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/deepfake/verify/start` | user | 200 |
| `POST /api/v1/deepfake/verify/answer` | user | 200 |
| `GET /api/v1/deepfake/verify/sessions/{session_id}` | user | 200 |
| `POST /api/v1/deepfake/verify/finalize` | user | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
