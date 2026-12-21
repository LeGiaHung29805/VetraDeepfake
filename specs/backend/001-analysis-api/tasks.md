# Công việc · Nhận video và quản lý vòng đời tác vụ

20/12/2026 · [Bằng chứng](../../../reports/acceptance.md) · [Chạy thử](../../../backend/RUNBOOK.md). Worker đã giải mã video mẫu, ghim gói và ghi kết quả mô phỏng. T003 còn mở; T008–T009 đã có triển khai/đo đường mẫu, giữ mở nghiệm thu US3 thật do thiếu010 T005 và gói được duyệt. Xem [báo cáo001](../../../reports/backend-001-readiness-load.md). T003 cần [010 T012](../010-inference-integration/tasks.md) trên gói đã kiểm từ training/004. Các dấu hoàn tất chỉ áp dụng cho đường mẫu.

T001–T002 mở đường kiểm bằng mẫu cho T004–T007. T003 phụ thuộc [010](../010-inference-integration/tasks.md). Xem [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [x] T001 [US1] FR-01 · SC-01 · Trong backend/ triển khai health/ready, xác thực theo security của OpenAPI và lưu quyền sở hữu request_id.
  - Kiểm tra · Kiểm thử ready khi model thiếu; người dùng thứ hai không thể đọc, xóa hoặc liệt kê hồ sơ của người thứ nhất.
- [x] T002 [US1] FR-02 · SC-02 · Nhận Media trong danh sách mẫu, kiểm kích thước 30 MiB, định dạng, thời lượng 30 giây và giới hạn điểm ảnh; tạo job và trả Accepted 202.
  - Kiểm tra · Gửi fixture hợp lệ nhận request_id; tệp bị từ chối không vào hàng đợi.
- [ ] T003 [US1] FR-03 · SC-03 · Trong backend/app/jobs/runner.py nối worker với bộ suy luận [010](../010-inference-integration/plan.md); lưu kết quả và snapshot phiên bản trong một giao dịch; xử lý hủy và thu hồi tệp.
  - Kiểm tra · Poll job thấy trạng thái cuối; retry sau sự cố không nhân bản kết quả; DELETE 202 không cho worker hồi sinh hồ sơ.
  - Tiến độ 010 US3: đã nối run_inference_once, snapshot m14, heartbeat/generation/ghi nguyên tử/dọn crash; IN05–07 dựng và HTTPS thử đã đạt. Chỉ Windows CPU/một worker TEST_ONLY; không có native adapter mặc định. Giữ T003 mở tới khi 010 T012 được kiểm trên gói/clip được duyệt. [Bằng chứng](../../../reports/backend-010-us3.md).
- [x] T004 [US1] FR-04 · SC-04 · Kiểm lịch sử phân trang và ánh xạ lỗi tại tests/contracts/test_analysis_api.py.
  - Kiểm tra · Response khớp Assessment/Page/Error và phân biệt trạng thái job với technical.status.

**Bàn giao US1** · Dịch vụ /analyze, /jobs, /assessments, /health và /ready có contract test.

## US2 · Dịch vụ và lịch sử

- [x] T005 [US2] FR-05 · Trong backend/app/analysis/service.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Phân biệt yêu cầu bị từ chối trước tiếp nhận, lỗi trong lúc xử lý và kết quả thiếu tín hiệu. Giữ mã khi gửi lại cùng ý định.
- [x] T006 [US2] FR-06 · Trong backend/app/analysis/service.py xử lý thay đổi trạng thái. Cho phép mở lại kết quả sau khi video hết hạn. Xóa làm mất truy cập ngay cả khi worker cũ đang chạy.
- [x] T007 [US2] FR-05, FR-06 · Kiểm bằng mẫu SC-05 và SC-06 tại backend/tests/test_analysis_lifecycle.py với A01–02, A19 và phần mẫu A03, DB01–02, DB08, DB11. B1/B2 mới kiểm bằng bộ giả ở tầng lưu trữ. Lưu kết quả đã lược trong reports/acceptance.md.

## US3 · Tích hợp và đo

- [ ] T008 [US3] FR-07 · SC-07 · Kiểm môi trường, probe các container và kho riêng tại backend/app/analysis/service.py và backend/tests/test_analysis_lifecycle.py. Đối chiếu 009 T022 và 010 T005 trước T003.
  - Đã kiểm: Runtime, fail-closed real, policy/gói, probe/giải mã MP4/MOV/WebM, I/O workspace riêng,503 trước request_id và frontend. Workspace probe chưa thay kho media thật.
  - BLOCKED:010 T005 và gói thật được duyệt; chưa nghiệm thu phân quyền kho media thật theo hồ sơ.
- [ ] T009 [US3] FR-08 · SC-08 · Hoàn tất A20 với 008 T007 tại backend/tests/test_analysis_load.py. Báo riêng giới hạn tải, 429, mất DB và P95 trong reports/acceptance.md. T007 chỉ kiểm hàng đầy của phần A20.
  - Đã kiểm: load12 mẫu cùng tải1/2/4 worker,008 tổng hợp P95/n/missing, queue cạnh tranh429 và mất kết nối DB503/rollback/phục hồi; frontend giữ intent và polling. [Kết quả](../../../reports/backend-001-readiness-load.md).
  - BLOCKED: A20 inference thật/010 IN07, corpus/budget vận hành. Không đóng toàn bộ task bằng kết quả mẫu.
