# Mục tiêu trước khi train LAV-DF

**Từ V1, FPR cảnh báo Fusion phải ≤ 2%.** Các mốc khác là mục tiêu đề xuất. Chưa có kết quả thực đo.

FPR = FP / (FP + TN) trên clip thật V0A0 đủ hai kênh. Với 1.000 clip thật đủ đôi, tối đa 20 cảnh báo sai. Báo cả số clip thiếu kênh. FDR = FP / (FP + TP) tính trên các cảnh báo, ghi N/A nếu không có cảnh báo.

Trong paired_test.json, đọc fusion_alerts cho M3 và M4. Sau hiệu chuẩn, chọn riêng ngưỡng trên validation có Recall cao nhất với FPR ≤ 2%. Nếu hòa chọn ngưỡng cao nhất. Nếu không có Recall dương khả thi, ghi chưa đạt. Khóa model và ngưỡng trước khi chấm test. Kiểm tra test.meets_fpr_limit trên model đã chọn. Nếu vượt 2%, ghi không đạt, không chỉnh ngưỡng theo test. Báo Recall và FDR cùng số đếm tại đúng ngưỡng này. Không suy rộng kết quả sang clip thiếu kênh.

## Trước khi chạy

1. Ghi phiên bản dữ liệu, SHA-256 manifest, seed 44, FPS và số clip theo bốn ô V/A ở từng split. Chỉ giữ clip có quyền và đủ hai nhãn hợp lệ. Yêu cầu 0 nhóm, nguồn hoặc clip trùng byte xuyên split. Kiểm tra 0 người trùng khi có ánh xạ. Nếu thiếu mã người, ghi chưa xác minh và chỉ báo kết quả thăm dò.
2. Sau extract, đếm số clip còn dùng được cho hình, tiếng và cả hai. Mỗi split cần cả hai lớp cho từng đích học. Thiếu lớp thì xử lý lại dữ liệu trước khi fit. Ô trống ghi N/A. Không công bố đã kiểm đủ bốn tình huống nếu còn ô trống.
3. Tính tỷ lệ lớp dương p trên validation sau lọc riêng cho y_v và y_a. Ghi p trước khi train. Giữ test chính thức ngoài các vòng chỉnh cấu hình theo [hướng dẫn](README.md).

## Mục tiêu từng vòng

| Chỉ số | V1 | V2 | V3 |
|---|---:|---:|---:|
| FPR cảnh báo Fusion | ≤ 2% | ≤ 2% | ≤ 2% |
| Recall tại ngưỡng cảnh báo (đề xuất) | ≥ 70% | ≥ 80% | ≥ 90% |
| Tỷ lệ clip đủ cả hai kênh trên tổng clip từng split | ≥ 70% | ≥ 75% | ≥ 80% |
| AP validation trừ p, từng CNN M1A và M2A | ≥ 0,05 | ≥ 0,10 | ≥ 0,15 |
| Macro-F1 Fusion | ≥ 0,55 | ≥ 0,60 | ≥ 0,65 |
| ROC-AUC Fusion | ≥ 0,60 | ≥ 0,65 | ≥ 0,70 |
| Brier Fusion | ≤ 0,24 | ≤ 0,23 | ≤ 0,22 |

Ví dụ nếu p = 0,33 thì AP mục tiêu lần lượt là 0,38, 0,43 và 0,48. Dùng p thực tế của từng nhánh. M1B tùy chọn, so với M1A trên cùng clip. M0 chỉ kiểm tra lệch nguồn. Nếu M0 có điểm cao, rà lại thời lượng, bitrate và nguồn trước khi kết luận model học được dấu hiệu giả.

## Đọc kết quả

- CNN chọn checkpoint theo best.val_ap trong train_report.json. Trường ap ở cấp ngoài là điểm test. Ghi thêm EER xấp xỉ của M2A, càng thấp càng tốt.
- Fusion chọn cấu hình theo validation_nll thấp hơn trên validation, hiệu chuẩn nhiệt độ trên calibration. Chốt trước khi chấm. Ngưỡng đối chứng cố định 0,5. Đọc paired_any_tampering trong paired_test.json của test tạm. Đối chứng dùng macro-F1 cho nhãn y_v OR y_a. So cả M3 và M4 với M1C, M2B, mean và soft_or trên cùng clip. Báo thêm AP, EER khi tính được và chênh lệch macro-F1 M4−M3 theo spec 004.
- Từ coverage, tính tổng paired chia tổng total. Ghi tỷ lệ báo nhầm V0A0 và tỷ lệ bỏ sót riêng V1A0, V0A1, V1A1 từ error_rate. Nếu tập clip thay đổi, so lại trên phần giao và báo độ phủ riêng.
- V1 hoàn thành khi có báo cáo tái lập được, kể cả khi chưa đạt mục tiêu. Nếu hụt mốc, ghi nguyên nhân và thử thay một yếu tố ở vòng sau. Chỉ gọi là cải thiện khi đối chiếu với điểm thực tế vòng trước. Không hạ mục tiêu sau khi xem test. Chấm test chính thức sau khi khóa toàn bộ cấu hình. Đặt mốc riêng cho SEA-Spoof, RADAR và MOZAIC khi có baseline tương ứng.
