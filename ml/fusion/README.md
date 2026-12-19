# Hợp nhất và hiệu chuẩn

Mốc [training/004-fusion-evaluation](../../specs/training/004-fusion-evaluation/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** scores.csv có hai logit và chất lượng, hash của pipeline.
- **Xử lý:** Fit M3/M4 trên train, chọn cấu hình trên validation rồi fit nhiệt độ trên calibration. Khóa hệ số trước khi mở test.
- **Bàn giao:** fusion_report.json và phiên bản calibration.
- **Nghiệm thu:** Report synthetic hoặc hash không khớp bị chặn khi yêu cầu điểm P1 thật.
