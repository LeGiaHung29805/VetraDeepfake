# M1 · So sánh ba cách sử dụng trọng số trên cùng kiến trúc

[Mục lục training](README.md) · [Kế hoạch chung M1](models/M1/plan.md) · [M1A · Từ đầu](models/M1/experiments/M1A/plan.md) · [M1B · Chuyển giao](models/M1/experiments/M1B/plan.md) · [M1C · Đóng băng](models/M1/experiments/M1C/plan.md)

**Trạng thái 18/12/2026** · [Đã chạy cột A trên RGB](../../reports/m1-architecture-44.md) với LR 0,001, seed 44 cho ba hàng. Chưa có hàng nào hoàn tất cả ba hướng. Áp dụng [kế hoạch kiến trúc](models/M1/architecture.md) trước khi thử thêm đặc trưng.

**Đầu ra cho Fusion** · Dùng phép so theo hàng để nghiên cứu ảnh hưởng của trọng số. Sau đó đưa các cấu hình đủ bằng chứng, kể cả SmallCNN, vào [vòng chọn một M1](model-selection.md). Giữ Xception V1/V2 làm mốc. Chỉ phiên bản Fusion mới dùng cấu hình thắng.

Mỗi hàng là một kiến trúc. Đọc ngang để so phương pháp trên cùng ảnh mặt. Đọc dọc để so các kiến trúc trong một phương pháp. Ba nhánh chạy độc lập. Mỗi nhánh trả một điểm sửa hình cho mỗi clip.

| Câu hỏi | Phép so | Có thể kết luận gì? |
|---|---|---|
| Khởi tạo từ ImageNet giúp được bao nhiêu? | M1B trừ M1A | Tác động của khởi tạo khi giữ nguyên kiến trúc, lịch học và dữ liệu |
| Có lợi khi huấn luyện trên LAV-DF so với dùng sẵn bộ phát hiện Deepfake? | M1A và M1B lần lượt so với M1C | Hiệu quả thực tế và chi phí của ba phương án. M1C khác cả dữ liệu tiền huấn luyện lẫn việc có cập nhật trọng số |
| Phương pháp nào ổn định trên nhiều kiến trúc? | Tổng hợp các hàng đủ điều kiện | Mức nhất quán của kết quả trong phạm vi đã thử |

## 1. Ma trận đề xuất

| Thứ tự | Kiến trúc và ảnh RGB | M1A · Khởi tạo ngẫu nhiên | M1B · Khởi tạo từ ImageNet | M1C · Checkpoint Deepfake đóng băng |
|---|---|---|---|---|
| 1 | Xception original · 256 × 256 | X-A · Học toàn mạng | X-B · Cần kiểm trọng số khớp bản original | X-C · Có trọng số trong [danh mục dự án](../../training/assets.py), còn kiểm xuất xứ và trùng dữ liệu |
| 2 | EfficientNet-B0 · 224 × 224 | E-A · Học toàn mạng | E-B · Có cách nạp ImageNet, cần chạy lịch chung | E-C · Cần tìm checkpoint Deepfake đúng biến thể |
| 3 | ResNet18 · 224 × 224 | R-A · Bổ sung kiến trúc | R-B · Kiểm nguồn và phiên bản ImageNet | R-C · Cần tìm checkpoint Deepfake tương thích |

**Chọn hàng đầu tiên** theo thứ tự trên sau khi kiểm trọng số. Nếu X-B chưa sẵn sàng, ưu tiên hoàn thành cặp E-A/E-B trong khi xác minh X-B. Đánh dấu ô thiếu là `N/A` và ghi lý do. Không lấy X-C ghép với E-A/E-B để kết luận về cùng một kiến trúc. SmallCNN V1 vẫn là mốc nội bộ của M1A.

**Điều kiện ghép hàng.** Khóa mã định nghĩa mạng, số lớp, số kênh, kích thước, head phân loại, thứ tự lớp, chuẩn hóa và số tham số trước khi chạy. Nếu M1C dùng hai logit, A và B dùng cùng head hai lớp và cùng điểm `logit_giả − logit_thật`. Nếu cả hàng dùng một logit, khóa chiều dương là sửa hình. Khi nạp ImageNet chỉ thay head phân loại gốc. M1C giữ nguyên toàn bộ head và trọng số, chạy ở chế độ đánh giá kể cả BatchNorm. Tải nghiêm ngặt và đối chiếu đầu ra trên mẫu đã biết. Nếu cần đổi kiến trúc hoặc cách tiền xử lý riêng cho một ô, báo phép đo đó riêng.

Trước khi xem điểm, ghi nguồn, phiên bản, quyền sử dụng, tập tiền huấn luyện, SHA-256 và khả năng trùng nguồn với các tập đánh giá. Chọn một checkpoint ngoài cho mỗi ô theo khả năng tương thích và nguồn gốc đã kiểm. Không chọn trọng số ngoài bằng test. Nếu biết có trùng thì loại khỏi phép so độc lập, nếu chưa xác minh thì ghi thăm dò. Khi thiếu trọng số Deepfake, không dùng checkpoint đã học trên LAV-DF của A/B thay cho C.

