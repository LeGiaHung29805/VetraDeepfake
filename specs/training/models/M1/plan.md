# M1 · Tìm cấu hình phát hiện khuôn mặt giả

[Mục lục training](../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Cách đọc** · Mỗi dòng trong bảng kết quả là một cấu hình cụ thể. Ví dụ đối chứng M1A V1 dùng SmallCNN, RGB, AdamW, BCE và trung bình logit các khung hình. Đổi kiến trúc hoặc optimizer tạo một cấu hình mới trong cùng nhóm nếu cách khởi tạo không đổi.

## 1. Các yếu tố cần thử

| Yếu tố | Phương án | Cách đối chiếu |
|---|---|---|
| Kiến trúc | SmallCNN làm mốc. Ưu tiên Xception, EfficientNet-B0, ResNet18. Có thể mở rộng ResNet50, EfficientNet-B4, MobileNetV3, ConvNeXt-Tiny, ViT và Swin khi đủ tài nguyên. | Giữ cùng nhóm trọng số và giao thức đánh giá. Ghi rõ khác biệt kích thước ảnh hoặc chuẩn hóa. |
| Đặc trưng | RGB, FFT, DCT, wavelet, SRM, mốc mặt, vùng mặt, chuyển động, tổ hợp với RGB | [E01–E08](experiments/M1A/plan.md) thử từng nhóm, sau đó đo phần tăng thêm khi ghép. |
| Nguồn trọng số | [M1A](experiments/M1A/plan.md) ngẫu nhiên, [M1B](experiments/M1B/plan.md) ImageNet, [M1C](experiments/M1C/plan.md) Deepfake đóng băng | [Ma trận cùng kiến trúc](../../m1-comparison.md) dùng chung ảnh và mã clip. |
| Thuật toán học | AdamW, Adam, SGD momentum, RMSprop, RAdam. Thử BCE, BCE cân lớp, Focal Loss, Asymmetric Loss và BCE làm mềm nhãn theo lịch của nhóm A. | Thay từng yếu tố trên RGB trước khi ghép. Chỉ áp dụng cho cấu hình có học. |
| Gộp khung hình | Trung bình, cực đại, trung bình Top-K, học trọng số theo chuỗi | Dùng lại cùng logit cho phép gộp cố định. Tách phép gộp cần huấn luyện. |

## 2. Thứ tự chạy

1. **Khóa dữ liệu.** [LAV-DF Balanced v1](../../../../reports/data-split.md), 2 FPS, chia theo nguồn với seed 44. Kiểm 7.397 clip train, 3.946 validation, 1.228 calibration và 1.239 test tạm có hình. Mở test chính thức sau khi khóa toàn bộ quy trình.
2. **So kiến trúc trên RGB trước.** [Vòng kiến trúc](architecture.md) dùng SmallCNN E01 làm mốc, chạy EfficientNet-B0 E-A, ResNet18 R-A và Xception X-A từ đầu. Đánh giá SHAP sau khi khôi phục checkpoint. Tạm hoãn E05–E08.
3. **Kiểm ảnh hưởng của trọng số.** Thử hai LR cho từng cặp A/B theo [ma trận](../../m1-comparison.md), xác minh đối chứng C đóng băng. Chọn tối đa ba kiến trúc theo kết quả RGB đủ bằng chứng. Đưa các kiến trúc này sang vòng thử đặc trưng, rồi tối ưu optimizer, loss và cách gộp. Các phép thử SmallCNN E01–E04 đã có tiếp tục làm đối chứng riêng.
4. **Ghép và xác nhận.** Đưa các cấu hình dẫn đầu từng nhóm vào vòng đầy đủ. Nếu chuyển một tổ hợp đặc trưng sang kiến trúc khác, kiểm tương thích đầu vào và đo lại với đối chứng RGB của chính kiến trúc đó. Ghi riêng kết quả ngoài ma trận chuẩn. Áp dụng cùng quy tắc dừng cho các tổ hợp và từng seed xác nhận.
5. **Chọn một M1.** Áp dụng [quy tắc chung](../../model-selection.md) trên cùng validation. Tối đa 52 báo nhầm trong 2.622 clip không sửa hình. Ưu tiên Recall, sau đó AP và độ trễ. Kiểm các seed 44, 45, 46 cho bản tự học, đo một lần cho bản đóng băng. Giữ riêng kết luận về phương pháp và quyết định chọn cấu hình.

## 3. Kết quả cần giao

Trong `reports/m1-comparison.md`, mỗi dòng ghi mã run, nhóm, kiến trúc, đặc trưng, lịch học, cách gộp, seed, ngưỡng, Recall, FPR, AP, độ phủ và chi phí. Chỉ cấu hình được chọn mới đi vào mục M1 của `selection.json` tại [003 T010](../../003-single-channel-training/tasks.md).
