# Công việc · Nhận video và quản lý vòng đời tác vụ

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Trong backend/ triển khai health/ready, xác thực theo security của OpenAPI và lưu quyền sở hữu request_id.
  - Bằng chứng cần đối chiếu: Kiểm thử ready khi model thiếu; người dùng thứ hai không thể đọc, xóa hoặc liệt kê hồ sơ của người thứ nhất.
- [ ] T002 [US1] **FR-02.** Nhận Media, kiểm kích thước 30 MiB, định dạng, thời lượng 30 giây và giới hạn điểm ảnh; tạo job và trả Accepted 202.
  - Bằng chứng cần đối chiếu: Gửi fixture hợp lệ nhận request_id; tệp bị từ chối không vào hàng đợi.
- [ ] T003 [US1] **FR-03.** Nối worker với engine bước 004; lưu kết quả và snapshot phiên bản trong một giao dịch; xử lý hủy và thu hồi tệp.
  - Bằng chứng cần đối chiếu: Poll job thấy trạng thái cuối; retry sau sự cố không nhân bản kết quả; DELETE 202 không cho worker hồi sinh hồ sơ.
- [ ] T004 [US1] **FR-04.** Đưa danh sách lịch sử phân trang và ánh xạ lỗi vào tests/contracts/.
  - Bằng chứng cần đối chiếu: Response khớp Assessment/Page/Error và phân biệt trạng thái job với technical.status.

**Bàn giao:** Dịch vụ /analyze, /jobs, /assessments, /health và /ready có contract test.
