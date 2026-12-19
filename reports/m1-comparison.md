# M1 · Thử nghiệm phát hiện sửa hình trên LAV-DF

[Kế hoạch M1](../specs/training/models/M1/plan.md) · [Ma trận trọng số](../specs/training/m1-comparison.md) · [Tiêu chí lựa chọn](../specs/training/model-selection.md) · [Screen01](m1a-screen01.md)

**Phân biệt giao thức** · Theo [quy tắc dừng sớm](../specs/training/early-stopping.md), chỉ các lượt mới có đầy đủ bằng chứng dừng theo AP mới được xét chọn. Các bảng 1 và 5 epoch bên dưới chỉ kiểm kỹ thuật. Mọi kết quả V1/V2, imagenet01 và các lượt 25 epoch theo lịch cũ được lưu riêng làm lịch sử.

## Kiến trúc RGB · Seed 44, LR 0,001

[So sánh bốn kiến trúc và SHAP](m1-architecture-44.md) · [Kết quả](m1-architecture-44.csv) · [130 epoch](m1-architecture-44-epochs.csv)

Cùng khởi tạo ngẫu nhiên, SmallCNN đạt Recall 5,51%, ResNet18 2,34%, EfficientNet-B0 2,11% và Xception 2,04% tại FPR ≤ 2%. Đây là vòng đầu. Cần so thêm LR và nguồn trọng số trước khi chọn kiến trúc để mở rộng đặc trưng.

## Thử đặc trưng riêng trên SmallCNN · Seed 44

[So sánh đủ năm cấu hình](m1-frequency-44.md) · [Chỉ số và checkpoint](m1-frequency-44.csv) · [357 epoch](m1-frequency-44-epochs.csv)

**E03 (RGB + DCT) dẫn đầu ở seed 44** với AP 62,75%, Recall 9,44% và FPR 1,95%. So với RGB, E03 phát hiện thêm 52 clip sửa hình và giảm một báo nhầm. Trong nhóm tần số F2, Haar đạt Recall 7,78% và FFT đạt 7,63%. Cả ba phiên mới đều đã dừng theo AP. Chưa chọn M1 cho Fusion.

## Đối chứng ban đầu · RGB và SRM

**Chưa khóa cấu hình M1.** Với cùng SmallCNN, thêm SRM giúp phát hiện thêm 18 clip ở ngưỡng báo nhầm cho phép trong lần đo này. RGB có AP cao hơn trên toàn bộ dải ngưỡng. Cả hai vẫn bỏ sót trên 93% clip sửa hình tại ngưỡng cảnh báo.

