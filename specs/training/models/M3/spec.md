# M3 · Fusion tuyến tính

[Tất cả mô hình](../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Fit trên hai logit** · [training/004](../../004-fusion-evaluation/spec.md)

Ước lượng khả năng có chỉnh sửa hình hoặc âm, với đích `max(y_v, y_a)`. M3 là đối chứng tuyến tính cho [M4](../M4/spec.md).

## Đầu vào và cách xử lý

M3 mới nhận hai logit thô `z_v` và `z_a` từ [cặp M1 và M2 đã chọn](../../model-selection.md). Train bằng [điểm ngoài fold](../../004-fusion-evaluation/plan.md) của các nhánh tự học trên clip B3. M1C và M2B là nguồn điểm cố định của V1/V2.

Tính `z = b + w_v × z_v + w_a × z_a`. Học ba hệ số trên train, chọn bước có NLL validation thấp nhất, học nhiệt độ T trên calibration và trả `sigmoid(z / T)`.

## Đầu ra

`models.M3` trong `fusion_report.json`, điểm đối chứng tại 0,5 và `fusion_alerts.M3` trong `paired_test.json`.

## Điều kiện nghiệm thu

Chọn ngưỡng có Recall cao nhất với FPR validation ≤ 2%. Giữ ngưỡng khi kiểm trên V0A0 đủ đôi. Ghi không đạt nếu thiếu ngưỡng khả thi hoặc FPR test vượt 2%.

## Trạng thái ngày 18/12/2026

M3 có NLL validation thấp hơn M4 ở cả hai vòng. Trên test tạm, V1 có FPR 1,80%, Recall 2,87%. V2 có FPR 2,62%, Recall 1,43%. Giữ V1 làm đối chứng.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../docs/rut_kinh_nghiem/README.md)
