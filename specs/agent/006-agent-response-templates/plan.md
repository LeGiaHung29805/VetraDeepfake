# 006 · Kế hoạch kiểm chứng

**[Đã thử chọn mã trên ba ứng viên](../../../reports/vee-v1.md#mô-hình-có-giúp-thêm-không)** · Lưu hai phép đo riêng cho vector có sẵn và nhúng trực tiếp. Tiếp theo cần cùng câu và nguồn có quyền, đối chứng hiện lời tại máy với chọn mã, chấm mù cả khi lỗi và khi người dùng phải chờ. Giữ 503, bỏ chọn và quá hạn trong mẫu số. Hai câu mới về cài đặt chưa phân lập được nguyên nhân của K07 cũ.

## So sánh cách trả lời

**Đề xuất cho [006](spec.md#trích-dẫn-với-gemini) và [007](../007-agent-evaluation/plan.md#đối-chứng-gemini)** · Khóa cùng câu hỏi, Rule, nguồn sau lọc, phiên bản và quyền. So ba cách riêng trên bản thử. Bản cục bộ hiển thị hướng dẫn có nguồn. Hai bản Gemini lần lượt trích nguyên văn và chọn mã câu. Không lấy lời đã sinh làm đáp án. Mỗi lần thử độc lập, không gọi tiếp bản thứ hai để bù lỗi bản thứ nhất.

1. Dùng hai câu K07 để xác định lớp lỗi, sau đó kiểm lại toàn bộ 16 VERIFY nhằm phát hiện hồi quy. Tách lỗi nhúng, không có nguồn, lỗi mạng, sai câu, quá hạn và mất quyền. Không tính HTTP 503 là sai nghĩa. Đối với câu đã qua kiểm, chấm đúng việc, thời điểm, phủ định, đủ điều kiện và bước tiếp theo.
2. Đo hai tỷ lệ trên toàn bộ ca có quyền đã đăng ký, gồm cả lỗi và câu không trả được. Tử số thứ nhất là số lượt qua kiểm với nguồn đúng. Tử số thứ hai chỉ giữ các lượt như vậy về trước mốc đã khóa. Cả hai dùng cùng mẫu số. Báo thêm theo từng câu qua tất cả các lần lặp và tỷ lệ thiếu số đo. Không thay đổi mốc khi biết kết quả.
3. Tách thời gian nhúng, sinh, kiểm, tổng phía máy chủ và đến lúc hiển thị. Timeout kết nối của adapter thử là 14 giây. Nếu thử trong phiên sau này, dùng [hạn của 001](../001-agent-orchestration/implementation-review.md) ở cả lúc nhận và trước khi chấp nhận. Mốc sớm hơn giữa giữ + 3 giây và giao + 2,5 giây quyết định. Đến đúng hạn cũng loại. Không tăng hạn để nhận câu muộn.
4. Nếu chỉ đạt trích nguyên văn mà người xem không hiểu bước tiếp theo tốt hơn, giữ lời cục bộ. Kiểm nguồn, bất biến hành động, quyền và ngân sách là điều kiện chặn độc lập với điểm chất lượng.

[Hợp đồng và bằng chứng FLEX_V1](flex-review.md) · FX-T1 khóa căn cứ, FX-T2 kiểm đầu ra, FX-T3 ghép vòng đời với OR-T3 và nghiệm thu OR-T4.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M006](../metrics.md#m006) · [Đọc 29 mẫu](catalog.md)

1. Duyệt lời dẫn, thư viện mệnh đề, giới hạn và thứ tự theo action. Chốt đầu vào templates, routes, explanation và quyền truy cập với người phụ trách.
2. Kiểm phản hồi đầu ra sai nghĩa, mất nguồn, hỏng schema, timeout và mất quyền. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Thử ẩn tên với V2, báo chất lượng bản cục bộ riêng trước khi bật phần sinh. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

Với [FLEX_V1](explain.md#diễn-giải-linh-hoạt), khóa từ điển nghĩa và ngữ pháp, dựng cặp câu đúng và sai từ C1–D4. Kiểm chữ mới, nguồn, hạn và thu hồi qua bộ giả lập của 001. So V2, pilot mã câu và FLEX_V1 trên cùng căn cứ. Báo riêng kết quả tự động với đánh giá người dùng sau này.

## Trước khi mở thử nghiệm

Thay ý mà giữ trích dẫn, thêm URL, tự đổi hành động, lặp lời khuyên, xóa hồ sơ trong lúc chờ. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M006](../metrics.md#m006), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** Kiểm 21 nhánh phản hồi. MATCH có trích dẫn và 0 lượt mới. VERIFY + MISS trả mẫu khi tắt EXPLAIN. Timeout hoặc sai căn cứ mất lượt. Mất quyền thì từ chối.

## Bổ sung D09

[LLM-01 đến LLM-06](generation-contract.md) · Đọc lại V2 và pilot trước khi thử gói mới. Khóa ca D2 cùng biến thể sai, kiểm đầu vào trước đặt rồi kiểm phản hồi giả lập và các cuộc đua. Chấm riêng tập phát triển và tập độc lập. Trong phiên m20 chỉ dùng bộ giả lập. Phép thử Gemini ở trên chạy tách khỏi hồ sơ. So hai mốc nhận và chấp nhận, thử đọc lời hợp lệ sau hạn nhận và chặn lời cũ khi PAUSE đến trong lúc kiểm. [D09 đã được duyệt](../review-rag-llm-ci.md).
