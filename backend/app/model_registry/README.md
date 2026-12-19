# Quản lý gói mô hình

**009 T024** chỉ dựng ranh giới hợp đồng trong routes.py: kiểm bearer/operator và body rồi trả 503 `MODEL_PROMOTION_NOT_ENABLED`. OpenAPI ghi `BLOCKED_OPERATIONS_APPROVAL`. Chưa có thao tác đổi gói thành công hoặc phê duyệt operations/001; `approved_by` do client gửi không được dùng làm quyền duyệt. [Bằng chứng](../../../reports/backend-009-completion.md).

Mốc [operations/001-operations-acceptance](../../../specs/operations/001-operations-acceptance/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Model bundle, calibration, kết quả nghiệm thu và quyền operator.
- **Xử lý:** Đối chiếu digest và compatibility, chuyển gói cho lần phân tích mới, lưu dấu vết đổi bản.
- **Bàn giao:** Phiên bản active và trace phát hành.
- **Nghiệm thu:** Hồ sơ cũ giữ mã gói cũ; rollback khôi phục bộ artifact đồng bộ.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/admin/models/promote` | operator | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
