# M0 · Kế hoạch kiểm tra và tái lập

[Tất cả mô hình](../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `003-single-channel-training` · [Quy trình training/003](../../003-single-channel-training/plan.md) · [Báo cáo V1](../../../../reports/m0-metadata.md)

## 1. Kiểm dữ liệu

1. Dùng [LAV-DF Balanced v1, split 44](../../../../reports/data-split.md). Đối chiếu `clip_id`, `group_id`, split, hai nhãn và hash trên ba phần [cache 2 FPS](../../../../docs/next_turn/cache-kaggle.md).
2. Đọc metadata theo [media.py](../../../../training/media.py). Bitrate ước tính bằng số byte tệp × 8 chia cho thời lượng. Kiểm thời lượng dương, kích thước hợp lệ, cột hằng và mẫu thiếu. Ghi lý do nếu phải loại clip.
3. Giữ 7.983 train, 4.134 validation, 1.307 calibration và 1.336 test tạm cho V1. Không áp bộ lọc khuôn mặt B1/B3 của M1.

## 2. Đối chiếu cách học

[train.py](../../../../training/train.py) dùng `StandardScaler` và `LogisticRegression(max_iter=1000, random_state=44)` của scikit-learn trên CPU. M0 không chọn epoch theo AP validation. Trường `device=cuda` và số epoch trong báo cáo thuộc cấu hình chung của job. Lịch sử epoch rỗng là phù hợp với nhánh này.

V1 đã có kết quả. Chỉ khi cần tái lập toàn bộ lần fit, dùng thư mục đầu ra mới với cache đầy đủ đã xác minh theo [runbook](../../../research-runbook.md). Mã mặc định sẽ chấm test tạm. Không dùng luồng đó để dò cấu hình.

## 3. Kiểm độc lập từ tham số đã lưu

Với từng vector metadata `x`, tính `u = (log1p(x) − mean) / scale`, `z = u · weights + bias` và `p = sigmoid(z / temperature)`. Tái tính năm chỉ số trong [báo cáo](../../../../reports/m0-metadata.md). [predict.py](../../../../training/predict.py) nạp trực tiếp JSON. Chạy probe chỉ để kiểm nạp lại.

## 4. Điều tra tiếp nếu cần giải thích thiên lệch

Trên train và validation, so riêng thời lượng, bitrate và cả hai. Phân tích theo bốn ô V/A và theo nhóm nguồn. Nếu tạo đối chứng `y_v` cho M1, khóa danh sách B1/B3, lưu tên và báo cáo riêng. Giữ nguyên M0 V1 và test công bố.