## 2. Khóa dữ liệu và cách tính điểm

**LAV-DF Balanced v1** · Dùng [manifest phát triển seed 44](../../reports/data-split.md) và [cache 2 FPS](../../docs/next_turn/cache-kaggle.md). Chuẩn bị một danh sách clip B1/B3 duy nhất theo `clip_id`, `group_id`, split, `y_v` và thứ tự ảnh mặt. Giữ các biến thể cùng nguồn trong một tập. Không dùng nhãn âm làm đầu vào. Mọi hàng dùng cùng ảnh gốc RGB 256 × 256. Chỉ thay kích thước và chuẩn hóa theo cấu hình đã khóa cho cả hàng.

| Tập | Không sửa hình | Sửa hình | M1A và M1B | M1C |
|---|---:|---:|---|---|
| Train | 4.944 | 2.453 | Cập nhật trọng số | Không học |
| Validation | 2.622 | 1.324 | Chọn checkpoint, so cấu hình, chọn ngưỡng | Chấm trọng số cố định, chọn ngưỡng |
| Calibration | 811 | 417 | Học nhiệt độ sau khi khóa | Chỉ hiệu chuẩn điểm ngoài mạng nếu cần báo xác suất |
| Test tạm | 818 | 421 | Kiểm tra một lần sau khi khóa | Cùng mã clip và ngưỡng đã khóa của C |

- Dùng cùng ảnh và thứ tự khi đánh giá. Gộp trung bình logit mọi ảnh hợp lệ của clip. Không dùng FFT, đặc trưng phụ, Top-K hoặc ensemble trong phép so chính. Giữ các thí nghiệm này ở [kế hoạch chuyên sâu M1A](models/M1/experiments/M1A/plan.md).
- Hash danh sách trước khi chạy. Đối chiếu mã clip, nhóm nguồn, nhãn và số ảnh từng clip trước khi so. [scores.csv của Fusion](002-media-branches/plan.md) chỉ có B3, thiếu một clip B1 trên test tạm. Xuất điểm M1C riêng cho cả B1 và B3. Nếu một nhánh thiếu điểm, kiểm nguyên nhân, báo độ phủ từng lớp và so trên giao chung cố định. Không gán số 0 cho tín hiệu thiếu.
- Tập test công bố 3.452 clip trước lọc giữ riêng đến đợt đánh giá cuối. [MOZAIC](../../data/DATASETS.md) chỉ dùng kiểm tra chéo bộ sau khi xác minh quyền, ánh xạ nhãn và trùng nguồn. Giữ nguyên trọng số, cách gộp và ngưỡng. Báo hai bộ riêng. Chưa có ánh xạ danh tính đầy đủ cho LAV-DF.

## 3. Thiết kế một hàng

1. **Kiểm kỹ thuật.** Dùng [train_ap.py](../../training/AP-RUNS.md) cho E-A/E-B và R-A/R-B. Hoàn thiện bộ chọn kiến trúc độc lập với mã M1A/B/C, chế độ chỉ train và validation cho A/B, chế độ suy luận cho C. [train.py](../../training/train.py) hiện gắn M1A với SmallCNN và M1B với EfficientNet-B0. `--screen` hiện chỉ hỗ trợ một số thí nghiệm M1A. Kiểm hash sai, nhãn đảo, thiếu ảnh, ảnh khác thứ tự và khả năng nạp lại trước khi cấp GPU.
2. **Cố định thí nghiệm A/B.** Cho cả hai học toàn mạng từ bước đầu, cùng head khởi tạo theo seed, cùng trạng thái huấn luyện BatchNorm, cùng lịch xáo trộn và một ảnh ngẫu nhiên mỗi clip mỗi epoch. Tắt tăng cường dữ liệu ở phép so chính. Khác biệt dự kiến duy nhất là trọng số ban đầu của bộ trích đặc trưng. Lịch đóng băng rồi mở khối cuối của imagenet01 là thí nghiệm phụ.
3. **Chọn LR ban đầu.** AdamW, weight decay 0,01, không cân lớp. Dùng BCEWithLogits cho một đầu ra hoặc CrossEntropy cho hai lớp. Batch 2, tích lũy 4. Nếu hết VRAM, đổi cả cặp sang 1 × 8 và chạy lại. Sau kiểm kỹ thuật, thử LR ban đầu 0,001 và 0,0001 cho cả A và B với seed 44. Mỗi lượt theo [quy tắc dừng chung](early-stopping.md). Chọn LR ban đầu chung có trung bình AP tốt nhất của A/B cao nhất, hòa chọn LR nhỏ hơn. Không dùng điểm sau 5 epoch để chọn LR.
4. **Đo chính.** Xác nhận mỗi cặp với seed 44, 45, 46. Dùng cùng LR ban đầu, quy tắc giảm LR và dừng sớm. Dùng cùng lịch lấy mẫu ở các epoch hai bên cùng chạy. Ghi riêng lịch LR thực tế, epoch tốt nhất, epoch dừng và giờ GPU từng bên. Được dùng lại seed 44 nếu khớp đầy đủ giao thức. C chạy một lần cố định, không nhân bản thành ba lần đo độc lập.
5. **Khóa trước đánh giá.** Chốt mã, cấu hình, trọng số, ngưỡng và danh sách clip. Dùng seed 44 cho checkpoint A/B bàn giao, không chọn seed theo test. Nếu hiệu chuẩn, học nhiệt độ riêng trên calibration, đổi ngưỡng logit sang xác suất tương ứng và kiểm số đếm validation không đổi. Lưu riêng điểm M1C gốc cho Fusion.

