# 003 · Công việc sau duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M003](../metrics.md#m003)

- [x] T003-1 · Đối chiếu bốn hành động với backend hiện có.
- [x] T003-2 · Thử phản ví dụ khác chủ thể, khác tên hợp lệ, lời trích và phủ nhận.
- [x] T003-3 · So cùng dữ kiện với hai đối chứng siết mọi VERIFY hoặc chỉ PAUSE khi AUTH.
- [x] T003-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M003](../metrics.md#m003).

Bằng chứng T003-1 và T003-2 trong [bộ kiểm lõi](../../../backend/tests/test_vee44_core.py). So 128 tổ hợp đơn phạm vi với backend, chạy 33 ca theo việc và nhóm 100 dòng đã gắn dữ kiện. Chất lượng trích xuất video còn đo riêng.

[Biên bản đối chứng đã ghim cho T003-3 và T003-4](../007-agent-evaluation/local-regression.md) ghi ma trận trên 100 ca dựng. Chỉ số trên tập độc lập còn mở.

**Thử lỗi** · Tách yêu cầu chung khỏi yêu cầu cá nhân, đối chiếu các tổ hợp chồng luật và thiếu dữ liệu.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [x] ENG03 v4.4 · Chạy 10 tình huống protocol44, tách hai thao tác APP và kiểm MISMATCH. Giữ cùng hành động khi thay thẻ hoặc bật EXPLAIN.

[Kiểm trực tiếp engine](../../../scripts/vee_context/test_grounding_regression.py) · 10/10 ca khớp tín hiệu, mã luật và hành động trên hai bản kho. [Đối chiếu AUTO_MISS qua phiên](../../../reports/vee-grounding.md) ghi riêng các ca đủ điều kiện giao.
