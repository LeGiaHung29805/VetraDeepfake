# Công việc · Điều tra hồ sơ

**20/12/2026 · Nối 006 US2** · [Báo cáo](../../../reports/backend-006-pagination.md): Trang trước/Trang sau, giữ bộ lọc/trang khi Escape/focus, hết hạn và đổi quyền. HTTPS 360/768/1440 px; không mở media/chat cho operator. Backend T004–T006 đã kiểm; chờ review nhánh.

- [x] T001 [US1] Triển khai tại frontend/src/features/admin/Investigation.tsx. Tách Tổng quan, Video, Âm thanh, Hội thoại và AI Trace. Giữ mã, gói và phiên bản từng lần chốt. Xuất tóm tắt theo danh sách trường cho phép.
- [x] T002 [US1] Kiểm thử tại frontend/tests/frontend.mjs. Mở ca từ danh sách đã lọc, dùng Escape quay lại. Vai trò vận hành không có trình phát, lời thoại, câu trả lời hay URL media trong bản xuất.
- [x] T003 [US1] Nối backend/006 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi chủ tại frontend/tests/frontend.mjs. Ghi bằng chứng ở reports/acceptance.md.

Thứ tự T001 → T002 → T003. [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

T001 và T002 áp dụng cho dữ liệu mẫu trong một tab. [Kiểm thử giao diện](../../../reports/acceptance.md). T003 đã kiểm qua [Chromium trên HTTPS](../../../frontend/tests/operator.mjs) và [PostgreSQL](../../../backend/tests/test_case_investigation.py) cho vai trò vận hành. Phân công chuyên viên thuộc backend/007.
