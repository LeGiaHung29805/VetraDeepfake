# M4 · Công việc và bằng chứng

[Tất cả mô hình](../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Đối chiếu [training/004 T001, T002, T002a, T003](../../004-fusion-evaluation/tasks.md). Mã bên dưới chỉ áp dụng trong thư mục M4.

- [x] T001 [US1] Đối chiếu M4 trên 1.238 clip đủ đôi, 17 FP ở V1 và 15 FP ở V2.
- [x] T002 [US1] Kiểm tra 2.000 lượt bootstrap hợp lệ ở V1. Khoảng 95% của chênh lệch macro-F1 từ −0,0792 đến 0,0017 chứa 0.
- [ ] T003 [US1] Ghi so sánh hai vòng, độ phủ và giới hạn vào báo cáo chung của training/004.

## Phiên bản từ cặp đã chọn

- [ ] T004 [US1] [004 T006](../../004-fusion-evaluation/tasks.md) · Fit M4 trên cùng hàng với M3. Kiểm phản ứng cổng và lỗi trên từng mức chất lượng.
- [ ] T005 [US1] Đối chiếu nhiệt độ và ngưỡng đã khóa. Báo chênh lệch M4−M3 về Recall và macro-F1 cùng khoảng tin cậy theo nhóm.

## Căn cứ

`artifacts/vetra-result-1/{V1,V2}/paired_test.json` và `fusion/fusion_report.json` tại thư mục từng vòng.

[Trạng thái và tiêu chí nghiệm thu](spec.md) · [Nhật ký](../../../../docs/rut_kinh_nghiem/README.md)
