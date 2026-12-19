# Kế hoạch · Sức khỏe dịch vụ và giám sát vận hành

**[Tích hợp đã triển khai](integration.md)** · [Bằng chứng](../../../reports/backend-008.md): 110/110 hồi quy, PostgreSQL m08, frontend HTTPS và số đo một worker CPU fixture. 001 T009, 010 IN07 và operations/001 giữ điều kiện còn mở riêng.

## Summary

Người vận hành phát hiện suy giảm và truy vết từ bộ đếm đến các ca bị ảnh hưởng.

## Technical Context

[Hợp đồng dịch vụ](../contracts-v2.md) · Điểm triển khai dự kiến tại backend/app/monitoring/overview.py. Dịch vụ Python, PostgreSQL, kiểm quyền ở từng tài nguyên và kiểm thử hợp đồng độc lập với worker ML.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Đo nội bộ ngay từ 001, 002 và 010. Khi công bố API dùng schema gốc, bộ lọc 006 và các nguồn đã tích hợp. Operations/001 nghiệm thu cuối.
2. Bổ sung dữ liệu cho monitoring/overview và traces. Tách số hồ sơ với số lần chốt, độ trễ theo thiết bị, độ phủ kênh, thử lại và trùng. Đánh dấu partial nếu thiếu dữ liệu.
3. Kiểm tại backend/tests/test_system_monitoring.py. Với 3 ca, 4 lần chốt và 2 lần timeout trên cùng một ca phải trả 1 ca lỗi, 2 lỗi. Mất nguồn telemetry không hiện chỉ số 0 giả. Không trộn sự kiện synthetic vào số liệu thực.
4. Thử truy cập chéo tổ chức và mất quyền operator. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)

## Tích hợp US2 với nền lưu trữ

- Dựng cùng đường dẫn monitoring của operations/001. Đọc cửa sổ UTC [from,before) theo lúc mở. Attempt bị từ chối dùng thời điểm nhận và báo nhóm riêng. Thuộc tính synthetic do môi trường và bundle xác định.
- Tổng hợp theo nguồn trước khi nối. Đếm DISTINCT request_id cho ca, (request_id,revision) từ finalizations cho lượt chốt, event_id cho lỗi. Tách retry thật và duplicate. Chỉ tính coverage khi quan sát được kênh. Không dùng thời gian timeout thay độ trễ thành công.
- Đối soát trace mẫu từ cổng nhận tới chốt. Chỉ hiện trường được phép, có as_of và missing_sources. Tín hiệu mất làm hạ mức tin cậy báo cáo. Không tự promote model hoặc thay đổi KB.

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Nghiệm thu độc lập tại `backend/tests/test_monitoring_denominators.py` với MO01–03, A20–22, DB10, CT08. Ghi riêng phần chưa thể chạy.

## US3 · Đo trước khi có dashboard

008 sở hữu cách tính và báo cáo nội bộ. 001 T009 tạo tải A20. 010 IN07 cung cấp số đo suy luận. operations/001 T001 sở hữu đường dẫn v4.4, promote và rollback. T002 của operations dùng lại bộ tính 008 để nghiệm thu.

Tách môi trường và nhóm theo gói, thiết bị, số worker. Báo số nhận, hoàn tất, timeout, từ chối, lỗi và số thiếu đo. Với mỗi ca thành công đo từ nhận đến bắt đầu xử lý, từ bắt đầu đến hoàn tất và từ nhận đến hoàn tất. Tính phân vị riêng trên mỗi dãy bằng hạng ceil(p × n) theo [quy tắc](../contracts-v2.md). Không cộng hai P95. Thiếu mẫu hợp lệ trả null và n=0. Ngân sách tải do đợt đo công bố trước, thiếu thì chỉ báo quan sát.
