# training/003 · Kiểm tra M0 và chọn cấu hình M1, M2

[Mục lục training](../README.md) · [M0](../models/M0/spec.md) · [M1](../models/M1/spec.md) · [M2](../models/M2/spec.md)

**Trạng thái** Đã có kết quả M0, M1A, M1B và M2A V1. M2A V2 còn dở. M2A-VI đang chuẩn bị. **Nguồn đối chiếu** 06 Data and ML, training/media.py, train.py, predict.py.

## User story US1 · Ưu tiên P1

Người huấn luyện so các cấu hình trong từng kênh trên validation, chọn một M1 và một M2, rồi kiểm tra nạp lại trên clip ngoài train. Mã M1A/B/C và M2A/B xác định nhóm thử nghiệm. M2A-VI là phần mở rộng riêng.

## Điều kiện bắt đầu

Các thí nghiệm LAV-DF dùng [cache và độ phủ của training/002](../002-media-branches/tasks.md) trên manifest đã khóa. [M2A-VI](../models/M2/experiments/M2A-VI/spec.md) là phần mở rộng riêng, cần quyền SEA-Spoof, bộ đọc audio rời và manifest tiếng Việt.

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-03 | Fit M0 trên metadata. Với M1A, M2A và M1B, dùng validation chọn checkpoint. | SC-03 · Ghi seed, nhãn, báo cáo và digest checkpoint CNN. M0 lưu tham số trong JSON và có [báo cáo riêng](../../../reports/m0-metadata.md). |
| FR-04 | Nạp lại tham số M0 hoặc checkpoint CNN và thử trên clip ngoài train. | SC-04 · Kiểm hash báo cáo M0 trước khi nạp. Checkpoint CNN sai hash bị từ chối. Demo giữ cờ synthetic và không sinh điểm nghiên cứu. |
| FR-05 | Sàng lọc cấu hình M1 và so ba nhóm M1A, M1B, M1C theo [từng kiến trúc](../m1-comparison.md). | SC-05 · Mỗi hàng có cùng định nghĩa mạng, ảnh, nhãn và tập đánh giá. Báo riêng các ô thiếu và chênh lệch theo cặp. |
| FR-06 | Sàng lọc cấu hình M2 và [so M2A với M2B](../m2-comparison.md) trên B2 và B3 theo nhãn `y_a`. | SC-06 · Trùng danh sách clip, cùng dấu logit, có bảng đo trên toàn tập và riêng B3. Loại run dở. |
| FR-07 | [Khóa một M1 và một M2](../model-selection.md) trên validation. | SC-07 · Tái lập được thứ hạng, ngưỡng và điểm theo clip từ hai bản đã khóa. Chặn bàn giao nếu thiếu hash hoặc đã dùng test để chọn. |
| FR-08 | Áp dụng [dừng sớm theo AP validation](../early-stopping.md) độc lập cho từng cấu hình và seed có học. | SC-08 · Tái lập quyết định giảm LR, thời điểm dừng và checkpoint tốt nhất từ lịch sử. Lượt thử ngắn và lượt bị gián đoạn không quyết định thứ hạng. |

## Trường hợp biên

Clip im tiếng, nhiều mặt hoặc không tìm được mặt phải có lý do thiếu tín hiệu; không thay điểm thiếu bằng 0.

## Đầu ra để chuyển bước

### Module thực hiện

- [ml/baselines](../../../ml/baselines/README.md) — M0 kiểm tra thiên lệch nguồn.
- [dl/vision](../../../dl/vision/README.md) — M1 phân tích khuôn mặt.
- [dl/audio](../../../dl/audio/README.md) — M2 phân tích giọng.

### Điều kiện bàn giao

Tham số M0, báo cáo nạp lại, hai bảng so sánh, hai bản trọng số và `selection.json` kèm cấu hình để [training/004](../004-fusion-evaluation/plan.md) tạo điểm ngoài fold.
