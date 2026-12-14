# Trace và chỉ số vận hành

Mốc [009-operations-acceptance](../../../specs/009-operations-acceptance/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Các sự kiện job, phiên, giải thích và release.
- **Xử lý:** Tổng hợp attempts, calls, dups, lỗi và độ trễ theo cửa sổ. Rút gọn dữ liệu nhận diện khi lưu trace.
- **Bàn giao:** Monitoring và Trace có as_of, partial.
- **Nghiệm thu:** Mất một phần telemetry phải ghi partial; trace không chứa raw media.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `GET /api/v1/admin/monitoring/traces/{trace_id}` | operator | 200 |
| `GET /api/v1/admin/monitoring/overview` | operator | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
