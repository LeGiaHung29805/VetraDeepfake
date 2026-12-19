# Công việc · Lập inventory và khóa tập dữ liệu

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Lập data/private/inventory.csv theo training/inventory.example.csv; ghi quyền và giới hạn lưu riêng theo source_id.
  - Bằng chứng cần đối chiếu: Đối chiếu từng clip_id với nguồn, người liên quan, y_v và y_a. Ghi lý do loại từng clip thiếu quyền hoặc nhãn.
- [ ] T002 [US1] **FR-02.** Dùng training/split.py khi chia mới hoặc training/lavdf_dev.py khi giữ split công bố LAV-DF Balanced v1, với seed 44 để tạo train/validation/calibration/test; sinh biến thể sau khi chia.
  - Bằng chứng cần đối chiếu: Giao tập person_id, group_id và source_id giữa mọi cặp split đều rỗng; file trùng byte được phát hiện.
- [ ] T003 [US1] **FR-03.** Khóa manifest và lập bảng hỗ trợ bốn nhóm V0A0, V1A0, V0A1, V1A1 trong reports/data-split.md.
  - Bằng chứng cần đối chiếu: Đếm lại từ manifest cho đúng tổng clip và số nhóm từng split; lưu hash và liệt kê nhóm thiếu lớp trước khi fit.

**Bàn giao:** Manifest có hash, seed, số người/nguồn/nhãn theo split.
