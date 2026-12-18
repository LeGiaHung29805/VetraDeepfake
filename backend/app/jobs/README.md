# Tiến trình và hủy job

Mốc [backend/001-analysis-api](../../../specs/backend/001-analysis-api/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** request_id, chủ hồ sơ và trạng thái job.
- **Xử lý:** Đọc trạng thái hoặc ghi yêu cầu hủy. Phối hợp với worker qua lease và bỏ kết quả đến muộn.
- **Bàn giao:** Assessment hoặc xác nhận hủy theo OpenAPI.
- **Nghiệm thu:** Hủy giữa khi chạy rồi để worker trả muộn; hồ sơ không tái xuất hiện.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `GET /api/v1/deepfake/jobs/{request_id}` | user | 200 |
| `DELETE /api/v1/deepfake/jobs/{request_id}` | user | 202 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
