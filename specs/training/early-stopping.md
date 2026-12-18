# M1 và M2 · Dừng theo tiến độ học trên validation

[Mục lục](README.md) · [Kế hoạch M1](models/M1/plan.md) · [Kế hoạch M2](models/M2/plan.md) · [Chọn cấu hình](model-selection.md)

**Triển khai** · [Bộ đếm và lịch LR](../../training/early_stopping.py) · [Train một cấu hình](../../training/train_ap.py) · [Gói Kaggle](../../training/package_ap.py) · [Kiểm kết quả](../../training/review_ap.py) · [Hướng dẫn](../../training/AP-RUNS.md)

**Phạm vi** · Áp dụng cho mọi lượt học dùng để chọn đặc trưng, kiến trúc, LR ban đầu, optimizer, loss, cách gộp có học và xác nhận theo seed của M1A, M1B, M2A. M2A-VI dùng cùng quy tắc trên validation tiếng Việt riêng. M1C và M2B đóng băng chỉ chấm điểm. M0 và cách fit M3/M4 giữ giao thức riêng.

Các lần chạy 1–5 epoch chỉ kiểm mã, dữ liệu, bộ nhớ và thời gian. Không loại, xếp hạng hay chọn LR từ các lần chạy này. Giữ kết quả cũ làm mốc lịch sử. Khi tham gia phép so mới, chạy cả đối chứng và ứng viên theo cùng quy tắc dưới đây.

## Quyết định sau mỗi epoch

1. Chấm toàn bộ validation ở cấp clip bằng cách gộp đã khóa trước lượt chạy. Theo dõi AP trên thang 0–1, nhãn `y_v` cho M1 và `y_a` cho M2. Không dùng calibration, test hoặc loss train để quyết định dừng. AP thiếu, không hữu hạn hoặc thiếu một lớp là lỗi đánh giá, phải kiểm tra lại lượt chạy.
2. **Giữ checkpoint tốt nhất.** Lưu trọng số mỗi khi AP tăng so với kỷ lục, kể cả tăng dưới 0,001. Hòa giữ epoch sớm nhất. Tính trên giá trị gốc, không làm tròn trước khi so.
3. **Đếm thời gian chững lại.** Epoch đầu đặt mốc AP và bộ đếm bằng 0. Từ epoch thứ hai, nếu AP tăng ít nhất `min_delta = 0,001` so với mốc cải thiện gần nhất (0,1 điểm phần trăm), cập nhật mốc và đặt lại bộ đếm. Nếu chưa đạt, tăng bộ đếm một đơn vị và giữ mốc để cộng dồn những tiến bộ nhỏ.
4. **Dừng sớm** khi đã hoàn thành ít nhất 15 epoch và có ít nhất 10 epoch liên tiếp chưa cải thiện đủ. Bộ đếm chạy từ đầu, không đặt lại tại epoch 15. Trần 100 epoch bảo vệ ngân sách. Ghi `early_stop` nếu thỏa điều kiện dừng, nếu chỉ chạm trần ghi `max_epochs`. Khi còn tăng ở trần, ghi chưa xác nhận hội tụ và xem lại ngân sách chung trước khi kết luận.
5. **Nếu tiếp tục**, cập nhật `ReduceLROnPlateau` theo AP validation với `mode=max`, `threshold_mode=abs`, `threshold=0.001`, `patience=4`, `factor=0.5`. Theo quy ước PyTorch, sau 5 lần liên tiếp không vượt mốc của scheduler hơn 0,001, giảm một nửa LR cho epoch kế tiếp. Scheduler có bộ đếm riêng. Giảm LR không đặt lại bộ đếm dừng sớm.
6. Khi kết thúc, nạp lại checkpoint có AP cao nhất, tái lập điểm validation và kiểm hash. Chọn ngưỡng và xếp hạng cấu hình theo [Recall tại FPR ≤ 2%](model-selection.md). Mỗi cấu hình và seed dừng độc lập.

**Ví dụ** · Nếu epoch 17 đạt AP 0,756 và đến hết epoch 27 không lần nào đạt 0,757, dừng sau epoch 27. Nếu epoch 23 có AP 0,7566 cao nhất thì nạp lại epoch 23. Nếu thay vào đó epoch 23 đạt 0,757, đặt lại bộ đếm và tiếp tục.

## Bằng chứng và khôi phục

- Ghi cấu hình, LR thực dùng, loss train, AP validation và bộ đếm mỗi epoch. Lưu đường học, lần giảm LR, `best_epoch`, `best_ap`, `stop_epoch`, lý do dừng, giờ GPU và SHA-256 checkpoint. So cả chất lượng và chi phí thực tế giữa các lượt.
- Lưu riêng trạng thái mới nhất để tiếp tục khi hết giờ Kaggle, gồm trọng số, optimizer, scheduler, AMP, bộ đếm, mốc AP, seed, trạng thái ngẫu nhiên và lịch lấy mẫu. Lượt bị gián đoạn ghi `interrupted`, chưa đủ điều kiện xếp hạng. Nếu thiếu trạng thái cần thiết, chạy lại từ đầu.
- Chỉ dùng lại kết quả khi cùng phiên bản giao thức, dữ liệu, mã, cấu hình và seed. [Checklist 003](003-single-channel-training/tasks.md) theo dõi việc triển khai và kiểm thử. Thay đổi specs không tự cập nhật các job đã gửi.
