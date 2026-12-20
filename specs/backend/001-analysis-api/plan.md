# Kế hoạch · Nhận video và quản lý vòng đời tác vụ

## Đầu vào và ranh giới

Dùng nền 009 cùng danh tính thử của 004 để kiểm hợp đồng. Chỉ nối inference thật khi có [gói đã kiểm từ training/004](../../training/004-fusion-evaluation/tasks.md). Đối chiếu 03 Protocol, 04 Architecture, ENG03_OpenAPI_v4.4.json. Upload quá lớn trả 413, không hỗ trợ trả 415; worker khởi động lại không tạo hai kết quả cuối.

## Trình tự triển khai

### 1. Trong backend/ triển khai health/ready, xác thực theo security của OpenAPI và lưu quyền sở hữu request_id.

Kiểm tra trước khi tiếp tục: Kiểm thử ready khi model thiếu; người dùng thứ hai không thể đọc, xóa hoặc liệt kê hồ sơ của người thứ nhất.

### 2. Nhận Media, kiểm kích thước 30 MiB, định dạng, thời lượng 30 giây và giới hạn điểm ảnh; tạo job và trả Accepted 202.

Kiểm tra trước khi tiếp tục: Gửi fixture hợp lệ nhận request_id; tệp bị từ chối không vào hàng đợi.

### 3. Nối worker với bộ suy luận [010](../010-inference-integration/plan.md); lưu kết quả và snapshot phiên bản trong một giao dịch; xử lý hủy và thu hồi tệp.

Kiểm tra trước khi tiếp tục: Poll job thấy trạng thái cuối; retry sau sự cố không nhân bản kết quả; DELETE 202 không cho worker hồi sinh hồ sơ.

### 4. Đưa danh sách lịch sử phân trang và ánh xạ lỗi vào tests/contracts/.

Kiểm tra trước khi tiếp tục: Response khớp Assessment/Page/Error và phân biệt trạng thái job với technical.status.

## Giao dịch và điểm khôi phục

Hàng đợi chỉ nhìn thấy job sau khi đã ghi ownership và phiên bản gói xử lý. Worker dùng lease; thao tác hoàn tất kiểm tra lease và trạng thái trước khi ghi. Khi nhận DELETE giữa hai lần poll, lưu trạng thái hủy trước khi thu hồi tệp. Kiểm bằng hai user dùng cùng nội dung byte, hai worker và một worker trả muộn.

Đối chiếu A01, A02, A16, A19 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Bàn giao

Dịch vụ /analyze, /jobs, /assessments, /health và /ready có contract test. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.

## Tích hợp US2 với nền lưu trữ

- Phân luồng lỗi theo giai đoạn. Trước khi cấp mã dùng trace_id. Đọc multipart theo giới hạn byte thực, kiểm chữ ký và stream thay vì tin MIME. Quyết định chấp nhận sau probe. Nếu phát hiện lỗi decode muộn thì job FAILED có reason_code. Không biến lỗi môi trường thành ABSTAIN.
- Kiểm gói theo manifest, quyền, pipeline_id, transform và calibration trước công bố. Sai hash hoặc gói tổng hợp trên đường thật làm ready không đạt. Không nhận clip.json do trình duyệt gửi như kết quả của worker.
- Kiểm Ready khi mất DB hoặc gói, kiểm queue khi đầy. Dùng Location của 202 để poll có giãn lần, dừng ở trạng thái cuối hoặc mất quyền. Xem [giao dịch nhận việc](../009-backend-foundation/plan.md).

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Kiểm bằng mẫu tại `backend/tests/test_analysis_lifecycle.py` với A01–A03, A19, DB01–02, DB08, DB11. Ghi riêng phần chưa thể chạy.

## US3 · Đường suy luận thật

001 sở hữu tiếp nhận và biên HTTP, [010](../010-inference-integration/contracts/inference.md) sở hữu nạp gói, chấm và kiểm đầu ra. Ghim ở giao dịch nhận, đối chiếu lại lúc ghi P1. Dùng kho riêng và [chính sách 009](../009-backend-foundation/lifecycle.md) trước khi truyền dữ liệu cho worker. Chặn clip riêng ở chế độ mẫu. T003 chỉ đóng sau IN01–06 cho đường phân tích thật, gồm kiểm bất biến ở tầng lưu trữ. Kiểm UI của 002 riêng.

A20 do [008](../008-system-monitoring/plan.md) tổng hợp. Dùng cùng tập, thiết bị, gói và tải gửi khi thay số worker, công bố ngân sách trước đo. Không suy P95 từ unit test hoặc truy vấn trên bảng rỗng. Thử cả mất DB lúc ready và lúc nhận mới.

## Triển khai kiểm US3 ·20/12/2026

[Runtime và bằng chứng](../../../reports/backend-001-readiness-load.md) đã nối readiness với tiếp nhận, giữ intent trước kiểm phụ thuộc, giới hạn queue và số worker cấu hình. Chế độ real chặn503, không cấp điểm mẫu. Workspace chỉ kiểm I/O và container tổng hợp, không mở media riêng. Không thêm bảng để thay thế thiết kế pin/quyền/retention của009/010.010 sẽ cung cấp gate bundle và kho theo hồ sơ; cần giữ ranh giới này khi mở đường thật.

Load harness `backend/tests/test_analysis_load.py` dùng cùng workload và008 tổng hợp, đo1/2/4 luồng CPU. Giữ heartbeat riêng cho từng worker; metadata HTTP/worker dùng cùng cấu hình. Chạy lại với inference thật sau010, ghi ngân sách trước đo và tách lỗi/rejection khỏi latency mẫu hoàn tất. T008–T009 giữ phần nghiệm thu thật BLOCKED.
