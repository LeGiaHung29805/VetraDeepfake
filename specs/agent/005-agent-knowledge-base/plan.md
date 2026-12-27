# 005 · Kế hoạch kiểm chứng

**[Thực nghiệm 1.0–1.2](../../../reports/vee-v1.md#thuật-toán-và-mẫu-số)** · Giữ bộ truy hồi tại máy cho câu tự nhập. Dùng [phép so cùng kho](../../../scripts/vee_v1/audit.py) để kiểm thay đổi thuật toán, [phép so hai kho](../../../scripts/vee_v1/coverage.py) để đo thêm nội dung. Các nhóm K04, K05 không được dùng làm nhãn đối chiếu. Lượt tiếp theo cần giữ riêng cả họ tình huống giữa các tập và kiểm hai ý bắt buộc, nhất là khi một nguồn bị rút.

## So sánh bộ tìm nguồn

**Đề xuất cho [005](spec.md#truy-hồi-tiếng-việt) và [007](../007-agent-evaluation/plan.md#đối-chứng-gemini)** · Tái chấm `edu-vi-v1` bằng `python -B -m scripts.vee_rag score` trên chỉ mục đã ghim. Báo riêng mọi thay đổi hash, nguồn bị rút và số câu không thể chấm. Không sao chép nhãn để tạo tập nguồn hợp lệ.

1. **Cùng đầu vào.** Giữ riêng phép so BM25, Dense và RRF chỉ đọc văn bản. Với dữ kiện cấu trúc, so bộ chọn nguyên trạng với chính bộ chọn kết hợp lần lượt từng cách xếp hạng. Dùng cùng ảnh chụp dữ kiện, quyền và tài liệu. Giữ cách lấy giao sau top 3 làm mốc. Thử lọc trước xếp hạng trên cùng mã câu để tìm ca mất nguồn do cắt sớm. Không gửi tài liệu bị cấm để làm phép so.
2. **Khóa trước khi chấm.** Người gắn nhãn xác định nguồn đúng, nguồn bắt buộc và trường hợp phải từ chối độc lập với luật chọn. Giữ các câu cùng họ, câu diễn đạt lại, có hoặc thiếu dấu và biến thể thời điểm trong cùng một tập. Chỉ chỉnh tham số hoặc ngưỡng từ chối trên tập phát triển. Nếu chưa có cơ chế từ chối, ghi rõ số lần vẫn trả ứng viên.
3. **Quyết định.** Với từng nhóm, báo Hit@1/3, Recall@3, MRR, nDCG@3, tìm đủ nguồn bắt buộc, trả sai khi cần từ chối và mất nguồn đúng sau lọc. Báo riêng P50/P95 xếp hạng cục bộ, nhúng truy vấn, dựng chỉ mục và chi phí. Nếu cách mới không tăng số ca đủ nguồn đúng trên tập độc lập hoặc gây lỗi quyền, giữ bộ chọn cũ. Chỉ chọn RRF khi số liệu chứng minh lợi ích so với từng nhánh thành phần.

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
