# 005 · Kế hoạch kiểm chứng

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M005](../metrics.md#m005) · [Đọc 40 thẻ](catalog.md)

1. Chốt sổ nguồn, phạm vi, lịch kiểm và quy trình đồng ý. Chốt đầu vào sources, cards, intake, crawl, release và quyền truy cập với người phụ trách.
2. Thử nhập chênh lệch, trùng, bất đồng, chỉ thị độc và rút quyền. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Diễn tập phát hành, đổi bản, xóa cache phụ thuộc và rollback không hồi sinh thẻ. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

## Chạy thử local

Dùng TEST_R8 và m15. Kiểm Q15 và Q11 trên hồ sơ mới, mở danh sách link đối chiếu ở mỗi thẻ, tải lại sau chốt và diễn tập thu hồi trên schema riêng. Kết quả ghi theo [ca nghiệm thu local](sample-integration.md#nghiệm-thu).

## Trước khi mở thử nghiệm phát hành

Nguồn mới, trùng, đổi, từ chối, gián đoạn, thu hồi, nội dung có chỉ thị và phản hồi rút đồng ý. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M005](../metrics.md#m005), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** Kiểm bản nhập thủ công, đồng ý chia sẻ chủ đề, nguồn độc lập và thu hồi trên bản ghim. Mô phỏng K21 trước và sau phát hành. Để tự động hóa thu thập sau thí điểm.

## R8 · Thứ tự và phụ thuộc

Duyệt nguồn và giới hạn địa phương trước, sau đó kiểm ánh xạ mã của 002, điều kiện của 003 và 004, cuối cùng kiểm mẫu 006 trên bản ghim. Chỉ mở thử nghiệm kho thiếu tri thức khi có quy trình xóa. Khi quay lui, giữ danh sách thu hồi mới nhất và ngừng nhận đóng góp.

## Bổ sung D08

[RAG-01 đến RAG-06](retrieval-contract.md) · Khóa bản TEST_R8 và nhãn đối chứng trước khi đổi cách tra. Dùng duyệt toàn bộ làm chuẩn. Sau kiểm quyền và chọn thẻ mới thử dùng lại, rút nguồn giữa hai lần đọc và đối chiếu số đếm. Báo riêng thử nghiệm tìm từ khóa nếu có. Thử trả NO_CARD khi dữ liệu đọc dở và HINT khi hết quyền hỏi. Đối chiếu số lần tra với 005 và số lượt đặt với giao dịch đã ghi của 001. [D08 đã duyệt](../review-rag-llm-ci.md). [Kết quả và lệnh chạy lại](retrieval-contract.md#đối-chứng-local-d08) dùng đúng bộ thẻ giả lập. Giữ riêng phần kiểm nguồn có quyền và tập nhãn độc lập.
