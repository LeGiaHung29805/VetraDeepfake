# Trích XAI theo đoạn

Mốc [frontend/002-evidence-ui](../../specs/frontend/002-evidence-ui/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Frame/cửa sổ hợp lệ, model và lớp đích.
- **Xử lý:** Tạo Grad-CAM cho hình, che đoạn 200 ms cho tiếng. Gắn mã clip, lớp đích và khoảng thời gian.
- **Bàn giao:** Bằng chứng theo từng nhánh.
- **Nghiệm thu:** Mốc đỉnh nằm trong thời lượng clip; kênh lỗi có lý do và không sinh ảnh minh họa giả.
