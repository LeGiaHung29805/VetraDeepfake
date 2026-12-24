# Kế hoạch · Agent 008

24/12/2026 · `feature/agent-008-vee-monitoring` · [Đặc tả](spec.md) · [Hồ sơ M01](quickstart.md) · [Công việc](tasks.md). Đã duyệt. [Bằng chứng triển khai](../../../reports/vee-monitoring.md).

## Summary

Làm dọc một trace M01 trên màn hình hiện hữu trước khi mở rộng thống kê. Dùng m15, m17, m18 làm nguồn số liệu nghiệp vụ, thêm dữ liệu quan sát tối thiểu tại nơi biết lý do. [Đối chiếu FIN19](research.md) · [Mô hình](data-model.md) · [Hợp đồng đề xuất](contracts/monitoring.md).

## Technical Context

Giữ FastAPI, SQLAlchemy, PostgreSQL và giao diện React/TypeScript hiện hữu. Đo trên localhost với fixture đã có, pytest, kiểm hợp đồng và Chromium. Không thêm dịch vụ, kết nối mới trên đường PAUSE hoặc cấu hình gọi ngoài. Dùng lại giới hạn 008. Không yêu cầu worker mô hình.

## Constitution Check

| Nguyên tắc | Kiểm trước và sau thiết kế |
|---|---|
| Quyền dữ liệu | Mẫu cục bộ. Chỉ mã trong danh sách cho phép. Thu hồi và xóa kế thừa 004/009 |
| Độc lập P1 | Dùng mốc P1 đã lưu. Không ghi ngược, không dùng Shadow chọn hành động |
| Tái lập | Khóa mốc nguồn, cờ, đầu vào, kết quả kỳ vọng và phần thiếu ở M01 |
| Hợp đồng và quyền | Phiên bản đọc riêng, kiểm v4.4, ops-v2, ops-v3, bearer và web, chặn chéo tổ chức |
| Nghiệm thu theo bước | Thiết kế đã duyệt. Kiểm từng câu chuyện với bằng chứng riêng. Không đóng các mốc 007 và Operations |

Rà thiết kế đáp ứng năm nguyên tắc. Bằng chứng thực thi thuộc các task còn mở.

## Project Structure

1. **Nguồn và đường ghi**. Trong `backend/app/vee` lấy kết quả đã tính của phiên, luật, bộ chọn câu và thẻ. Tạo lô quan sát có số thứ tự và mã lý do tại nhánh thực thi. Ghi lô sau phản hồi trong giao dịch riêng, kiểm hạn, khóa ngoại và giới hạn chờ. Chỉ dùng savepoint để bảo toàn mốc chấp nhận khi rút EXPLAIN. Không che lỗi nghiệp vụ hoặc ghi bước của lệnh đã hủy. Không khóa kho để ghi trace. Phân biệt mốc tạo phản hồi và mốc gửi thực sự.
2. **Dữ liệu bổ sung**. Đề xuất bảng `vee_monitoring_steps` trong migration tiến tới kế tiếp, khóa theo [mô hình](data-model.md), FK hồ sơ ON DELETE CASCADE, chặn ghi muộn, chỉ cấp đọc/thêm tối thiểu. Chỉ mục theo hồ sơ, thời gian và khóa chống lặp. Mã kiểu đóng, không có cột nội dung tự do. Lỗi đo không làm đổi phản hồi. Không sửa `monitoring_events` đã khóa, không backfill bằng suy luận.
3. **Đọc**. `backend/app/monitoring` dùng projection riêng cho ops-v3. Lọc lứa trước, truy vấn theo tập, giới hạn và hạ partial từng nguồn. Chỉ chiếu cột đã lược, tránh đưa snapshot vào ứng dụng đọc. GET monitoring không ghi telemetry nghiệp vụ. Thay đổi hợp đồng trong `specs/backend/008-system-monitoring/contracts/monitoring.openapi.json` và các bản 009 chịu ảnh hưởng khi triển khai.
4. **Giao diện**. `frontend/src/features/admin/monitoring` thêm mục Vee V2 trong Sức khỏe dịch vụ. Hàng đầu ghi lứa, nguồn mẫu/thật, số phiên, từng chốt và hiện đã chốt. Tiếp theo là hỏi/dừng, kho, Shadow, EXPLAIN và độ trễ. Nhóm cũ ghi “Xác minh cũ” cho chốt, thẻ và explain_calls, giải thích mẫu số toàn lứa của unfinalized_cases. Ẩn số này khỏi tóm tắt Vee. Bộ lọc liên kết ghi rõ không thay mẫu số.
5. **Chi tiết**. Một danh sách theo thời điểm có nhãn nguồn. Mỗi dòng tóm tắt hành động và lý do, mở rộng xem mã, phiên bản, việc và thời lượng. Dùng chữ và biểu tượng, không chỉ dựa vào màu. Trên 360 px xếp dọc, dùng bàn phím, trả focus về ca khi đóng. Cờ thiếu nguồn và cắt danh sách luôn nhìn thấy.
6. **Tải lại**. Giữ poll 15 giây khi đang xem và làm mới khi quay lại. Hủy và bỏ phản hồi cũ khi đổi bộ lọc, hồ sơ hoặc phiên. 401/403 xóa màn hình, 404 gỡ trace. Lỗi tạm thời chỉ giữ tổng cũ đã lược trong cùng phiên và lứa với nhãn thời điểm, ẩn chi tiết nhạy cảm. Không lưu trace ra localStorage. 406 khi máy chủ chỉ có v2 thì đọc v2 một lần và báo “Chưa hỗ trợ Vee”, không điền 0.

