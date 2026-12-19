# M2 · Tìm cấu hình phát hiện giọng nói giả

[Mục lục training](../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Cách đọc** · Mỗi dòng trong bảng kết quả là một cấu hình âm thanh. Giữ [M2A V1](experiments/M2A/plan.md) làm mốc tự học và [M2B AASIST-L](experiments/M2B/plan.md) làm mốc đóng băng. Các biến thể mở rộng dưới đây là đề xuất cần triển khai, chưa có kết quả đo.

## 1. Các yếu tố cần thử

| Yếu tố | Phương án | Cách đối chiếu |
|---|---|---|
| Đặc trưng | Log-Mel 64 dải làm mốc. Thử MFCC, LFCC và phổ log biên độ. | Dùng cùng cửa sổ, bước thời gian và SmallCNN. Ghi kích thước, chuẩn hóa, chi phí. |
| Kiến trúc | SmallCNN, thử thêm ResNet18 một kênh và CNN kết hợp GRU | So trên cùng Log-Mel trước khi thay đặc trưng. Ghi số tham số và độ trễ. |
| Cách học | M2A học từ đầu. M2B giữ nguyên AASIST-L, dùng sóng âm theo đúng định dạng của mạng. | Đo hai cấu hình hoàn chỉnh trên cùng clip. Không áp optimizer hay loss mới cho M2B. |
| Tối ưu và hàm mất mát | AdamW, Adam, SGD momentum. BCE, BCE cân lớp và Focal Loss. | Đổi từng yếu tố quanh V1. Thử LR 0,001 và 0,0003 cho Adam/AdamW, 0,01 và 0,03 cho SGD. Tính trọng số lớp từ train. |
| Gộp cửa sổ | Trung bình logit, cực đại, trung bình 20% cửa sổ điểm cao nhất, làm tròn lên | Dùng lại cùng điểm từng cửa sổ. Đối chiếu clip chỉ có một cửa sổ và clip bị sửa đoạn ngắn. |

## 2. Thứ tự chạy

1. **Khóa dữ liệu.** [LAV-DF Balanced v1](../../../../reports/data-split.md), split 44, mono 16 kHz, cùng mốc thời gian. Kiểm 7.981 clip train, 4.134 validation, 1.307 calibration và 1.335 test tạm có tiếng. Thực hiện [đối chiếu M2A và M2B](../../m2-comparison.md), bổ sung phần B2 còn thiếu.
2. **Tái lập đối chứng.** Nạp lại V1, xuất logit thô. Nếu thử cân lớp, chạy lại từ đầu theo lịch V1, đổi riêng trọng số lớp. Không xếp hạng checkpoint V2 dở. Xác minh dấu và hash M2B.
3. **Thử từng yếu tố của M2A.** Dùng seed 44 cho từng đặc trưng với SmallCNN, từng mạng với Log-Mel, rồi optimizer, loss và cách gộp. Chạy cả đối chứng V1 và từng cấu hình có học theo [quy tắc dừng sớm](../../early-stopping.md). Lượt 1–5 epoch chỉ kiểm kỹ thuật.
4. **Xác nhận.** Đo lại các tổ hợp triển vọng với cấu hình gốc. Đề xuất tối đa hai cấu hình mới cùng đối chứng V1 chạy lại với seed 44, 45, 46. Dừng độc lập từng lượt và khôi phục checkpoint có AP validation cao nhất. M2B đóng băng chỉ đo một lần.
5. **Chọn một M2.** Xếp hạng trên B2+B3 theo [quy tắc chung](../../model-selection.md). Tối đa 54 báo nhầm trong 2.720 clip không sửa tiếng. Ưu tiên Recall, sau đó AP và độ trễ. Báo riêng EER, clip chỉ sửa hình và kết quả B3. Không thay ngưỡng theo bảng phụ.

## 3. Kết quả cần giao

Trong `reports/m2-comparison.md`, ghi mã run, nhóm, kiến trúc, đầu vào, cửa sổ, lịch học, cách gộp, seed, ngưỡng, Recall, FPR, AP, độ phủ và chi phí. Chỉ cấu hình được chọn đi vào mục M2 của `selection.json` tại [003 T010](../../003-single-channel-training/tasks.md).

**Mở rộng tiếng Việt** · Theo [M2A-VI](experiments/M2A-VI/plan.md), chỉ dùng SEA-Spoof khi đủ quyền. Đánh giá bản gốc và bản bổ sung trên cùng RADAR VI sau khi khóa. Báo riêng, không dùng RADAR VI để chọn cấu hình.
