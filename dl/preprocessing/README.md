# Giải mã và tạo cache

Mốc [training/002-media-branches](../../specs/training/002-media-branches/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Manifest đã khóa và video gốc.
- **Xử lý:** Kiểm byte, thời lượng và độ phân giải. Dùng FFmpeg lấy frame và audio. Lưu thời gian và lý do khi thiếu kênh.
- **Bàn giao:** index.json và features.npz cho mỗi run.
- **Nghiệm thu:** Clip mất tiếng vẫn có frame; quá giới hạn trả lý do và không đi vào cache hợp lệ.
