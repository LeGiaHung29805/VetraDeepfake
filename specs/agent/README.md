# Agent · Vee hỗ trợ xác minh video

**Bản nháp ngày 18/12/2026, chờ duyệt.** [Đọc đặc tả 001](001-agent-orchestration/spec.md) · [Xem 16 ca kiểm](001-agent-orchestration/quickstart.md)

Vee hỏi để làm rõ điều còn thiếu và giải thích hướng dẫn bằng tiếng Việt. Chẳng hạn cùng một clip nhờ chuyển tiền, khi người xem xác nhận bị thúc ép, hướng dẫn đổi từ **Xác minh** sang **Tạm dừng**. Rút dữ kiện đó thì hướng dẫn có thể trở về **Xác minh**. Điểm kỹ thuật giữ nguyên.

## Ba quyết định cần duyệt

| Phần | Đề xuất | Giới hạn |
|---|---|---|
| Bản đầu · US1–US2 | Chọn câu bằng luật theo ngữ cảnh, tối đa ba câu cho cả phiên. Cho từ chối, sửa, dừng, bổ sung và xem lý do. | Thử trên hồ sơ dựng. Không gọi mô hình sinh. Không sửa P1 hay tự quyết định hành động. |
| Tri thức · US3 | Ghim nguồn và bộ câu, kiểm thu hồi. Dùng FIRST cho yêu cầu trả trước ở bản mới, giữ cách đọc hồ sơ cũ. | Thử K02 và K05 bằng bộ dựng. Tích hợp nguồn phát hành sau backend/003. |
| Diễn giải · US4 | Mặc định tắt. Thử giới hạn một lượt trên toàn hồ sơ khi chốt đủ điều kiện. | Chỉ mô phỏng. Chưa chọn hoặc cấp quyền cho nhà cung cấp. |

## Tài liệu triển khai sau duyệt

[Đối chiếu ENG03 và mã hiện tại](001-agent-orchestration/research.md) · [Kế hoạch](001-agent-orchestration/plan.md) · [Hợp đồng điều phối](001-agent-orchestration/contracts/orchestration.md) · [Dữ liệu](001-agent-orchestration/data-model.md) · [22 công việc](001-agent-orchestration/tasks.md) · [Kiểm tra đặc tả](001-agent-orchestration/checklists/requirements.md)

Mốc này dùng [phiên và policy 002](../backend/002-verification-policy/integration.md), [nền 009](../backend/009-backend-foundation/contracts/context.md) và [giao diện Vee](../frontend/001-frontend-experience/context-chat.md). [Danh mục dự án](../README.md).
