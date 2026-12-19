# Công việc · Sức khỏe dịch vụ và giám sát vận hành

## Bằng chứng hoàn thành

19/12/2026 · **TESTED_SYNTHETIC**, nhánh feature/008-system-monitoring. [Báo cáo](../../../reports/backend-008.md) · [Tích hợp và giới hạn](integration.md) · [OpenAPI](contracts/monitoring.openapi.json). T001–T006 qua API/PostgreSQL/Chromium; T007–T008 có một worker CPU, n=6, đủ ba dãy phân vị và lý do tài nguyên thiếu. 110/110 ca hồi quy qua; hai ca bổ sung kiểm lại qua, không cộng trùng. A20 2/4 worker và mất DB dưới tải NOT_RUN; không đóng 001 T009, 010 IN07 hoặc operations/001. Không sửa agent/training.

- [x] T001 [US1] FR-01, FR-02 · Triển khai tại backend/app/monitoring/overview.py. Bổ sung dữ liệu cho monitoring/overview và traces. Tách số hồ sơ với số lần chốt, độ trễ theo thiết bị, độ phủ kênh, thử lại và trùng. Đánh dấu partial nếu thiếu dữ liệu. Lọc theo tổ chức và operator, tách dữ liệu dựng và loại nội dung riêng.
- [x] T002 [US1] FR-01, FR-02 · SC-01, SC-02 · Kiểm thử tại backend/tests/test_system_monitoring.py. Với 3 ca, 4 lần chốt và 2 lần timeout trên cùng một ca phải trả 1 ca lỗi, 2 lỗi. Mất nguồn telemetry không hiện chỉ số 0 giả. Không trộn sự kiện synthetic vào số liệu thực.
- [x] T003 [US1] FR-02 · SC-02 · Nối operations/001 và backend/006 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi tổ chức tại backend/tests/test_system_monitoring.py. Ghi bằng chứng ở reports/acceptance.md.

Đo trước bằng T007–T008. T001–T006 thuộc P2, dùng lại bộ tính của US3. [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

[Ma trận đối chiếu API](../contract-tests.md) · [Hợp đồng](../contracts-v2.md)

## US2 · Vận hành

- [x] T004 [US2] FR-03 · Trong backend/app/monitoring/overview.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Công bố thời điểm quan sát, mẫu số, phạm vi thiết bị, gói và chỉ số thiếu. Không biến thiếu số liệu thành độ trễ bằng 0.
- [x] T005 [US2] FR-04 · Trong backend/app/monitoring/overview.py xử lý thay đổi trạng thái. Phân biệt sự kiện trước tiếp nhận, số hồ sơ, lần chốt và số lỗi. Khử lặp trước tổng hợp và giữ trace đã lược.
- [x] T006 [US2] FR-03, FR-04 · Kiểm SC-03 và SC-04 tại backend/tests/test_monitoring_denominators.py với MO01–03, A20–22, DB10, CT08. Lưu kết quả đã lược trong reports/acceptance.md.

## US3 · Báo cáo nội bộ

- [x] T007 [US3] FR-05, FR-03, FR-04 · Thu sự kiện và tính chỉ số tại backend/app/monitoring/metrics.py. Đo một worker trước, dùng lại lúc 001 T009 tạo tải A20.
- [x] T008 [US3] FR-05 · SC-05 · Kiểm mẫu số, p50/p95, thiết bị và tài nguyên tại backend/tests/test_monitoring_denominators.py. Ghi kết quả một worker và trạng thái riêng của A20 tại reports/acceptance.md. Chưa chạy 2/4 worker thì không đóng 001 T009.
