# Worker suy luận

Mốc [backend/001-analysis-api](../../../specs/backend/001-analysis-api/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Job hợp lệ, media và phiên bản model/calibration đã ghim.
- **Xử lý:** Lấy lease, gọi adapter hai nhánh, xác định B1/B2/B3/NONE. Ghi technical, provenance và trạng thái cuối nguyên tử.
- **Bàn giao:** Assessment có mode, p1, reason và model_version.
- **Nghiệm thu:** Mất cả hai kênh trả NONE và P1 rỗng; phát lại job không tạo assessment thứ hai.
