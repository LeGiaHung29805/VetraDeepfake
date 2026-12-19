# M2 · Nhóm thử nghiệm M2B · AASIST-L trích điểm âm

[M2 · Tổng quan](../../spec.md) · [Mục lục training](../../../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Trọng số đóng băng** · [training/002](../../../../002-media-branches/spec.md)

M2B cung cấp logit âm `z_a` cho [M3](../../../M3/spec.md) và [M4](../../../M4/spec.md) ở V1/V2. Phiên bản tiếp theo [so M2B với M2A](../../../../m2-comparison.md) theo nhãn `y_a` trước khi quyết định nguồn điểm âm.

## Đầu vào và cách xử lý

Sóng mono 16 kHz, cửa sổ 64.600 mẫu, bước 2 giây. Bỏ đoạn dưới một giây hoặc có tỷ lệ khung vượt ngưỡng năng lượng không quá 15%.

Giữ nguyên AASIST-L. Lấy logit spoof trừ bona fide và tính trung bình trên các cửa sổ. `q_a` phản ánh năng lượng và mức bão hòa tín hiệu.

## Đầu ra

Bản ghi âm có mốc thời gian, số mẫu hợp lệ, logit và chất lượng. B2 có âm riêng, B3 có cả hai kênh. Chỉ B3 đi vào `scores.csv`.

## Điều kiện nghiệm thu

Với logit spoof 3 và bona fide 1 phải thu được 2. Đặc trưng có 160 chiều. Clip im tiếng phải có trạng thái thiếu âm.

## Trạng thái ngày 18/12/2026

Có tiếng ở 14.757/14.760 clip, gồm 13.807 B3 và 950 B2. AP theo `y_a` trên 1.238 clip test tạm đủ đôi đạt 38,99%.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../../../docs/rut_kinh_nghiem/README.md)
