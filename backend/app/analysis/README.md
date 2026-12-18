# Tiếp nhận video

Mốc [backend/001-analysis-api](../../../specs/backend/001-analysis-api/spec.md) · [đã kiểm bằng video mẫu](../../../reports/acceptance.md). Xem [HTTP](routes.py), [kiểm media](service.py), [giao dịch](store.py) và [worker](../jobs/runner.py).

- **Đầu vào:** Media multipart và thông tin người gửi.
- **Xử lý:** Kiểm container thực, tối đa 30 MiB, 30 giây, 4096 × 2304 pixel tính theo tích. Ghi job, chủ sở hữu và gói xử lý.
- **Bàn giao:** Accepted với request_id để poll.
- **Nghiệm thu:** Đúng biên đi tiếp; vượt byte trả 413, sai loại trả 415.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/deepfake/analyze` | user | 202 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
