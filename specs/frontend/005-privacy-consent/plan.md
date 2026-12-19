# Kế hoạch · Quyền riêng tư theo hồ sơ

## Summary

Chủ hồ sơ biết ai có thể xem nội dung nào và rút riêng từng quyền.

## Technical Context

[Giao diện mẫu](../../frontend/001-frontend-experience/spec.md) · Phụ thuộc backend/004. Điểm triển khai dự kiến tại frontend/src/features/verification/Consent.tsx. React và TypeScript, trạng thái trong tab, kiểm Playwright trên ba chiều rộng.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Đối chiếu dữ liệu đầu vào và trạng thái thiếu với backend/004.
2. Ba lựa chọn tắt ban đầu cho xem video kèm tiếng, đọc hội thoại và cải thiện mô hình. Chỉ tác động hồ sơ này, ghi lịch sử thay đổi. Rút quyền hoặc xóa làm mất truy cập.
3. Kiểm tại frontend/tests/frontend.mjs. Bật cải thiện mô hình không mở video. Bật video không mở chat. Khi rút quyền, mở lại ca không thấy nội dung đã rút.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)
