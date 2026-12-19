# Công việc · Quyền riêng tư theo hồ sơ

- [x] T001 [US1] Triển khai tại frontend/src/features/verification/Consent.tsx. Ba lựa chọn tắt ban đầu cho xem video kèm tiếng, đọc hội thoại và cải thiện mô hình. Chỉ tác động hồ sơ này, ghi lịch sử thay đổi. Rút quyền hoặc xóa làm mất truy cập.
- [x] T002 [US1] Kiểm thử tại frontend/tests/frontend.mjs. Bật cải thiện mô hình không mở video. Bật video không mở chat. Khi rút quyền, mở lại ca không thấy nội dung đã rút.
- [x] T003 [US1] Nối backend/004 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi chủ tại frontend/tests/frontend.mjs. [Bằng chứng HTTPS](../../../reports/acceptance.md) qua frontend.mjs --https và server.mjs.

Thứ tự T001 → T002 → T003. [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

T001 và T002 áp dụng cho dữ liệu mẫu trong một tab. [Kiểm thử giao diện](../../../reports/acceptance.md). T003 cần kiểm chứng độc lập trên dịch vụ.
