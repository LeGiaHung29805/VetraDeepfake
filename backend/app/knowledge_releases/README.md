# Phát hành và thu hồi

Mốc [backend/003-knowledge-release](../../../specs/backend/003-knowledge-release/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Các thẻ đã duyệt và release đang hoạt động.
- **Xử lý:** Publish manifest nguyên tử. Ghim bản vào hồ sơ mới; áp danh sách thu hồi khi truy xuất cả hồ sơ cũ.
- **Bàn giao:** Release, manifest_hash và dấu vết rollback.
- **Nghiệm thu:** Quay về bản chứa thẻ đã rút vẫn chặn thẻ.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/admin/knowledge/publish` | publisher | 200 |
| `POST /api/v1/admin/knowledge/revoke` | publisher | 200 |
| `POST /api/v1/admin/knowledge/rollback` | publisher | 200 |
| `GET /api/v1/admin/knowledge/releases` | publisher | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
