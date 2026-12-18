# Công việc · Âm thanh và lời thoại

- [x] T001 [US1] Triển khai tại frontend/src/features/evidence/CaseEvidence.tsx. Chọn Giọng nói để xem dạng sóng từ tệp đang mở và phát giới hạn trong đoạn. Nội dung ghi nguồn và thời điểm. Đồng bộ chỉ đưa nhận xét có căn cứ.
- [x] T002 [US1] Kiểm thử tại frontend/tests/frontend.mjs. Ca 01 tua tới 6 giây và dừng ở cuối đoạn. Ca 02 bắt đầu tại 0. Ca 08 không có nút nghe hay dạng sóng giả.
- [ ] T003 [US1] Nối backend/005 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi chủ tại frontend/tests/frontend.mjs. Ghi bằng chứng ở reports/acceptance.md.

Thứ tự T001 → T002 → T003. [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

T001 và T002 áp dụng cho dữ liệu mẫu trong một tab. [Kiểm thử giao diện](../../../reports/acceptance.md). T003 cần kiểm chứng độc lập trên dịch vụ.
