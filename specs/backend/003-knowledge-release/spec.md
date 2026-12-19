# backend/003 · Duyệt nguồn, xuất bản và thu hồi tri thức

**19/12/2026 · US1–US2** · [Quy trình quản trị đã triển khai](workflow.md), nhánh `feature/knowledge-management-workflow`; nguồn → scan → biên tập/riêng tư/test/duyệt → build/publish → revoke/rollback, frontend HTTPS và m10. [Bằng chứng](../../../reports/knowledge-management-workflow.md). Nguồn tổng hợp, adapter thật chưa cấu hình; không triển khai agent/training.

**Trạng thái** US1–US3 TESTED_SYNTHETIC · P2. T001–T008 đã triển khai và nối frontend trên nguồn tổng hợp; yêu cầu lần này mở US1/US2 từng hoãn ở đợt US3. **Nguồn đối chiếu** 12 Knowledge Update, 03 Protocol, Workbench ca 14.

## User story US1 · Ưu tiên P2

Biên tập viên, người duyệt và người phát hành có thể truy nguyên hướng dẫn đang dùng về thẻ và bản phát hành.

## Điều kiện bắt đầu

Dùng pin mặc định từ 009 và bộ ca kiểm thử của [backend/002](../002-verification-policy/tasks.md). Không cần agent hoặc dịch vụ bên thứ ba để kiểm duyệt nguồn thủ công.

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

- [backend/app/knowledge_sources](../../../backend/app/knowledge_sources/README.md) — Nguồn và tác vụ quét.
- [frontend/src/features/admin/sources](../../../frontend/src/features/admin/sources/README.md) — Quản lý nguồn.
- [backend/app/knowledge_review](../../../backend/app/knowledge_review/README.md) — Biên tập và kiểm thử thẻ.
- [frontend/src/features/admin/reviews](../../../frontend/src/features/admin/reviews/README.md) — Duyệt đề xuất.
- [backend/app/knowledge_releases](../../../backend/app/knowledge_releases/README.md) — Phát hành và thu hồi.
- [frontend/src/features/admin/releases](../../../frontend/src/features/admin/releases/README.md) — Quản lý bản phát hành.
- [backend/app/feedback_review](../../../backend/app/feedback_review/README.md) — Rà phản hồi.
- [frontend/src/features/admin/feedback](../../../frontend/src/features/admin/feedback/README.md) — Rà phản hồi người dùng.

### Điều kiện bàn giao

Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.

## US2 · Kiểm nguồn và thu hồi bản đã phát hành (P2)

Người duyệt cần phân biệt đề tài được gợi ý từ phản hồi với bằng chứng có quyền dùng trong hướng dẫn.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-04 | Chỉ đưa mã chủ đề có đồng ý vào hàng chờ. Nội dung dùng lại cần nguồn độc lập, kiểm riêng tư, ca loại trừ và người duyệt khác người soạn. | SC-04 · 100 đóng góp cùng chủ đề không đủ quyền xuất bản. Sửa bản đã duyệt làm mất hiệu lực kết quả test trước đó. Người soạn tự duyệt bị chặn. |
| FR-05 | Phiên cũ giữ đồng bộ thẻ, câu hỏi và chỉ mục. Thu hồi có hiệu lực ngay cả với alias và câu dẫn xuất. | SC-05 · Rút quyền nguồn giữa dựng index và đổi con trỏ làm phát hành thất bại toàn bộ. Rút K05 chặn alias FIRST của thẻ trên mọi bản, không xóa FIRST tự khai độc lập. |

Đối chiếu A09–14, UI02–04, DB06, CT06 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).

## US3 · Dùng bộ hướng dẫn thủ công đã duyệt (P2)

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-06 | Biên soạn thủ công một bộ thẻ và câu hỏi có phiên bản, nguồn độc lập, quyền, hạn, ca dương và loại trừ. Người duyệt khác người soạn. | SC-06 · Nguồn thiếu quyền, hết hạn hoặc tự duyệt bị loại. Ghim R1 rồi đổi R2 vẫn đọc đúng từng bản. Rút thẻ rồi quay lui không trả lại thẻ hay alias. Thiếu căn cứ dùng mẫu cơ bản. |

US3 không cần quét nguồn, giao diện xuất bản hay tự động tiếp nhận phản hồi. Giữ nguyên các điều kiện quyền và thu hồi khi đưa thẻ vào sử dụng.
