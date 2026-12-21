# 001 · Công việc sau duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M001](../metrics.md#m001) · [Hợp đồng điều phối](contracts/orchestration.md)

- [x] T001-1 · Ghim phiên bản và quyền. Đánh dấu P1 còn chờ hoặc đã gắn, cho phép cảnh báo sớm.
- [x] T001-2 · Tạo giao dịch idempotent, mô phỏng hai tab, lỗi trước và sau gửi.
- [ ] T001-3 · Đối chiếu API và duyệt riêng khả năng sinh trước khi nối nhà cung cấp.
- [ ] T001-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M001](../metrics.md#m001).

T001-1 và T001-2 đã có [API phiên Vee v2](contracts/session-api.md) và [bộ kiểm HTTP/PostgreSQL](../../../backend/tests/test_vee_session_api.py) cho luồng cục bộ. Đã kiểm P1 đến muộn, phiên bản lệnh, hai tab, phản hồi gửi lại và mất quyền. Lượt hồi quy chung ngày 21/12/2026 đạt 102/102. Phần gọi dịch vụ ngoài và chỉ số thực nghiệm theo T001-3 và T001-4 vẫn chờ.

**Thử lỗi** · Bấm chốt hai lần, đổi thiết bị, tắt trợ lý, rút nguồn khi đang sinh, hết quyền khi xem lịch sử.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [ ] ENG03 v4.4 · Kiểm đủ 30 cấu hình. Chỉ VERIFY + MISS sau xác nhận đủ điều kiện mới có thể đặt chỗ. Thử timeout, hai tab và lỗi sau khi đặt. Không cấp lại lượt khi sửa hoặc chốt lại.
