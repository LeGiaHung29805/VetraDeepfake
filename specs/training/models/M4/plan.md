# M4 · Kế hoạch fit và kiểm định

[Tất cả mô hình](../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `004-fusion-evaluation` · [Quy trình training/004](../../004-fusion-evaluation/plan.md)

**Điểm xuất phát** · Đã đo, chưa vượt M3 trên validation. [Split phát triển](../../../../reports/data-split.md) · [Lệnh dùng chung](../../../research-runbook.md)

## Train lại sau khi khóa M1 và M2

1. Dùng cùng bảng điểm từ [004 T005](../../004-fusion-evaluation/tasks.md) với M3. Kiểm chất lượng hình và âm, nhãn OR và hash từng nguồn.
2. Fit cổng mới từ đầu. Giữ hai logit cố định, giảm riêng chất lượng hình rồi chất lượng âm. Đo chiều thay đổi và biên độ của tỷ trọng hình. Đối chiếu lỗi thực tế trên clip mờ hoặc âm nhiễu.
3. Theo [quy trình chọn Fusion](../../004-fusion-evaluation/plan.md), so M4 với M3 trên cả tập và theo chất lượng từng kênh. Báo riêng trường hợp cổng gần cố định hoặc phản ứng ngược.

## Đối chiếu V1/V2 với M1C và M2B

1. Tái dùng đầu ra của [lần fit chung M3 và M4](../M3/plan.md). Kiểm cùng `pipeline_id`, hash và mã clip. Kiểm `q_v`, `q_a` hữu hạn trong [0, 1].
2. Đọc hệ số cổng và NLL validation từ [fusion.py](../../../../training/fusion.py) và báo cáo. Kiểm tỷ trọng hai kênh cộng thành 1. Tách riêng thử nghiệm đồng bộ nếu đủ điều kiện.
3. Đối chiếu nhiệt độ riêng của M4 và ngưỡng chọn trên validation. Đếm FP, TN, TP, FN theo ngưỡng đó, tách khỏi phép so sánh ở 0,5.
4. Đọc phân bố bootstrap M4 trừ M3 theo nhóm. Báo cỡ mẫu, lỗi theo bốn ô và khoảng 95% khi đủ điều kiện. Nếu khoảng chứa 0, chưa kết luận có cải thiện.

## Bằng chứng đối chiếu

`artifacts/vetra-result-1/{V1,V2}/paired_test.json` và `fusion/fusion_report.json` tại thư mục từng vòng.

[Kiểm tra công việc của M4](tasks.md) · [Tiêu chí đo](../../../../docs/next_turn/metrics.md)
