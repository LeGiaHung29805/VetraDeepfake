# frontend/004 · Điều tra hồ sơ

18/12/2026 · Đã kiểm tích hợp vận hành trên mẫu HTTPS · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P1

Người vận hành mở chi tiết mà không mất bộ lọc. Chuyên viên chỉ xem phần đã cấp quyền.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Tách Tổng quan, Video, Âm thanh, Hội thoại và AI Trace. Giữ mã, gói và phiên bản từng lần chốt. Xuất tóm tắt theo danh sách trường cho phép.
- FR-02 · Tách quyền theo chủ, mục đích, hồ sơ và lần chốt. Thiếu bằng chứng thì hiển thị lý do. Không suy ra điểm từ phần dữ liệu thiếu.

## Key Entities

Hồ sơ có mã riêng, liên kết chủ và phiên bản phân tích. Mỗi lần chốt tham chiếu bản phân tích bất biến. Giao diện không truyền tệp hoặc lời nhập vào nhật ký.

## Success Criteria

- SC-01 · Mở ca từ danh sách đã lọc, dùng Escape quay lại. Vai trò vận hành không có trình phát, lời thoại, câu trả lời hay URL media trong bản xuất.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Các lần chốt không làm thay đổi điểm kỹ thuật.

## Assumptions

Phụ thuộc backend/006. Thử bằng dữ liệu tổng hợp trước. Không dùng sự đồng ý cải thiện mô hình thay cho quyền xem xét thủ công.
