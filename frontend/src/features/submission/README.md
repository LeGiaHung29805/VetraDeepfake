# Gửi video

Mốc [backend/001-analysis-api](../../../../specs/backend/001-analysis-api/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Tệp video do người dùng chọn.
- **Xử lý:** Hiện giới hạn trước khi gửi, gửi multipart, gắn request_id khi server chấp nhận và giải thích lỗi 413/415.
- **Bàn giao:** Job vừa tạo hoặc trạng thái lỗi có thể chọn lại tệp.
- **Nghiệm thu:** Thử đúng giới hạn và vượt giới hạn; nút gửi lặp không tạo lần gửi ngoài ý muốn.
