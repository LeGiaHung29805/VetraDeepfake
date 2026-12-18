# frontend/005 · Quyền riêng tư theo hồ sơ

18/12/2026 · [Đã nối quyền với backend/004 trên môi trường mẫu](../../../reports/acceptance.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P1

Chủ hồ sơ biết ai có thể xem nội dung nào và rút riêng từng quyền.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Ba lựa chọn tắt ban đầu cho xem video kèm tiếng, đọc hội thoại và cải thiện mô hình. Chỉ tác động hồ sơ này, ghi lịch sử thay đổi. Rút quyền hoặc xóa làm mất truy cập.
- FR-02 · Tách quyền theo chủ, mục đích, hồ sơ và lần chốt. Thiếu bằng chứng thì hiển thị lý do. Không suy ra điểm từ phần dữ liệu thiếu.

## Key Entities

Hồ sơ có mã riêng, liên kết chủ và phiên bản phân tích. Mỗi lần chốt tham chiếu bản phân tích bất biến. Giao diện không truyền tệp hoặc lời nhập vào nhật ký.

## Success Criteria

- SC-01 · Bật cải thiện mô hình không mở video. Bật video không mở chat. Khi rút quyền, mở lại ca không thấy nội dung đã rút.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Các lần chốt không làm thay đổi điểm kỹ thuật.

## Assumptions

Phụ thuộc backend/004. Thử bằng dữ liệu tổng hợp trước. Không dùng sự đồng ý cải thiện mô hình thay cho quyền xem xét thủ công.
