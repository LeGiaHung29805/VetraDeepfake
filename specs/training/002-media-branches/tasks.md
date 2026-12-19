# Công việc · Trích xuất tín hiệu hình và tiếng

[Mục lục training](../README.md) · [M1C](../models/M1/experiments/M1C/tasks.md) · [M2B](../models/M2/experiments/M2B/tasks.md)

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Nạp trọng số bằng training/assets.py, ghi digest, thiết bị và bản FFmpeg; chạy pipeline.py analyze trên probe.mp4.
  - Bằng chứng cần đối chiếu: Đọc lại clip.json và so hash media, thời lượng, số cửa sổ và miền thời gian với video.
- [ ] T002 [US1] **FR-02.** Chạy pipeline.py extract trên manifest; thu logit Xception M1C và AASIST-L M2B, lưu chỉ số chất lượng.
  - Bằng chứng cần đối chiếu: Đối chiếu index.json và scores.csv với manifest. Báo số clip mỗi nhánh trước và sau lọc.

- [ ] T003 [US1] **FR-03.** Xuất riêng điểm M1C B1+B3 và M2B B2+B3. Kiểm khớp phần B3 với `scores.csv` và giữ nguyên hash đối chứng.

**Bàn giao** · Cache, điểm M1C/M2B và độ phủ từng kênh cho [training/003](../003-single-channel-training/tasks.md).
