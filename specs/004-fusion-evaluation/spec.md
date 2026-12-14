# 004 · Hiệu chuẩn Fusion và kiểm định theo nhóm

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 06 Data and ML, training/fusion.py, evaluate.py.

## User story US1 · Ưu tiên P1

Người đánh giá có thể kiểm tra Fusion có cải thiện so với kênh đơn trên đúng cùng tập clip hay không.

## Điều kiện bắt đầu

Cache hai kênh, manifest và train report từ bước 003. Bàn giao trước bước này: [Trích xuất tín hiệu và huấn luyện mô hình đơn kênh](../003-media-branches/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Fit M3 tuyến tính và M4 có trọng số theo chất lượng bằng training/pipeline.py fit trên cache extract; lưu fusion_report.json. | SC-01 · Hash đầu vào, pipeline_id và hash manifest khớp cache; fit nhiệt độ bằng calibration. |
| FR-02 | Dùng training/evaluate.py so M1C, M2B, mean, soft_or, M3, M4 cùng ngưỡng 0.5 đã khóa trên test. | SC-02 · Báo macro-F1, Brier, AP, ROC-AUC, EER khi tính được, cỡ mẫu và lỗi từng nhóm V/A. |
| FR-03 | Đối chiếu M4−M3 bằng bootstrap theo group_id; chốt báo cáo ở reports/fusion-evaluation.md. | SC-03 · Chỉ xuất khoảng 95% khi đủ điều kiện của evaluate.py; ghi lý do bỏ qua khi synthetic hoặc dưới 10 nhóm test. |

## Trường hợp biên

Tập test chỉ có một lớp phải ghi lý do thiếu chỉ số. Chế độ một kênh cần hiệu chuẩn riêng trước khi trả P1.

## Đầu ra để chuyển bước

### Module thực hiện

- [ml/fusion](../../ml/fusion/README.md) — Hợp nhất và hiệu chuẩn.
- [ml/evaluation](../../ml/evaluation/README.md) — So sánh trên tập khóa.

### Điều kiện bàn giao

Báo cáo sáu phương án, độ phủ theo nhóm và phiên bản hiệu chuẩn. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
