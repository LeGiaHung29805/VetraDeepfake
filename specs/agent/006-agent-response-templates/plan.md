# 006 · Kế hoạch kiểm chứng

[Kế hoạch kiểm FLEX_V1 trước triển khai](flex-review.md) · FX-T1 khóa căn cứ, FX-T2 kiểm đầu ra, FX-T3 ghép vòng đời với OR-T3 và nghiệm thu OR-T4.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M006](../metrics.md#m006) · [Đọc 29 mẫu](catalog.md)

1. Duyệt lời dẫn, thư viện mệnh đề, giới hạn và thứ tự theo action. Chốt đầu vào templates, routes, explanation và quyền truy cập với người phụ trách.
2. Kiểm phản hồi đầu ra sai nghĩa, mất nguồn, hỏng schema, timeout và mất quyền. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Thử ẩn tên với V2, báo chất lượng bản cục bộ riêng trước khi bật phần sinh. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

Sau duyệt [FLEX_V1](explain.md#diễn-giải-linh-hoạt), khóa từ điển nghĩa và ngữ pháp, dựng cặp câu đúng và sai từ C1–D4. Kiểm chữ mới, nguồn, hạn và thu hồi qua bộ giả lập của 001. So V2, pilot mã câu và FLEX_V1 trên cùng căn cứ. Báo riêng kết quả tự động với đánh giá người dùng sau này.

## Trước khi mở thử nghiệm

Thay ý mà giữ trích dẫn, thêm URL, tự đổi hành động, lặp lời khuyên, xóa hồ sơ trong lúc chờ. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M006](../metrics.md#m006), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** Kiểm 21 nhánh phản hồi. MATCH có trích dẫn và 0 lượt mới. VERIFY + MISS trả mẫu khi tắt EXPLAIN. Timeout hoặc sai căn cứ mất lượt. Mất quyền thì từ chối.

## Bổ sung D09

[LLM-01 đến LLM-06](generation-contract.md) · Đọc lại V2 và pilot trước khi thử gói mới. Khóa ca D2 cùng biến thể sai, kiểm đầu vào trước đặt rồi kiểm phản hồi giả lập và các cuộc đua. Chấm riêng tập phát triển và tập độc lập. Không gọi mô hình thật. So hai mốc nhận và chấp nhận, thử đọc lời hợp lệ sau hạn nhận và chặn lời cũ khi PAUSE đến trong lúc kiểm. Áp dụng sau khi chốt [D09](../review-rag-llm-ci.md).
