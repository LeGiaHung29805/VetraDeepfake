# Kế hoạch · Trích xuất tín hiệu hình và tiếng

[Mục lục training](../README.md) · [M1C](../models/M1/experiments/M1C/plan.md) · [M2B](../models/M2/experiments/M2B/plan.md)

## Đầu vào và ranh giới

Manifest đã khóa ở bước training/001 và bộ trích có checksum. Đối chiếu 06 Data and ML, training/media.py, train.py, predict.py. Clip im tiếng, nhiều mặt hoặc không tìm được mặt phải có lý do thiếu tín hiệu; không thay điểm thiếu bằng 0.

## Trình tự triển khai

### 1. Nạp trọng số bằng training/assets.py, ghi digest, thiết bị và bản FFmpeg; chạy pipeline.py analyze trên probe.mp4.

Kiểm tra trước khi tiếp tục: Đọc lại clip.json và so hash media, thời lượng, số cửa sổ và miền thời gian với video.

### 2. Chạy pipeline.py extract trên manifest; thu logit Xception M1C và AASIST-L M2B, lưu chỉ số chất lượng.

Kiểm tra trước khi tiếp tục: Đối chiếu index.json và scores.csv với manifest. Báo số clip mỗi nhánh trước và sau lọc.

## So dấu logit và kiểm tra mất kênh

Kiểm tra zA bằng hai logit spoof/bona fide đã biết trước khi đưa điểm vào Fusion. Xception xuất đặc trưng 2.048 chiều; AASIST-L xuất 160 chiều. Fusion đọc logit và chất lượng theo clip. Khi chỉ còn giọng, lưu B2. Khi mất cả hai, lưu NONE và P1 rỗng.

Đối chiếu A03, DL02, DL03 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Dùng M1C để so với M1A và M1B

Theo [ma trận M1](../m1-comparison.md), trích điểm hình riêng cho B1 và B3. Giữ `scores.csv` chỉ chứa B3 cho Fusion. Xác minh nguồn và kiến trúc từng bộ trọng số theo [M1C T004–T006](../models/M1/experiments/M1C/tasks.md).

## Dùng M2B để so với M2A

Theo [kế hoạch M2](../m2-comparison.md), đọc điểm âm từ `clip.json` đã xác minh cho B2 và B3. Khi thiếu điểm, chấm lại từ sóng âm hợp lệ. Đối chiếu [M2B T004](../models/M2/experiments/M2B/tasks.md). Xuất riêng theo split, kiểm trùng mã, số cửa sổ và hash. Bước chọn chỉ dùng train và validation.

## Bàn giao

Cache, điểm M1C/M2B và coverage riêng cho từng kênh. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
