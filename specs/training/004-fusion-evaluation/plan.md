# 004 · Train lại M3 và M4 từ cặp M1 và M2 đã chọn

[Mục lục](../README.md) · [Chọn M1 và M2](../model-selection.md) · [M3](../models/M3/plan.md) · [M4](../models/M4/plan.md) · [Checklist](tasks.md)

**Mục tiêu** · Xác định việc thay hai bộ phát hiện có giúp phát hiện nhiều clip bị sửa hơn ở mức báo nhầm cho phép, và việc thêm chất lượng kênh có giúp M4 vượt M3. Huấn luyện hai mô hình độc lập trên cùng bảng điểm. Chỉ chọn một mô hình Fusion cho đầu ra kỹ thuật P1.

**Hiện trạng** · V1/V2 dùng M1C Xception và M2B AASIST-L đóng băng. M3 được chọn theo NLL validation ở cả hai vòng. Tại ngưỡng cảnh báo V1 trên test tạm, M3 phát hiện 18/628 clip bị sửa và báo nhầm 11/610 clip thật. Giữ nguyên [lệnh và kết quả đối chứng](../../research-runbook.md). Chưa có lần fit nào từ cặp mới.

## 1. Tạo điểm đầu vào đúng nguồn

Chỉ bắt đầu sau [003 T010](../003-single-channel-training/tasks.md). Kiểm tra `selection.json`, hash manifest, phiên bản cache, trọng số và quy trình chấm từng kênh. Cùng `clip_id` phải có cùng nhóm, nguồn, split và nhãn. Phân biệt rõ điểm dùng để train Fusion và điểm dùng khi suy luận.

| Phần dữ liệu | Nguồn điểm M1 và M2 | Mục đích | Số B3 dự kiến |
|---|---|---|---:|
| Train | Điểm ngoài fold (OOF) cho từng nhánh tự học | Học hệ số M3, M4 | 7.395 |
| Validation | Hai bản cuối của 003, chỉ học trên train | Chọn bước, mô hình và ngưỡng | 3.946 |
| Calibration | Cùng hai bản cuối | Học nhiệt độ riêng từng mô hình | 1.228 |
| Test tạm | Cùng hai bản cuối sau khi khóa | Kiểm hồi quy trên dữ liệu đã từng xem | 1.238 |
| Test chính thức và từng tập ngoài | Gói đã khóa, không học thêm | Kiểm định riêng khi đủ điều kiện | Đếm sau lọc từng tập |

### Cách tạo điểm ngoài fold cho train

1. Chia **riêng train** thành 5 phần theo `group_id`, seed 44. Giữ các biến thể chung nguồn trong cùng phần, cân đối bốn tổ hợp nhãn khi có thể. Dùng chung một bảng `fold_manifest.csv` cho cả hai kênh, kể cả B1 và B2. Kiểm trùng nhóm, nguồn, hash nội dung và danh tính khi có ánh xạ. Không đổi split gốc.
2. Lần lượt giữ lại một phần. Với mỗi nhánh tự học, khởi tạo lại theo đúng phương pháp đã chọn, học trên bốn phần còn lại. M1 dùng B1+B3, M2 dùng B2+B3. Với mỗi nhánh, chạy lại đúng lịch LR tới `best_epoch` của bản đã khóa ở 003 theo [quy tắc dừng](../early-stopping.md). Bỏ các epoch chờ sau checkpoint tốt nhất. Không cập nhật LR hay quyết định dừng bằng dữ liệu ngoài fold. Tính thống kê chuẩn hóa, trọng số lớp và lấy mẫu chỉ từ phần học. Cấm khởi tạo bằng checkpoint từng học toàn train. Không dùng phần giữ lại để dừng sớm hoặc chọn tham số.
3. Chấm phần giữ lại đúng một lần cho mỗi clip hợp lệ. Ví dụ, nếu gia đình clip G thuộc phần 3, cả M1 và M2 phải loại toàn bộ G khi học để chấm phần 3. Với M1C hoặc M2B đóng băng, có thể tái dùng điểm đã kiểm đúng nguồn, hash và tiền xử lý, không fit trên train. Ghi giới hạn nếu chưa kiểm được trùng lặp với dữ liệu tiền huấn luyện.
4. Ghép năm phần theo mã clip. Mỗi hàng B3 cần một `z_v` và một `z_a` thô, trước nhiệt độ, cùng chiều tăng về giả. Gắn `q_v` và `q_a` trong [0, 1] theo cùng phiên bản [đo chất lượng](../../../training/media.py). Ghi fold, mã run và hash trọng số thực tế từng nhánh cho mỗi hàng. Tách cột định danh, nhãn và thông tin kiểm toán khỏi đặc trưng học.
5. Chặn fit khi có nhóm lọt vào phần học của chính điểm đó, thiếu hoặc trùng hàng, lệch nhãn, sai hash, giá trị không hữu hạn hay chất lượng ngoài miền. Kiểm đủ hai lớp và báo phân bố điểm theo fold so với validation để phát hiện lệch giữa mô hình học trên 4/5 và mô hình học toàn train. Không dùng điểm toàn train thay OOF.

