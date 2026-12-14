# Quản lý gói mô hình

Mốc [009-operations-acceptance](../../../specs/009-operations-acceptance/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Model bundle, calibration, kết quả nghiệm thu và quyền operator.
- **Xử lý:** Đối chiếu digest và compatibility, chuyển gói cho lần phân tích mới, lưu dấu vết đổi bản.
- **Bàn giao:** Phiên bản active và trace phát hành.
- **Nghiệm thu:** Hồ sơ cũ giữ mã gói cũ; rollback khôi phục bộ artifact đồng bộ.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/admin/models/promote` | operator | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
