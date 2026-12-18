# frontend/003 · Âm thanh và lời thoại

17/12/2026 · Đã dựng bản mẫu, chờ tích hợp · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P1

Người xem nghe lại đúng đoạn có lời nhắn, đối chiếu phụ đề và biết khi nào thiếu tiếng.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Chọn Giọng nói để xem dạng sóng từ tệp đang mở và phát giới hạn trong đoạn. Nội dung ghi nguồn và thời điểm. Đồng bộ chỉ đưa nhận xét có căn cứ.
- FR-02 · Tách quyền theo chủ, mục đích, hồ sơ và lần chốt. Thiếu bằng chứng thì hiển thị lý do. Không suy ra điểm từ phần dữ liệu thiếu.

## Key Entities

Hồ sơ có mã riêng, liên kết chủ và phiên bản phân tích. Mỗi lần chốt tham chiếu bản phân tích bất biến. Giao diện không truyền tệp hoặc lời nhập vào nhật ký.

## Success Criteria

- SC-01 · Ca 01 tua tới 6 giây và dừng ở cuối đoạn. Ca 02 bắt đầu tại 0. Ca 08 không có nút nghe hay dạng sóng giả.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Các lần chốt không làm thay đổi điểm kỹ thuật.

## Assumptions

Phụ thuộc backend/005. Thử bằng dữ liệu tổng hợp trước. Không dùng sự đồng ý cải thiện mô hình thay cho quyền xem xét thủ công.
