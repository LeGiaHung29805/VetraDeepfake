# Kế hoạch · Điều tra hồ sơ

## Summary

Người vận hành mở chi tiết mà không mất bộ lọc. Chuyên viên chỉ xem phần đã cấp quyền.

## Technical Context

[Giao diện mẫu](../../frontend/001-frontend-experience/spec.md) · Phụ thuộc backend/006. Điểm triển khai dự kiến tại frontend/src/features/admin/Investigation.tsx. React và TypeScript, trạng thái trong tab, kiểm Playwright trên ba chiều rộng.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Đối chiếu dữ liệu đầu vào và trạng thái thiếu với backend/006.
2. Tách Tổng quan, Video, Âm thanh, Hội thoại và AI Trace. Giữ mã, gói và phiên bản từng lần chốt. Xuất tóm tắt theo danh sách trường cho phép.
3. Kiểm tại frontend/tests/frontend.mjs. Mở ca từ danh sách đã lọc, dùng Escape quay lại. Vai trò vận hành không có trình phát, lời thoại, câu trả lời hay URL media trong bản xuất.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)

## US2

Operator.tsx giữ Search/cursor và các cursor trang trước trong tab. operatorApi.ts đọc CasePage mới. Đọc lại theo focus/định kỳ dùng page_cursor; nút Làm mới bỏ cursor để lấy tập mới. Bỏ phản hồi cũ bằng generation hiện có, xóa dữ liệu/chi tiết khi đọc bị từ chối, đổi chủ hoặc đổi tài khoản. Kiểm riêng `frontend/tests/operator-pagination.mjs` với backend/tests/test_case_pagination_browser.py và schema PostgreSQL cô lập; giữ hồi quy operator.mjs cũ. Không mở trình phát hoặc chat cho vai trò vận hành.
