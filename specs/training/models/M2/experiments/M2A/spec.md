# M2 · Nhóm thử nghiệm M2A · SmallCNN trên phổ Log-Mel

[M2 · Tổng quan](../../spec.md) · [Mục lục training](../../../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Train từ đầu** · [training/003](../../../../003-single-channel-training/spec.md)

Phát hiện âm thanh bị chỉnh sửa theo `y_a`. Giữ checkpoint LAV-DF làm đối chứng cho [M2A-VI](../M2A-VI/spec.md). Nếu [thắng vòng chọn M2](../../../../m2-comparison.md), M2A cung cấp logit thô cho cả M3 và M4.

## Đầu vào và cách xử lý

Clip B2/B3 có tiếng mono 16 kHz. Dùng 64.000 mẫu đầu mỗi cửa sổ để tạo phổ Log-Mel 64 dải. Clip chỉ sửa hình có `y_a = 0`.

SmallCNN một kênh. Chọn ngẫu nhiên một cửa sổ mỗi clip khi học, lấy trung bình logit khi chấm, sau đó áp dụng nhiệt độ.

## Đầu ra

`best.pt`, `train_report.json`, kết quả probe và số đo AP, ROC-AUC, EER xấp xỉ theo `y_a`.

## Điều kiện nghiệm thu

Kiểm hash, đủ hai lớp ở từng split và nạp lại trên clip ngoài train. Báo riêng kết quả theo từng bộ dữ liệu.

## Trạng thái ngày 18/12/2026

V1 đạt AP validation 99,48% ở epoch 24, EER xấp xỉ 1,57% trên test tạm. V2 có `best.pt` tạm, thiếu `train_report.json`. Chưa có kết luận trên giọng Việt.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../../../docs/rut_kinh_nghiem/README.md)
