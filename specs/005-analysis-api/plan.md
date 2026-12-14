# Kế hoạch · Nhận video và quản lý vòng đời tác vụ

## Đầu vào và ranh giới

Hợp đồng v4.4 và gói inference đã định danh ở bước 004. Đối chiếu 03 Protocol, 04 Architecture, ENG03_OpenAPI_v4.4.json. Upload quá lớn trả 413, không hỗ trợ trả 415; worker khởi động lại không tạo hai kết quả cuối.

## Trình tự triển khai

### 1. Trong backend/ triển khai health/ready, xác thực theo security của OpenAPI và lưu quyền sở hữu request_id.

Kiểm tra trước khi tiếp tục: Kiểm thử ready khi model thiếu; người dùng thứ hai không thể đọc, xóa hoặc liệt kê hồ sơ của người thứ nhất.

### 2. Nhận Media, kiểm kích thước 30 MiB, định dạng, thời lượng 30 giây và giới hạn điểm ảnh; tạo job và trả Accepted 202.

Kiểm tra trước khi tiếp tục: Gửi fixture hợp lệ nhận request_id; tệp bị từ chối không vào hàng đợi.

### 3. Nối worker với engine bước 004; lưu kết quả và snapshot phiên bản trong một giao dịch; xử lý hủy và thu hồi tệp.

Kiểm tra trước khi tiếp tục: Poll job thấy trạng thái cuối; retry sau sự cố không nhân bản kết quả; DELETE 202 không cho worker hồi sinh hồ sơ.

### 4. Đưa danh sách lịch sử phân trang và ánh xạ lỗi vào tests/contracts/.

Kiểm tra trước khi tiếp tục: Response khớp Assessment/Page/Error và phân biệt trạng thái job với technical.status.

## Giao dịch và điểm khôi phục

Hàng đợi chỉ nhìn thấy job sau khi đã ghi ownership và phiên bản gói xử lý. Worker dùng lease; thao tác hoàn tất kiểm tra lease và trạng thái trước khi ghi. Khi nhận DELETE giữa hai lần poll, lưu trạng thái hủy trước khi thu hồi tệp. Kiểm bằng hai user dùng cùng nội dung byte, hai worker và một worker trả muộn.

Đối chiếu A01, A02, A16, A19 trong [ma trận nghiệm thu ENG03](../../tests/README.md).

## Bàn giao

Dịch vụ /analyze, /jobs, /assessments, /health và /ready có contract test. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
