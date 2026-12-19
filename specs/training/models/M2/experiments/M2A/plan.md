# M2 · Nhóm thử nghiệm M2A · Kế hoạch huấn luyện và đánh giá

[M2 · Tổng quan](../../plan.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `003-single-channel-training` · [Quy trình training/003](../../../../003-single-channel-training/plan.md)

**Điểm xuất phát** · V1 xong, V2 dừng sau epoch 4. [Split phát triển](../../../../../../reports/data-split.md) · [Cache Kaggle](../../../../../../docs/next_turn/cache-kaggle.md)

## Trình tự

1. Kiểm cache âm 2 FPS, seed 44. Đối chiếu 7.981 clip train, 4.134 validation, 1.307 calibration, 1.335 test tạm.
2. V1 cũ dùng AdamW, batch 2 × tích lũy 4, tối đa 25 epoch và patience 5. Khi so mới, chạy lại đối chứng và các biến thể theo [quy tắc dừng sớm](../../../../early-stopping.md). Kiểm nhãn cửa sổ với `fake_periods` khi phân tích lỗi.
3. Nếu tiếp tục V2, chỉ chạy M2A cân lớp trong thư mục mới. Chạy từ đầu vì checkpoint tạm thiếu trạng thái optimizer. Đặt lại batch và tích lũy nếu dùng [gói cache](../../../../../../training/package_cached_train.py) mặc định 8 × 1.
4. Chọn checkpoint theo AP validation, hiệu chuẩn nhiệt độ và kiểm nạp lại. Khóa bản gốc trước phép so tiếng Việt.

## Sàng lọc cấu hình M2A

Theo [kế hoạch M2](../../plan.md), giữ V1 làm mốc để so đặc trưng, kiến trúc, optimizer, loss và cách gộp. Ghi rõ cấu hình cần triển khai và kết quả đã xác nhận. Việc hiệu chuẩn ở bước 4 chỉ áp dụng sau khi khóa cấu hình.

## Bàn giao cho vòng chọn M2

Xác minh V1, chạy các seed xác nhận và xuất logit B2/B3 trước hiệu chuẩn. Loại bản V2 dở. Theo [bảng so sánh M2](../../../../m2-comparison.md) và [quy tắc khóa cặp](../../../../model-selection.md). Nếu được chọn, cung cấp cấu hình để huấn luyện lại theo nhóm tại 004.

## Bằng chứng đối chiếu

`artifacts/vetra-result-1/V1/M2A/` và `artifacts/vetra-result-1/V2/M2A/`.

[Kiểm tra công việc của M2A](tasks.md) · [Tiêu chí đo](../../../../../../docs/next_turn/metrics.md)
