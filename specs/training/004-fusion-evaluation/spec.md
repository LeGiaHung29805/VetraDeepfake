# training/004 · Train lại M3 và M4, hiệu chuẩn và kiểm định

[Mục lục training](../README.md) · [M3](../models/M3/spec.md) · [M4](../models/M4/spec.md)

**Trạng thái** · V1 và V2 đã fit trên cặp đóng băng. Các yêu cầu FR-01 đến FR-03 giữ làm đối chứng. FR-04 đến FR-07 mô tả [phiên bản mới](plan.md) chưa triển khai.

## User story US1 · Ưu tiên P1

Người đánh giá có thể kiểm tra Fusion có cải thiện so với kênh đơn trên đúng cùng tập clip hay không.

## Điều kiện bắt đầu

Đối chứng cần [cache 002](../002-media-branches/tasks.md). Phiên bản mới cần thêm [cặp M1 và M2 đã chọn tại 003](../model-selection.md) kèm cấu hình tái lập. Giữ nguyên dữ liệu và báo cáo các vòng cũ.

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Fit M3 tuyến tính và M4 có trọng số theo chất lượng bằng training/pipeline.py fit trên cache extract; lưu fusion_report.json. | SC-01 · Hash đầu vào, pipeline_id và hash manifest khớp cache; fit nhiệt độ bằng calibration. |
| FR-02 | Dùng training/evaluate.py so M1C, M2B, mean, soft_or, M3, M4 cùng ngưỡng 0.5 đã khóa trên test. | SC-02 · Báo macro-F1, Brier, AP, ROC-AUC, EER khi tính được, cỡ mẫu và lỗi từng nhóm V/A. |
| FR-02a | Từ V1, chọn ngưỡng cảnh báo riêng M3/M4 trên validation để tối đa Recall với FPR ≤ 2%. | SC-02a · Kiểm FPR ≤ 2% trên test V0A0 đủ đôi ở ngưỡng đã khóa. Báo Recall, FDR, FP, TN, TP, FN. Thiếu ngưỡng khả thi hoặc vượt mức thì ghi không đạt. |
| FR-03 | Đối chiếu M4−M3 bằng bootstrap theo group_id; chốt báo cáo ở reports/fusion-evaluation.md. | SC-03 · Chỉ xuất khoảng 95% khi đủ điều kiện của evaluate.py; ghi lý do bỏ qua khi synthetic hoặc dưới 10 nhóm test. |
| FR-04 | Tạo điểm ngoài fold cho nhánh tự học, kiểm nguồn điểm đóng băng. | SC-04 · Mỗi clip train B3 có đúng một cặp logit, không trùng nhóm giữa phần học và phần chấm. Phát hiện được ví dụ rò rỉ cố ý. |
| FR-05 | Fit mới M3 và M4 độc lập trên cùng hàng B3 với nhãn OR. | SC-05 · Cùng hash danh sách clip và logit. Kiểm công thức M3 và phản ứng của cổng M4 khi giảm chất lượng riêng từng kênh. |
| FR-06 | Chọn bằng NLL validation, hiệu chuẩn, khóa ngưỡng rồi mới chấm test. | SC-06 · Kiểm thứ tự đọc split, FPR ≤ 2%, so các kênh đơn, hai cách gộp đơn giản và V1/V2 trên cùng clip. Báo chênh lệch theo nhóm. |
| FR-07 | Gắn đúng phiên bản M1, M2 và Fusion khi phân tích clip mới. | SC-07 · Tái lập điểm khi nạp lại. Từ chối tráo mô hình, thiếu hash, sai quy trình chấm hoặc dùng demo làm kết quả thật. |

## Trường hợp biên

Tập test chỉ có một lớp phải ghi lý do thiếu chỉ số. Chế độ một kênh cần hiệu chuẩn riêng trước khi trả P1.

## Đầu ra để chuyển bước

### Module thực hiện

- [ml/fusion](../../../ml/fusion/README.md) — Hợp nhất và hiệu chuẩn.
- [ml/evaluation](../../../ml/evaluation/README.md) — So sánh trên tập khóa.

### Điều kiện bàn giao

Cặp M1 và M2, bảng điểm có nguồn gốc, hai báo cáo fit trong cùng gói, phiên bản hiệu chuẩn, quyết định chọn Fusion và báo cáo kiểm định. Việc đổi mô hình phục vụ cần qua nghiệm thu riêng.
