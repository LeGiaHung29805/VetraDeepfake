# training/002 · Trích xuất tín hiệu hình và tiếng

[Mục lục training](../README.md) · [M1C](../models/M1/experiments/M1C/spec.md) · [M2B](../models/M2/experiments/M2B/spec.md)

**Trạng thái** Đã trích xuất trên tập phát triển. Chờ nghiệm thu đầy đủ. **Nguồn đối chiếu** 06 Data and ML, training/media.py, train.py, predict.py.

## User story US1 · Ưu tiên P1

Người làm ML có thể tái tạo điểm hình, điểm âm và biết kênh nào thiếu trên từng clip.

## Điều kiện bắt đầu

Manifest đã khóa ở bước training/001 và bộ trích có checksum. Bàn giao trước bước này: [Lập inventory và khóa tập dữ liệu](../001-data-protocol/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Nạp trọng số bằng training/assets.py, ghi digest, thiết bị và bản FFmpeg; chạy pipeline.py analyze trên probe.mp4. | SC-01 · Đọc lại clip.json và so hash media, thời lượng, số cửa sổ và miền thời gian với video. |
| FR-02 | Chạy pipeline.py extract trên manifest; thu logit Xception M1C và AASIST-L M2B, lưu chỉ số chất lượng. | SC-02 · Đối chiếu index.json và scores.csv với manifest. Báo số clip mỗi nhánh trước và sau lọc. |
| FR-03 | Xuất điểm đóng băng theo kênh cho [vòng chọn M1 và M2](../model-selection.md). | SC-03 · M1C bao phủ B1+B3, M2B bao phủ B2+B3. Kiểm khớp logit B3 với đối chứng, ghi riêng clip thiếu tín hiệu và giữ nguyên cache gốc. |

## Trường hợp biên

Clip im tiếng, nhiều mặt hoặc không tìm được mặt phải có lý do thiếu tín hiệu; không thay điểm thiếu bằng 0.

## Đầu ra để chuyển bước

### Module thực hiện

- [dl/preprocessing](../../../dl/preprocessing/README.md) — Giải mã và tạo cache.
- [dl/vision](../../../dl/vision/README.md) — M1 phân tích khuôn mặt.
- [dl/audio](../../../dl/audio/README.md) — M2 phân tích giọng.

### Điều kiện bàn giao

Cache, điểm M1C/M2B và coverage riêng cho từng kênh. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
