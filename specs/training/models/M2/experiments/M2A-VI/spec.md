# M2 · Nhóm thử nghiệm M2A-VI · Thí nghiệm giọng Việt

[M2 · Tổng quan](../../spec.md) · [Mục lục training](../../../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Train bổ sung với SEA-Spoof** · [training/003](../../../../003-single-channel-training/spec.md)

Đo tác động của dữ liệu giọng Việt bằng cách so với [M2A gốc](../M2A/spec.md) trên cùng các câu tiếng Việt. Đây là kế hoạch mở rộng training/003.

## Đầu vào và cách xử lý

Chỉ nhận SEA-Spoof khi có quyền sử dụng phù hợp. Lọc `language=vi`, ánh xạ `bonafide` thành 0 và `spoof` thành 1 cho `y_a`. Để nhãn hình chưa biết.

Giữ tiền xử lý 16 kHz, Log-Mel 64 dải. Chốt trước phương án train riêng hoặc tinh chỉnh từ M2A. Phương án tinh chỉnh cần bổ sung nạp checkpoint ban đầu.

## Đầu ra

Manifest audio riêng, bằng chứng quyền sử dụng, cấu hình học, checkpoint, kết quả nạp lại và báo cáo so sánh hai bản M2A.

## Điều kiện nghiệm thu

Kiểm tách người và nguồn, xử lý nhãn lạ, file lỗi và im lặng. Khóa cả hai mô hình và ngưỡng trước khi chấm RADAR 2026 VI.

## Trạng thái ngày 18/12/2026

Đã gửi yêu cầu truy cập SEA-Spoof. Chờ xác nhận phạm vi dùng trên Kaggle riêng tư. Mã hiện tại chưa có bộ đọc audio rời và chưa có tùy chọn `--model M2A-VI`.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../../../docs/rut_kinh_nghiem/README.md)
