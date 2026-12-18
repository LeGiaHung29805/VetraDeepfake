# Phân quyền

Mốc [backend/001-analysis-api](../../../specs/backend/001-analysis-api/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Danh tính đã xác thực, role và chủ hồ sơ.
- **Xử lý:** Đối chiếu x-required-role từng operation. Lọc ownership khi đọc và khi ghi trong cùng giao dịch.
- **Bàn giao:** Ngữ cảnh người dùng cho handler.
- **Nghiệm thu:** Hai tài khoản có cùng hash clip vẫn chỉ đọc được hồ sơ thuộc quyền.
