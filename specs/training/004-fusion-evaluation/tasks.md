# Công việc · Hiệu chuẩn Fusion và kiểm định theo nhóm

[Mục lục training](../README.md) · [M3](../models/M3/tasks.md) · [M4](../models/M4/tasks.md)

## Đối chứng V1/V2 · M1C và M2B

Giữ nguyên bằng chứng hiện có. Các task dưới đây đối chiếu [đặc tả](spec.md) của mốc cũ.

- [ ] T001 [US1] **FR-01.** Fit M3 tuyến tính và M4 có trọng số theo chất lượng bằng training/pipeline.py fit trên cache extract; lưu fusion_report.json.
  - Bằng chứng cần đối chiếu: Hash đầu vào, pipeline_id và hash manifest khớp cache; fit nhiệt độ bằng calibration.
- [ ] T002 [US1] **FR-02.** Dùng training/evaluate.py so M1C, M2B, mean, soft_or, M3, M4 cùng ngưỡng 0.5 đã khóa trên test.
  - Bằng chứng cần đối chiếu: Báo macro-F1, Brier, AP, ROC-AUC, EER khi tính được, cỡ mẫu và lỗi từng nhóm V/A.
- [ ] T002a [US1] **FR-02a.** Đối chiếu fusion_alerts với số đếm trên validation và test. Ghi ngưỡng, Recall, FDR, kết luận FPR ≤ 2% và số clip thật thiếu kênh.
- [ ] T003 [US1] **FR-03.** Đối chiếu M4−M3 bằng bootstrap theo group_id; chốt báo cáo ở reports/fusion-evaluation.md.
  - Bằng chứng cần đối chiếu: Chỉ xuất khoảng 95% khi đủ điều kiện của evaluate.py; ghi lý do bỏ qua khi synthetic hoặc dưới 10 nhóm test.

## Train lại từ cặp được chọn tại 003

- [ ] T004 [US1] **FR-04.** Nhận [003 T010](../003-single-channel-training/tasks.md). Xác minh hai bản, khóa năm fold train theo nhóm và thử từ chối trùng nguồn.
- [ ] T005 [US1] **FR-04.** Tạo `train_oof.csv`, kiểm một cặp logit mỗi B3, hash, dấu, chất lượng và nguồn điểm. Tách bảng validation, calibration, test theo quyền đọc từng bước.
- [ ] T006 [US1] **FR-05.** Fit mới [M3](../models/M3/tasks.md) và [M4](../models/M4/tasks.md) từ cùng bảng. Kiểm hệ số, chất lượng và tình huống thiếu kênh.
- [ ] T007 [US1] **FR-06.** Kiểm chặn truy cập test sớm. Chốt NLL, nhiệt độ, ngưỡng riêng và hash gói theo [kế hoạch](plan.md).
- [ ] T008 [US1] **FR-06.** Chạy phép so ghép cặp với V1/V2, kênh đơn và cách gộp đơn giản. Ghi FPR, Recall, độ phủ, sai số từng ô V/A, khoảng tin cậy và kết luận cho từng tập.
- [ ] T009 [US1] **FR-07.** Kiểm suy luận trên clip ngoài train và từ chối gói sai. Lưu kết quả cùng phiên bản mô hình, quy trình chấm, ngưỡng và giới hạn trong `reports/fusion-evaluation.md`.