## 4. Quy tắc kết luận

1. **Từng lần đo.** Trên validation, dùng [select_threshold](../../training/evaluate.py) để tối đa Recall với FPR ≤ 2% cho từng model. Giữ các điểm bằng nhau cùng phía và chọn ngưỡng cao nhất khi hòa. Mẫu âm gồm cả clip chỉ sửa tiếng. Với 2.622 âm, tối đa 52 FP. Nếu không có ngưỡng cho Recall dương, ghi không đạt. Không loại các lần thất bại để nâng trung bình.
2. **Trong mỗi hàng.** So Recall trung bình của A/B qua ba seed với Recall cố định của C. Ghi từng seed, độ lệch chuẩn A/B và chênh lệch theo cặp. Ưu tiên Recall cao hơn, rồi AP cao hơn, rồi thời gian suy luận trung vị mỗi clip thấp hơn trên cùng thiết bị. Để đề xuất một phương pháp dẫn đầu, yêu cầu đủ lần đo khả thi và thắng về Recall ở ít nhất hai trong ba cặp so với từng đối thủ. Nếu chưa có khác biệt rõ, ghi đồng hạng hoặc chưa đủ bằng chứng.
3. **Giữa các hàng.** Tách bảng A/B khỏi bảng A/B/C. Tổng hợp bằng trung bình đều theo kiến trúc trên các hàng đủ cùng tập phương pháp, kèm số hàng thắng. Một hàng chỉ cho kết luận ở kiến trúc đó. Chỉ đề xuất một phương pháp chung khi có ít nhất hai hàng đủ ba hướng và phương pháp đứng đầu trung bình cũng thắng đa số hàng. Nếu kết quả đảo chiều, báo lựa chọn theo kiến trúc.
4. **Xác nhận.** Báo từng test tại ngưỡng đã khóa. Nếu FPR vượt 2%, ghi không đạt trên tập tương ứng và không điều chỉnh bằng test. Báo khoảng 95% của chênh lệch Recall bằng 2.000 lần lấy mẫu lại cùng các `group_id` cho các nhánh, giữ nguyên ngưỡng. Ghi số nhóm và số lượt hợp lệ. Nếu khoảng chứa 0 hoặc chưa đủ nhóm, chỉ mô tả chênh lệch quan sát. Không thay model Fusion theo kết quả thăm dò.

**Bàn giao dự kiến** · [training/003 T005–T006](003-single-channel-training/tasks.md) tổng hợp vào `reports/m1-comparison.md` theo từng kiến trúc × hướng × seed, gồm nguồn trọng số, hash, AP, ROC-AUC, Recall, FPR, FDR, TP/FP/TN/FN, độ phủ, giờ GPU, VRAM và độ trễ. Tách macro-F1 tại 0,5 và Brier sau hiệu chuẩn. Ghi riêng ô thiếu, lý do và phạm vi kết luận. Điểm từng clip và checkpoint lưu riêng ngoài Git.

## 5. Số đo đã có để tham khảo

| Phiên trên validation | Kiến trúc | AP | Recall khi FPR ≤ 2% | TP / FP |
|---|---|---:|---:|---:|
| M1A V1 | SmallCNN | 59,52% | 7,02% | 93 / 50 |
| M1B imagenet01 | EfficientNet-B0 | 53,55% | 6,34% | 84 / 52 |
| M1C đóng băng | Xception | 31,58% | 1,36% | 18 / 52 |

[Nhật ký đo](../../docs/rut_kinh_nghiem/README.md) ghi cùng cỡ mẫu 3.946 clip. [Đã xuất điểm validation M1B theo clip và kiểm ghép cặp](../../reports/m1-comparison.md). Ba dòng này khác kiến trúc, đầu vào và lịch học nên chưa tách được ảnh hưởng của phương pháp. [M0](models/M0/spec.md) dùng nhãn OR và [screen01](../../reports/m1a-screen01.md) dùng ngân sách ngắn, đều nằm ngoài bảng xếp hạng chính.
