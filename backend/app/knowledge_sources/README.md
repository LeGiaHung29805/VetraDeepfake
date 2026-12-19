# Nguồn và tác vụ quét

catalog.py đăng ký connector có giới hạn; scanner.py claim lease/generation, fetch ngoài SQL và commit document/proposal/checkpoint nguyên tử. Không mở URL tùy ý. Hash/dedupe/fingerprint và cách ly nội dung cần lược được kiểm trong backend/tests/test_knowledge_workflow.py. Thêm PUT nguồn và GET workspace theo hợp đồng mở rộng.

Mốc [backend/003-knowledge-release](../../../specs/backend/003-knowledge-release/spec.md) · đã triển khai US1/US2 trên nguồn tổng hợp. [Thiết kế m10](../../../specs/backend/003-knowledge-release/workflow.md) · [Bằng chứng](../../../reports/knowledge-management-workflow.md).

- **Đầu vào:** Nguồn đăng ký, quyền thu thập và phiên bản.
- **Xử lý:** Kiểm quyền, đưa scan vào hàng đợi, khử trùng và cung cấp tiến trình theo job_id.
- **Bàn giao:** ScanResult và tài liệu ứng viên.
- **Nghiệm thu:** Quét S03 hai lần chỉ sinh một ứng viên; S04 thiếu quyền bị chặn.

## Thao tác trong hợp đồng

| Endpoint | Vai trò | HTTP thành công |
|---|---|---|
| `POST /api/v1/admin/knowledge/sources` | editor | 200 |
| `POST /api/v1/admin/knowledge/scan` | editor | 202 |
| `GET /api/v1/admin/knowledge/scan/{job_id}` | editor | 200 |

Tra schema, tham số và mã lỗi trong [OpenAPI v4.4](../../../contracts/ENG03_OpenAPI_v4.4.json).
