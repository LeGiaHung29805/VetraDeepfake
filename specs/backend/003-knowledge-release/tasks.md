# Công việc · Duyệt nguồn, xuất bản và thu hồi tri thức

## Bằng chứng US3

19/12/2026 · TESTED_SYNTHETIC, nhánh feature/003-knowledge-release. [Thiết kế và giới hạn](integration.md) · [Báo cáo](../../../reports/backend-003.md). T007–T008 qua A09/A12–14/DB06 và ca 01/03/10/14; 128/128 hồi quy, năm luồng HTTPS, năm ca bổ sung kiểm lại. m09 đã áp dụng hai DB, mỗi bên 63 bảng, có dump trước nâng. T001–T006 vẫn hoãn; chưa nghiệm thu scan/index ngoài/nguồn thật hoặc vòng duyệt trực tuyến.

Làm US3 trước. T001–T006 hoãn đến khi có nhu cầu quản trị toàn bộ quy trình. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] FR-01 · SC-01 · Trong backend/ thực hiện đăng ký nguồn, scan, poll scan và proposals; lưu quyền dùng, hash và dấu vết trùng.
  - Kiểm tra · Quét S03 hai lần có một đề xuất; nguồn S04 thiếu quyền không vào hàng xuất bản.
- [ ] T002 [US1] FR-02 · SC-02 · Tạo test, review và feedback/review theo vai trò; ghi ca khẳng định, phủ định và expected_version.
  - Kiểm tra · K05 qua cả ca dương/âm mới đủ điều kiện duyệt; quyền editor không thể tự phát hành.
- [ ] T003 [US1] FR-03 · SC-03 · Triển khai publish/releases/revoke/rollback và UI quản trị tương ứng; ghim release theo lần kiểm tra.
  - Kiểm tra · Với ca 14, hồ sơ cũ hiện R1, kiểm tra mới dùng R2 và P1 giữ 0,62 trong demo; thu hồi K05 chặn truy xuất ở cả hai bản.

**Bàn giao US1** · Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi.

## US2 · Phát hành

- [ ] T004 [US2] FR-04 · Trong backend/app/knowledge_releases/service.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Chỉ đưa mã chủ đề có đồng ý vào hàng chờ. Nội dung dùng lại cần nguồn độc lập, kiểm riêng tư, ca loại trừ và người duyệt khác người soạn.
- [ ] T005 [US2] FR-05 · Trong backend/app/knowledge_releases/service.py xử lý thay đổi trạng thái. Phiên cũ giữ đồng bộ thẻ, câu hỏi và chỉ mục. Thu hồi có hiệu lực ngay cả với alias và câu dẫn xuất.
- [ ] T006 [US2] FR-04, FR-05 · Kiểm SC-04 và SC-05 tại backend/tests/test_release_integrity.py với A09–14, UI02–04, DB06, CT06. Lưu kết quả đã lược trong reports/acceptance.md.

## US3 · Bộ thủ công

- [x] T007 [US3] FR-06 · Kiểm manifest thủ công, bản ghim, nguồn, người duyệt, hạn, thu hồi và phương án dự phòng tại backend/app/knowledge_releases/service.py. Nối bộ đọc theo phiên bản ở backend/app/verification/service.py.
- [x] T008 [US3] FR-06 · SC-06 · Chạy A09, A12–14 và DB06 trên bộ thủ công tại backend/tests/test_release_integrity.py. Ghi riêng kết quả và phần API chưa bật trong reports/acceptance.md.
