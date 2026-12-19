# Công việc · Chuyên viên kiểm tra kết quả

- [x] T001 [US1] Triển khai tại frontend/src/features/admin/Investigation.tsx. Ca đã chốt được gửi một yêu cầu mỗi lần chốt. Chuyên viên nhận, chọn kết quả và lý do có cấu trúc. Đánh dấu sai lệch không tự sửa P1, phát hành hoặc huấn luyện.
- [x] T002 [US1] Kiểm thử tại frontend/tests/frontend.mjs. Không cho gửi trùng hoặc xử lý sau khi rút quyền. Chủ hồ sơ thấy phản hồi đúng lần chốt. Sửa dữ kiện và chốt lại không gắn kết luận cũ vào lần mới.
- [x] T003 [US1] Nối backend/007 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi chủ tại frontend/tests/frontend.mjs. Ghi bằng chứng ở reports/acceptance.md.

Thứ tự T001 → T002 → T003. [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

T001 và T002 áp dụng cho dữ liệu mẫu trong một tab. [Kiểm thử giao diện](../../../reports/acceptance.md). T003 cần kiểm chứng độc lập trên dịch vụ.

**T003 · 19/12/2026 · TESTED_SYNTHETIC** · [API](../../../backend/tests/test_human_review.py), [đua](../../../backend/tests/test_review_races.py) và [Chromium HTTPS](../../../frontend/tests/human-review.mjs) đã kiểm. [Kết quả và giới hạn chat/media](../../../reports/backend-007.md). Luồng dịch vụ nằm trong src/features/human-review, tách khỏi bản mẫu trong tab.
