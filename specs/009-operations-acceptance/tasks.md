# Công việc · Diễn tập vận hành và nghiệm thu thí điểm

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Trong backend/ triển khai monitoring/overview, traces và models/promote; ghi model, calibration, policy, release cùng điểm chuyển trạng thái.
  - Bằng chứng cần đối chiếu: Replay cùng snapshot cho cùng quyết định. Trace không ghi nguyên clip, transcript hoặc dữ kiện riêng tư.
- [ ] T002 [US1] **FR-02.** Tính độ trễ, coverage theo kênh, attempts, explain_calls, lỗi và trùng; ghi mẫu số, cửa sổ quan sát và thiết bị.
  - Bằng chứng cần đối chiếu: Mô phỏng timeout, worker chết, retry và đổi model lỗi. Đối chiếu số liệu với sự kiện và diễn tập rollback.
- [ ] T003 [US1] **FR-03.** Trong tests/ chạy contract test cho toàn bộ 26 thao tác, luồng 01/02/03/10/14, thiếu kênh, xóa dữ liệu và quyền quản trị.
  - Bằng chứng cần đối chiếu: Ghi expected/actual, phiên bản, dữ liệu, bằng chứng và trạng thái từng ca vào reports/acceptance.md.
- [ ] T004 [US1] **FR-04.** Đối chiếu G2/G5 với tài liệu 06/11, tách đo thực nghiệm trên dữ liệu độc lập khỏi demo tổng hợp.
  - Bằng chứng cần đối chiếu: Biên bản ghi đạt/chưa đạt theo tiêu chí gốc, giới hạn GPU/Kaggle và quyết định thí điểm của người phụ trách.

**Bàn giao:** Biên bản nghiệm thu, báo cáo hồi quy và quy trình rollback.