| Run Kaggle riêng tư v1 | Epoch tốt nhất / dừng | AP | ROC-AUC | Recall | FPR | TP / FP | FN / TN |
|---|---:|---:|---:|---:|---:|---:|---:|
| [E01 · RGB](https://www.kaggle.com/code/legiahung2908/vetra-ap-rgb44) | 69 / 79 | 62,10% | 83,28% | 5,51% | 1,98% | 73 / 52 | 1.251 / 2.570 |
| [E04 · RGB + SRM](https://www.kaggle.com/code/legiahung2908/vetra-ap-srm44) | 52 / 62 | 59,70% | 81,89% | 6,87% | 1,95% | 91 / 51 | 1.233 / 2.571 |

Trên 1.324 clip sửa hình, 27 clip được cả hai phát hiện, 64 chỉ được E04 phát hiện và 46 chỉ được E01 phát hiện. Chênh lệch Recall E04 trừ E01 là **+1,36 điểm phần trăm**. Lấy mẫu lại theo 3.265 nhóm nguồn, 2.000/2.000 lượt hợp lệ, khoảng 95% từ −0,23 đến +3,06 điểm phần trăm. Khoảng chứa 0. Kết quả phụ thuộc seed và ngưỡng chọn trên validation, chưa chứng minh lợi thế ổn định của SRM.

![Đường AP của hai phiên và các lần giảm learning rate](m1-ap-44.svg)

[Tải lịch sử 141 epoch](m1-ap-44.csv) gồm loss, AP chưa làm tròn, LR hiện tại và kế tiếp, bộ đếm của hai cơ chế, thời gian và epoch tốt nhất.

| Cấu hình | Giảm LR sau epoch | Chuẩn bị cache | Tổng giờ GPU | Đỉnh MiB | Độ trễ trung vị |
|---|---|---:|---:|---:|---:|
| E01 | 29, 35, 45, 57, 67, 74 | 221,1 s | 1,093 | 10.496,5 | 25,20 ms/clip |
| E04 | 32, 40, 50, 57 | 220,9 s | 0,915 | 10.703,9 | 24,61 ms/clip |

Cả hai dùng Tesla T4 và PyTorch 2.11.0+cu130, dừng với `early_stop`. Độ trễ tính trên cùng 100 clip sau 4 clip khởi động, gồm tiền xử lý ảnh đã cắt, chưa gồm giải mã và dò mặt. E04 có 394.033 tham số, E01 có 389.153. Cần đối chứng RGB tương đương số tham số trước khi quy toàn bộ thay đổi cho SRM.

**Kiểm chứng** · [review_ap.py](../training/review_ap.py) tái tạo đủ 141 quyết định, đối chiếu lịch lấy mẫu, mã nguồn, 3.946 mã clip, nhóm, nhãn và số khung. Đã nạp lại cả hai checkpoint và kiểm probe CPU. Ngưỡng logit của E01 là 1,0836438313 và E04 là 0,9394549549, làm tròn để hiển thị. Không hiệu chuẩn hoặc chấm test trong đợt này. Ví dụ ở E01, epoch 63 tăng AP từ 0,619385 lên 0,619890 và lưu checkpoint nhưng chưa đủ đặt lại bộ đếm. Epoch 69 vượt mốc, sau đó đủ 10 epoch chững.

| Bằng chứng | SHA-256 |
|---|---|
| Lịch lấy mẫu chung | `17687a7a3d62efd7ddc87eb511d3bb86679ff6b9fb0d3193b255caa7d13056fb` |
| E01 best.pt | `6a943ed42fd4809ae8869bd13cf3e6e2c889686b85bcf951fa8ef6493c651275` |
| E04 best.pt | `070f9ba16baaaa9629588956539022c61aebd0bffef303996861c877fd47aa3f` |

**Tiếp theo** · Ưu tiên hoàn thành phép so LR và nguồn trọng số trên RGB, kiểm nguồn của M1C. Sau khi chọn kiến trúc đi tiếp, đo đặc trưng và tổ hợp, rồi thử optimizer và loss. Xác nhận ứng viên cuối với seed 44, 45, 46 trước khi chuyển sang Fusion.

## Cách kiểm riêng hai lượt RGB và SRM

Dữ liệu riêng ở `artifacts/ap-runs/{rgb44-v1,srm44-v1}/ap`. [Hướng dẫn tái lập](../training/AP-RUNS.md) ghi cách đóng gói, lấy đầu ra và khôi phục. Chạy lệnh sau với đường dẫn kết quả mới để không ghi đè bản đã kiểm.

```powershell
python training/review_ap.py artifacts/ap-runs/rgb44-v1/ap artifacts/ap-runs/srm44-v1/ap --out artifacts/ap-runs/review-44.json
```

## Thiết kế đợt thử với giao thức dừng theo AP

Đợt đầu kiểm khả năng tái lập của hai đường chạy. E01 là đối chứng chỉ dùng RGB. E04 bổ sung phần dư từ bộ lọc SRM đã có mã và dữ liệu tương thích, không cần thêm mốc mặt hay timestamp. Cả hai khởi tạo lại, seed 44, AdamW 0,001, weight decay 0,01, BCE, batch 2 × tích lũy 4, trung bình logit theo clip. Đợt tiếp theo giữ cùng cấu hình khi thêm từng đặc trưng FFT, DCT và Haar. Không dùng thử nghiệm ngắn để loại ứng viên.

Mỗi lượt có tối thiểu 15 epoch, tối đa 100 epoch, dừng khi 10 epoch liên tiếp chưa cải thiện AP đủ 0,001. Giữ riêng checkpoint cao nhất kể cả khi mức tăng nhỏ hơn 0,001. LR giảm một nửa theo bộ đếm riêng. [Hướng dẫn và cách khôi phục](../training/AP-RUNS.md).

## Kiểm kỹ thuật optimizer và loss · 5 epoch

[Recipes01 v1](https://www.kaggle.com/code/legiahung2908/vetra-m1-recipes01) hoàn tất, cùng lịch ảnh với screen01. Đã đối chiếu lại 3 checkpoint và 9 phép gộp. Tesla T4, 1.077,1 giây gồm 224,6 giây nạp cache, 109,3 giây chuẩn bị validation. Mỗi lượt dùng đỉnh 10.497,5 MiB. Các số dưới đây chỉ xác minh mã hoạt động.

| Cấu hình | Epoch AP cao nhất | AP validation từng epoch (%) | Giây từng epoch | TP / FP của P01 | Tổng giây |
|---|---:|---|---|---:|---:|
| A02 · Adam 0,001 | 5 | 33,89 / 33,33 / 33,03 / 32,18 / 34,09 | 62,9 / 53,2 / 50,9 / 49,2 / 46,6 | 26 / 51 | 288,5 |
| B02 · BCE cân lớp | 5 | 33,71 / 34,68 / 33,82 / 33,35 / 35,14 | 40,4 / 41,9 / 40,7 / 41,2 / 40,7 | 38 / 49 | 226,4 |
| B03 · Focal Loss | 4 | 32,14 / 33,33 / 34,06 / 34,79 / 33,61 | 41,0 / 42,1 / 40,9 / 42,1 / 40,5 | 27 / 52 | 228,2 |

## Kiểm kỹ thuật SmallCNN · 5 epoch

Kaggle screen02 v1 hoàn tất. Đã đối chiếu từng logit khung hình, hash, số ảnh và probe của cả năm cấu hình qua hai lượt chạy. Cột AP và TP / FP dùng trung bình logit P01. Hai cột cuối đổi cách gộp trên chính checkpoint đó.

| Đầu vào | Epoch chọn | AP | Recall | FPR | TP / FP | Recall P02 | Recall P03 |
|---|---:|---:|---:|---:|---:|---:|---:|
| E01 · RGB | 5 | 34,22% | 2,04% | 1,98% | 27 / 52 | 2,04% | 2,27% |
| E02 · RGB + FFT | 2 | 33,74% | 2,04% | 1,98% | 27 / 52 | 1,74% | 1,36% |
| E03 · RGB + DCT | 4 | 34,93% | 2,72% | 1,91% | 36 / 50 | 2,04% | 2,34% |
| E03-W · RGB + Haar | 5 | 38,71% | 3,47% | 1,91% | 46 / 50 | 2,95% | 2,87% |
| E04 · RGB + SRM | 5 | 42,58% | 5,59% | 1,95% | 74 / 51 | 2,04% | 3,25% |

Mỗi cấu hình đã nạp lại được trên probe CPU, có điểm cho 53.126 khung của 3.946 clip. Không dùng chênh lệch sau 5 epoch để chọn hoặc loại đặc trưng.

**Chi phí screen02** · Tesla T4, PyTorch 2.11.0+cu130. Tổng 1.515,5 giây, gồm 207,2 giây nạp cache. E03 giữ các lô validation trong RAM do dung lượng lớn nên đỉnh VRAM thấp hơn. Thời gian từng epoch dưới đây gồm validation.

| Mã | Bản đồ phụ | Tham số | AP validation từng epoch (%) | Giây từng epoch | Tổng giây | MiB GPU đỉnh |
|---|---|---:|---|---|---:|---:|
| E03 | 64 × 32 × 32 | 403.105 | 33,75 / 34,47 / 33,68 / 34,93 / 34,79 | 70,5 / 63,9 / 64,0 / 63,9 / 63,6 | 498,9 | 593,8 |
| E03-W | 3 × 32 × 32 | 394.321 | 34,82 / 35,23 / 34,58 / 38,40 / 38,71 | 58,2 / 55,3 / 53,7 / 52,6 / 52,5 | 403,4 | 11.161,6 |
| E04 | 1 × 32 × 32 | 394.033 | 35,03 / 39,49 / 39,41 / 38,94 / 42,58 | 58,8 / 55,6 / 53,6 / 52,4 / 52,0 | 404,9 | 10.705,0 |

Ảnh RGB 3 × 128 × 128 có miền [−1, 1]. Các biến đổi phụ cố định trên ảnh 256 × 256, nhánh phụ tạo vector 32 chiều ghép với 256 chiều RGB. Không ước lượng chuẩn hóa từ validation. Lưu trung bình và phương sai tích lũy BatchNorm từ train cùng checkpoint và trong mục `features` của kết quả kiểm chứng cục bộ.

## Kiểm kỹ thuật EfficientNet-B0 · 1 epoch

Kaggle v1 đã hoàn tất cả hai nhánh. Đã nạp lại hai checkpoint, kiểm probe CPU, đối chiếu nhãn, mã nhóm, số ảnh và tính lại điểm trên cùng 3.946 clip validation. LR 0,001. Cả hai có cùng SHA-256 đầu phân loại ban đầu `c510b538bc4020a2310d787145a0217639618ecf95383b286b4c66aa565f200b`. Trọng số ImageNet có SHA-256 `7f5810bc96def8f7552d5b7e68d53c4786f81167d28291b21c0d90e1fca14934`.

| Khởi tạo | AP | Recall | FPR | TP / FP | Giây epoch, gồm validation | MiB GPU đỉnh |
|---|---:|---:|---:|---:|---:|---:|
| E-A · Ngẫu nhiên | 32,58% | 1,74% | 1,87% | 23 / 49 | 244,2 | 1.094,3 |
| E-B · ImageNet | 52,08% | 4,76% | 1,91% | 63 / 50 | 218,4 | 1.094,5 |

Hai nhánh chạy được với cùng lịch chọn ảnh và cùng head. Để chọn LR phải chạy lại cả hai cách khởi tạo với từng LR theo giao thức AP. Không dùng phép thử này để quyết định LR hay hướng khởi tạo.

Tesla T4, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130. Tổng 990,3 giây gồm 230,9 giây chuẩn bị, 158,0 giây chấm checkpoint imagenet01 và 311,7 / 286,4 giây cho E-A / E-B kể cả nạp lại. Phiên này bật Internet để lấy trọng số đã ghim. Không gửi clip ra ngoài Kaggle.

## Các cấu hình theo lịch cũ

[SRM 25 epoch v1](https://www.kaggle.com/code/legiahung2908/vetra-m1a-srm44) được gửi trước khi áp dụng giao thức AP. Đã kiểm epoch 24, AP 52,73%, Recall 4,61%, TP 61, FP 52. Phiên này dùng patience 5, giữ riêng với E04 mới.

| Cấu hình | AP | Recall | FPR | TP / FP |
|---|---:|---:|---:|---:|
| M1A V1 · SmallCNN RGB, epoch 24/25 | 59,52% | 7,02% | 1,91% | 93 / 50 |
| M1B imagenet01 · EfficientNet-B0, 10 + 5 epoch | 53,55% | 6,34% | 1,98% | 84 / 52 |
| M1C · Xception đóng băng | 31,58% | 1,36% | 1,98% | 18 / 52 |

M1B imagenet01 đã chấm lại từng clip trên Kaggle và khớp báo cáo trước. Thứ hạng giữa ba dòng phụ thuộc cả kiến trúc, đầu vào và lịch học. M1B cũ so với M1A V1 giảm 0,68 điểm phần trăm Recall, khoảng bootstrap 95% từ −2,48 đến +1,17 điểm có chứa 0. Cả hai cùng phát hiện 11 clip sửa hình. M1A V1 vẫn là mốc đối chứng, chưa đủ bằng chứng khẳng định vượt M1B.

## Thiết kế đợt thử ngày 18/12/2026

Chỉ dùng train và validation của [split phát triển 44](data-split.md). Dùng ba phần cache riêng tư 2 FPS v1, hash manifest `9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581`. Có 7.397 clip train và 3.946 clip validation B1/B3. Validation gồm 1.324 clip sửa hình và 2.622 clip không sửa hình, thuộc 3.265 nhóm nguồn. Chưa xác minh độc lập danh tính.

Chọn epoch theo AP validation cao nhất khi gộp trung bình logit của mọi khung hình. Chọn ngưỡng riêng từng cấu hình để tối đa Recall với FPR ≤ 2% trên nhãn hình, tối đa 52 báo nhầm. Hòa chọn ngưỡng cao hơn. So chỉ số theo từng ngân sách. Ngưỡng và thứ hạng trên chính validation còn mang tính thăm dò.

| Phép so | Biến đổi | Giữ nguyên |
|---|---|---|
| [screen02](https://www.kaggle.com/code/legiahung2908/vetra-m1a-screen02) so với screen01 | E03 thêm DCT, E03-W thêm Haar, E04 thêm SRM vào RGB. E01 RGB và E02 RGB + FFT đã chạy. | SmallCNN, seed 44, 5 epoch, batch 2 × tích lũy 4, AdamW 0,001, weight decay 0,01, BCE và cùng lịch lấy mẫu |
| [efficientnet-pilot01](https://www.kaggle.com/code/legiahung2908/vetra-m1-efficientnet-pilot01) | E-A khởi tạo ngẫu nhiên, E-B khởi tạo từ ImageNet. Kiểm kỹ thuật trước khi so hai tốc độ học. | EfficientNet-B0, RGB 224, cùng đầu phân loại, toàn mạng, BatchNorm ở chế độ học, 1 epoch, seed 44, batch 2 × 4, AdamW 0,001 và BCE |
| [recipes01](https://www.kaggle.com/code/legiahung2908/vetra-m1-recipes01) so với E01 | A02 đổi AdamW sang Adam ở 0,001. B02 và B03 lần lượt thay BCE bằng BCE cân lớp và Focal Loss γ = 2. | RGB, cùng lịch 5 epoch của E01. B02 chỉ lấy tỷ lệ 4.944/2.453 từ train. B02 và B03 giữ AdamW 0,001. |

Mỗi phiên có thư mục riêng, không ghi đè đầu ra cũ. Cấu hình 5 epoch dùng lịch SHA-256 `d27044b1e8059c7b6b407727790febb5e9d7d4f287ff0ed954d54402f18b2f22`. P01 lấy trung bình, P02 lấy cực đại, P03 lấy trung bình 20% khung có điểm cao nhất, làm tròn lên. So phụ P02/P03 trên chính checkpoint chọn bằng P01.

## Nguồn trọng số và kiểm chứng

- [Mã so A/B](../training/m1_pair.py) hỗ trợ EfficientNet-B0 và ResNet18 độc lập với cách khởi tạo. Kiểm SHA-256 của [EfficientNet-B0 ImageNet](https://download.pytorch.org/models/efficientnet_b0_rwightman-7f5810bc.pth) và [ResNet18 ImageNet](https://download.pytorch.org/models/resnet18-f37072fd.pth) trước khi nạp. Đã kiểm cả hai trên CPU. Phiên GPU lần này chỉ dùng EfficientNet-B0. Chưa có cặp Xception original với trọng số ImageNet tương thích đã xác minh.
- [Mã thử optimizer và loss](../training/m1_recipes.py) giữ lịch chọn ảnh và đầu vào RGB của E01. Các biến thể còn lại chỉ được kiểm đường chạy bằng dữ liệu dựng cho tới khi có báo cáo GPU.
- [Mã kiểm chứng](../training/review_m1.py) đối chiếu nguồn, mẫu, trọng số, điểm validation và probe CPU. Với đối chứng cũ, dùng điểm validation lưu sẵn của SmallCNN V1 và điểm hình Xception từ CSV đủ đôi. Toàn bộ 3.946 clip validation có hình đều là B3. Không suy rộng việc khớp mã validation sang các split khác.
- Chênh lệch Recall dùng 2.000 lần lấy mẫu lại cùng nhóm nguồn với ngưỡng cố định, seed 44. Khoảng 95% chỉ mô tả độ biến thiên trên validation ở những ngưỡng này. Không dùng khoảng này làm kiểm định độc lập sau chọn cấu hình.
