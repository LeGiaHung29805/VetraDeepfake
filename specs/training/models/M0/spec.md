# M0 · Kiểm tra thiên lệch dữ liệu bằng metadata

[Tất cả mô hình](../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Kết quả V1](../../../../reports/m0-metadata.md)

**Logistic Regression** · [training/003](../../003-single-channel-training/spec.md)

## US1 · Có thể đoán nhãn từ thuộc tính tệp đến mức nào?

M0 đo xem thời lượng, kích thước khung hình và bitrate có liên hệ với nhãn chỉnh sửa hay không. Kết quả giúp nhóm rà soát cách tạo dữ liệu trước khi diễn giải điểm của các mô hình học từ nội dung.

| Thành phần | Quy ước |
|---|---|
| Đầu vào | Bốn số theo thứ tự thời lượng (giây), chiều rộng và chiều cao (pixel), bitrate trung bình ước tính (bit/giây) |
| Đích | `max(y_v, y_a)`. V0A0 là lớp 0. V1A0, V0A1 và V1A1 là lớp 1 |
| Phạm vi | Mọi clip có metadata hợp lệ trong manifest phát triển, kể cả clip mất một kênh |
| Xử lý | `log1p` từng cột, chuẩn hóa và học hồi quy logistic trên train. Học nhiệt độ riêng trên calibration |
| Đầu ra | `train_report.json` chứa tham số chuẩn hóa, trọng số, hệ số chặn, nhiệt độ và chỉ số. M0 không sinh `best.pt` |

## Điều kiện nghiệm thu

| Mã | Kiểm tra |
|---|---|
| SC-01 | Đối chiếu manifest, nhóm nguồn, hai nhãn, bốn ô V/A, số mẫu và cờ `synthetic`. Kiểm cột hằng và giá trị không hữu hạn. |
| SC-02 | Đọc lại tham số JSON, tái tính AP, ROC-AUC, macro-F1 tại 0,5, Brier và EER xấp xỉ trên đúng test tạm. Kiểm nạp lại bằng clip probe. |
| SC-03 | Báo mức nền theo tỷ lệ dương và nguy cơ lệch nguồn. Ghi rõ những giả thuyết còn cần kiểm chứng. |

## Trạng thái ngày 18/12/2026

V1 đã hoàn tất ngày 17/12. V2 dùng lại M0. Trên **1.336 clip test tạm**, AP đạt **66,14%**, ROC-AUC **66,59%**, macro-F1 **62,50%**, Brier **0,2293**, EER xấp xỉ **37,20%**. Đã tái tính đủ năm chỉ số từ tham số đã lưu.

M0 không tham gia [xếp hạng M1](../../m1-comparison.md) và không cung cấp điểm cho Fusion. Chẳng hạn clip chỉ sửa tiếng là dương với M0 nhưng âm với M1. Nếu cần đối chứng metadata cho M1, phải lập thí nghiệm riêng với nhãn `y_v` trên cùng danh sách clip hình.
