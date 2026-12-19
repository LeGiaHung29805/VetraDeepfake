# Công việc · Tiếp nhận và phản hồi chuyên viên

- [x] T001 [US1] FR-01, FR-02 · Triển khai tại backend/app/feedback_review/cases.py. Tối đa một yêu cầu hoạt động cho mỗi lần chốt. Tiếp nhận nguyên tử. Tách quyền theo bản chốt, kiểm mã lý do và cấm tác động P1 hoặc KB. Chỉ chuyên viên được giao có quyền đọc theo từng phạm vi. Hoàn tất, hủy, mở lại hoặc rút hết quyền làm đóng truy cập.
- [x] T002 [US1] FR-01, FR-02 · SC-01, SC-02 · Kiểm thử tại backend/tests/test_human_review.py. Hai người nhận cùng lúc chỉ một người thắng. Gửi lại cùng khóa không sinh phản hồi thứ hai. Rút video vẫn cho đọc chat nếu còn quyền. Chốt lại không nhận nhầm ý kiến cũ. P1 không đổi.
- [x] T003 [US1] FR-02 · SC-02 · Nối backend/002, 004–006 và frontend/006 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi chủ tại backend/tests/test_human_review.py. Ghi bằng chứng ở reports/acceptance.md.

Thứ tự đã triển khai trong phạm vi chat đã xác nhận: T001 → T004–T005 → T002 → T003 → T006. [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

[Ma trận đối chiếu API](../contract-tests.md) · [Hợp đồng](../contracts-v2.md)

## US2 · Chuyên viên

- [x] T004 [US2] FR-03 · Trong backend/app/feedback_review/cases.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Chỉ nhận yêu cầu cho bản chốt hiện hành có ít nhất một phạm vi xem còn dùng được. Đóng rồi không nhận lại cùng bản. Sau hủy có thể gửi yêu cầu mới nếu còn điều kiện.
- [x] T005 [US2] FR-04 · Trong backend/app/feedback_review/cases.py xử lý thay đổi trạng thái. Chỉ người được giao mới được chốt nhận định có cấu trúc. Phản hồi tới đúng bản, thông báo một lần.
- [x] T006 [US2] FR-03, FR-04 · Kiểm SC-03 và SC-04 tại backend/tests/test_review_races.py với RV01–05, DB07, CT04. Lưu kết quả đã lược trong reports/acceptance.md.

**19/12/2026 · TESTED_SYNTHETIC** · [Bằng chứng](../../../reports/backend-007.md) · [Phạm vi API và UI](integration.md). T001–T006 kiểm bằng hai phiên chuyên viên và nguồn dựng; frontend/006 T003 đã nối HTTPS. Nguồn triển khai chỉ có chat đã xác nhận. RV05 kiểm độc lập hai quyền với adapter media dựng, không coi là nghiệm thu byte/stream EV02, EV04 của 005. Chưa mở media chuyên viên từ xa, chưa kiểm dữ liệu thật.
