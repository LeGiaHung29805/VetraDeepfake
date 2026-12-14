# M1 phân tích khuôn mặt

Mốc [003-media-branches](../../specs/003-media-branches/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Frame có mặt, timestamp, y_v và split.
- **Xử lý:** Huấn luyện M1A, đánh giá M1B khi đủ tài nguyên; chạy M1C đóng băng để lấy logit hướng giả và chất lượng.
- **Bàn giao:** Checkpoint nhánh đã học, z_v và q_v theo clip.
- **Nghiệm thu:** Nạp lại checkpoint đúng digest; không tìm thấy mặt thì trả lý do thiếu hình.
