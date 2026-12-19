# Duyệt đề xuất

Đã nối máy chủ tại `#tri-thuc` bằng [KnowledgeDesk.tsx](../KnowledgeDesk.tsx) và [knowledgeApi.ts](../knowledgeApi.ts): biên tập, kiểm riêng tư độc lập, ca dương/âm, duyệt/trả sửa và xung đột version. Các thao tác dùng STAFF cookie/CSRF, khóa chống lặp và quyền do server kiểm.

[Thiết kế và giới hạn](../../../../../specs/backend/003-knowledge-release/workflow.md) · [Bằng chứng](../../../../../reports/knowledge-management-workflow.md) · [Kiểm HTTPS](../../../../tests/knowledge-workflow.mjs). Thư mục này mô tả trách nhiệm; dùng chung một workspace, không nhân bản store.
