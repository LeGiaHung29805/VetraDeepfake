# Kế hoạch · Âm thanh và lời thoại

## Summary

Người xem nghe lại đúng đoạn có lời nhắn, đối chiếu phụ đề và biết khi nào thiếu tiếng.

## Technical Context

[Giao diện mẫu](../../frontend/001-frontend-experience/spec.md) · Phụ thuộc backend/005. Điểm triển khai dự kiến tại frontend/src/features/evidence/CaseEvidence.tsx. React và TypeScript, trạng thái trong tab, kiểm Playwright trên ba chiều rộng.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Đối chiếu dữ liệu đầu vào và trạng thái thiếu với backend/005.
2. Chọn Giọng nói để xem dạng sóng từ tệp đang mở và phát giới hạn trong đoạn. Nội dung ghi nguồn và thời điểm. Đồng bộ chỉ đưa nhận xét có căn cứ.
3. Kiểm tại frontend/tests/frontend.mjs. Ca 01 tua tới 6 giây và dừng ở cuối đoạn. Ca 02 bắt đầu tại 0. Ca 08 không có nút nghe hay dạng sóng giả.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)
