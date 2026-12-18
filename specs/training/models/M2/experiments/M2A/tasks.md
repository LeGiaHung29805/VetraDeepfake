# M2 · Nhóm thử nghiệm M2A · Công việc và bằng chứng

[M2 · Tổng quan](../../tasks.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Đối chiếu [training/003 T003–T004](../../../../003-single-channel-training/tasks.md). Mã bên dưới chỉ áp dụng cho nhóm M2A.

- [x] T001 [US1] Xác nhận V1 có báo cáo, AP validation, EER test tạm và probe OK.
- [ ] T002 [US1] Hoàn tất run cân lớp riêng, xác minh checkpoint và so với V1 trên cùng split.
- [ ] T003 [US1] Kiểm thử hash sai và trường hợp không có cửa sổ âm hợp lệ.
- [ ] T004 [US1] Chốt checkpoint đối chứng cho lần đánh giá với M2A-VI.

- [ ] T005 [US1] [Chọn M2 cho Fusion](../../../../model-selection.md) · Xác minh V1, chạy các seed xác nhận và xuất logit B2/B3 trước hiệu chuẩn. Loại bản V2 dở.

- [ ] T006 [US1] Thực hiện [M2 T002–T003](../../tasks.md), kiểm thử đầu vào và chạy sàng lọc từng yếu tố. Đối chiếu cấu hình vào vòng xác nhận với V1 cùng ngân sách.

## Căn cứ

`artifacts/vetra-result-1/V1/M2A/` và `artifacts/vetra-result-1/V2/M2A/`.

[Trạng thái và tiêu chí nghiệm thu](spec.md) · [Nhật ký](../../../../../../docs/rut_kinh_nghiem/README.md)
