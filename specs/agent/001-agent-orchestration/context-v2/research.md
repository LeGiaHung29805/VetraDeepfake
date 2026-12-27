# Căn cứ cho năm đề nghị về ngữ cảnh Vee

[Phiếu duyệt C01–C05](spec.md) · [Kế hoạch](plan.md) · [Hồ sơ minh họa](quickstart.md)

**Phạm vi đối chiếu ngày 27/12/2026.** Mã và báo cáo Vetra ở `3609f70`, tài liệu học về RAG và một hệ thống hội thoại tham chiếu của chủ dự án. Phần này ghi quyết định thiết kế và cách bác bỏ giả thuyết bằng thử nghiệm. Số đo bên dưới là số đã có của Vetra. Chưa có phép đo mới cho C01–C05.

## Đọc mã trước khi thiết kế

| Phát hiện | Quyết định đề nghị | Phương án đã cân nhắc và lý do |
|---|---|---|
| [Session.project](../../../../backend/app/vee/session.py) chiếu câu trả lời lên căn cứ gốc. [service](../../../../backend/app/vee/service.py) phục hồi base sau lệnh và có đường cập nhật bằng chứng riêng. | C01 dùng phiên hiện có, gắn phiên bản và nguồn vào tập câu trả lời. Dựng ảnh hiện hành để hiểu và tra. | Chép hội thoại vào base dễ làm mất điều đã ghi hoặc đưa nội dung bị rút trở lại. Kho vector theo người dùng vượt nhu cầu của phiên hữu hạn. |
| [Bộ hiểu cục bộ](../../../../backend/app/vee/vietnamese.py) và [002](../../002-agent-data-foundation/spec.md) có ranh giới giữa lời nhập với lựa chọn đã xác nhận. [Q11](../../../../backend/app/vee/context_questions.py) đòi đúng thao tác và loại PARTIAL. | C02 tạo đề xuất trước, đo cách hiểu từ câu và ảnh trong môi trường thử. | Dùng mô hình ghi thẳng hoặc tự chọn mã gần nhất khiến câu giả định và lời người khác có thể thành dữ kiện của chủ. |
| [Session._replace_answer](../../../../backend/app/vee/session.py) hiện bỏ các trả lời cùng việc ở lượt sau một câu chủ động bị sửa, trừ Q07. Mất điều kiện Q11 đã được kiểm khi chiếu. | C03 xác định quan hệ cha theo nghĩa, chỉ loại phần thực sự phụ thuộc. Kiểm lại cả khi kết quả nền tới muộn. | Đếm theo thứ tự lượt quá rộng. Giữ nguyên tất cả lại để sót con mất căn cứ. Cần thử cả lỗi xóa thừa và xóa thiếu. |
| [engine](../../../../backend/app/vee/engine.py) tách signals và guidance_signals. [AUTO_MISS](../../../../backend/app/vee/auto_miss.py) có cổng đặt, nhận và trả. | Kiểm tiến độ, xung đột và nguồn khi đọc phần phụ thuộc. Giữ ưu tiên 003 và giới hạn lượt hiện tại. | Chỉ nghe điểm retrieval hoặc một cờ kỹ thuật riêng lẻ có thể làm sai tình huống đang dùng. |
| Từ đối chiếu hệ thống hội thoại tham chiếu, một lời đính chính có thể được hiểu đúng ở lượt sửa nhưng lời khuyên cũ lại xuất hiện khi hỏi tiếp. | C04 tách nhánh sửa và rút, giữ câu nhắc giống nhau. Chấm cả lời đã xuất và bốn lượt quyết định. | Chỉ chấm dữ kiện cuối hoặc chỉ thử hội thoại một lượt bỏ lọt lỗi phục hồi lời cũ. Không chuyển dữ liệu, ngưỡng hoặc tỷ lệ của sản phẩm khác sang Vee. |
| [005](../../005-agent-knowledge-base/retrieval-contract.md) kiểm điều kiện thẻ, [006](../../006-agent-response-templates/generation-contract.md) kiểm từng vế giải thích. | C05 kiểm căn cứ sau khi đóng gói, thêm ca mà câu trả lời thực sự cần tri thức. | Tìm được đoạn hoặc gắn đúng mã nguồn chưa chứng minh lời diễn đạt đúng. Tắt retrieval để xem nhóm nào thực sự hưởng lợi. |