Ngân sách bổ sung tối đa 10 lượt học cho hai nhánh tự học, 5 lượt nếu chỉ một nhánh tự học, 0 nếu cả hai đóng băng. Tái dùng bản cuối 003 khi đúng cấu hình và đã học trên toàn train. Chỉ các bản cuối đi cùng gói suy luận.

## 2. Fit lại trên cùng hàng B3

Nhãn chung là `y = max(y_v, y_a)`. Chỉ V0A0 là âm. Hai mô hình bắt đầu từ hệ số 0, giữ cố định M1 và M2. Dùng cùng ngân sách như [fusion.py](../../../training/fusion.py), tối đa 800 bước, tốc độ học 0,08, L2 0,001 và trọng số lớp thật 1 ở phép so chính. V2 cân lớp là đối chứng phụ.

| Mô hình | Đặc trưng | Điều cần kiểm |
|---|---|---|
| M3 tuyến tính | `z_v, z_a` | Học `b + w_v × z_v + w_a × z_a`. Báo hệ số và lỗi khi chỉ một kênh bị sửa. |
| M4 theo chất lượng | `z_v, z_a, q_v, q_a` | Học `g = sigmoid(b + w_v × q_v + w_a × q_a)`, sau đó `g × z_v + (1 − g) × z_a + c`. Kiểm trọng số hình g khi chất lượng thay đổi. |

Giữ nguyên logit và thay riêng từng chất lượng trên lưới 0, 0,25, 0,5, 0,75, 1. Khi hình xấu hơn, g cần giảm. Khi âm xấu hơn, g cần tăng. Ghi biên độ và trường hợp cổng gần như cố định hoặc đi ngược kỳ vọng. Đối chiếu thêm clip mờ và âm nhiễu trên validation, báo độ phủ, Recall và FPR theo mức chất lượng. Nếu hành vi không phù hợp, ghi rõ giới hạn trước khi đề xuất M4. Tách `M4_sync` khỏi phép chọn chính.

## 3. Chọn Fusion và khóa cảnh báo

1. Chọn bước có NLL validation thấp nhất cho mỗi mô hình. Giữ quy tắc chọn họ theo NLL validation thấp hơn giữa M3 và M4, hòa chọn M3. Ghi cả hai kết quả và mã được chọn trước khi đọc test.
2. Học một nhiệt độ dương cho từng mô hình trên calibration. Trên validation đã hiệu chuẩn, chọn riêng ngưỡng tối đa Recall với FPR ≤ 2% theo [quy tắc cảnh báo](../../../docs/next_turn/metrics.md). Hòa chọn ngưỡng cao nhất. Với 1.963 V0A0 chỉ được tối đa 39 FP. Nếu bản được chọn không có ngưỡng cho Recall dương, dừng đề xuất cảnh báo.
3. Khóa cặp M1/M2, phiên bản đo chất lượng, hệ số, nhiệt độ, ngưỡng, mã mô hình được chọn và hash gói trước khi mở test. Không chuyển sang mô hình còn lại vì điểm test tốt hơn. Tách kết luận về chất lượng xác suất theo NLL khỏi hiệu quả cảnh báo thực tế.

