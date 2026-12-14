# Kế hoạch · Trích xuất tín hiệu và huấn luyện mô hình đơn kênh

## Đầu vào và ranh giới

Manifest đã khóa ở bước 002 và bộ trích có checksum. Đối chiếu 06 Data and ML, training/media.py, train.py, predict.py. Clip im tiếng, nhiều mặt hoặc không tìm được mặt phải có lý do thiếu tín hiệu; không thay điểm thiếu bằng 0.

## Trình tự triển khai

### 1. Nạp trọng số bằng training/assets.py, ghi digest, thiết bị và bản FFmpeg; chạy pipeline.py analyze trên probe.mp4.

Kiểm tra trước khi tiếp tục: Đọc lại clip.json và so hash media, thời lượng, số cửa sổ và miền thời gian với video.

### 2. Chạy pipeline.py extract trên manifest; thu logit Xception M1C và AASIST-L M2B, lưu chỉ số chất lượng.

Kiểm tra trước khi tiếp tục: Đối chiếu index.json và scores.csv với manifest. Báo số clip mỗi nhánh trước và sau lọc.

### 3. Dùng train.py cho M0, M1A, M2A, rồi M1B khi tài nguyên cho phép; dùng validation chọn checkpoint.

Kiểm tra trước khi tiếp tục: Mỗi run có seed, đích nhãn, digest checkpoint và train report; ghi riêng kết quả M0 kiểm tra lệch nguồn.

### 4. Dùng predict.py nạp lại checkpoint và chạy một clip giữ ngoài tập train.

Kiểm tra trước khi tiếp tục: Checkpoint sai hash bị từ chối; dữ liệu demo giữ cờ synthetic và không sinh điểm nghiên cứu.

## So dấu logit và kiểm tra mất kênh

Kiểm tra zA bằng hai logit spoof/bona fide đã biết trước khi đưa điểm vào Fusion. Xception xuất đặc trưng 2.048 chiều; AASIST-L xuất 160 chiều. Fusion đọc logit và chất lượng theo clip. Khi chỉ còn giọng, lưu B2. Khi mất cả hai, lưu NONE và P1 rỗng.

Đối chiếu A03, DL02, DL03 trong [ma trận nghiệm thu ENG03](../../tests/README.md).

## Bàn giao

Cache, checkpoint, train report và coverage riêng cho từng kênh. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
