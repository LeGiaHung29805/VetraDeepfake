# backend/008 · Sức khỏe dịch vụ và giám sát vận hành

**[Tích hợp đã triển khai](integration.md)** · [Bằng chứng](../../../reports/backend-008.md): 110/110 hồi quy, PostgreSQL m08, frontend HTTPS và số đo một worker CPU fixture. 001 T009, 010 IN07 và operations/001 giữ điều kiện còn mở riêng.

19/12/2026 · TESTED_SYNTHETIC · Bộ đo, dashboard và trace đã nối; một worker CPU fixture. Tải 2/4 worker và suy luận thật chưa chạy. · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P2

Người vận hành phát hiện suy giảm và truy vết từ bộ đếm đến các ca bị ảnh hưởng.

Kiểm độc lập bằng hai tổ chức, một người vận hành mỗi tổ chức và hai nguồn sự kiện thật, mô phỏng tách biệt.

## Requirements

- FR-01 · Bổ sung dữ liệu cho monitoring/overview và traces. Tách số hồ sơ với số lần chốt, độ trễ theo thiết bị, độ phủ kênh, thử lại và trùng. Đánh dấu partial nếu thiếu dữ liệu.
- FR-02 · Giới hạn trace theo tổ chức và quyền operator. Loại nội dung cá nhân và tách số liệu dựng. Đánh dấu nguồn thiếu ngay cả khi các nguồn còn lại vẫn trả kết quả.

## Key Entities

Lượt gửi, hồ sơ, lần chốt, sự kiện đo, mẫu số và trạng thái nguồn.

## Success Criteria

- SC-01 · Với 3 ca, 4 lần chốt và 2 lần timeout trên cùng một ca phải trả 1 ca lỗi, 2 lỗi. Mất nguồn telemetry không hiện chỉ số 0 giả. Không trộn sự kiện synthetic vào số liệu thực.
- SC-02 · Người vận hành tổ chức B không thể mở trace của A. Đổi bộ lọc không làm thay đổi điểm kỹ thuật.

## Điều kiện tích hợp

Đo nội bộ ngay từ 001, 002 và 010. Khi công bố API dùng schema gốc, bộ lọc 006 và các nguồn đã tích hợp. Operations/001 nghiệm thu cuối.

[Hợp đồng 004–008](../contracts-v2.md) · [Ca nghiệm thu](../contract-tests.md)

## US2 · Phân biệt lỗi dịch vụ và thiếu số đo (P2)

Người trực hệ thống cần phân biệt mất tín hiệu đo với dịch vụ không có lỗi, đồng thời tách ca mẫu khỏi ca thật.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-03 | Công bố thời điểm quan sát, mẫu số, phạm vi thiết bị, gói và chỉ số thiếu. Không biến thiếu số liệu thành độ trễ bằng 0. | SC-03 · Mất heartbeat trả partial kèm nguồn thiếu. Với 100, 200, 600 ms và một bản rỗng, P95 = 600 ms và n = 3. Không có mẫu hợp lệ trả null. |
| FR-04 | Phân biệt sự kiện trước tiếp nhận, số hồ sơ, lần chốt và số lỗi. Khử lặp trước tổng hợp và giữ trace đã lược. | SC-04 · Thêm một lần bị từ chối trước cấp mã và một event trùng không tăng số hồ sơ. Không lẫn mẫu tổng hợp vào cửa sổ thật. |

Đối chiếu MO01–03, A20–22, DB10, CT08 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).

## US3 · Đo hiệu năng của bản nghiên cứu (P1)

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-05 | Đo theo từng gói, thiết bị, số worker và nguồn dữ liệu. Tách thời gian đợi, xử lý và tổng thời gian. | SC-05 · Có báo cáo một worker, n hợp lệ, p50/p95, đỉnh RAM, VRAM nếu dùng GPU, lỗi, timeout và độ phủ. Trường thiếu có lý do. Kiểm A20 riêng với 1/2/4 worker. |
