# Công việc · Hiển thị căn cứ theo đoạn và kết quả kỹ thuật

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Trong backend/ ánh xạ frame Grad-CAM, lớp đích và che âm 200 ms sang Evidence, giữ start_ms/end_ms và quality.
  - Bằng chứng cần đối chiếu: Mỗi đoạn có thứ tự thời gian hợp lệ trong clip; căn cứ không có dữ liệu mang trạng thái thiếu.
- [ ] T002 [US1] **FR-02.** Trong frontend/src/ nối lịch sử, trang kết quả và trình phát; đối chiếu SHA-256 trước khi ghép video.
  - Bằng chứng cần đối chiếu: Với probe.mp4 chọn căn cứ hình hoặc tiếng đưa con trỏ tới đúng đoạn. Video khác bị từ chối.
- [ ] T003 [US1] **FR-03.** Tách điểm kỹ thuật, tín hiệu nội dung và hướng dẫn; cung cấp nhãn chữ, focus bàn phím và lý do ABSTAIN.
  - Bằng chứng cần đối chiếu: Rà 18 HAX trong 05 UI Workflow, ghi từng kết quả ở reports/hax.md; clip P1 null hiển thị trạng thái chờ hiệu chuẩn.

**Bàn giao:** Trang kết quả có timeline, căn cứ có nguồn và đường xem khi thiếu kênh.

- [x] T004 [US2] Thêm bốn mục theo đoạn ở frontend/src/features/evidence/CaseEvidence.tsx và kiểm thao tác trong frontend/tests/frontend.mjs. [Bằng chứng](../../../reports/acceptance.md).
