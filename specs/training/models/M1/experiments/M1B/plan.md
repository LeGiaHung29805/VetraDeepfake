# M1 · Nhóm thử nghiệm M1B · Kế hoạch huấn luyện và đánh giá

[M1 · Tổng quan](../../plan.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `003-single-channel-training` · [Quy trình training/003](../../../../003-single-channel-training/plan.md)

**Điểm xuất phát** · Đã đo bản imagenet01. [Split phát triển](../../../../../../reports/data-split.md) · [Cache Kaggle](../../../../../../docs/next_turn/cache-kaggle.md)

## Lịch chung để so với M1A và M1C · US2

1. Theo [ma trận M1](../../../../m1-comparison.md), xác minh X-B, E-B, R-B. Ghi mã nguồn và phiên bản trọng số ImageNet tương thích với từng kiến trúc. Không chuyển sang khởi tạo ngẫu nhiên khi thiếu tệp.
2. Nạp bộ trích, thay head bằng cùng khởi tạo với [M1A](../M1A/plan.md). Kiểm toàn mạng được phép học, kể cả khối đầu và BatchNorm. Dùng đúng cách chuẩn hóa chung của hàng.
3. Cùng A thử hai LR ban đầu theo [ma trận M1](../../../../m1-comparison.md). Xác nhận với seed 44, 45, 46 theo [quy tắc dừng sớm](../../../../early-stopping.md). Ghi giờ GPU, VRAM, lịch giảm LR và điểm từng clip.
4. Báo chênh lệch B−A để đo lợi ích khởi tạo. Báo B−C để so chi phí và hiệu quả với bộ phát hiện đóng băng. Nếu muốn thử lại lịch đóng băng một phần, đưa vào bảng phụ.

## Đối chiếu phiên imagenet01 · US1

1. Xác minh manifest và ba phần cache hình. Bản đã chạy dùng 7.397 clip train, 3.946 validation, 1.228 calibration và 1.239 test tạm.
2. Đối chiếu cấu hình cũ [imagenet01](../../../../../../training/package_cached_train.py) với seed 44, batch 8, không cân lớp. Phiên cũ học đầu phân loại 10 epoch ở 0,001 rồi tinh chỉnh khối cuối 5 epoch ở 0,00001.
3. So AP validation giữa hai giai đoạn, nạp checkpoint tốt nhất, học nhiệt độ trên calibration. Chọn ngưỡng riêng trên validation rồi mới đọc test tạm.
4. Với phép so sánh tiếp theo, lưu điểm theo mã clip và kiểm tra phần giao với M1A. Ghi ảnh hưởng có thể có của batch và lịch học khi diễn giải kết quả.

## Bàn giao cho vòng chọn M1

Xuất logit theo clip của EfficientNet-B0 và các cấu hình đủ điều kiện. Kiểm nạp lại và ghi rõ lịch mở khóa lớp. Theo [bảng so sánh M1](../../../../m1-comparison.md) và [quy tắc khóa cặp](../../../../model-selection.md). Nếu được chọn, cung cấp cấu hình để huấn luyện lại theo nhóm tại 004.

## Bằng chứng đối chiếu

`artifacts/vetra-m1b-imagenet01/M1B/` và mục M1B imagenet01 trong [nhật ký](../../../../../../docs/rut_kinh_nghiem/README.md).

[Kiểm tra công việc của M1B](tasks.md) · [Tiêu chí đo](../../../../../../docs/next_turn/metrics.md)