[Biên bản ngữ cảnh và tri thức](../../../../reports/vee-kb-context.md) đã kiểm K35/K39, ghim bản, rút nguồn, Q07 độc lập và giới hạn câu trên môi trường mẫu. [Bộ ngữ cảnh 007](../../../../reports/vee-007-labeled-context.md) có 33/33 lượt chọn câu hoặc im lặng đúng trên mẫu đã gắn nhãn. Khoảng trống cần lấp là nối các bước này với câu nói tự do, trạng thái có nguồn và lượt nhắc sau sửa. Không dùng các kết quả đó thay nghiệm thu hội thoại.

## Bài học RAG được đưa vào từng phép thử

Số trang dưới đây tính theo trang PDF từ 1, một trang có thể chứa nhiều slide. Dùng kiến thức phương pháp để thiết kế, không nạp tệp bài giảng vào kho sản phẩm.

| Tài liệu VinUni | Phần áp dụng cụ thể | Bằng chứng cần thu sau duyệt |
|---|---|---|
| Phase 1, `AI_THUC_CHIEN_B6.pdf`, tr. 4–6, 10, 12–16, 17–21, 27–29 | Tách dựng chỉ mục khỏi xử lý yêu cầu. Chunk theo nghĩa, lưu quyền và nguồn. So nguyên mục, ý con quay về mục cha, nhãn ngữ cảnh. | Đúng mục cha, số ý mất điều kiện, thời gian dựng lại, số vector và kiểm thu hồi. |
| Phase 1, `AI_THUC_CHIEN_B7.pdf`, tr. 7–10 | Giữ từ khóa tiếng Việt, thử BM25, cosine và RRF. Lọc quyền trước xếp hạng. Kiểm kết quả sau khi bỏ trùng và cắt theo ngân sách. | So R1–R5 trên cùng truy vấn, Hit@3 trước và sau đóng gói, MRR và số lần trả sai ngoài phạm vi. |
| Cùng bài 7, tr. 19–20, 22 | Tách ngữ cảnh phiên khỏi hồ sơ dài hạn. Ghi có chọn lọc, nguồn, thời hạn, xử lý xung đột và không dùng văn bản cũ thay dữ kiện. | So M0–M2, kiểm đúng sau sửa/rút, hết hạn, hai tab và câu lược chủ thể. |
| Phase 1, `AI_THUC_CHIEN_B8.pdf`, tr. 14 | Tách bước có thể khôi phục khỏi thao tác có tác dụng bên ngoài. | Gián đoạn trước và sau khi phát yêu cầu, 0 lần phát lại ngoài kế hoạch. |
| Phase 1, `AI_THUC_CHIEN_B9.pdf`, tr. 11, 20 | Phân nhóm lỗi, kiểm theo loại và hiệu chỉnh phép chấm. | Điểm theo nhóm, lỗi đầu tiên, đúng thành sai, sai thành đúng và đối chứng nhãn người. |
| Phase 2, `Track2_Infra_B6.pdf`, tr. 1–8 | Đo tìm chính xác và chi phí ở quy mô kho nhỏ trước khi chọn chỉ mục xấp xỉ. | Đường cơ sở cosine chính xác, kích thước và P95. Chỉ xét ANN khi có bằng chứng cần. |
| Phase 2, `Track2_Infra_B13.pdf`, tr. 8–9, 19–20 | Ràng buộc phiên với chủ, xác nhận trước thay đổi và giới hạn truy cập lịch sử. | Chặn phát lại sai quyền, kiểm dữ liệu đã rút và lời cũ không lọt qua cache. |

## V1 cho biết gì về embedding và chunking?

