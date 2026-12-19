# M3 · Công việc và bằng chứng

[Tất cả mô hình](../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Đối chiếu [training/004 T001, T002, T002a, T003](../../004-fusion-evaluation/tasks.md). Mã bên dưới chỉ áp dụng trong thư mục M3.

- [x] T001 [US1] Kiểm tra `selected` và NLL validation của M3, M4 ở V1 và V2.
- [x] T002 [US1] Đối chiếu V1 có 11 FP, 18 TP và V2 có 16 FP, 9 TP trên test tạm.
- [ ] T003 [US1] Tổng hợp sáu phương án trên cùng clip và độ phủ theo nhóm vào `reports/fusion-evaluation.md`.

## Phiên bản từ cặp đã chọn

- [ ] T004 [US1] [004 T006](../../004-fusion-evaluation/tasks.md) · Fit M3 từ hai logit đúng nguồn. Kiểm hệ số, NLL và điểm nạp lại.
- [ ] T005 [US1] Đối chiếu nhiệt độ và ngưỡng đã khóa. Đo thay đổi so với M3 V1, kênh đơn và hai cách gộp đơn giản.

## Căn cứ

`artifacts/vetra-result-1/{V1,V2}/fusion/fusion_report.json` và `paired_test.json` tại thư mục từng vòng.

[Trạng thái và tiêu chí nghiệm thu](spec.md) · [Nhật ký](../../../../docs/rut_kinh_nghiem/README.md)
