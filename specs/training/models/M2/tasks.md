# M2 · Công việc chọn cấu hình âm thanh

[Mục lục training](../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Theo dõi quyết định chung ở đây. Các checklist bên dưới giữ mã task và bằng chứng của từng nhóm.

| Nhóm | Đã có | Việc tiếp theo |
|---|---|---|
| [M2A](experiments/M2A/tasks.md) | V1 có báo cáo, V2 chưa hoàn tất | T002–T005 kiểm cân lớp, nạp lại và logit B2/B3. T006 sàng lọc các biến thể. |
| [M2B](experiments/M2B/tasks.md) | AASIST-L có điểm B3 | T002–T004 kiểm dấu, âm thiếu và điểm B2. |
| [M2A-VI](experiments/M2A-VI/tasks.md) | Kế hoạch riêng | T001–T004 kiểm quyền, bộ đọc và đánh giá tiếng Việt. Không chặn lựa chọn M2 trên LAV-DF. |

- [ ] T001 [US1] **FR-01.** Đối chiếu [002 T003](../../002-media-branches/tasks.md) và [003 T007](../../003-single-channel-training/tasks.md). Xác minh 4.134 mã validation có tiếng và cùng nhãn.
- [ ] T002 [US1] **FR-02.** Khóa ma trận, ngân sách và mốc V1. Kiểm bộ trích đặc trưng, biến thể kiến trúc, loss và cách gộp trước khi sàng lọc.
- [ ] T003 [US1] **FR-02.** Xác nhận các cấu hình tự học qua ba seed. So với M2B cố định, báo độ phủ và lỗi trên B2+B3 và riêng B3 theo [003 T008](../../003-single-channel-training/tasks.md).
- [ ] T004 [US1] **FR-03.** Xếp hạng, nạp lại bản được chọn, kiểm `z_a` và bàn giao cho [003 T009–T010](../../003-single-channel-training/tasks.md).
