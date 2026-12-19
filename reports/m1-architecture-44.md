# M1 · So sánh kiến trúc trên RGB trước khi thử thêm đặc trưng

[Kế hoạch](../specs/training/models/M1/architecture.md) · [Kết quả đầy đủ](m1-architecture-44.csv) · [Lịch sử 130 epoch](m1-architecture-44-epochs.csv) · [SHAP theo vùng](m1-architecture-44-shap.csv) · [Cách kiểm lại](../training/AP-RUNS.md)

**SmallCNN dẫn đầu vòng RGB ở seed 44.** Cùng 52 báo nhầm, SmallCNN phát hiện 73 clip sửa hình và ResNet18 phát hiện 31. Ba mạng mới chỉ đạt AP cao hơn tỷ lệ dương 33,55% khoảng 1,02–1,20 điểm phần trăm. ROC-AUC xấp xỉ 0,51. Chưa chọn kiến trúc cho Fusion.

## Kết quả validation

Các liên kết mở phiên Kaggle riêng tư v1. Mỗi mạng chọn checkpoint theo AP cao nhất, ngưỡng riêng tối đa hóa Recall với tối đa 52 báo nhầm. Hòa Recall thì lấy ngưỡng cao hơn. Hai số epoch là tốt nhất và dừng.

| Cấu hình khởi tạo ngẫu nhiên | Epoch | Recall | FPR | TP / FP | FN / TN | AP | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| [SmallCNN · E01](https://www.kaggle.com/code/legiahung2908/vetra-ap-rgb44) | 69 / 79 | **5,51%** | 1,98% | 73 / 52 | 1.251 / 2.570 | 62,10% | 83,28% |
| [ResNet18 · R-A](https://www.kaggle.com/code/legiahung2908/vetra-ap-arch-r44) | 4 / 15 | 2,34% | 1,98% | 31 / 52 | 1.293 / 2.570 | 34,61% | 51,24% |
| [EfficientNet-B0 · E-A](https://www.kaggle.com/code/legiahung2908/vetra-ap-arch-e44) | 14 / 21 | 2,11% | 1,95% | 28 / 51 | 1.296 / 2.571 | 34,57% | 51,35% |
| [Xception original · X-A](https://www.kaggle.com/code/legiahung2908/vetra-ap-arch-x44) | 5 / 15 | 2,04% | 1,60% | 27 / 42 | 1.297 / 2.580 | 34,75% | 51,58% |

So với SmallCNN, chênh lệch Recall và khoảng 95% là −3,17 điểm phần trăm [−4,69 đến −1,60] với R-A, −3,40 [−4,87 đến −1,93] với E-A và −3,47 [−4,98 đến −1,97] với X-A. Bootstrap theo cặp giữ ngưỡng cố định, 2.000/2.000 lượt hợp lệ trên 3.265 nhóm nguồn cho từng cặp. Các khoảng này chưa tính việc thay seed, chọn ngưỡng và thử nhiều cấu hình.

Ở [vòng đặc trưng SmallCNN](m1-frequency-44.md), E03 dùng thêm DCT và đạt Recall 9,44%. Giữ kết quả đó ở bảng riêng. X-A khởi tạo ngẫu nhiên, khác phiên Xception dùng trọng số Deepfake đóng băng X-C.

## SHAP cho biết gì?

![Độ lớn SHAP của từng vùng ảnh trong ba mạng mới](m1-architecture-44-shap.svg)

Trên mẫu đã khóa, vùng có trung bình |SHAP| lớn nhất là **trên trái** với ResNet18, **trên phải** với EfficientNet-B0 và **dưới phải** với Xception. Vị trí tính theo khung hình. SHAP có dấu cho biết vùng đó góp phần tăng hay giảm logit so với nền. Ví dụ vùng trên trái của ResNet18 có trung bình có dấu −0,2621 và độ lớn trung bình 0,2634. Vùng này chủ yếu kéo điểm về lớp âm trên mẫu đã chọn.

- Sau khi nạp checkpoint tốt nhất, [mã tính SHAP](../training/m1_arch.py) chấm đủ 16 tổ hợp che bốn góc phần tư bằng nền xám 128. Mỗi mặt nạ được áp dụng xuyên suốt clip. Cùng 16 clip validation gồm 8 dương, 8 âm, không lặp nhóm, chọn độc lập với dự đoán. E01 được chạy trước khi có bước này, chưa có SHAP cùng giao thức.
- [Mã kiểm](../training/review_arch.py) đối chiếu mã clip, checkpoint và tổng đóng góp cộng điểm nền. Sai lệch tuyệt đối lớn nhất giữa điểm đầy đủ và logit validation dưới 0,000002. [Kiểm thử](../training/test_m1_arch.py) đối chiếu công thức với 24 hoán vị.
- Khi che vùng ảnh, đầu vào có thể khác xa ảnh thật. Mức nhạy với vị trí chưa chứng minh vùng đó chứa dấu vết giả mạo. Cả ba mạng chỉ nhận RGB. Để biết DCT, FFT hay Haar có ích, cần huấn luyện thêm từng nhánh và so với RGB của chính mạng đó.

## Giao thức và tài nguyên

LAV-DF Balanced v1, ba phần cache 2 FPS v1, seed 44. Đủ 7.397 clip train và 3.946 clip validation có hình gồm 1.324 dương và 2.622 âm. Cùng thứ tự và nhãn `y_v`, cùng lịch lấy một ảnh mỗi clip train mỗi epoch. Khi chấm lấy trung bình logit trên 53.126 khung theo từng clip. Không dùng calibration hoặc test. Chia theo nhóm nguồn, chưa xác minh đầy đủ trùng danh tính.

Cùng AdamW LR 0,001, weight decay 0,01, BCE, batch 2 tích lũy 4. [Early Stopping](../specs/training/early-stopping.md) lưu mọi kỷ lục AP và đặt lại bộ đếm khi tăng tích lũy đủ 0,001. Dừng sau 10 epoch chững, tối thiểu 15 và tối đa 100. Cả bốn phiên đều `early_stop`. Ví dụ E-A có mốc 0,345468 ở epoch 11. AP tăng lên 0,345726 ở epoch 14 đủ để lưu checkpoint nhưng chưa đặt lại bộ đếm, nên dừng ở epoch 21.

| Mã | Giảm LR sau epoch | Nạp cache (s) | Trung vị s/epoch | Giờ GPU | Đỉnh MiB | ms/clip | Tham số |
|---|---|---:|---:|---:|---:|---:|---:|
| E01 | 29, 35, 45, 57, 67, 74 | 221,1 | 44,1 | 1,093 | 10.496,5 | 25,20 | 389.153 |
| R-A | 7, 12 | 234,7 | 142,6 | 0,714 | 832,1 | 29,13 | 11.177.025 |
| E-A | 9, 16 | 224,2 | 226,6 | 1,429 | 1.091,9 | 15,99 | 4.008.829 |
| X-A | 10 | 223,1 | 458,3 | 2,093 | 1.414,6 | 91,55 | 21.861.162 |

Tổng thời gian của ba lượt mới là 4,236 giờ GPU theo báo cáo chương trình, gồm nạp cache, chưa gồm SHAP sau khi huấn luyện. Cùng Tesla T4 và PyTorch 2.11.0+cu130. Độ trễ đo trên 100 clip sau 4 clip khởi động từ ảnh đã cắt. E01 giữ cache validation trên GPU trong khi các mạng mới đọc theo batch. Đỉnh bộ nhớ bao gồm cả khác biệt cách nạp.

Đã kiểm SHA-256 nguồn, lịch lấy mẫu, trọng số, probe CPU, tên nhóm, nhãn, số khung, logit lưu và toàn bộ quyết định LR và dừng. [CSV](m1-architecture-44.csv) ghi cả ngưỡng chính xác và digest checkpoint. Ba phiên mới dùng cùng phiên bản trainer, E01 dùng phiên bản trước khi thêm X-A và SHAP. Bộ kiểm chỉ chấp nhận cặp phiên bản nguồn đã ghim cho đối chứng cũ.

**Giới hạn và quyết định** · Chỉ một seed và một LR, kích thước đầu vào 128/224/256, chuẩn hóa và head khác nhau. Chưa thể quy toàn bộ chênh lệch cho kiến trúc. Tiếp theo đo LR 0,0001 cho nhánh A và hai LR của nhánh B với trọng số ImageNet phù hợp. Giữ X-B ở trạng thái thiếu cho tới khi xác minh được checkpoint tương thích. Chọn kiến trúc đi tiếp rồi mới mở rộng đặc trưng.
