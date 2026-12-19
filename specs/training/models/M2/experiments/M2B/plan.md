# M2 · Nhóm thử nghiệm M2B · Kế hoạch trích xuất và kiểm tra

[M2 · Tổng quan](../../plan.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `003-media-branches` · [Quy trình training/002](../../../../002-media-branches/plan.md)

**Điểm xuất phát** · Đã trích điểm âm. [Split phát triển](../../../../../../reports/data-split.md) · [Lệnh dùng chung](../../../../../research-runbook.md)

## Trình tự

1. Kiểm digest trọng số, thiết bị và probe cùng [M1C](../../../M1/experiments/M1C/plan.md). Xác nhận đầu vào của AASIST-L là sóng âm.
2. Khi cần trích mới, dùng `pipeline.py extract` chung cho hai kênh. Đối chiếu `valid_samples` với cửa sổ cuối và kiểm thứ tự lớp trong [media.py](../../../../../../training/media.py).
3. Đếm B2/B3 theo split, đối chiếu `z_a`, `q_a` ở các hàng B3. Kiểm riêng clip im lặng, tiếng ngắn và âm bị bão hòa.
4. Đọc `per_channel_raw.M2B_yA` để đánh giá trên tập đủ đôi. Nếu so với M2A, giới hạn cả hai trên cùng mã clip.

## Bàn giao cho vòng chọn M2

Bổ sung điểm B2, kiểm khớp B3 và chấm đúng danh sách validation của M2A. Theo [bảng so sánh M2](../../../../m2-comparison.md) và [quy tắc khóa cặp](../../../../model-selection.md). Chỉ tái dùng điểm khi đã xác minh đúng phiên bản và nguồn.

## Bằng chứng đối chiếu

`artifacts/vetra-result-1/index.json`, `scores.csv` và `V1/paired_test.json` trong cùng thư mục.

[Kiểm tra công việc của M2B](tasks.md) · [Tiêu chí đo](../../../../../../docs/next_turn/metrics.md)
