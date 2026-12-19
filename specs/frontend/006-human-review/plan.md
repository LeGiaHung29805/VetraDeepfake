# Kế hoạch · Chuyên viên kiểm tra kết quả

## Summary

Chủ hồ sơ nhờ xem lại kết quả và nhận phản hồi độc lập với kết luận tự động.

## Technical Context

[Giao diện mẫu](../../frontend/001-frontend-experience/spec.md) · Phụ thuộc backend/007. Bản mẫu dùng frontend/src/features/admin/Investigation.tsx. Bản HTTPS dùng frontend/src/features/human-review/Reviewer.tsx và ReviewRequest.tsx, React/TypeScript, trạng thái lấy từ backend/007, kiểm Chromium trên ba chiều rộng.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Đối chiếu dữ liệu đầu vào và trạng thái thiếu với backend/007.
2. Ca đã chốt được gửi một yêu cầu mỗi lần chốt. Chuyên viên nhận, chọn kết quả và lý do có cấu trúc. Đánh dấu sai lệch không tự sửa P1, phát hành hoặc huấn luyện.
3. Kiểm tại frontend/tests/frontend.mjs. Không cho gửi trùng hoặc xử lý sau khi rút quyền. Chủ hồ sơ thấy phản hồi đúng lần chốt. Sửa dữ kiện và chốt lại không gắn kết luận cũ vào lần mới.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)

Bản dịch vụ chỉ có chat đã xác nhận và tài khoản STAFF/TOTP. [Thiết kế](../../backend/007-human-review/integration.md) · [Bằng chứng](../../../reports/backend-007.md).
