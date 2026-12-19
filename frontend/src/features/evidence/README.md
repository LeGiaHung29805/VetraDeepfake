# Timeline hình và tiếng

Mốc [frontend/002-evidence-ui](../../../../specs/frontend/002-evidence-ui/spec.md) · [005 ghép tại máy](../../../../specs/backend/005-media-evidence/tasks.md).

- **Đầu vào:** Evidence, media đã ghép và timestamp.
- **Xử lý:** Đổi ms sang giây khi seek, cho phép chọn kênh và hiển thị văn bản thay thế.
- **Bàn giao:** Đoạn đang chọn, lớp đích và nguồn.
- **Nghiệm thu:** Điều khiển được bằng bàn phím; sự kiện không có mốc vẫn có mô tả.

Trong trang HTTPS, [manifest.ts](manifest.ts) kiểm phản hồi theo phiên bản và [danh sách mẫu chung](../../../../backend/app/analysis/fixtures.json). [CaseEvidence.tsx](CaseEvidence.tsx) dùng lại các kênh của bản trải nghiệm, đối chiếu SHA-256 bằng Web Crypto rồi kiểm lại quyền trước khi tạo URL blob. Tệp chỉ tồn tại trong phiên xem. [Kiểm thử HTTPS](../../../tests/server.mjs) dùng cả sáu tệp thật của bộ mẫu. Xem [hướng dẫn thao tác](../../../../backend/RUNBOOK.md).
