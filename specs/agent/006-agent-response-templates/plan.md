# 006 · Kế hoạch kiểm chứng

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M006](../metrics.md#m006) · [Đọc 29 mẫu](catalog.md)

1. Duyệt lời dẫn, thư viện mệnh đề, giới hạn và thứ tự theo action. Chốt đầu vào templates, routes, explanation và quyền truy cập với người phụ trách.
2. Kiểm phản hồi đầu ra sai nghĩa, mất nguồn, hỏng schema, timeout và mất quyền. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Thử ẩn tên với V2, báo chất lượng bản cục bộ riêng trước khi bật phần sinh. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

Sau khi duyệt [hợp đồng EXPLAIN](explain.md), xây danh mục mã câu và liên kết mệnh đề cùng phạm vi. Ghép bộ giả lập với vòng đời của 001, thử cả câu đúng lẫn đầu ra sai nghĩa, rồi kiểm V2 còn hiển thị khi lỗi.

## Trước khi mở thử nghiệm

Thay ý mà giữ trích dẫn, thêm URL, tự đổi hành động, lặp lời khuyên, xóa hồ sơ trong lúc chờ. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M006](../metrics.md#m006), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** Kiểm 21 nhánh phản hồi. MATCH có trích dẫn và 0 lượt mới. VERIFY + MISS trả mẫu khi tắt EXPLAIN. Timeout hoặc sai căn cứ mất lượt. Mất quyền thì từ chối.
