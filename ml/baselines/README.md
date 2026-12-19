# M0 kiểm tra thiên lệch nguồn

Mốc [training/003-single-channel-training](../../specs/training/003-single-channel-training/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Metadata và nhãn có can thiệp ở ít nhất một kênh.
- **Xử lý:** Fit chuẩn hóa và logistic trên train. So kết quả validation theo nguồn, thời lượng và bitrate.
- **Bàn giao:** Báo cáo M0 cùng hash manifest.
- **Nghiệm thu:** Chỉ số của M0 được ghi riêng; adapter phục vụ người dùng không sử dụng M0.
