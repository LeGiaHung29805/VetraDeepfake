# 003 · Kế hoạch kiểm chứng

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M003](../metrics.md#m003)

1. Đối chiếu bốn hành động với backend hiện có. Chốt đầu vào rules, decision và quyền truy cập với người phụ trách.
2. Thử phản ví dụ khác chủ thể, khác tên hợp lệ, lời trích và phủ nhận. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. So cùng dữ kiện với hai đối chứng siết mọi VERIFY hoặc chỉ PAUSE khi AUTH. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

## Trước khi mở thử nghiệm

Tách yêu cầu chung khỏi yêu cầu cá nhân, đối chiếu các tổ hợp chồng luật và thiếu dữ liệu. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M003](../metrics.md#m003), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** Chạy 10 tình huống protocol44, tách hai thao tác APP và kiểm MISMATCH. Giữ cùng hành động khi thay thẻ hoặc bật EXPLAIN.
