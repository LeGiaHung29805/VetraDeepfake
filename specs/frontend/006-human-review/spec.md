# frontend/006 · Chuyên viên kiểm tra kết quả

19/12/2026 · TESTED_SYNTHETIC · Đã nối backend/007 qua HTTPS cho chat đã xác nhận · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P1

Chủ hồ sơ nhờ xem lại kết quả và nhận phản hồi độc lập với kết luận tự động.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Ca đã chốt được gửi một yêu cầu mỗi lần chốt. Chuyên viên nhận, chọn kết quả và lý do có cấu trúc. Đánh dấu sai lệch không tự sửa P1, phát hành hoặc huấn luyện.
- FR-02 · Tách quyền theo chủ, mục đích, hồ sơ và lần chốt. Thiếu bằng chứng thì hiển thị lý do. Không suy ra điểm từ phần dữ liệu thiếu.

## Key Entities

Hồ sơ có mã riêng, liên kết chủ và phiên bản phân tích. Mỗi lần chốt tham chiếu bản phân tích bất biến. Giao diện không truyền tệp hoặc lời nhập vào nhật ký.

## Success Criteria

- SC-01 · Không cho gửi trùng hoặc xử lý sau khi rút quyền. Chủ hồ sơ thấy phản hồi đúng lần chốt. Sửa dữ kiện và chốt lại không gắn kết luận cũ vào lần mới.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Các lần chốt không làm thay đổi điểm kỹ thuật.

## Assumptions

Phụ thuộc backend/007. Thử bằng dữ liệu tổng hợp trước. Không dùng sự đồng ý cải thiện mô hình thay cho quyền xem xét thủ công.

[Phạm vi tích hợp dịch vụ](../../backend/007-human-review/integration.md) · [Bằng chứng](../../../reports/backend-007.md).
