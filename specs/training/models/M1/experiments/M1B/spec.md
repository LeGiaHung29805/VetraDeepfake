# M1 · Nhóm thử nghiệm M1B · Học chuyển giao từ ImageNet

[M1 · Tổng quan](../../spec.md) · [Mục lục training](../../../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Tinh chỉnh từ ImageNet** · [training/003](../../../../003-single-channel-training/spec.md)

M1B nạp trọng số đã học nhận diện hình ảnh trên ImageNet, thay đầu phân loại và học nhãn sửa hình `y_v` trên LAV-DF. M1B khởi động độc lập với [M1A](../M1A/spec.md). Mục tiêu là đo lợi ích của kiến thức hình ảnh có sẵn. M1B cũng dự [vòng chọn M1 cho Fusion](../../../../model-selection.md).

## US1 · EfficientNet-B0 imagenet01 đã chạy

Ảnh mặt B1/B3 từ cache 2 FPS. Đổi kích thước về 224 × 224 và chuẩn hóa theo ImageNet. Kiểm nguồn trọng số trước khi chạy.

Dùng EfficientNet-B0 với đầu phân loại một logit. Học đầu phân loại khi đóng băng phần trích đặc trưng, sau đó mở khối cuối để tinh chỉnh.

## US2 · So sánh trọng số ban đầu

**FR-01** · Dùng đúng biến thể Xception, EfficientNet-B0 hoặc ResNet18 của [hàng so sánh](../../../../m1-comparison.md). Khởi tạo phần trích đặc trưng từ ImageNet và đầu phân loại giống M1A. Mở toàn mạng từ đầu theo cùng lịch với A.

**SC-01** · Kiểm nguồn, quyền, SHA-256 và danh sách lớp đã nạp. Chỉ cho phép khác head của nhiệm vụ ImageNet. Ghi thông tin chuẩn hóa, số tham số được học và hash lịch lấy ảnh. Nếu thiếu trọng số phù hợp, ghi ô B chưa có dữ liệu.

## Đầu ra

Checkpoint tốt nhất theo AP validation, lịch sử học, điểm theo clip và kết quả probe. Bản đã khóa có thêm nhiệt độ và ngưỡng cảnh báo. Ghi riêng các giai đoạn đóng băng của imagenet01.

## Điều kiện nghiệm thu

Đối chiếu số mẫu, AP validation và Recall tại FPR ≤ 2% với M1A. Khi thiếu trọng số ImageNet, ghi rõ lý do dừng.

## Trạng thái ngày 18/12/2026

Bản imagenet01 có AP validation 53,55%. Trên test tạm, phát hiện 16/421 và báo nhầm 10/818 ở ngưỡng 0,667422. Vẫn giữ M1A V1 làm đối chứng.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../../../docs/rut_kinh_nghiem/README.md)
