# M1A · Sàng lọc RGB và FFT · 18/12/2026

[Kế hoạch](../specs/training/models/M1/experiments/M1A/plan.md) · [Checklist](../specs/training/models/M1/experiments/M1A/tasks.md)

**Kaggle v1 COMPLETE · đã kiểm lại trên CPU.** Trong 5 epoch, thêm FFT vào RGB cho cùng Recall ở cách gộp mặc định và giảm AP 0,48 điểm phần trăm. Giữ M1A V1 làm đối chứng. Chưa đủ bằng chứng để loại FFT ở ngân sách dài hơn hoặc chọn cấu hình triển khai.

## Kết quả validation

Có 1.324 clip sửa hình và 2.622 clip không sửa hình. Mỗi hàng dùng một ngưỡng logit riêng chọn trên chính tập validation. P02 và P03 dùng cùng checkpoint với P01 trong từng thí nghiệm. Chưa chấm test hay học nhiệt độ.

| Đầu vào | Gộp logit | AP | ROC-AUC | TP | FN | FP | TN | Recall | FPR | FDR |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E01 · RGB | P01 · Trung bình | 34,22% | 51,97% | 27 | 1.297 | 52 | 2.570 | 2,04% | 1,98% | 65,82% |
| E01 · RGB | P02 · Cực đại | 34,28% | 52,25% | 27 | 1.297 | 52 | 2.570 | 2,04% | 1,98% | 65,82% |
| E01 · RGB | P03 · Top 20% | 34,17% | 52,04% | 30 | 1.294 | 49 | 2.573 | **2,27%** | 1,87% | 62,03% |
| E02 · RGB + FFT | P01 · Trung bình | 33,74% | 50,20% | 27 | 1.297 | 52 | 2.570 | 2,04% | 1,98% | 65,82% |
| E02 · RGB + FFT | P02 · Cực đại | 33,96% | 50,89% | 23 | 1.301 | 51 | 2.571 | 1,74% | 1,95% | 68,92% |
| E02 · RGB + FFT | P03 · Top 20% | 33,65% | 50,53% | 18 | 1.306 | 52 | 2.570 | 1,36% | 1,98% | 74,29% |

E01 + Top 20% đứng đầu theo Recall, nhưng chỉ phát hiện thêm ba clip so với E01 + trung bình. Thay đổi này chưa được xác nhận qua nhiều seed. Tỷ lệ dương là 33,55%. AP của E01 và E02 khi gộp trung bình chỉ cao hơn tỷ lệ này lần lượt 0,67 và 0,19 điểm phần trăm.

## Diễn biến và chi phí

| Epoch | AP E01 | AP E02 | Giây E01 | Giây E02 |
|---|---:|---:|---:|---:|
| 1 | 33,45% | 33,08% | 59,5 | 54,2 |
| 2 | 33,58% | **33,74%** | 49,4 | 44,7 |
| 3 | 33,67% | 33,47% | 48,0 | 44,8 |
| 4 | 33,07% | 33,30% | 46,7 | 45,0 |
| 5 | **34,22%** | 33,34% | 45,5 | 45,0 |

AP E01 từng epoch lệch dưới 0,0001 điểm phần trăm so với 5 epoch đầu V1. V1 cũ đạt 41,71% ở epoch 8 rồi 59,52% ở epoch 24. Vì vậy phép thử ngắn có thể bỏ qua cấu hình học chậm.

Tesla T4, PyTorch 2.11.0+cu130. Tổng 998,0 giây gồm 258,7 giây xác minh và nạp 156 khối, 372,9 giây cho E01 và 366,4 giây cho E02. Thời gian mỗi cấu hình gồm chuẩn bị dữ liệu validation và kiểm checkpoint. Bộ nhớ GPU đỉnh 10.497,5 MiB và 10.706,0 MiB chủ yếu do giữ các lô validation sẵn trên GPU. Hai mô hình có 389.153 và 394.033 tham số.

Đã kiểm SHA-256 mã, tệp lịch chọn ảnh, checkpoint và tệp logit. Đã tính lại đủ sáu hàng từ 53.126 logit khung hình mỗi mô hình, khớp toàn bộ số đếm và ngưỡng. Cả hai checkpoint chạy được 10 khung của probe trên CPU. Xem `artifacts/m1a-experiments/screen01-v1/M1A/verified.json` để lấy ngưỡng đầy đủ. Bước tiếp theo là E03, E03-W và E04 với cùng ngân sách. Giữ nguyên đối chứng E01.

## Thiết kế khóa trước khi gửi

Một phiên GPU riêng tư, dự trù 90 phút gồm nạp cache, tối đa 10 epoch cộng cả hai cấu hình. Không tự gửi lại. Cùng lịch xáo trộn clip và chọn một ảnh mỗi clip mỗi epoch, seed 44, batch 2 × tích lũy 4, AdamW 0,001, weight decay 0,01, BCEWithLogits, patience 5.

