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

## Bổ sung D10

[CI-01 đến CI-06](vee-ci.md) · Đã duyệt ngày 27/12/2026. Ghép vào từng bước [OR-T1–OR-T4](../../agent/review-rag-llm-ci.md).

[Bằng chứng D10](vee-ci.md#bằng-chứng-triển-khai) · Đã thêm kiểm trên runner và chạy tám kiểm tra CG cục bộ. Đối chiếu kết quả G1–G4 trên đúng SHA trước khi đóng từng task.

- [ ] CI-T1 · OR-T1 · CI-01, CI-02 · Khóa nhóm, SHA và môi trường kiểm. Thử đổi phạm vi, sai DB, sai chuẩn. OR-A09/10/12, CG01/03/04.
- [ ] CI-T2 · OR-T2 · CI-03 · Chạy G1–G4 theo phạm vi, đối chiếu quyết định và UI trên fixture đã ghim. OR-A01–07/12–17/21/22, CG02.
- [ ] CI-T3 · OR-T3 · CI-04 · Đối soát Run, Inputs, Case và Summary với giao dịch và 008. Tách quyền giao, lần gọi và lần trả. Kiểm mất quan sát, quyền, thiếu ca và lọc artifact. OR-A08/09/18–20/27, CG02/04/05.
- [ ] CI-T4 · OR-T4 · CI-05, CI-06 · Đối chiếu đủ OR-A01–28, CG01–08, gồm OR-A11/23–26/28 và biên bản P95 trên máy riêng. Báo nhóm chưa đạt hoặc chưa chạy.
