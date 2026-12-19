# M1 · Nhóm thử nghiệm M1A · Huấn luyện từ đầu và thử đặc trưng

[M1 · Tổng quan](../../plan.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `003-single-channel-training` · [Quy trình training/003](../../../../003-single-channel-training/plan.md)

**Thứ tự ưu tiên** · Bắt đầu bằng [so sánh các kiến trúc trên RGB](../../architecture.md) và SHAP. Giữ E01–E04 làm bằng chứng riêng cho SmallCNN. Hoãn mở rộng E05–E08 cho đến khi có danh sách kiến trúc đi tiếp. Các vòng đặc trưng dưới đây áp dụng sau bước đó.

## So sánh cùng kiến trúc · US3

Theo [ma trận M1](../../../../m1-comparison.md), M1A cung cấp cột khởi tạo ngẫu nhiên. Tách mã lần chạy X-A, E-A, R-A khỏi các thí nghiệm E01–E08 của SmallCNN.

1. Dựng đúng biến thể Xception, EfficientNet-B0 hoặc ResNet18 đã khóa cho hàng đó. Tắt mọi trọng số pretrained. Lưu cấu hình và hash trạng thái ban đầu.
2. Ghép với [M1B](../M1B/plan.md) cùng head khởi tạo, danh sách ảnh, batch và LR ban đầu chung. Cả hai học toàn mạng. Mỗi lượt tuân theo [quy tắc dừng sớm](../../../../early-stopping.md). Dùng ảnh RGB và trung bình logit.
3. So từng seed với B và điểm cố định của [M1C](../M1C/plan.md). Bàn giao điểm từng clip, độ phủ và chi phí để tổng hợp. Không dùng kết quả chọn đặc trưng riêng của SmallCNN làm lợi thế cho A.

## Nghiên cứu riêng trên SmallCNN · US1–US2

**Mục tiêu** · Tăng Recall ở mức FPR ≤ 2% trên nhãn sửa hình `y_v`. V1 đạt Recall 7,02%, FPR 1,91% và AP 59,52% trên validation.

**Tiến độ 18/12/2026** · [Screen01](../../../../../../reports/m1a-screen01.md) và [screen02](../../../../../../reports/m1-comparison.md) đã kiểm kỹ thuật E01–E04, gồm E03-W. [Năm phiên dừng theo AP](../../../../../../reports/m1-frequency-44.md) trên cùng seed 44 cho thấy E03 dẫn đầu nhóm F2 với Recall 9,44%, FPR 1,95% và AP 62,75%. Giữ E03 làm đại diện tạm thời cho F2. Còn E05–E07 trước khi chọn hai nhóm cho E08.

| Vòng | Câu hỏi | Đầu ra |
|---|---|---|
| 0 | Có tái lập được V1 và tách riêng dữ liệu đánh giá không? | Danh sách clip, kiểm thử và ngân sách đã khóa |
| 1 | Từng đặc trưng bổ sung được gì cho RGB? | Tối đa hai nhóm bổ sung và một tổ hợp |
| 2 | Optimizer, loss và cách gộp nào có triển vọng? | Hai cách học thay thế cho V1 |
| 3 | Thứ hạng có đổi khi kết hợp đặc trưng với cách học khác? | Ma trận so sánh chéo và hai ứng viên |
| 4 | Cấu hình nào ổn định qua nhiều lần huấn luyện? | Quyết định giữ V1 hoặc chọn ứng viên, kèm bằng chứng |

### 0. Khóa dữ liệu và đối chứng

Giữ [LAV-DF Balanced v1, split 44](../../../../../../reports/data-split.md). Chia theo video nguồn trước khi trích ảnh. Giữ cùng `group_id` cho bản gốc và các biến thể. Seed chia tập luôn là 44, kể cả khi đổi seed huấn luyện.

| Tập sau lọc B1/B3 ở 2 FPS | Không sửa hình | Sửa hình | Vai trò |
|---|---:|---:|---|
| Train | 4.944 | 2.453 | Học trọng số và thống kê chuẩn hóa |
| Validation | 2.622 | 1.324 | Chọn checkpoint, cấu hình và ngưỡng |
| Calibration | 811 | 417 | Học nhiệt độ sau khi chốt cấu hình |
| Test tạm | 818 | 421 | Kiểm tra cấu hình đã khóa |

Giữ riêng 3.452 clip test công bố trước lọc. Đối chiếu SHA-256 manifest, `pipeline_id`, mã clip, nhãn và nhóm. Ghi độ phủ trên tổng số clip trước lọc và số clip từng ô V/A. Không dùng nhãn âm, `fake_periods` hay đường dẫn nguồn làm đầu vào.

**Đối chứng E01** · Dùng [cache 2 FPS](../../../../../../docs/next_turn/cache-kaggle.md), ảnh RGB 128 × 128, SmallCNN, một ảnh ngẫu nhiên mỗi clip khi học, AdamW với learning rate 0,001, BCEWithLogits và trung bình logit khi chấm. Batch 2, tích lũy 4. V1 cũ giới hạn 25 epoch, patience 5. Khi so mới, chạy lại đối chứng theo quy tắc dừng chung. V2 từng đổi trọng số dương thành 2,0155. Đối chiếu V1 bằng điểm lưu sẵn trước khi chạy mới.

**Lượt chọn cấu hình** · Dùng [train_ap.py](../../../../../../training/train_ap.py) và [review_ap.py](../../../../../../training/review_ap.py) theo [hướng dẫn](../../../../../../training/AP-RUNS.md). Lệnh `train.py --screen` dùng cho lịch sử và kiểm kỹ thuật. Không dùng lượt ngắn hoặc lượt theo lịch cũ để chọn đặc trưng.

### 1. Đo đóng góp của từng nhóm đặc trưng

Giữ cách học E01. Với từng seed, lưu thứ tự clip và chỉ số ảnh đã chọn để các biến thể dùng cùng ảnh. Tạo đặc trưng phụ từ đúng vùng mặt RGB 256 × 256 trước khi thu nhỏ đầu vào SmallCNN. Giữ nguyên phép tăng cường dữ liệu giữa các lần chạy. Trong cùng một nhóm, thử từng biến thể riêng.

| Mã | Nhóm | Đầu vào bổ sung và phép kiểm |
|---|---|---|
| E01 | F1 · Không gian | RGB toàn mặt. SmallCNN học kết cấu, màu và bố cục. Đối chiếu kích thước vector 256 chiều. |
| E02 | F2 · Tần số | Phổ biên độ FFT hai chiều trên ảnh xám, dịch tâm và lấy `log(1 + biên độ)`. Kiểm ảnh hằng và ảnh sọc. |
| E03 | F2 · Tần số | Hệ số DCT khối 8 × 8. Thử riêng E03-W với ba dải chi tiết wavelet Haar một mức. |
| E04 | F5 · Nhiễu | Bản đồ phần dư từ bộ lọc thông cao SRM cố định. Kiểm ảnh phẳng và lưu phiên bản bộ lọc. |
| E05 | F3 · Hình học | Mốc mặt căn chỉnh, tọa độ chuẩn hóa theo khoảng cách hai mắt, độ mở mắt (EAR) và miệng (MAR). Kiểm trường hợp mất mốc hoặc mẫu số bằng 0. |
| E06 | F6 · Vùng mặt | Cắt mắt, miệng, mũi và viền mặt theo mốc. Dùng chung bộ mã hóa vùng. Thử riêng vùng miệng và cả bốn vùng để đo phần tăng thêm. |
| E07 | F4 · Thời gian | Hiệu tuyệt đối giữa hai ảnh mặt đã căn chỉnh. Thử riêng E07-OF với optical flow. Kiểm thứ tự thời gian, khoảng trống và cặp ảnh tĩnh. |
| E08 | Kết hợp | RGB cộng hai nhóm bổ sung đứng đầu nếu đủ điều kiện. Bỏ lần lượt từng nhóm để xác định phần đóng góp khi học chung. |

**Cách ghép** · Giữ nhánh RGB. Dùng CNN nhỏ cho bản đồ ảnh và MLP cho vector hình học. Chiếu mỗi nhánh phụ về 32 chiều rồi nối với vector RGB trước lớp phân loại. Ghi số tham số. Với tổ hợp dẫn đầu, thêm đối chứng RGB có số tham số tương đương để kiểm ảnh hưởng của việc tăng kích thước mạng.

**Mẫu thiếu** · Giữ mọi clip RGB hợp lệ. Nếu thiếu mốc hoặc cặp ảnh, dùng mặt nạ cho nhánh phụ, giữ dự đoán RGB và ghi lý do. Nếu mất cả RGB, trả trạng thái thiếu tín hiệu. Báo tỷ lệ dùng được từng nhánh theo lớp. So sánh cả trên tập chung và toàn bộ tập RGB có xử lý thiếu.

**Thử nghiệm thời gian** · [Cache chia phần](../../../../../../training/cache_parts.py) chỉ lưu ảnh mặt đã lọc, thiếu mốc thời gian. Cần trích lại chuỗi có thời gian và mã khung từ video gốc cho E07. Ghép đúng hai khung liên tiếp có cùng mặt, bỏ cặp bị đứt quãng. Giữ cùng khung đích cho RGB và cặp ảnh. Thử ở 2 FPS trước. Nếu tăng lên 5 FPS, tạo cache độc lập và chạy cả RGB lẫn RGB + F4 ở 5 FPS. Báo riêng ảnh hưởng của FPS. Chỉ so chéo các ô cùng FPS.

### 2. Sàng lọc thuật toán trên RGB

Giữ E01 và thay từng yếu tố. Các giá trị dưới đây là điểm khởi đầu cho vòng sàng lọc. Ghi rõ learning rate, weight decay, tham số optimizer và lịch học của từng lần chạy.

| Yếu tố | Các biến thể đề xuất | Giữ cố định |
|---|---|---|
| A · Optimizer | A01 AdamW, A02 Adam, A03 SGD momentum 0,9, A04 RMSprop, A05 RAdam. Thử LR 0,0003 và 0,001 cho mỗi loại, riêng SGD thử 0,01 và 0,03. | BCE, trung bình logit, cùng batch và quy tắc dừng |
| B · Loss | B01 BCE, B02 Weighted BCE theo tỷ lệ âm/dương train, B03 Focal Loss γ = 2, B04 Asymmetric Loss γ dương = 0 và γ âm = 4, B05 BCE làm mềm nhãn với ε = 0,05. | AdamW 0,001, trung bình logit, không cộng dồn cân lớp |
| P · Gộp khi chấm | P01 trung bình, P02 cực đại, P03 trung bình Top-K với K = max(1, làm tròn lên 20% số ảnh hợp lệ). | Dùng lại logit từng ảnh của cùng checkpoint, không train lại ba lần |
| P04 · Học theo clip | Multiple Instance Learning (MIL) với attention học trọng số khung. So với MIL gộp trung bình trên cùng chuỗi. | Lấy tối đa 8 khung cách đều mỗi clip, mặt nạ cho chuỗi ngắn, loss ở cấp clip cho cả hai bản |

Không thể học attention theo thời gian từ một ảnh duy nhất. Ghi MIL thành phép so riêng vì cách lấy mẫu và đơn vị tính loss cùng thay đổi. So cả chi phí theo clip và số ảnh đã xử lý.

### 3. Ma trận kết hợp

1. Chọn biến thể tốt nhất của mỗi nhóm F2–F6 ở 2 FPS theo quy tắc xếp hạng ở vòng 4. Lấy hai nhóm đứng đầu có ngưỡng khả thi, kể cả khi chưa vượt RGB. Ghi rõ trường hợp đó để kiểm tra xem kết hợp hai nhóm có làm thay đổi kết quả hay không. Giữ thử nghiệm 5 FPS ở bảng riêng.
2. Từ vòng 2, lập ba cách học. **R0** giữ thuật toán của E01 cho mọi đầu vào. **R1** ghép optimizer và LR tốt nhất với loss tốt nhất, giữ P01. Nếu trùng R0, dùng tổ hợp khác tốt nhất đã đo với P01. **R2** dùng optimizer và loss của R1 với cách gộp thay thế tốt nhất trong P02–P04. Đo lại tổ hợp mới vì kết quả từng yếu tố chưa chứng minh hiệu quả khi ghép.
3. Điền mỗi ô bằng Recall tại FPR ≤ 2%, AP, độ phủ và chi phí. Nếu không đủ hai nhóm, bỏ hàng không tạo được và ghi lý do. Nếu R2 dùng MIL, thêm đối chứng MIL trung bình cho từng hàng tương ứng.

| Đặc trưng | R0 · V1 | R1 · Đổi cách tối ưu và loss | R2 · Đổi cách gộp |
|---|---|---|---|
| RGB | Mốc V1 | RGB × R1 | RGB × R2 |
| RGB + nhóm thứ nhất | Đo riêng nhóm 1 | Nhóm 1 × R1 | Nhóm 1 × R2 |
| RGB + nhóm thứ hai | Đo riêng nhóm 2 | Nhóm 2 × R1 | Nhóm 2 × R2 |
| E08 · RGB + cả hai | E08 × R0 | E08 × R1 | E08 × R2 |

So theo cột để đo phần tăng thêm của đặc trưng, theo hàng để đo tác động của cách học. Nếu nhóm dẫn đầu thay đổi theo cột, báo tương tác đó. Với E08, so trực tiếp với hai hàng chỉ có một nhóm bổ sung trong cùng cột.

**Ngân sách và điều kiện dừng** · Vòng 1–3 dùng seed 44 và [quy tắc dừng theo AP validation](../../../../early-stopping.md) cho từng cấu hình học, gồm E01 và mọi nhóm đặc trưng hợp lệ. Các lượt 1–5 epoch chỉ đo tài nguyên và kiểm mã. Không dùng chúng để loại đặc trưng hoặc chọn tổ hợp. Chỉ dùng lại kết quả khi hash dữ liệu, mã, cấu hình, seed và giao thức khớp. Khi thiếu GPU, đánh dấu lượt chưa hoàn thành và giới hạn kết luận theo số cấu hình đã đo.

### 4. Chọn và kiểm chứng cấu hình

1. **Chọn checkpoint** theo AP validation cao nhất trong mỗi lần train, giữ epoch sớm hơn khi hòa. Ghi AP trừ tỷ lệ dương (1.324/3.946 ở 2 FPS) theo [mục tiêu CNN](../../../../../../docs/next_turn/metrics.md).
2. **Chọn ngưỡng riêng** theo [quy tắc trong evaluate.py](../../../../../../training/evaluate.py) với nhãn `y_v`. Gộp điểm trùng nhau, tối đa hóa Recall khi FPR ≤ 2%, chọn ngưỡng cao nhất nếu hòa. Trong 2.622 clip không sửa hình, tối đa 52 clip được phép báo nhầm. Loại cấu hình không có ngưỡng cho Recall dương khả thi. Không lấy ngưỡng V1 áp cho model khác.
3. **Xếp hạng** theo Recall validation giảm dần rồi AP giảm dần, thời gian suy luận mỗi clip tăng dần và VRAM tăng dần trên cùng thiết bị. Chỉ xét các bản có cùng tập đánh giá, đủ hai lớp, không rò rỉ và nạp lại được. Báo thêm ROC-AUC, số đếm TP/FP/TN/FN, FDR, số tham số và giờ GPU.
4. **Xác nhận** tối đa hai ứng viên tốt nhất và đối chứng RGB × R0 với seed huấn luyện 44, 45, 46. Dùng cùng seed cho từng cặp và cùng quy tắc dừng như vòng 3. Báo trung bình, độ lệch chuẩn và chênh lệch từng seed. Chỉ xét thay V1 khi cả ba cặp có ngưỡng khả thi, Recall trung bình cao hơn đối chứng và Recall cao hơn ở ít nhất hai trong ba cặp. Xếp các ứng viên đạt điều kiện theo giá trị trung bình ở bước 3. Nếu không có ứng viên đạt, giữ V1. Dùng seed 44 cho bản bàn giao để tránh chọn seed theo điểm.
5. **Khóa và chấm** cấu hình, trọng số, FPS và cách gộp trước khi học nhiệt độ trên calibration. Quy đổi ngưỡng logit đã chọn sang xác suất bằng cùng nhiệt độ và kiểm lại số đếm validation. Lưu ngưỡng đủ độ chính xác. Chấm test tạm với ngưỡng cố định, báo thêm Brier và macro-F1 tại 0,5. Nếu vượt FPR 2%, ghi không đạt, không chỉnh ngưỡng theo test. Chỉ mở test chính thức trong lần đánh giá cuối với manifest riêng sau khi khóa toàn bộ quy trình.

## Bàn giao cho vòng chọn M1

Đưa SmallCNN và các cấu hình đã xác nhận đầy đủ vào vòng chọn M1. Giữ riêng kết quả sàng lọc ngắn. Theo [bảng so sánh M1](../../../../m1-comparison.md) và [quy tắc khóa cặp](../../../../model-selection.md). Nếu được chọn, cung cấp cấu hình để huấn luyện lại theo nhóm tại 004.

## Bằng chứng đối chiếu

- **Đã có** · `artifacts/vetra-result-1/{V1,V2}/M1A/`, `artifacts/m1a-measured/m1a_scores.json` và `m1a_alerts.json` cùng thư mục.
- **Dự kiến** · Mỗi lần chạy lưu riêng dưới `artifacts/m1a-experiments/<run_id>/`. Lưu cấu hình, phiên bản mã, hash manifest và cache, seed, FPS, thiết bị, lịch sử, checkpoint và hash, điểm từng clip theo nhóm, thời gian, VRAM, trạng thái lỗi. Giữ dữ liệu riêng ngoài Git.
- **Báo cáo** · Tổng hợp vào `reports/m1a-experiments.md` gồm bảng xếp hạng validation, ma trận kết hợp, kết quả bỏ từng nhóm, cấu hình đã khóa, kết quả test và các ô chưa đo. Tách số liệu thật khỏi kiểm thử bằng dữ liệu tổng hợp.

[Kiểm tra công việc của M1A](tasks.md) · [Tiêu chí đo](../../../../../../docs/next_turn/metrics.md)