## 4. Chứng minh giá trị của việc train lại

- **So trên cùng B3, cùng nhãn OR.** Đo M1 đã chọn dùng riêng, M2 đã chọn dùng riêng, trung bình hai xác suất, `soft_or = 1 − (1 − p_v)(1 − p_a)`, M3 mới và M4 mới. Hai đường đơn dùng ngưỡng OR riêng học trên B3 validation để so công bằng. Giữ riêng bảng đánh giá theo nhãn đơn kênh ở 003.
- **So với bản cũ.** Giữ M3/M4 V1 và V2 với đúng cặp cũ và ngưỡng cũ. Đối chiếu trên cùng mã clip. Khi cần phân tích đóng góp, fit thêm hai cặp thay riêng M1 hoặc riêng M2 theo cùng giao thức OOF. Ghi rõ trường hợp cặp trùng. Không chọn lại cặp theo test.
- **Báo theo tình huống.** Ghi FPR trên V0A0, Recall trên V1A0, V0A1, V1A1 và toàn bộ clip sửa, FDR, TP/FP/TN/FN, độ phủ. Báo riêng macro-F1 tại 0,5, Brier, AP, ROC-AUC và EER khi tính được. Ghi N/A khi mẫu số bằng 0. B1, B2 cần hiệu chuẩn riêng trước khi trả P1. NONE trả thiếu tín hiệu. Không điền 0 thay kênh thiếu.
- **Định lượng thay đổi.** So M4−M3 và bản được chọn−M3 V1 bằng chênh lệch Recall tại ngưỡng đã khóa và macro-F1 tại 0,5. Lấy mẫu lại cùng `group_id` cho mọi phương án, 2.000 lượt. Chỉ báo khoảng 95% khi dữ liệu thật có ít nhất 10 nhóm và 1.900 lượt hợp lệ. Khoảng chứa 0 thì chưa đủ bằng chứng cải thiện.
- **Kết luận.** Nếu FPR test vượt 2% thì ghi không đạt, không điều chỉnh bằng test. Nếu chưa tăng Recall so với mốc cũ ở mức FPR cho phép, chưa đề xuất thay thế. Báo riêng từng tập. Điểm P1 mô tả dấu hiệu can thiệp kỹ thuật, không xác minh danh tính hay kết luận ý định lừa đảo.

## 5. Việc cần triển khai trước khi chạy

[pipeline.py](../../../training/pipeline.py) hiện dùng điểm từ bộ trích đóng băng, [fusion.py](../../../training/fusion.py) đọc cả test trong lần fit. Cần tách các bước tạo điểm, fit, chọn, hiệu chuẩn, khóa và [đánh giá](../../../training/evaluate.py). Kiểm thử bằng bộ đọc báo lỗi khi chạm split chưa được phép. Không thay nội dung `scores.csv` của V1/V2.

Trong thư mục run mới, lưu `selection.json`, `fold_manifest.csv`, `train_oof.csv`, bảng điểm riêng từng split, `fusion_report.json`, `paired_test.json` và hash từng tệp. Bổ sung phiên bản schema nhận diện đúng cặp và nguồn điểm. Kiểm `analyze` nạp đúng hai bản cuối và tái lập logit, chất lượng, P1 trên clip ngoài train. Từ chối khi tráo checkpoint, sai tiền xử lý, sai hash hoặc dùng demo để xuất kết quả nghiên cứu.

Bàn giao bảng tổng hợp tại `reports/fusion-evaluation.md` với giới hạn, quyết định và đường dẫn bằng chứng. Đối chiếu DL04, DL06, DL08 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).
