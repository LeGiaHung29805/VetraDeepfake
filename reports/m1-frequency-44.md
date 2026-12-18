# M1A · So sánh FFT, DCT và Haar trên LAV-DF

[Thử nghiệm M1](m1-comparison.md) · [Kế hoạch M1A](../specs/training/models/M1/experiments/M1A/plan.md) · [Quy tắc dừng](../specs/training/early-stopping.md) · [Bảng kết quả](m1-frequency-44.csv) · [Lịch sử 357 epoch](m1-frequency-44-epochs.csv)

**E03 (RGB + DCT) đứng đầu trong năm cấu hình ở seed 44.** Với một báo nhầm ít hơn RGB, DCT phát hiện thêm 52 clip sửa hình. Tuy vậy, E03 bỏ sót 1.199 trong 1.324 clip dương. Đây là kết quả sàng lọc trên validation, chưa đủ để thay V1 hoặc chuyển sang Fusion.

## Kết quả tại FPR tối đa 2%

Mỗi hàng là một phiên Kaggle riêng tư v1 đã dừng với `early_stop`. Xếp theo Recall tại ngưỡng riêng của từng phiên. AP quyết định checkpoint. Hai số trong cột epoch lần lượt là epoch có AP cao nhất và epoch dừng.

| Phiên | Epoch | Recall | FPR | TP / FP | FN / TN | AP | ROC-AUC | FDR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [E03 · RGB + DCT](https://www.kaggle.com/code/legiahung2908/vetra-ap-dct44) | 49 / 59 | **9,44%** | 1,95% | 125 / 51 | 1.199 / 2.571 | **62,75%** | 82,76% | 28,98% |
| [E03-W · RGB + Haar](https://www.kaggle.com/code/legiahung2908/vetra-ap-haar44) | 85 / 95 | 7,78% | 1,95% | 103 / 51 | 1.221 / 2.571 | 59,80% | 80,17% | 33,12% |
| [E02 · RGB + FFT](https://www.kaggle.com/code/legiahung2908/vetra-ap-fft44) | 52 / 62 | 7,63% | 1,98% | 101 / 52 | 1.223 / 2.570 | 61,85% | 82,66% | 33,99% |
| [E04 · RGB + SRM](https://www.kaggle.com/code/legiahung2908/vetra-ap-srm44) | 52 / 62 | 6,87% | 1,95% | 91 / 51 | 1.233 / 2.571 | 59,70% | 81,89% | 35,92% |
| [E01 · RGB](https://www.kaggle.com/code/legiahung2908/vetra-ap-rgb44) | 69 / 79 | 5,51% | 1,98% | 73 / 52 | 1.251 / 2.570 | 62,10% | **83,28%** | 41,60% |

![Đường AP theo epoch và khoảng 95% của mức thay đổi Recall so với RGB](m1-frequency-44.svg)

FDR tính trên các clip bị cảnh báo. Với DCT, 51 trong 176 cảnh báo là báo nhầm. FPR tính trên toàn bộ 2.622 clip âm. Ngưỡng cho phép tối đa 52 báo nhầm. Dùng ngưỡng logit cao nhất khi hòa Recall, giữ nguyên các điểm trùng nhau. [CSV](m1-frequency-44.csv) lưu ngưỡng chưa làm tròn, AP trừ tỷ lệ dương 33,55%, độ phủ và SHA-256 của từng checkpoint.

## Đóng góp so với RGB

Đơn vị chênh lệch là điểm phần trăm. Hai cột cuối đếm clip dương chỉ một bên phát hiện.

| Cấu hình | Δ Recall | Khoảng 95% | Δ AP | Chỉ cấu hình này | Chỉ RGB |
|---|---:|---:|---:|---:|---:|
| E03 | +3,93 | +2,22 đến +5,62 | +0,65 | 86 | 34 |
| E03-W | +2,27 | +0,74 đến +3,90 | −2,29 | 68 | 38 |
| E02 | +2,11 | +0,83 đến +3,40 | −0,25 | 49 | 21 |
| E04 | +1,36 | −0,23 đến +3,06 | −2,40 | 64 | 46 |

Trong nhóm F2, DCT hơn Haar 22 clip dương, tương ứng +1,66 điểm Recall (khoảng 95% từ +0,08 đến +3,38). DCT hơn FFT 24 clip, tương ứng +1,81 điểm (+0,14 đến +3,55). Haar hơn FFT 2 clip, khoảng từ −1,63 đến +1,98 điểm chứa 0.

[Bootstrap theo cặp](../training/review_m1.py) lấy mẫu lại 3.265 nhóm nguồn, giữ ngưỡng đã chọn trên validation và thu được 2.000/2.000 lượt hợp lệ cho mỗi cặp. Các khoảng trên chỉ mô tả dao động theo nhóm với ngưỡng cố định. Chúng chưa tính việc chọn ngưỡng, thử nhiều cấu hình hay thay đổi seed.

## Giao thức và chi phí

Ba phần cache LAV-DF 2 FPS v1, 7.397 clip train, 3.946 clip validation với 53.126 khung mặt. Cả năm phiên phủ 100% cùng tập validation có tín hiệu hình, nhãn `y_v`. Mỗi epoch lấy một khung theo lịch chung cho mỗi clip train. Khi chấm, tính trung bình logit trên mọi khung hợp lệ của từng clip. Không dùng calibration hay test.

SmallCNN khởi tạo từ đầu, seed 44, AdamW, LR ban đầu 0,001, weight decay 0,01, BCE, batch 2 với tích lũy 4 bước. Cùng nhánh RGB 3 × 128 × 128. Nhánh phụ có bản đồ 32 × 32 với 1 kênh FFT, 64 kênh DCT khối 8 × 8, 3 dải chi tiết Haar hoặc 1 kênh SRM.

Giao thức `vetra.ap-stop.1` lưu mọi kỷ lục AP, hòa lấy epoch sớm hơn. Bộ đếm chờ đặt lại khi AP tăng tích lũy ít nhất 0,001 so với mốc. Dừng sau 10 epoch chững và tối thiểu 15 epoch, trần 100. Bộ đếm LR độc lập giảm một nửa sau 5 epoch không cải thiện đủ.

| Mã | Giảm LR sau epoch | Nạp cache (s) | Trung vị s/epoch | Giờ GPU | Đỉnh MiB | ms/clip | Tham số |
|---|---|---:|---:|---:|---:|---:|---:|
| E03 | 47, 54 | 231,0 | 63,4 | 1,156 | 591,4 | 28,21 | 403.105 |
| E03-W | 22, 48, 65, 82, 90 | 237,6 | 46,4 | 1,360 | 11.160,4 | 27,41 | 394.321 |
| E02 | 29, 36, 57 | 227,0 | 49,3 | 0,980 | 10.704,6 | 25,66 | 394.033 |
| E04 | 32, 40, 50, 57 | 220,9 | 45,9 | 0,915 | 10.703,9 | 24,61 | 394.033 |
| E01 | 29, 35, 45, 57, 67, 74 | 221,1 | 44,1 | 1,093 | 10.496,5 | 25,20 | 389.153 |

Ba phiên mới dùng tổng cộng **3,496 giờ GPU** tính theo thời gian chương trình ghi nhận, gồm nạp cache. Cùng Tesla T4, PyTorch 2.11.0+cu130. Độ trễ là trung vị 100 clip sau 4 clip khởi động, gồm biến đổi ảnh đã cắt, chưa gồm giải mã và dò mặt. Đỉnh bộ nhớ đo bằng PyTorch. [Bộ nạp](../training/m1a_screen.py) giữ các batch validation DCT trong RAM khi không đủ VRAM. Vì thế đỉnh GPU thấp của E03 không đại diện cho tổng bộ nhớ cần dùng.

## Kiểm chứng và quyết định

[Mã kiểm](../training/m1_frequency.py) và [hướng dẫn chạy lại](../training/AP-RUNS.md) dùng năm thư mục v1 trong `artifacts/ap-runs/`. Đã tái tạo lịch LR và dừng của 357 epoch, đối chiếu mã nguồn, chỉ mục, lịch lấy mẫu, mã clip, nhóm, nhãn, số khung, thống kê BatchNorm và nạp lại năm checkpoint trên CPU để chạy probe. Chỉ số tính lại từ logit từng clip khớp báo cáo Kaggle. Lịch lấy mẫu chung có SHA-256 `17687a7a3d62efd7ddc87eb511d3bb86679ff6b9fb0d3193b255caa7d13056fb`.

**Giữ E03 làm đại diện tạm thời của F2.** E02 và E03-W cũng thuộc F2. Cần đo E05–E07 trước khi chọn hai nhóm khác nhau cho E08. Bổ sung đối chứng RGB tương đương số tham số cho tổ hợp dẫn đầu. Sau các vòng thử thuật toán và tổ hợp, xác nhận ứng viên cuối cùng với đối chứng trên seed 44, 45, 46 theo [T010–T015](../specs/training/models/M1/experiments/M1A/tasks.md).
