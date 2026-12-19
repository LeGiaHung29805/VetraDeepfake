# M1 · Phát hiện khuôn mặt giả

[Mục lục training](../../README.md) · **Đặc tả** · [Kế hoạch thử nghiệm](plan.md) · [Công việc](tasks.md)

**Mục tiêu** · Chọn một cấu hình phát hiện sửa hình tốt nhất trong số đã kiểm chứng. Mỗi clip đủ hình nhận một điểm `z_v`. M1A, M1B và M1C là ba cách khởi tạo và sử dụng trọng số trong cùng bài toán. Mỗi lần chạy chỉ thuộc một nhóm.

## Ba nhóm thử nghiệm

| Nhóm | Câu hỏi | Ví dụ đã có |
|---|---|---|
| [M1A · Học từ đầu](experiments/M1A/spec.md) | Nếu chỉ học từ dữ liệu của dự án, cấu hình nào hiệu quả nhất? | SmallCNN V1, V2 và [sàng lọc RGB, FFT](../../../../reports/m1a-screen01.md) |
| [M1B · Học chuyển giao](experiments/M1B/spec.md) | Trọng số ImageNet có giúp ích khi tinh chỉnh trên LAV-DF? | EfficientNet-B0 imagenet01 |
| [M1C · Dùng bộ phát hiện có sẵn](experiments/M1C/spec.md) | Giữ nguyên mô hình đã học Deepfake thì hiệu quả đến đâu? | Xception đóng băng |

Ví dụ, cùng một EfficientNet-B0 có thể thuộc M1A khi học từ đầu hoặc M1B khi khởi tạo từ ImageNet. Chỉ thêm ô M1C khi có trọng số Deepfake đúng kiến trúc. Không chuyển checkpoint từ A sang B hay gộp ba điểm để tạo M1.

## US1 · Chọn cấu hình hình ảnh

| Yêu cầu | Điều kiện nghiệm thu |
|---|---|
| FR-01 · So trên cùng clip B1 và B3, nhãn `y_v` | SC-01 · Mọi ứng viên có cùng mã clip, nhóm nguồn và nhãn. Clip chỉ sửa tiếng là mẫu âm. Ghi lý do nếu không thấy mặt. |
| FR-02 · Tách tác động của kiến trúc, đặc trưng, trọng số và cách học | SC-02 · Ghi rõ yếu tố thay đổi trong mỗi phép so. Báo riêng các ô thiếu và kết quả chạy ngắn. |
| FR-04 · So kiến trúc trước khi mở rộng đặc trưng | SC-04 · Báo riêng vòng RGB khởi tạo ngẫu nhiên, vòng trọng số và vòng thử thêm đặc trưng trên từng kiến trúc. Không dùng kết quả E03 để mặc định chọn DCT cho mọi mạng. |
| FR-05 · Giải thích dự đoán bằng SHAP | SC-05 · Cố định vùng, mẫu, nền và đầu ra. Kiểm tổng đóng góp khớp thay đổi logit. Kiểm lợi ích của đặc trưng bằng huấn luyện có và không có nhánh đó. |
| FR-03 · Chọn một cấu hình cho Fusion | SC-03 · Tái tạo được thứ hạng validation và logit thô theo clip khi nạp lại. Nếu chưa đủ bằng chứng, ghi rõ lý do chưa chọn. |

## Đầu ra và trạng thái

Chưa chốt M1. Bàn giao một cấu hình gồm nhóm, kiến trúc, đầu vào, cách học, cách gộp khung hình, ngưỡng và trọng số đã kiểm hash cho [003](../../003-single-channel-training/tasks.md). [004](../../004-fusion-evaluation/plan.md) cần cả quy trình huấn luyện để tạo điểm ngoài fold nếu cấu hình có học trên LAV-DF.
