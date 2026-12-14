# Công việc · Duyệt nguồn, xuất bản và thu hồi tri thức

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Trong backend/ thực hiện đăng ký nguồn, scan, poll scan và proposals; lưu quyền dùng, hash và dấu vết trùng.
  - Bằng chứng cần đối chiếu: Quét S03 hai lần có một đề xuất; nguồn S04 thiếu quyền không vào hàng xuất bản.
- [ ] T002 [US1] **FR-02.** Tạo test, review và feedback/review theo vai trò; ghi ca khẳng định, phủ định và expected_version.
  - Bằng chứng cần đối chiếu: K05 qua cả ca dương/âm mới đủ điều kiện duyệt; quyền editor không thể tự phát hành.
- [ ] T003 [US1] **FR-03.** Triển khai publish/releases/revoke/rollback và UI quản trị tương ứng; ghim release theo lần kiểm tra.
  - Bằng chứng cần đối chiếu: Với ca 14, hồ sơ cũ hiện R1, kiểm tra mới dùng R2 và P1 giữ 0,62 trong demo; thu hồi K05 chặn truy xuất ở cả hai bản.

**Bàn giao:** Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi.