Theo [báo cáo V1](../../../../reports/vee-v1.md) và [điều kiện còn mở](../../007-agent-evaluation/spec.md#đánh-giá-hướng-dẫn-v1), 272 + 88 + 90 + 94 + 100 = 644 câu tổng hợp thuộc các đợt khác nhau. Không gộp làm một tỷ lệ chung và không dùng làm tập kín cho đánh giá mới.

| Quan sát đã có | Hệ quả cho thiết kế |
|---|---|
| Trên 106 câu dương, Top 1 của BM25 là 50, dense theo tình huống là 102, dense tách câu là 96 và RRF là 74. Dense và RRF thô đều trả cả 30 câu ngoài phạm vi. | Chọn nguyên tình huống làm mốc. So cùng điều kiện từ chối. RRF cần chứng minh lợi ích trên tiếng Việt nhiều lượt. |
| Hybrid có trọng số trả đúng 103 trong 104 lần có trả, recall 103/106. Trên đợt 90 câu khác, cách tại máy đạt 67/68 dương, bằng Hybrid. | Chưa có cơ sở buộc mọi câu dùng embedding. Đo riêng lợi ích theo kiểu câu, dữ kiện và chi phí. |
| Mở rộng từ 60 lên 70 mục cho kết quả từ 58 lên 69 câu đúng trên 70 câu dương của đợt 94. Bộ 100 câu ngắn có 68/70 dương đúng và 28/30 âm từ chối đúng. | Kiểm thiếu nội dung trước khi đổi model. Chỉ mở rộng sau khi tách thiếu dữ kiện, thiếu nguồn và lỗi xếp hạng. |
| Bước chọn bằng Gemini 3.5 Flash-Lite đúng kịp 14/16 lượt có vector sẵn, 5/8 lượt nhúng trực tiếp. | Không chuyển kết quả sang Gemini 3.6. Đo G1, G2, G3, G4 riêng và công bố cả lỗi, thời gian mạng, token, chi phí. |

## Vì sao cần nhiều nguồn cùng đủ điều kiện?

Trên [bộ giáo dục 44 câu](../../../../reports/vee-gemini.md), Dense đạt Hit@3 trên 38/38 câu dương, nhưng cả 16 câu VERIFY chỉ còn **một** nguồn đủ điều kiện sau lọc. Bộ chọn tại máy có thể trả đúng nguồn đó mà không cần so thứ hạng. Cả sáu câu âm đều INSUFFICIENT. Phép đo này chưa trả lời được trường hợp VERIFY có nhiều ứng viên hợp lệ hoặc chưa có nguồn nào giải đáp trọn câu hỏi. Ở lượt trực tiếp gần nhất chỉ 5/16 câu qua kiểm nguồn và về trước 3 giây. Mẫu số này khác lượt 5/8 của thư viện V1.

Đợt mới giữ riêng hai thước đo. Phép so xếp hạng dùng cùng truy vấn và cùng tập quyền cho mọi bộ tìm. Phép so toàn luồng mới cộng lợi ích từ việc đã nắm được dữ kiện. Phải công bố cả số ứng viên trước/sau lọc và tỷ lệ chỉ còn đúng một lựa chọn. Kiểm thêm [ma trận nguồn](evaluation.md#candidate-matrix) để tránh suy sai nguyên nhân cải thiện.

## Chốt thiết kế thử, chưa chốt kết quả

Dùng đúng [Gemini 3.6 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash), [Gemini Embedding 2](https://ai.google.dev/gemini-api/docs/embeddings) và kiểm [đầu ra có cấu trúc](https://ai.google.dev/gemini-api/docs/structured-output) theo [hợp đồng đề nghị](contracts/rag-gemini.md). Tài liệu xác nhận tên model. Khả năng dùng trên dự án, bản thực tế, hạn mức và phí phải kiểm tại nơi chạy sau duyệt. Phương án cục bộ là mốc đối chiếu. Nếu lợi ích chưa rõ hoặc thiếu quyền, không chuyển sang đường có nhà cung cấp.
