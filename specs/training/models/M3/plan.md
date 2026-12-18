# M3 · Kế hoạch fit và kiểm định

[Tất cả mô hình](../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `004-fusion-evaluation` · [Quy trình training/004](../../004-fusion-evaluation/plan.md)

**Điểm xuất phát** · Được chọn ở V1 và V2. [Split phát triển](../../../../reports/data-split.md) · [Lệnh dùng chung](../../../research-runbook.md)

## Train lại sau khi khóa M1 và M2

1. Nhận bảng điểm từ [004 T005](../../004-fusion-evaluation/tasks.md). Kiểm nguồn hai logit và nhãn OR. Chỉ dùng hai logit làm đặc trưng.
2. Fit lại ba hệ số từ đầu. Kiểm bằng tay một hàng, theo dõi NLL validation và so sai số khi chỉ hình hoặc chỉ tiếng bị sửa.
3. Theo [quy trình chọn Fusion](../../004-fusion-evaluation/plan.md) để so M4 cùng đầu vào và M3 V1 cùng clip. Ghi chênh lệch Recall tại ngưỡng cảnh báo đã khóa.

## Đối chiếu V1/V2 với M1C và M2B

1. Kiểm hash của manifest, `scores.csv` và mã pipeline. Đếm số hàng đủ đôi theo train, validation, calibration, test tạm lần lượt là 7.395, 3.946, 1.228, 1.238.
2. Chạy một lần `pipeline.py fit` cho cả M3 và M4 ở mỗi cấu hình. V1 dùng trọng số lớp thật 1, V2 dùng 2. Đối chiếu hệ số, bước và NLL trên validation.
3. Học nhiệt độ từng model trên calibration. Chạy [evaluate.py](../../../../training/evaluate.py) với cùng cache và báo cáo. Ghi riêng ngưỡng 0,5 và ngưỡng cảnh báo đã chọn trên validation.
4. Đếm báo nhầm trên 610 clip thật và phát hiện đúng trên 628 clip bị sửa trong test tạm. Ghi thêm 98 clip thiếu kênh và kết quả từng tổ hợp V/A.

## Bằng chứng đối chiếu

`artifacts/vetra-result-1/{V1,V2}/fusion/fusion_report.json` và `paired_test.json` tại thư mục từng vòng.

[Kiểm tra công việc của M3](tasks.md) · [Tiêu chí đo](../../../../docs/next_turn/metrics.md)
