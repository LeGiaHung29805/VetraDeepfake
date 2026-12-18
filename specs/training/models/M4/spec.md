# M4 · Fusion theo chất lượng

[Tất cả mô hình](../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Fit trọng số theo chất lượng** · [training/004](../../004-fusion-evaluation/spec.md)

Kiểm tra xem điều chỉnh tỷ trọng hai kênh theo chất lượng có cải thiện so với [M3](../M3/spec.md) trên nhãn `max(y_v, y_a)`.

## Đầu vào và cách xử lý

M4 mới dùng cùng hàng B3 và cùng logit `z_v`, `z_a` với M3 từ [cặp đã chọn](../../model-selection.md). Bổ sung `q_v`, `q_a` đo trực tiếp từ hình và tiếng theo [quy trình chung](../../004-fusion-evaluation/plan.md). V1/V2 dùng M1C và M2B.

Tính `g = sigmoid(b + w_v × q_v + w_a × q_a)` rồi `z = g × z_v + (1 − g) × z_a + c`. Tỷ trọng hình là g, tỷ trọng âm là 1 − g. Biến thể `M4_sync` chỉ xét khi có đủ dữ liệu đồng bộ hợp lệ và biến thiên.

## Đầu ra

`models.M4`, nhiệt độ, ngưỡng cảnh báo riêng, `fusion_alerts.M4` và `delta_macro_f1_M4_minus_M3`.

## Điều kiện nghiệm thu

Chọn ngưỡng riêng trên validation để tối đa hóa Recall với FPR ≤ 2%. Kiểm lại giới hạn trên test đủ đôi. Đánh giá chênh lệch macro-F1 ở ngưỡng 0,5 bằng bootstrap theo `group_id`. Chỉ báo khoảng 95% với dữ liệu thực, ít nhất 10 nhóm test và ít nhất 1.900/2.000 lượt hợp lệ.

## Trạng thái ngày 18/12/2026

Trên test tạm, V1 có FPR 2,79%, Recall 1,43%. V2 có FPR 2,46%, Recall 1,27%. Cả hai vượt mức báo nhầm 2%.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../docs/rut_kinh_nghiem/README.md)
