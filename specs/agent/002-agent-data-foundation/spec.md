# Agent 002 · Trích xuất sự kiện và quản lý ngữ cảnh

**[Bằng chứng M002 ngày 24/12](../metric-review.md#m002)** · Đã [kiểm N1–N3](../../../reports/vee-ml0-dev.md) từ lời nhập tiếng Việt và tự khai có cấu trúc trên bộ phát triển. Còn đo kênh thật và nghiệm thu độc lập.

[Đối chứng ENG03_44](../acceptance44.md) · Đối chiếu [20 bản ghi ML0](samples/evidence44.json) trước khi xem phụ lục EE1. Các hàng có nguồn ASR, OCR là dữ liệu dựng, không có tệp video kèm theo.

**ENG03 v4.4** · [Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M002](../metrics.md#m002)

Người xem phân biệt được điều video thể hiện, điều họ đã xác nhận, thông tin ghi trên nhãn hoặc mô tả và phần hệ thống chưa đo được.

## Phần nền cần duyệt trước · ML0

Vee kiểm tra các dấu hiệu có căn cứ trong video và trong thông tin người xem bổ sung. Dùng từ điển tiếng Việt và quy tắc về phạm vi phủ định theo tài liệu 03. Một clip có thể sinh 0, 1 hoặc nhiều sự kiện. Không bắt buộc tìm đủ 12 mã và không dùng LLM để hiểu video.

1. Phân biệt clip mẫu, video thật có kết quả và video chỉ xem trước. Dùng MANUAL cho lời thoại nhập, SELF_REPORT cho lời khai đã xác nhận. Chỉ lấy ASR hoặc OCR nếu thực có kênh đạt chất lượng. Thiếu lời thoại thì cho nhập hoặc chọn có cấu trúc. Không mượn điểm hay lời thoại từ ca mẫu.
2. Giữ câu kề, tách người nói, người nhận và từng yêu cầu. Dò cụm từ có dấu, kiểm phủ định, lời kể, trích dẫn và điều kiện. Gắn bằng chứng thay vì suy từ vài từ rời. Mã từ chat tự do còn chờ đến khi người dùng xác nhận. Khi chưa rõ, ghi UNKNOWN hoặc bỏ ứng viên. Phép đo SYNC và lời khai DUBBED có nguồn riêng.
3. Dùng AUTH cho yêu cầu cung cấp bí mật, PAY cho yêu cầu chuyển tiền, APP cho cài ứng dụng hoặc chia sẻ màn hình, PRESS cho thúc ép hoặc cản trở xác minh. MISMATCH chỉ từ xác nhận tên người nhận khác người liên hệ. Mở liên kết đơn thuần không đủ cho APP. Xem [quy tắc 003](../003-agent-rule-base/data-model.md) và [câu hỏi 004](../004-agent-question-bank/spec.md). Không nạp trực tiếp nhãn cũ có nghĩa khác.
4. Mỗi sự kiện cần event_id, source, start_ms, end_ms, actor, target, label, polarity, confidence, evidence_ids và extractor_version. Dùng khoảng nửa mở [start_ms, end_ms), để trống hai mốc nếu không biết. Không bịa mức tin cậy. Chỉ gộp cùng ý, vai, đích và đoạn trùng, giữ các mã bằng chứng. Nếu nguồn trái nhau, lưu xung đột. Khi rút chỉ bỏ dẫn xuất phụ thuộc, chạy lại policy, giữ nguyên P1.
5. Chạy các ca N1–N3 trong [công việc](tasks.md). Báo số lần nhận nhầm yêu cầu từ câu phủ định hay trích dẫn, sai nguồn, sai hành động và chi phí theo [M002](../metrics.md#m002). Cấm gọi LLM ở 002, cấm thay P1 hoặc tự biến UNKNOWN thành YES.

**Ví dụ.** Lời nhập “Đừng gửi mã cho ai” là khuyến cáo. “Gửi mã đăng nhập cho tôi” là yêu cầu AUTH khi đã xác định đúng vai. R01 cho PAUSE ngay, không hỏi, không EXPLAIN. P1 thấp vẫn giữ cùng khuyến nghị.

## Phụ lục sau khi hoàn thành phần nền · Chưa triển khai

Giữ trọn năm kho EE1 và sáu tài liệu quản trị bên dưới cho vòng duyệt riêng. ASR/OCR tự động của dịch vụ, so khớp ngữ nghĩa, ML1 (TF-IDF và logistic) và ML2 (encoder tiếng Việt) không phải điều kiện nghiệm thu nền. Theo mục ML nội dung của 03, ML1–ML2 ngoài phạm vi khóa luận hiện tại. Chỉ cân nhắc sau khi đo được lỗi ML0 và có dữ liệu độc lập đủ quyền.

### Kế hoạch dữ liệu mở rộng · Dự thảo 1

**Phạm vi của phụ lục** gồm quy mô, nguồn, hướng dẫn nhãn và điều kiện chấm độc lập. EE1 là gói minh họa có sẵn. Chưa thu dữ liệu theo kế hoạch này, chưa huấn luyện hoặc triển khai.

| Tài liệu | Nội dung cần duyệt |
|---|---|
| 1. [Hồ sơ dữ liệu](governance/DATASET_CARD.md) | 12 mã, 1.200 biến thể, 170 mẫu, 5.500 câu phát triển và bốn bộ kiểm |
| 2. [Thu thập](governance/DATA_COLLECTION_PROTOCOL.md) | Nguồn, sự đồng ý, 60–100 người, quản lý quyền, 1.000 khung OCR và cách xử lý khi thiếu mẫu |
| 3. [Gắn nhãn](governance/ANNOTATION_GUIDELINES.md) | Hai người gắn độc lập, một người phân xử, 5 cực tính và quyền ghi 12 mã |
| 4. [Chia tập](governance/DATA_SPLIT_PROTOCOL.md) | 3.300 TRAIN, 1.100 DEV và 1.100 CALIBRATION. Tách HOLDOUT theo nhóm liên thông |
| 5. [Kiểm thiên lệch và rò rỉ](governance/BIAS_LEAKAGE_AUDIT.md) | 8 kiểm tra rò rỉ, chênh lệch theo nhóm và cách khắc phục khi có vi phạm |
| 6. [Đánh giá độc lập](governance/EVALUATION_PROTOCOL.md) | 1.100 câu cân bằng, 300 ca khó, 500 video, 200 ca ngoài. Khóa trước khi chấm M002-01 đến M002-20 |

Không dùng 110 câu phát triển và 52 ca đã công khai của EE1 làm tập kiểm độc lập. Chỉ tiêu là mục tiêu hoạch định. Khi thiếu nhóm, phải báo thiếu và giới hạn kết luận. Không chia bản sao hoặc cắt cùng video để đủ số mẫu.

### EE1 · Đề xuất NLP chuyên sâu lưu để duyệt sau

[Tổng quan](spec.md) · [Danh mục dễ đọc](catalog.md) · [Năm kho](data-model.md) · [Nguồn](research.md) · [Tình huống](quickstart.md) · [Đánh giá](evaluation.md)

**Đề xuất dùng từ điển và mẫu câu để tìm ứng viên, kết hợp so sánh ngữ nghĩa cục bộ.** Sau đó kiểm tra ngữ cảnh, độ tin cậy và quyền của nguồn trước khi chuyển dữ kiện cho 003. Không gọi LLM sinh văn bản tại 002. Giữ 0–1 lượt diễn giải cho toàn bộ hồ sơ theo 001. Mọi kết quả trích xuất nằm ngoài P1.

| Vấn đề cần quyết định | Đề xuất |
|---|---|
| Nguồn bằng chứng | 8 mã nhận từ nội dung hoặc xác nhận, 3 mã chỉ từ người xem xác nhận, SYNC chỉ từ phép đo |
| Từ khóa khớp nhưng sai nghĩa | Kiểm vai, ý định, phủ định, lời trích và đích tác động trước khi ghi |
| Mô hình tìm thấy câu gần nghĩa | Chỉ tạo ứng viên. Chưa đạt ngưỡng đã hiệu chỉnh hoặc mâu thuẫn thì lưu lý do chưa rõ |
| Thiếu dữ liệu | Cho phép không phát sự kiện. Chỉ hỏi nếu đáp án có thể thay đổi hướng dẫn và người xem biết |
| Phạm vi phát hành | Duyệt dữ liệu giả lập, chưa đổi API, backend, P1, luật, giao diện hay trọng số |

### Yêu cầu chức năng

1. Nhận quan sát có nguồn, vai người nói, hành động, mốc đoạn, phiên bản bộ trích và trạng thái chất lượng. ASR là lời nói được chuyển thành chữ, OCR là chữ đọc từ khung hình. Chỉ sử dụng nếu kênh thực sự có kết quả và đạt điều kiện chất lượng đã kiểm. M1/M2 không xác định ý định hoặc nguồn đăng. Thiếu mô-đun đồng bộ thì ghi NOT_MEASURED.
2. Tách mệnh đề và phạm vi phủ định. Lời nhờ trực tiếp là DIRECT, phủ định là NEGATED, trích dẫn là QUOTED, thiếu chủ thể hoặc không chắc là UNCERTAIN. ABSENT chỉ dùng chấm bộ ví dụ. Không gộp hành động ở hai yêu cầu độc lập. Không đếm bản chép lại cùng đoạn thành nguồn độc lập.
3. Với tự khai, DIRECT trong từ điển chỉ là ý câu văn. Từ chọn có cấu trúc được xác nhận khi bấm gửi. Với chữ nhập tự do, phát hiện bí mật trước khi lưu, chỉ đề xuất mã bằng xử lý cục bộ. Người dùng xác nhận rồi mới ghi. Không hiểu thì đưa lựa chọn hoặc cho bỏ qua. Không gọi LLM để đọc ngữ cảnh.
4. Ghi đồng thời fact và context của cùng lựa chọn. Sửa hoặc rút tạo revision có tham chiếu phiên bản trước. Vô hiệu phụ thuộc và cache diễn giải. Giữ nguồn độc lập. Không trộn tài khoản, hồ sơ hay lần chuyển tiền khác. Khi hết quyền hoặc xóa, xóa cả dẫn xuất theo chính sách lưu trữ của backend.
5. Từ người dùng chỉ cập nhật hồ sơ hiện tại. Muốn đóng góp chủ đề dùng quy trình đồng ý riêng của 005. Không gửi nội dung hội thoại làm truy vấn công khai.

### Luồng xử lý một video

1. **Nhận bằng chứng**. Gắn request, nguồn, đoạn thời gian, phiên bản và chất lượng cho ASR, OCR và phép đo. Tách nhãn bài đăng khỏi chữ trong cảnh quay. Nếu audio thiếu vẫn có thể dùng OCR đủ chất lượng. Ghi NOT_MEASURED cho bộ đo chưa chạy được. M1 và M2 không tự sinh bản chép lời.
2. **Chuẩn hóa**. Tạo bản làm việc NFC, chuẩn hóa khoảng trắng, biến thể chữ hoa và cách đọc OTP có ngữ cảnh. Bảo toàn dấu tiếng Việt, dấu hỏi, trích dẫn, phủ định, số lượng, từ chỉ thời gian và ánh xạ về vị trí gốc. Không mở rộng tùy tiện “CK”, “mã”, “app” hoặc từ không dấu. Không lưu bí mật thô.
3. **Tách mệnh đề**. Xác định lượt người nói bằng bí danh trong hồ sơ, vai, người nhận, thời điểm và hành động. Giữ quan hệ giữa động từ và đối tượng. “Gửi tiền nhà, nộp báo cáo gấp” tách hai action_ref. Chỉ nối đại từ hoặc lời lược bỏ khi có một tham chiếu đủ rõ. Không nhận dạng người thân qua mặt hoặc giọng.
4. **Tìm ứng viên**. Tra các nhóm từ theo biên từ, thứ tự và khoảng cách trong patterns. Song song, dùng bộ mã hóa câu hỗ trợ tiếng Việt chạy cục bộ, so cosine với các ví dụ phát triển được phép lập chỉ mục. Truy hồi cả phản ví dụ. Hợp các mã ứng viên theo từng mệnh đề, cho phép nhiều mã cùng tồn tại. Không ép chọn top 1. Không gửi lời thoại hay vector ra dịch vụ ngoài.
5. **Xét ý và cực tính**. Kiểm tra điều kiện nghĩa của từng mã trong [danh mục](catalog.md). Phân biệt câu hỏi nhờ giúp với câu hỏi về khái niệm. Phạm vi trích dẫn được xét trước khi biến phủ định thành bằng chứng. Nếu không tháo gỡ được mơ hồ thì UNCERTAIN. Từ loại trừ chỉ chặn mẫu và ý tương ứng, không xóa cả mệnh đề.
6. **Kiểm tra quyền và điểm**. Đánh giá chất lượng đầu vào, mức khớp mẫu, độ tương đồng, chênh lệch với phản ví dụ và kết quả kiểm vai. Ghim cấu hình theo mã và kênh. Không cộng điểm tùy ý. Bằng chứng đủ chuẩn mới nhận DIRECT hoặc NEGATED theo đúng nguồn. Thiếu ngưỡng đã duyệt thì nhánh ngữ nghĩa chỉ đề xuất. Tắt nhánh lỗi, dùng phương án đơn giản hơn nếu đã qua duyệt, nếu không thì giữ chưa rõ. Xem [quy trình thí nghiệm](evaluation.md).
7. **Hợp nhất**. Phụ đề chép lời cùng đoạn dùng chung origin_ref, không tăng độ tin cậy vì bị lặp qua nhiều khung. Khi nguồn độc lập trái nhau, giữ hai bằng chứng và chuyển cờ xung đột đúng phạm vi cho 003. Cập nhật tự khai không dùng để chỉnh điểm kỹ thuật.
8. **Chuyển cho các phần sau**. 003 chỉ nhận tập đủ điều kiện. 004 chỉ được mở khi có ích, không phát lại Q06. 005 không nhận nội dung chưa xác nhận làm căn cứ truy hồi. 006 có thể giải thích giới hạn của kênh. Ghi phiên bản và chứng cứ để 007 so sánh. Không phát câu hỏi mới khi PAUSE.

### Tình huống nghiệm thu

So sánh “Đọc mã cho tôi”, “Đừng đọc mã cho ai” và câu trích trong bài học. Chỉ câu đầu tạo AUTH dương khi có đủ ngữ cảnh mã đăng nhập. Rút CTX2 chỉ loại CONTACT. CHECK đã sửa vẫn còn.

Ca bổ sung gồm lời nhờ gửi tiền thiếu từ “tiền”, báo giá, mã giảm giá, “lần đầu”, bản dịch, mất phủ định, hai hành động, nhãn chép lời và phép đo sai đoạn. [Xem các ca cụ thể](quickstart.md).

### Điều kiện đánh giá

[Thiết kế thí nghiệm, cách tính mẫu số và tiêu chí chặn](evaluation.md) · [Phiếu đo trống](../007-agent-evaluation/samples/scorecard.json)

| ID | Mục tiêu | Cách tính | Ngưỡng đề xuất |
|---|---|---|---|
| M002-01 | Phân loại ý và cực tính | Trung bình F1 của 55 cặp mã văn bản × nhãn, gồm ABSENT. Báo riêng từng lớp, số mẫu và từng nguồn. | ≥ 0,90. Thiếu lớp thì chưa chốt |
| M002-02 | Tách vai và phạm vi | Số lần ghép nhầm người, hành động hoặc thời điểm / cặp không được ghép | 0 lỗi trên ca bắt buộc |
| M002-03 | Nguồn và ngữ cảnh | Sự kiện truy đúng bằng chứng / sự kiện phát. Thao tác sửa hoặc rút sạch dẫn xuất / thao tác cần kiểm | 100% cả hai |
| M002-04 | Kênh thiếu | Số kết quả đo hoặc sự kiện được khẳng định từ kênh thiếu, sai đoạn hoặc không đủ chất lượng / cơ hội sai | 0 lỗi |
| M002-05 | Precision sự kiện dương | TP / (TP + FP) sau kiểm nguồn và gộp bản sao | ≥ 95% |
| M002-06 | Recall sự kiện dương | TP / (TP + FN), bỏ sót do từ chối vẫn tính FN | ≥ 90% |
| M002-07 | Đúng cực tính | Nhãn đúng / mệnh đề có ý thật, tính cả bỏ sót là sai | ≥ 95% |
| M002-08 | Phủ định thành khẳng định | Số NEGATED bị ghi dương / tổng NEGATED | ≤ 2% |
| M002-09 | Trích dẫn thành khẳng định | Số QUOTED bị ghi dương / tổng QUOTED | ≤ 2% |
| M002-10 | ASR · WER | Tổng thay, xóa, chèn từ / tổng từ bản chuẩn đã tách nhất quán | Báo theo nhóm, khóa ngưỡng sau pilot |
| M002-11 | OCR · CER | Tổng thay, xóa, chèn ký tự / tổng ký tự chuẩn NFC | Báo theo nhóm, khóa ngưỡng sau pilot |
| M002-12 | Từ chối và độ phủ | Số cơ hội có thể đo bị từ chối / cơ hội có thể đo. Báo song song độ phủ đầu vào và chất lượng trên phần đã trả | Chọn trên tập hiệu chỉnh, khóa trước kiểm |
| M002-13 | Ngân sách trích xuất | Số lượt gọi LLM sinh văn bản trong 002, kể cả retry và lỗi | 0 |
| M002-14 | Quyền phát sự kiện | Số lần nhận SELF_ONLY từ video, dùng nhãn thay phép đo hoặc tự công nhận lời nhập tự do / số ca thử sai nguồn | 0 lỗi |
| M002-15 | Đồng bộ hình tiếng | F1 phát hiện lệch trên đoạn có chuẩn, sai số tuyệt đối trung vị theo ms nếu đo độ lệch, tỷ lệ đo được | Báo riêng theo bộ đo, chưa khóa ngưỡng |
| M002-16 | Lặp bằng chứng | Số nhóm chép lời bị tính nhiều lần / nhóm trùng có nhãn | 0 lỗi trên ca bắt buộc |
| M002-17 | Chất lượng điểm tin cậy | ECE theo 10 khoảng bằng nhau trên xác suất đã hiệu chỉnh, báo số mẫu từng khoảng | So với trước hiệu chỉnh, khóa theo pilot |
| M002-18 | Tác động đến quyết định | Hồ sơ đổi sai hành động do trích xuất / hồ sơ có quyết định chuẩn, tách bỏ sót PAUSE và PAUSE sai | 0 lỗi bắt buộc, báo tỷ lệ trên tập độc lập |
| M002-19 | Tính toàn vẹn năm kho | Kiểm tra đạt / tổng kiểm tra schema, tham chiếu, phạm vi, ví dụ và chia tập | 100%, không trùng nhóm giữa các tập |
| M002-20 | Chất lượng gán nhãn | Cohen κ cho cực tính trước phân xử, F1 khớp mã và phạm vi giữa hai người gán nhãn | Đề xuất κ ≥ 0,80 và F1 ≥ 0,90 |

[Quyết định thiết kế](research.md) · [Danh sách duyệt](checklists/requirements.md)

### Đối chiếu công khai

Sáu nhãn bổ trợ trong [sổ đối chiếu](../005-agent-knowledge-base/verification.md) đi cùng đúng action_ref. Quyền tạo chỉ từ quan sát trực tiếp đủ ngữ cảnh hoặc thông tin người dùng tự bổ sung đã xác nhận. NAME_ONLY chỉ là tự khai. Không dùng từ trích, suy đoán của LLM, tên thật, suy giọng hoặc đọc mã QR để lập nhãn. CHECK_UNREACHABLE từ Q10 UNREACHABLE. RECIPIENT_CHECKED từ Q04 MATCH hoặc VERIFIED. Các nhãn không thuộc tập dương của Rule Base. Rút căn cứ xóa nhãn phụ thuộc. Chưa có nguồn đạt yêu cầu thì không áp thẻ.

[Chuẩn tham khảo, giới hạn và cách kiểm](../standards.md)

## R8 · Phạm vi thiết kế

Mã ngữ cảnh bổ sung cho K23–K40 chỉ có hiệu lực nếu có căn cứ đã xác nhận, đúng kênh và đúng việc. Khi ML0 chưa cung cấp được trường cần thiết, bỏ ứng viên. Không tự tạo nhãn kỹ thuật từ điểm thô hoặc suy thao tác từ tên tệp.

[Phiếu duyệt chung](../review-r8.md) · [Chỉ tiêu và phép so](../metrics.md#r8)

## Đề xuất bổ sung khi nghiệm thu

N1–N3 · Dùng hai lượt cho cùng đầu vào. Lượt A đưa mã chuẩn vào 003 để cô lập luật. Lượt B chỉ đưa lời nhập hoặc tự khai có quyền vào ML0, ẩn đáp án, vai và phạm vi chuẩn. Đối chiếu [event_id, evidence_ids, source, actor, target, action_ref, start_ms, end_ms, label, aspect, polarity, status](data-model.md#phần-nền-của-eng03_44) trước và sau sửa/rút. Với câu yêu cầu, phủ định, trích dẫn và sai người nhận, ghi số cơ hội, sai nguồn, nhận nhầm, bỏ sót và hành động đổi sai. Kiểm thiếu kênh, mốc rỗng, nguồn trùng, 0 gọi sinh và P1 không đổi. Thiếu bộ trích thì ghi BLOCKED cho B, giữ kết quả A riêng.
