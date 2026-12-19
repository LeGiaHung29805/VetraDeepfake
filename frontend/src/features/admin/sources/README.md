# Quản lý nguồn

Đã nối máy chủ tại `#tri-thuc` bằng [KnowledgeDesk.tsx](../KnowledgeDesk.tsx) và [knowledgeApi.ts](../knowledgeApi.ts): đăng ký nguồn có quyền, scan/poll, trạng thái trùng/cách ly và ngừng nguồn. Các thao tác dùng STAFF cookie/CSRF, khóa chống lặp và quyền do server kiểm.

[Thiết kế và giới hạn](../../../../../specs/backend/003-knowledge-release/workflow.md) · [Bằng chứng](../../../../../reports/knowledge-management-workflow.md) · [Kiểm HTTPS](../../../../tests/knowledge-workflow.mjs). Thư mục này mô tả trách nhiệm; dùng chung một workspace, không nhân bản store.
