# Công việc · Trích xuất tín hiệu và huấn luyện mô hình đơn kênh

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Nạp trọng số bằng training/assets.py, ghi digest, thiết bị và bản FFmpeg; chạy pipeline.py analyze trên probe.mp4.
  - Bằng chứng cần đối chiếu: Đọc lại clip.json và so hash media, thời lượng, số cửa sổ và miền thời gian với video.
- [ ] T002 [US1] **FR-02.** Chạy pipeline.py extract trên manifest; thu logit Xception M1C và AASIST-L M2B, lưu chỉ số chất lượng.
  - Bằng chứng cần đối chiếu: Đối chiếu index.json và scores.csv với manifest. Báo số clip mỗi nhánh trước và sau lọc.
- [ ] T003 [US1] **FR-03.** Dùng train.py cho M0, M1A, M2A, rồi M1B khi tài nguyên cho phép; dùng validation chọn checkpoint.
  - Bằng chứng cần đối chiếu: Mỗi run có seed, đích nhãn, digest checkpoint và train report; ghi riêng kết quả M0 kiểm tra lệch nguồn.
- [ ] T004 [US1] **FR-04.** Dùng predict.py nạp lại checkpoint và chạy một clip giữ ngoài tập train.
  - Bằng chứng cần đối chiếu: Checkpoint sai hash bị từ chối; dữ liệu demo giữ cờ synthetic và không sinh điểm nghiên cứu.

**Bàn giao:** Cache, checkpoint, train report và coverage riêng cho từng kênh.
