# Kế hoạch · Hiệu chuẩn Fusion và kiểm định theo nhóm

## Đầu vào và ranh giới

Cache hai kênh, manifest và train report từ bước 003. Đối chiếu 06 Data and ML, training/fusion.py, evaluate.py. Tập test chỉ có một lớp phải ghi lý do thiếu chỉ số. Chế độ một kênh cần hiệu chuẩn riêng trước khi trả P1.

## Trình tự triển khai

### 1. Fit M3 tuyến tính và M4 có trọng số theo chất lượng bằng training/fusion.py --input trên scores.csv; lưu fusion_report.json.

Kiểm tra trước khi tiếp tục: Hash đầu vào, pipeline_id và hash manifest khớp cache; fit nhiệt độ bằng calibration.

### 2. Dùng training/evaluate.py so M1C, M2B, mean, soft_or, M3, M4 cùng ngưỡng 0.5 đã khóa trên test.

Kiểm tra trước khi tiếp tục: Báo macro-F1, Brier, AP, ROC-AUC, EER khi tính được, cỡ mẫu và lỗi từng nhóm V/A.

### 3. Đối chiếu M4−M3 bằng bootstrap theo group_id; chốt báo cáo ở reports/fusion-evaluation.md.

Kiểm tra trước khi tiếp tục: Chỉ xuất khoảng 95% khi đủ điều kiện của evaluate.py; ghi lý do bỏ qua khi synthetic hoặc dưới 10 nhóm test.

## Bảo vệ phép so sánh ghép cặp

Trong thư mục training của bản dựng, chạy `python fusion.py --input runs/cache/scores.csv --out runs/fusion`, sau đó `python evaluate.py --cache runs/cache --report runs/fusion/fusion_report.json --out runs/paired_test.json`. Dùng thư mục run mới cho mỗi lần fit. Đối chiếu mẫu số paired với số clip đủ nhãn trong từng ô V/A. Ghi sai số riêng khi chỉ một kênh bị can thiệp.

Đối chiếu DL04, DL06, DL08 trong [ma trận nghiệm thu ENG03](../../tests/README.md).

## Bàn giao

Báo cáo sáu phương án, độ phủ theo nhóm và phiên bản hiệu chuẩn. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