## Kiểm chứng và quay lui

- Kiểm M01 trước và sau, rồi M02–M11. Giữ đối chứng HTTP và Chromium riêng. Kiểm 200/201 dòng, 5.000/5.001 hồ sơ, 50.000/50.001 hàng, giới hạn 20 liên kết và truy vấn không tăng tuyến tính theo từng hồ sơ. Kiểm migration trên schema thử riêng theo runbook.
- Theo [M001-04](../../../reports/vee-early-pause.md), đo lại cả hai chế độ kết nối, 5 cặp làm nóng rồi 160 cặp đảo thứ tự mỗi cấu hình, cùng dữ kiện. Giữ đối chứng Shadow/V2, thêm đo bật/tắt quan sát trên cùng cấu hình Shadow. Tăng P95 = 100 × (P95 bật / P95 tắt − 1), trần đề xuất 10% cho từng phép so. Thử chặn kho bằng sự kiện đồng bộ. Không lấy thời gian giả lập làm SLO.
- Nếu thay đổi P1, luật, quyền, ngân sách, chậm cảnh báo vượt trần, sai mẫu số hoặc lộ dữ liệu, dừng mở rộng. Tắt thu mới, đưa UI về ops-v2, giữ nhãn phạm vi cũ, dùng backend tương thích. Giữ nguyên dữ liệu theo TTL, không downgrade, không phát lại tác vụ. Kiểm lại quyền, purge và M01 trên đường cũ.

## Complexity Tracking

Hai phần mới có lý do cụ thể. Mã lý do và lần đọc bổ sung chưa có trong lịch sử phiên nên cần nguồn đo riêng. Hợp đồng đóng yêu cầu phiên bản opt-in. Không dựng dashboard hay hàng đợi độc lập.

## T018–T023

Tính phần tóm tắt từ các mốc đã lược quyền trước cắt. Thêm số đo đơn điệu tại đường gửi phản hồi Vee, ghi sau phản hồi bằng lô m19 hiện hữu. Giữ nguyên nghiệp vụ, hợp đồng cũ và migration. Dùng schema tạm trên vetra_test để kiểm biên thực. Giả lập lỗi mở kết nối của riêng ứng dụng thử, không dừng dịch vụ PostgreSQL dùng chung. Chạy tuần tự các nhóm dùng schema và benchmark.

## Kiểm lại độ ổn định M001-04

Dùng [quy trình M11](quickstart.md) cho ba vòng đầy đủ. Giữ cùng phép so khi bật/tắt Shadow và bật/tắt quan sát. Ghi thời gian từng lượt lấy kết nối cùng thứ tự trong cặp. Chạy chẩn đoán có đo SQL và đọc cấu hình riêng. Không đánh giá độ ổn định từ một vòng hoặc từ riêng những lượt chạy lại đạt.

Các endpoint Vee có giao dịch xác thực chung kiểm trực tiếp recovery_state và bảng inference_results trong giao dịch trước xác thực và xử lý. Chỉ dùng lại giá trị cấu hình tệp trong một lệnh. Không dùng lại kết quả phân quyền, trạng thái phục hồi hoặc kết nối cho công việc nền. Giữ scope function để kết thúc giao dịch trước phản hồi. Các API khác giữ kiểm tra ở middleware.
