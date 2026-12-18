# Theo dõi tác vụ

Mốc [backend/001-analysis-api](../../../../specs/backend/001-analysis-api/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** request_id và kết quả poll.
- **Xử lý:** Hiện trạng thái hàng đợi, đang chạy, lỗi, hủy hoặc hoàn tất. Dừng poll khi rời hồ sơ hoặc có trạng thái cuối.
- **Bàn giao:** Liên kết tới kết quả hoặc xác nhận hủy.
- **Nghiệm thu:** Chuyển hồ sơ khi request cũ chưa về không ghi đè kết quả mới.
