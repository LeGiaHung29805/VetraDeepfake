# M1 · Nhóm thử nghiệm M1C · Kế hoạch trích xuất và kiểm tra

[M1 · Tổng quan](../../plan.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `003-media-branches` · [Quy trình training/002](../../../../002-media-branches/plan.md)

**Điểm xuất phát** · Đã trích điểm hình. [Split phát triển](../../../../../../reports/data-split.md) · [Lệnh dùng chung](../../../../../research-runbook.md)

## Đối chứng trọng số Deepfake có sẵn · US2

1. Ưu tiên X-C theo [ma trận M1](../../../../m1-comparison.md). Đối chiếu `xception_best.pth` với Xception original hai lớp trong [assets.py](../../../../../../training/assets.py). Xác minh tập đã học trước khi tuyên bố đánh giá độc lập. E-C và R-C cần checkpoint Deepfake đúng kiến trúc.
2. Kiểm chiều logit, mã ảnh, chuẩn hóa và số lớp. Chạy chế độ đánh giá, tắt gradient. So hash trọng số và thống kê BatchNorm trước và sau. Chấm một lần trên validation rồi dùng cùng điểm cho từng cặp seed của A/B.
3. Chỉ dùng lại điểm cũ khi đủ hash, mã clip, số ảnh và biến đổi khớp hàng. Khi thiếu điểm hình của B1, dùng lại ảnh có sẵn để chấm riêng. Giữ nguyên thư mục Fusion và không tự kích hoạt trích xuất lại cả hai kênh.
4. Chọn ngưỡng C trên validation, ghi chi phí suy luận và độ phủ. Đánh giá tập giữ riêng cùng đợt với A/B sau khi khóa. Báo rõ chi phí tiền huấn luyện bên ngoài nếu biết.

## Quy trình trích xuất Xception cho Fusion · US1

1. Kiểm hash trọng số bằng [assets.py](../../../../../../training/assets.py), FPS và phiên bản FFmpeg. Xem kết quả probe trước khi quyết định trích lại.
2. Khi cần cache mới, chạy bước `extract` chung với [M2B](../../../M2/experiments/M2B/plan.md). Kiểm ảnh chỉ có một mặt, mốc thời gian và dấu logit trong [media.py](../../../../../../training/media.py).
3. Đếm B1 và B3 theo split. Kiểm một clip mất mặt và một clip nhiều mặt. So `z_v`, `q_v` trên hàng B3 với bản ghi của clip.
4. Đánh giá riêng bằng `y_v`. Bàn giao `index.json` và `scores.csv` cùng hash cho Fusion. Khi đổi FPS, tạo cache mới và fit lại Fusion.

## Bàn giao cho vòng chọn M1

Bàn giao điểm cố định, nguồn và hash trọng số. Kiểm trùng nguồn dữ liệu tiền huấn luyện trước khi dùng cho Fusion mới. Theo [bảng so sánh M1](../../../../m1-comparison.md) và [quy tắc khóa cặp](../../../../model-selection.md). Chỉ tái dùng điểm khi đã xác minh đúng phiên bản và nguồn.

## Bằng chứng đối chiếu

`artifacts/vetra-result-1/index.json`, `scores.csv` và `probe/clip.json` trong cùng thư mục.

[Kiểm tra công việc của M1C](tasks.md) · [Tiêu chí đo](../../../../../../docs/next_turn/metrics.md)