| Mã | Đầu vào | Ngân sách |
|---|---|---:|
| E01 | SmallCNN trên RGB 128 × 128 | 5 epoch |
| E02 | RGB cộng log phổ biên độ FFT của ảnh xám 256 × 256, gộp xuống 32 × 32 rồi mã hóa thành vector 32 chiều | 5 epoch |

LAV-DF Balanced v1, [split 44](data-split.md), cache 2 FPS phần 0, 1, 2 phiên bản 1. SHA-256 manifest `9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581`. Đã đối chiếu mã clip, nhóm nguồn, nhãn và mode của 14.760 hàng giữa manifest, chỉ mục V1 và ba phần cache. Có 14.760 hash clip khác nhau, không trùng nhóm giữa các tập. Chưa xác minh độc lập danh tính.

| Tập | Nhóm trước lọc | V0A0 | V1A0 | V0A1 | V1A1 | Dùng được / tổng |
|---|---:|---:|---:|---:|---:|---:|
| Train | 6.606 | 3.691 | 1.209 | 1.253 | 1.244 | 7.397 / 7.983 |
| Validation | 3.418 | 1.963 | 619 | 659 | 705 | 3.946 / 4.134 |

Chọn epoch có AP validation cao nhất theo trung bình logit (P01). So P02 cực đại và P03 trung bình 20% khung có điểm cao nhất trên cùng checkpoint. Chọn ngưỡng logit riêng cho từng phép gộp để tối đa Recall với FPR ≤ 2% (tối đa 52/2.622). Chỉ dùng train và validation. Giữ nguyên calibration và hai tập test. V1 có AP validation 59,52%, Recall 7,02% sau khi chọn epoch 24/25. Đối chứng cùng ngân sách của E02 là E01 trong phiên này.

## Kiểm tra đầu vào và mã

- **T003** · Đã sao chép riêng hai checkpoint V1 và V2 vào thư mục tạm, chạy [predict.py](../training/predict.py) trên probe bằng CPU. Cả hai bản gốc trả OK, bản sao thêm byte bị từ chối với lỗi `Checkpoint mismatch`. Kiểm thử hồi quy xác nhận phát hiện sai hash trước khi nạp trọng số.
- **T005** · Tính lại từ điểm validation V1 đã lưu được 93 TP và 50 FP. Khóa ba SHA-256 chỉ mục trong [m1a_cache.py](../training/m1a_cache.py). Mỗi khối nén có thể chứa nhiều tập. Bộ đọc giải nén và kiểm hash toàn khối, chỉ ghi vùng byte ảnh train và validation vào tệp tạm. Chỉ hai tập này được tạo mẫu và đọc nhãn trong quá trình học.
- **T006** · [Chế độ sàng lọc](../training/m1a_screen.py) chạy riêng trước luồng hiệu chuẩn cũ. Kiểm thử dùng hàng dữ liệu báo lỗi nếu đọc trường ngoài tên tập của calibration hoặc test. Đối chiếu từng byte ảnh được giữ lại. Sáu ca kiểm thử cục bộ qua, gồm ngưỡng 52/53 FP và các biến đổi RGB, FFT, DCT, Haar, SRM trên dữ liệu dựng. Kết quả dựng chỉ dùng kiểm mã.
- **Bản gốc** · `scripts/reference.py` phát hiện sai checksum ở `training/evaluate.py`. Bốn tệp evaluate, fusion, pipeline và train trong thư mục training đã được sửa so với bàn giao. Đối chiếu riêng 42 tệp gốc trong `artifacts/eng03-v4.4` đều khớp `docs/source-manifest.json`. Giữ nguyên manifest.

## Tái lập

Từ gốc dự án, dùng môi trường có PyTorch, NumPy, scikit-learn, OpenCV 4, FFmpeg và FFprobe. Đã dùng OpenCV headless 4.14.0.94 để đọc probe vì bản 5.1.0.95 cục bộ thiếu `CascadeClassifier`.

```powershell
python -m unittest discover -s training -p "test_*.py" -v
python training/package_cached_train.py M1A screen01 --screen E01 E02
```

Lệnh đóng gói tạo script trong `artifacts/vetra-m1a-screen01`. [Phiên Kaggle riêng tư v1](https://www.kaggle.com/code/legiahung2908/vetra-m1a-screen01) dùng GPU, tắt Internet và gắn đúng ba nguồn cache. Khi tái lập, kiểm tra phiên đã có trước. Dùng tên mới nếu đổi cấu hình. Tải kết quả v1 một lần vào `artifacts/m1a-experiments/screen01-v1`, giữ checkpoint và logit ngoài Git.

```powershell
python training/review_m1a.py artifacts/m1a-experiments/screen01-v1/M1A
```

Lệnh kiểm chứng cần ba chỉ mục đã ghim tại `artifacts/cache-verified`. Mã so hash nguồn, lịch chọn ảnh, mã clip, nhóm, nhãn và số frame của từng clip. Sau đó tính lại các chỉ số từ logit và chạy probe trên CPU. Điểm thô chưa hiệu chuẩn.
