# M2 · Phát hiện giọng nói giả

[Mục lục training](../../README.md) · **Đặc tả** · [Kế hoạch thử nghiệm](plan.md) · [Công việc](tasks.md)

**Mục tiêu** · Chọn một cấu hình phát hiện sửa tiếng tốt nhất trong số đã kiểm chứng. Mỗi clip đủ âm nhận một điểm `z_a`. Hai nhóm chính cùng giải bài toán này trên LAV-DF.

| Nhóm thử nghiệm | Câu hỏi | Điểm xuất phát |
|---|---|---|
| [M2A · Học từ đầu](experiments/M2A/spec.md) | Đặc trưng, kiến trúc và cách học nào hiệu quả khi tự train? | SmallCNN trên phổ Log-Mel. V1 đã chạy, V2 cân lớp dừng sau epoch 4. |
| [M2B · Dùng bộ phát hiện có sẵn](experiments/M2B/spec.md) | Mô hình chống giả giọng đã huấn luyện sẵn hiệu quả đến đâu khi giữ nguyên trọng số? | AASIST-L trên sóng âm, đã có điểm cho clip đủ đôi. |
| [M2A-VI · Mở rộng tiếng Việt](experiments/M2A-VI/spec.md) | Bổ sung dữ liệu giọng Việt có cải thiện kết quả trên tiếng Việt? | Chờ quyền SEA-Spoof và bộ đọc audio rời. So riêng với M2A gốc. |

Mã nhóm giữ theo các lần chạy hiện có. **M2B dùng trọng số đóng băng** dù M1B ở nhánh hình dùng fine-tuning. M2A-VI là thí nghiệm mở rộng của M2A, không tham gia xếp hạng LAV-DF.

## US1 · Chọn cấu hình âm thanh

| Yêu cầu | Điều kiện nghiệm thu |
|---|---|
| FR-01 · So trên cùng clip B2 và B3, nhãn `y_a` | SC-01 · Mọi ứng viên có cùng mã clip, nhóm nguồn và nhãn. Clip chỉ sửa hình là mẫu âm. Ghi lý do nếu thiếu tiếng. |
| FR-02 · Đo đóng góp của đặc trưng, kiến trúc và cách học | SC-02 · So từng yếu tố trong nhóm tự học. Khi M2A và M2B khác cả đầu vào lẫn mạng, chỉ kết luận về cấu hình hoàn chỉnh. |
| FR-03 · Chọn một cấu hình cho Fusion | SC-03 · Tái tạo thứ hạng validation và logit thô khi nạp lại. Tách riêng bảng B3 và bảng tiếng Việt. |

## Đầu ra và trạng thái

Chưa chốt M2. Bàn giao cấu hình âm thanh, cách chia cửa sổ, cách gộp, ngưỡng và trọng số đã kiểm hash cho [003](../../003-single-channel-training/tasks.md). [004](../../004-fusion-evaluation/plan.md) dùng điểm ngoài fold nếu cấu hình có học trên LAV-DF.
