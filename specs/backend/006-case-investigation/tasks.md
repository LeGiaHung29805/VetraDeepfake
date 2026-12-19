# Công việc · Danh sách người dùng và điều tra ca

**Review local trong Codex** · [Báo cáo sửa](../../../reports/backend-006-local-review.md): giữ list khi detail404, đúng filter khi retry, phân biệt lỗi/rỗng;32 snapshot nhỏ với tổng120.000 thành viên/operator. Kiểm UI thực và hồi quy quota/cạnh tranh, không thay migration hoặc agent/training.

[Kiểm thử trên mẫu](../../../reports/acceptance.md) · [Cách thử trên HTTPS](../../../backend/RUNBOOK.md)

**20/12/2026 · US1–US2 TESTED_SYNTHETIC** · [Báo cáo](../../../reports/backend-006-pagination.md): m12, snapshot/phân trang, xuất allowlist và frontend. Lượt rộng 184 đạt/1 lỗi schema/2 bỏ qua; sửa tên schema và kiểm lại 24/24, gồm hai bài tách cổng. Chờ review nhánh.

- [x] T001 [US1] FR-01, FR-02 · Triển khai tại backend/app/monitoring/cases.py. Giới hạn theo tổ chức, giữ bản ghim và P1 rỗng khi thiếu. Lọc theo thời điểm mở, mã giả danh, mã tình huống, rủi ro và lỗi. Chi tiết gắn trace, gói và bản phát hành. Không trả raw transcript, đường dẫn kho, nhận diện, thông tin đăng nhập hoặc câu trả lời.
- [x] T002 [US1] FR-01, FR-02 · SC-01, SC-02 · Kiểm chéo tổ chức, P1 rỗng và xuất theo danh sách cho phép tại backend/tests/test_case_investigation.py. Hai ca cùng clip có hai mã độc lập. Danh sách chỉ trả ca còn quyền theo bộ lọc. Kiểm phân trang ở SC-03. Xuất trước và sau thu hồi đều không có URL media. Ca đã xóa không còn trong chỉ mục.
- [x] T003 [US1] FR-02 · SC-02 · Nối backend/001, 002, 004 và frontend/004 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi chủ tại backend/tests/test_case_investigation.py. Ghi bằng chứng ở reports/acceptance.md.

Thứ tự T001 → T002 → T003 trong một tổ chức. T004–T006 đã kiểm snapshot và bản xuất mở rộng trên dữ liệu tổng hợp; xem [giới hạn](integration.md). [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

[Ma trận đối chiếu API](../contract-tests.md) · [Hợp đồng](../contracts-v2.md)

## US2 · Điều tra

- [x] T004 [US2] FR-03 · Trong backend/app/monitoring/cases.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Tìm trên mã giả danh trong tổ chức, lọc trước phân trang, phân biệt lần mở và lần chốt. Ca mới không làm xô lệch trang đang xem.
- [x] T005 [US2] FR-04 · Trong backend/app/monitoring/cases.py xử lý thay đổi trạng thái. Xuất tóm tắt dùng danh sách cho phép, loại mọi nội dung riêng dù vai trò khác đang được xem tệp.
- [x] T006 [US2] FR-03, FR-04 · Kiểm SC-03 và SC-04 tại backend/tests/test_case_pagination.py với OP01–02, A21, CT05, CT09. Lưu kết quả đã lược trong reports/acceptance.md.
