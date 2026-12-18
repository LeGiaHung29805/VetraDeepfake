# M2 · Chọn bộ phát hiện tiếng giả

[Mục lục](README.md) · [Kế hoạch chung M2](models/M2/plan.md) · [M2A](models/M2/experiments/M2A/plan.md) · [M2B](models/M2/experiments/M2B/plan.md) · [Quy tắc chọn chung](model-selection.md) · [Công việc 003](003-single-channel-training/tasks.md)

**Câu hỏi** · Trên cùng clip LAV-DF, mô hình nào phát hiện được nhiều trường hợp sửa tiếng nhất khi tỷ lệ báo nhầm trên tiếng thật không quá 2%?

Các cấu hình M2A, kể cả đối chứng chạy lại, tuân theo [quy tắc dừng chung](early-stopping.md). M2B giữ trọng số cố định. V1 và V2 dưới đây là kết quả lịch sử.

| Ứng viên | Cách lấy điểm âm | Bằng chứng hiện có | Việc còn thiếu |
|---|---|---|---|
| M2A V1 | SmallCNN học Log-Mel, trung bình logit các cửa sổ | AP validation 99,48% ở epoch 24 | Nạp lại, xuất logit thô, kiểm độ ổn định qua seed |
| M2A cân lớp | Cùng đầu vào và lịch học, chỉ đổi trọng số lớp tính từ train | V2 dừng sau epoch 4 | Chạy lại từ đầu trong run riêng nếu đưa vào vòng so sánh |
| M2B | AASIST-L đóng băng, trung bình logit spoof trừ bona fide | AP test tạm 38,99% trên 1.238 clip B3 | Bổ sung B2 và chấm cùng validation với M2A |

Các số cũ khác split hoặc khác phạm vi clip. Chưa thể dùng chúng để chọn M2.

## Trình tự đo

1. Khóa manifest, sóng mono 16 kHz, danh sách cửa sổ hợp lệ và mốc thời gian. Giữ biến đổi riêng đúng với từng mạng. Đối chiếu 64.000 mẫu cho Log-Mel và 64.600 mẫu cho AASIST-L. Ghi số mẫu thực, đệm và quy tắc bỏ khoảng lặng.
2. Bổ sung xuất điểm theo `clip_id` cho B2 và B3 từ cache đã xác minh. [pipeline.py](../../training/pipeline.py) hiện chỉ ghi B3 vào `scores.csv`. Kiểm dấu, số cửa sổ và điểm M2B B3 so với bản cũ. Nếu thiếu điểm B2 thì chấm từ sóng đã lưu. Không trích lại hình chỉ để tính điểm âm.
3. Kiểm tra cùng 4.134 mã validation, gồm 1.414 dương và 2.720 âm. Chấm nhãn `y_a` theo [quy tắc chung](model-selection.md), tối đa 54 FP trên tập đủ. Báo thêm EER xấp xỉ, độ phủ, chi phí và lỗi theo độ dài, khoảng lặng, bão hòa. Kiểm riêng trường hợp mô hình báo giả khi chỉ hình bị sửa.
4. Lập bảng phụ trên 3.946 B3 validation để xem khả năng chuyển sang Fusion. Giữ tiêu chí chọn chính trên B2+B3. Lưu danh sách sai khác theo clip để so cặp, không đổi ngưỡng theo bảng phụ.
5. Khóa một bản M2 và chuyển sang [train lại Fusion](004-fusion-evaluation/plan.md). [M2A-VI](models/M2/experiments/M2A-VI/plan.md) đánh giá riêng sau khi đủ quyền và dữ liệu. Giữ RADAR VI cho đánh giá ngoài, không dùng để chọn M2.
