# M1 · Công việc chọn cấu hình hình ảnh

[Mục lục training](../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Theo dõi quyết định chung ở đây. Các checklist bên dưới giữ mã task và bằng chứng của từng nhóm.

| Nhóm | Đã có | Việc tiếp theo |
|---|---|---|
| [M1A](experiments/M1A/tasks.md) | [Đã so 4 mạng RGB](../../../../reports/m1-architecture-44.md) và [5 cấu hình SmallCNN](../../../../reports/m1-frequency-44.md) | T007 đo thêm LR và nguồn trọng số trước khi mở rộng E05–E08. |
| [M1B](experiments/M1B/tasks.md) | Đã chấm imagenet01 theo clip và kiểm kỹ thuật E-A/E-B | T004–T007 so hai LR theo giao thức mới và xác nhận qua seed. |
| [M1C](experiments/M1C/tasks.md) | Xception | T004–T007 xác minh trọng số, lấy đủ điểm B1/B3 và kiểm hash trước, sau suy luận. |

- [ ] T001 [US1] **FR-01.** Đối chiếu [002 T003](../../002-media-branches/tasks.md), mã clip, nhãn, split và độ phủ của ba nhóm.
- [ ] T002 [US1] **FR-02.** Khóa ma trận, ngân sách và biến giữ cố định. Tách kết quả sàng lọc đặc trưng khỏi phép so trọng số.
- [ ] T003 [US1] **FR-02.** Đối chiếu các lần chạy đầy đủ và báo ô thiếu theo [003 T005–T006](../../003-single-channel-training/tasks.md).
- [ ] T004 [US1] **FR-03.** Xếp hạng, nạp lại bản được chọn, kiểm `z_v` và bàn giao cho [003 T009–T010](../../003-single-channel-training/tasks.md).
- [x] T005 [US1] **FR-04.** [Vòng kiến trúc](architecture.md) chạy E-A, R-A, X-A ở seed 44 và LR 0,001. Kiểm checkpoint, lịch học, độ phủ và so với E01. Giữ riêng phép so X-A với Xception đóng băng. [Kết quả bốn mạng](../../../../reports/m1-architecture-44.md).
- [x] T006 [US1] **FR-05.** Đối chiếu SHAP với logit 16 clip cố định cho mỗi mạng mới. Kiểm nền, mặt nạ, tính cộng và đúng checkpoint. [SHAP đã kiểm](../../../../reports/m1-architecture-44-shap.csv).
- [ ] T007 [US1] **FR-04.** Đo các LR, nguồn trọng số còn thiếu, xác nhận danh sách kiến trúc đi tiếp trước khi mở rộng đặc trưng. Ghi các ô thiếu và lý do.
