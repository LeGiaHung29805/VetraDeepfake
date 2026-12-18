# M1 · Nhóm thử nghiệm M1B · Công việc và bằng chứng

[M1 · Tổng quan](../../tasks.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Đối chiếu [training/003 T003–T004](../../../../003-single-channel-training/tasks.md). Mã bên dưới chỉ áp dụng cho nhóm M1B.

- [x] T001 [US1] Xác nhận bản imagenet01 có đủ hai giai đoạn và checkpoint tốt nhất ở epoch 5 của khối cuối.
- [x] T002 [US1] Đối chiếu hash, kết quả nạp lại trên CPU và kiểm thử từ chối hash sai theo nhật ký.
- [x] T003 [US1] Xuất điểm từng clip để đối chiếu trực tiếp với M1A và ghi chênh lệch theo nhóm nguồn. [imagenet01 đã khớp 3.946 mã validation](../../../../../../reports/m1-comparison.md).

## US2 · Học chuyển giao cùng kiến trúc · FR-01 / SC-01

- [ ] T004 [US2] Kiểm trọng số ImageNet cho X-B, E-B, R-B trong [ma trận M1](../../../../m1-comparison.md). Ghi phiên bản, quyền và SHA-256, kiểm tình huống thiếu lớp hoặc sai biến thể.
- [ ] T005 [US2] Ghép head khởi tạo và lịch lấy ảnh với A. Xác nhận học toàn bộ mạng, cùng chế độ BatchNorm, LR và batch. Chạy ba seed theo lịch chung.
- [ ] T006 [US2] Đối chiếu từng cặp B−A và B−C theo nhóm nguồn. Ghi riêng kết quả lịch đóng băng của imagenet01. Khóa cấu hình trước khi chấm tập giữ riêng.

- [ ] T007 [US2] [Chọn M1 cho Fusion](../../../../model-selection.md) · Xuất logit theo clip của EfficientNet-B0 và các cấu hình đủ điều kiện. Kiểm nạp lại và ghi rõ lịch mở khóa lớp.

## Căn cứ

`artifacts/vetra-m1b-imagenet01/M1B/` và mục M1B imagenet01 trong [nhật ký](../../../../../../docs/rut_kinh_nghiem/README.md).

[Trạng thái và tiêu chí nghiệm thu](spec.md) · [Nhật ký](../../../../../../docs/rut_kinh_nghiem/README.md)
