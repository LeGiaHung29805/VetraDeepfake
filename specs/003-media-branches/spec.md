# 003 · Trích xuất tín hiệu và huấn luyện mô hình đơn kênh

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 06 Data and ML, training/media.py, train.py, predict.py.

## User story US1 · Ưu tiên P1

Người làm ML có thể tái tạo điểm hình, điểm âm và biết kênh nào thiếu trên từng clip.

## Điều kiện bắt đầu

Manifest đã khóa ở bước 002 và bộ trích có checksum. Bàn giao trước bước này: [Lập inventory và khóa tập dữ liệu](../002-data-protocol/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Nạp trọng số bằng training/assets.py, ghi digest, thiết bị và bản FFmpeg; chạy pipeline.py analyze trên probe.mp4. | SC-01 · Đọc lại clip.json và so hash media, thời lượng, số cửa sổ và miền thời gian với video. |
| FR-02 | Chạy pipeline.py extract trên manifest; thu logit Xception M1C và AASIST-L M2B, lưu chỉ số chất lượng. | SC-02 · Đối chiếu index.json và scores.csv với manifest. Báo số clip mỗi nhánh trước và sau lọc. |
| FR-03 | Dùng train.py cho M0, M1A, M2A, rồi M1B khi tài nguyên cho phép; dùng validation chọn checkpoint. | SC-03 · Mỗi run có seed, đích nhãn, digest checkpoint và train report; ghi riêng kết quả M0 kiểm tra lệch nguồn. |
| FR-04 | Dùng predict.py nạp lại checkpoint và chạy một clip giữ ngoài tập train. | SC-04 · Checkpoint sai hash bị từ chối; dữ liệu demo giữ cờ synthetic và không sinh điểm nghiên cứu. |

## Trường hợp biên

Clip im tiếng, nhiều mặt hoặc không tìm được mặt phải có lý do thiếu tín hiệu; không thay điểm thiếu bằng 0.

## Đầu ra để chuyển bước

### Module thực hiện

- [dl/preprocessing](../../dl/preprocessing/README.md) — Giải mã và tạo cache.
- [ml/baselines](../../ml/baselines/README.md) — M0 kiểm tra thiên lệch nguồn.
- [dl/vision](../../dl/vision/README.md) — M1 phân tích khuôn mặt.
- [dl/audio](../../dl/audio/README.md) — M2 phân tích giọng.

### Điều kiện bàn giao

Cache, checkpoint, train report và coverage riêng cho từng kênh. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
