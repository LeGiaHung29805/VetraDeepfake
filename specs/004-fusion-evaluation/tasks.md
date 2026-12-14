# Công việc · Hiệu chuẩn Fusion và kiểm định theo nhóm

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Fit M3 tuyến tính và M4 có trọng số theo chất lượng bằng training/pipeline.py fit trên cache extract; lưu fusion_report.json.
  - Bằng chứng cần đối chiếu: Hash đầu vào, pipeline_id và hash manifest khớp cache; fit nhiệt độ bằng calibration.
- [ ] T002 [US1] **FR-02.** Dùng training/evaluate.py so M1C, M2B, mean, soft_or, M3, M4 cùng ngưỡng 0.5 đã khóa trên test.
  - Bằng chứng cần đối chiếu: Báo macro-F1, Brier, AP, ROC-AUC, EER khi tính được, cỡ mẫu và lỗi từng nhóm V/A.
- [ ] T003 [US1] **FR-03.** Đối chiếu M4−M3 bằng bootstrap theo group_id; chốt báo cáo ở reports/fusion-evaluation.md.
  - Bằng chứng cần đối chiếu: Chỉ xuất khoảng 95% khi đủ điều kiện của evaluate.py; ghi lý do bỏ qua khi synthetic hoặc dưới 10 nhóm test.

**Bàn giao:** Báo cáo sáu phương án, độ phủ theo nhóm và phiên bản hiệu chuẩn.
