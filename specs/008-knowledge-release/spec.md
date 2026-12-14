# 008 · Duyệt nguồn, xuất bản và thu hồi tri thức

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 12 Knowledge Update, 03 Protocol, Workbench ca 14.

## User story US1 · Ưu tiên P1

Biên tập viên, người duyệt và người phát hành có thể truy nguyên hướng dẫn đang dùng về thẻ và bản phát hành.

## Điều kiện bắt đầu

Phiên ghim release_id từ bước 007. Bàn giao trước bước này: [Xác nhận dữ kiện và chốt hướng dẫn](../007-verification-policy/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Trong backend/ thực hiện đăng ký nguồn, scan, poll scan và proposals; lưu quyền dùng, hash và dấu vết trùng. | SC-01 · Quét S03 hai lần có một đề xuất; nguồn S04 thiếu quyền không vào hàng xuất bản. |
| FR-02 | Tạo test, review và feedback/review theo vai trò; ghi ca khẳng định, phủ định và expected_version. | SC-02 · K05 qua cả ca dương/âm mới đủ điều kiện duyệt; quyền editor không thể tự phát hành. |
| FR-03 | Triển khai publish/releases/revoke/rollback và UI quản trị tương ứng; ghim release theo lần kiểm tra. | SC-03 · Với ca 14, hồ sơ cũ hiện R1, kiểm tra mới dùng R2 và P1 giữ 0,62 trong demo; thu hồi K05 chặn truy xuất ở cả hai bản. |

## Trường hợp biên

Rollback về bản chứa thẻ đã thu hồi vẫn phải chặn thẻ; quét lặp chỉ tăng bộ đếm trùng.

## Đầu ra để chuyển bước

### Module thực hiện

- [backend/app/knowledge_sources](../../backend/app/knowledge_sources/README.md) — Nguồn và tác vụ quét.
- [frontend/src/features/admin/sources](../../frontend/src/features/admin/sources/README.md) — Quản lý nguồn.
- [backend/app/knowledge_review](../../backend/app/knowledge_review/README.md) — Biên tập và kiểm thử thẻ.
- [frontend/src/features/admin/reviews](../../frontend/src/features/admin/reviews/README.md) — Duyệt đề xuất.
- [backend/app/knowledge_releases](../../backend/app/knowledge_releases/README.md) — Phát hành và thu hồi.
- [frontend/src/features/admin/releases](../../frontend/src/features/admin/releases/README.md) — Quản lý bản phát hành.
- [backend/app/feedback_review](../../backend/app/feedback_review/README.md) — Rà phản hồi.
- [frontend/src/features/admin/feedback](../../frontend/src/features/admin/feedback/README.md) — Rà phản hồi người dùng.

### Điều kiện bàn giao

Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
