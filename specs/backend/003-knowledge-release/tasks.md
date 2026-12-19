# Công việc · Duyệt nguồn, xuất bản và thu hồi tri thức

## Bằng chứng hiện hành US1–US3

19/12/2026 · TESTED_SYNTHETIC, nhánh `feature/knowledge-management-workflow`. [Thiết kế m10](workflow.md) · [Báo cáo](../../../reports/knowledge-management-workflow.md). 141/141 hồi quy qua, gồm 11 ca workflow và sáu luồng HTTPS. SC-01–05, A09–14, UI02–04, DB06 và CT06 được kiểm trên nguồn tổng hợp; không nghiệm thu nguồn thật, crawl web, chỉ mục ngữ nghĩa hoặc tải lớn. Bằng chứng US3 trước đó giữ tại [báo cáo lịch sử](../../../reports/backend-003.md).

US3 đã làm trước. Yêu cầu hiện tại mở T001–T006 và kết nối frontend. Mỗi task bên dưới đã có bằng chứng độc lập trong test_knowledge_workflow.py, test_release_integrity.py, test_browser.py và kiểm hợp đồng; không cộng các lần chạy lại thành số ca mới.

- [x] T001 [US1] FR-01 · SC-01 · Trong backend/ thực hiện đăng ký nguồn, scan, poll scan và proposals; lưu quyền dùng, hash và dấu vết trùng.
  - Kiểm tra · Quét S03 hai lần có một đề xuất; nguồn S04 thiếu quyền không vào hàng xuất bản.
- [x] T002 [US1] FR-02 · SC-02 · Tạo test, review và feedback/review theo vai trò; ghi ca khẳng định, phủ định và expected_version.
  - Kiểm tra · K05 qua cả ca dương/âm mới đủ điều kiện duyệt; quyền editor không thể tự phát hành.
- [x] T003 [US1] FR-03 · SC-03 · Triển khai publish/releases/revoke/rollback và UI quản trị tương ứng; ghim release theo lần kiểm tra.
  - Kiểm tra · Với ca 14, hồ sơ cũ hiện R1, kiểm tra mới dùng R2 và P1 giữ 0,62 trong demo; thu hồi K05 chặn truy xuất ở cả hai bản.

**Bàn giao US1** · Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi.

## US2 · Phát hành

- [x] T004 [US2] FR-04 · Trong backend/app/knowledge_review/workflow.py và bộ đọc knowledge_releases/service.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Chỉ đưa mã chủ đề có đồng ý vào hàng chờ. Nội dung dùng lại cần nguồn độc lập, kiểm riêng tư, ca loại trừ và người duyệt khác người soạn.
- [x] T005 [US2] FR-05 · Trong knowledge_review/workflow.py và knowledge_releases/service.py xử lý thay đổi trạng thái. Phiên cũ giữ đồng bộ thẻ, câu hỏi và chỉ mục. Thu hồi có hiệu lực ngay cả với alias và câu dẫn xuất.
- [x] T006 [US2] FR-04, FR-05 · Kiểm SC-04 và SC-05 tại backend/tests/test_knowledge_workflow.py cùng test_release_integrity.py với A09–14, UI02–04, DB06, CT06. Lưu kết quả đã lược trong reports/acceptance.md.

## US3 · Bộ thủ công

- [x] T007 [US3] FR-06 · Kiểm manifest thủ công, bản ghim, nguồn, người duyệt, hạn, thu hồi và phương án dự phòng tại backend/app/knowledge_releases/service.py. Nối bộ đọc theo phiên bản ở backend/app/verification/service.py.
- [x] T008 [US3] FR-06 · SC-06 · Chạy A09, A12–14 và DB06 trên bộ thủ công tại backend/tests/test_release_integrity.py. Ghi riêng kết quả và phần API chưa bật trong reports/acceptance.md.
