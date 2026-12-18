# Công việc · Kiểm tra M0 và chọn cấu hình M1, M2

[Mục lục training](../README.md) · [M0](../models/M0/tasks.md) · [M1](../models/M1/tasks.md) · [M2](../models/M2/tasks.md)

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

Giữ mã T003–T004 để đối chiếu nhật ký trước khi tách mốc.

- [ ] T003 [US1] **FR-03.** Đối chiếu seed, nhãn, báo cáo và digest checkpoint CNN được chọn trên validation. Phần [M0 đã có kết quả](../../../reports/m0-metadata.md).
- [ ] T004 [US1] **FR-04.** Kiểm nạp lại tham số M0 và checkpoint CNN trên clip ngoài train. Xác minh từ chối checkpoint sai hash và giữ cờ synthetic cho demo.
- [x] T011 [US1] **FR-08.** Trước T005–T009, triển khai [quy tắc dừng](../early-stopping.md) cho cả lệnh cục bộ và gói Kaggle M1/M2. Kiểm LR, mốc AP, bộ đếm và nạp bản tốt nhất. [Lệnh M1/M2 và khôi phục](../../../training/AP-RUNS.md).
- [x] T012 [US1] **FR-08.** Kiểm AP đi ngang, tăng nhỏ cộng dồn, tăng đúng 0,001, hồi phục sau giảm LR, mốc tối thiểu 15, trần 100 và tiếp tục sau gián đoạn. Xác nhận thử ngắn không tham gia chọn LR hay loại đặc trưng. [Kiểm thử CPU](../../../training/test_early_stopping.py).
- [ ] T005 [US1] **FR-05.** Theo [checklist M1](../models/M1/tasks.md), khóa [ma trận M1](../m1-comparison.md) và kiểm khả năng ghép từng hàng theo [M1A T018](../models/M1/experiments/M1A/tasks.md), [M1B T004](../models/M1/experiments/M1B/tasks.md), [M1C T004](../models/M1/experiments/M1C/tasks.md).
- [ ] T006 [US1] **FR-05.** Đối chiếu điểm theo clip và kết quả qua ba seed. Tổng hợp hàng đủ điều kiện vào `reports/m1-comparison.md`, ghi độ phủ, chi phí và giới hạn kết luận trước khi mở test chính thức.
- [ ] T007 [US1] **FR-06.** Xuất logit M2A và M2B trên B2/B3 theo [kế hoạch M2](../m2-comparison.md). Kiểm clip, lớp, dấu, thiếu âm và nguồn trọng số.
- [ ] T008 [US1] **FR-06.** Theo [checklist M2](../models/M2/tasks.md), so các cấu hình đầy đủ trên validation theo seed. Báo cả B2+B3 và B3 trong `reports/m2-comparison.md`.
- [ ] T009 [US1] **FR-07.** Kiểm lại hai bảng bằng [quy tắc chọn chung](../model-selection.md), ghi lý do chọn hoặc dừng cho từng kênh. Kiểm thử chặn đọc calibration và test khi xếp hạng.
- [ ] T010 [US1] **FR-07.** Nạp lại hai bản đã chọn, đối chiếu logit và hash. Bàn giao `selection.json` cùng cấu hình huấn luyện cho [004 T004](../004-fusion-evaluation/tasks.md).

Theo dõi [công việc M2A-VI](../models/M2/experiments/M2A-VI/tasks.md) riêng để việc chờ dữ liệu tiếng Việt không ảnh hưởng đến nghiệm thu LAV-DF.

**Bàn giao** · Kết quả M0 riêng, bảng M1 và M2, cặp đã khóa và bằng chứng tái lập.
