# Bộ hướng dẫn từ máy chủ

Vận hành → **Bộ hướng dẫn** dùng [ManualReleases.tsx](ManualReleases.tsx), phiên STAFF/TOTP operator và GET manual/releases. [Phạm vi US3](../../../../../specs/backend/003-knowledge-release/integration.md) · [Bằng chứng](../../../../../reports/backend-003.md).

Đọc bộ trong tổ chức, pointer hiện hành, hạn, số thẻ/câu hỏi còn dùng được và trạng thái thiếu. Poll 15 giây và khi trở lại; hủy request/bỏ phản hồi cũ, xóa dữ liệu khi mất phiên. Màn hình này vẫn chỉ đọc. Luồng publisher build/publish/revoke/rollback nằm ở #tri-thuc trong [KnowledgeDesk.tsx](../KnowledgeDesk.tsx), dùng head/version và xác nhận trước ghi. [Thiết kế US1/US2](../../../../../specs/backend/003-knowledge-release/workflow.md).
