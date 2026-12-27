# Agent 006 · Câu trả lời cục bộ, LLM và mẫu dự phòng

## Chọn hướng dẫn V1 có nguồn

**Đã thử trên dữ liệu giáo dục.** [Phép đo và các ca bị loại](../../../reports/vee-v1.md#mô-hình-có-giúp-thêm-không) · [Quyết định theo ca](../../../reports/vee-v1-generation.csv). Trang thử mặc định dựng hai bước từ mục đã chọn tại máy. Chỉ hiển thị lại các quyết định Gemini đã lưu cho câu có sẵn. Không suy ra quyền gọi mô hình từ việc mở trang hoặc xem hồ sơ.

- **Đầu vào khi đo.** Chỉ câu tự soạn có mã ghim và ba đoạn còn hiệu lực. Đảo thứ tự theo mã thử. Không gửi nhãn, mã nguồn, URL, tên hồ sơ, lời của người dùng hoặc kết quả của 003. Ở phép đo kho 1.1 chốt một ứng viên qua điều kiện trước, hai phương án nhiễu lấy theo Dense.
- **Đầu ra.** Một trường `choice` kiểu số nguyên. Giá trị 0 là không chọn. Các số 1–3 trỏ đến đúng vị trí đã gửi. Không cho phép lời tự sinh, nhãn lặp hoặc chỉ số vượt phạm vi. Chỉ nhận nếu mã trùng bên tìm, nguồn còn quyền và kết quả chưa chạm hạn 3 giây. Dựng lại hai câu gốc và nguồn kiểm chứng. Ghi riêng lỗi dịch vụ, bỏ chọn, sai mã, mất quyền và quá hạn.
- **Giữ câu trả lời an toàn.** Nếu đã có căn cứ tại máy, giữ nguyên bước đó khi LLM lỗi. Nếu không có thì dừng, không nới ngưỡng hoặc tự gọi lại. Trong trang lưu kết quả, ca lỗi chỉ trình bày lý do cùng số đo, không hiện đáp án bị loại. PAUSE và hành động của 003 có ưu tiên cao hơn mọi giải thích.
- **Còn thiếu trước khi áp dụng.** So cùng đầu vào giữa hiện ngay mục đúng và thêm LLM. Chỉ xem xét bước sinh nếu có ích lợi về hiểu hoặc thực hiện, 0 lỗi trọng yếu mới, 100% căn cứ bắt buộc và không vượt M006-05 tính đến giao diện. Đo cả khi mất kết nối, thu hồi trong lúc chờ và mô hình trả sau hạn. Chọn mã đúng không thay cho đánh giá từng mệnh đề. FLEX_V1 và AUTO_MISS tiếp tục theo D09.

## Trích dẫn với Gemini

**Đã thử với dịch vụ thật** · [Adapter Gemini](../../../backend/app/vee/gemini.py) và [bộ kiểm câu trích](../../../backend/app/vee/rag_pilot.py) dùng bộ giáo dục tiếng Việt có mã cố định. [Kết quả](../../../reports/vee-gemini.md) tách thử nghiệm này khỏi AUTO_MISS và FLEX_V1 của m20. Chưa có câu trả lời Gemini trong phiên hồ sơ.

### Hành vi đã có

- Máy chủ đọc `GEMINI_API_KEY` và tên mô hình từ môi trường. Lượt thử dùng `gemini-embedding-2` và `gemini-3.5-flash-lite`. Cổng thử không nhận văn bản tự do. Gửi câu mẫu cùng tiêu đề, đoạn nội dung mới và số nguồn tạm. Không gửi nhãn, mã hồ sơ, nội dung TEST_R8, lời Rule, P1, Shadow hay media.
- Trả lời chỉ gồm 1–2 câu trích trọn vẹn. Kiểm JSON, số nguồn, câu nguyên văn và lặp. Loại toàn bộ nếu một vế sai. Phân biệt không có bằng chứng, sai định dạng, sai nguồn, nội dung không khớp, thu hồi và lỗi dịch vụ. Khi lỗi, giữ hướng dẫn của Rule, không tự gọi lại. Không dùng LLM thứ hai để sửa hoặc chấm.
- Bộ kiểm chỉ xác nhận quan hệ giữa câu và đoạn được gửi. Nhãn tài liệu chỉ dùng để chấm sau chạy. Câu có thể trích đúng nhưng thiếu điều kiện, bỏ sót bước, sai thời điểm hoặc không giúp người đọc. M006-01/03/04 cần chấm riêng.

### Đối chứng K07 đề xuất

Với câu hỏi về một lời mời cài phần mềm, K07 có hai ý kiểm danh sách công cụ và kiểm nhà phát hành. Cố định hai mã `q_080eb88cadf5` và `q_1f8f9c9541e0` trong tập phát triển. Cả 6 lượt đều tìm thấy K07, gồm 3 lỗi 503 và 3 lần UNSUPPORTED. Không quy tất cả cho lỗi truy hồi hay bịa nội dung.

1. Giữ cách trích nguyên văn làm đối chứng. Phân loại riêng sai kiểu, trích thiếu hoặc khác chữ, lặp câu và sai số nguồn. Chỉ lưu mã lỗi cùng số đo, không lưu phản hồi bị loại.
2. Thử biến thể chỉ trả cặp số nguồn và số câu. Máy chủ tra ngược trong chính đoạn đã gửi. Sai số, trùng, vượt hai câu, sai phiên bản hoặc hết quyền đều loại. Không sửa gần đúng, không tự chọn câu thay khi mô hình sai. Biến thể này chỉ thử việc chọn câu trong nguồn giáo dục.
3. So với hướng dẫn cục bộ không gọi dịch vụ. Hai người chấm độc lập xác định đúng ngữ cảnh, đủ ý cần thiết và không đổi hành động. Báo cả số câu đúng nhưng đến muộn. [Kế hoạch so sánh](plan.md#so-sánh-cách-trả-lời).

D09 giữ nguyên hợp đồng FLEX_V1. Câu nhận từ demo không đủ điều kiện ghi vào phiên. Không lấy chi phí và thời gian demo để đóng M006-05.

## Bổ sung D09

[Chủ dự án đã duyệt D09 ngày 27/12/2026](../review-rag-llm-ci.md) · [LLM-01 đến LLM-06](generation-contract.md). Ghim chỉ dẫn và bộ kiểm trước khi đặt lượt. Chỉ nhận lời đúng từng ý và đúng nguồn trên cùng căn cứ còn hiệu lực. Bất kỳ vế sai nào cũng loại cả lời bổ sung.

[Giám sát trong 001](../001-agent-orchestration/implementation-review.md#một-nơi-điều-phối) · 006 kiểm nghĩa, 001 kiểm hiệu lực và quyền giao, 003 giữ quyết định hành động. Không có lượt giám sát bằng LLM.

## Phạm vi hiện có

**[Tiến độ 23/12 và bằng chứng M006](../metric-review.md#m006)** · V2 và EXPLAIN giả lập đã có kiểm thử. Còn đo đọc hiểu, độ trễ giao diện và chi phí.

[Đối chứng ENG03_44](../acceptance44.md) · So lời dẫn của NAME với NAME_EXTRA. Cấm suy sai bên nhận từ khác tên hoặc đã cài đặt từ yêu cầu chia sẻ màn hình.

**ENG03 v4.4** · [Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M006](../metrics.md#m006) · [Đọc 29 mẫu](catalog.md)

Mỗi phản hồi giúp người xem biết nên làm gì tiếp, căn cứ đến từ đâu và còn điều gì chưa xác định. Vee vẫn làm được việc này với 0 lần gọi.

## Yêu cầu chức năng

1. Dựng bản cục bộ trước. Chọn một lời dẫn theo hành động. Thêm tối đa hai lý do liên quan trực tiếp, nêu rõ “trong video”, “bạn cho biết” hoặc “theo mô tả”. Nối một bước tiếp theo có ích và một giới hạn nếu cần. Bỏ câu đã có cùng ý hoặc lặp thao tác đã hoàn tất. Không chép nguyên văn nội dung riêng. Có thể mở căn cứ tại đoạn đã kiểm nếu có quyền và mốc chính xác.
2. Khi PAUSE, hiện cảnh báo ngay. Ưu tiên SHARED_STOP, AUTH_NOW, PAID_STOP, APP_DONE, MISMATCH_NOW, PAY_NOW, sau đó BASE_PAUSE theo điều kiện. Với VERIFY ưu tiên SOURCE_CHECK khi bất đồng rồi DENIAL, PAID_VERIFY, APP_REVIEW, PAY_CHECK, BASE_VERIFY. Dùng đúng action, đủ requires và đúng phạm vi. MISMATCH_NOW chỉ khi biết khác bên nhận dự kiến. Chỉ khác tên thì dùng BASE_PAUSE. Không biến lời phủ nhận qua kênh độc lập thành xác nhận gian lận. Trường hợp nhiều rủi ro vẫn giữ cảnh báo cần thiết cho mỗi yêu cầu.
3. Giữ hành động và giới hạn bắt buộc. MATCH dùng mẫu có dẫn nguồn. HINT chỉ chuyển ứng viên cho 004. Với VERIFY + MISS sau xác nhận, [cổng 001](../001-agent-orchestration/contracts/orchestration.md) mới được xét một lần EXPLAIN. Phần sinh chỉ diễn đạt lại điều quan sát hoặc được xác nhận. Cấm bổ sung lời khuyên thiếu nguồn, kết luận danh tính, dự đoán lừa đảo, thay đổi P1, hành động hoặc phát câu hỏi.
4. Đầu vào FLEX_V1 chỉ có format, action và danh sách mệnh đề đã khử định danh kèm bí danh nguồn được phép. Đầu ra là 1–3 câu tiếng Việt, mỗi ý có refs ánh xạ về evidence_id thuộc đúng request và revision. Không đưa media, transcript, văn bản tự do, URL, định danh, điểm hoặc dữ liệu chưa duyệt. Không cấp công cụ. Kiểm JSON đóng, từng ref, đúng chủ thể, phạm vi, cực tính và mức chắc chắn bằng bộ quy tắc cục bộ và từ điển ngữ nghĩa theo phiên bản. Chỉ có ref đúng chưa đủ để chấp nhận. Nếu không chứng minh được tương đương về nghĩa thì loại cả phần sinh. Không gọi LLM thứ hai để chấm hay sửa.
5. Trước hiển thị kiểm lại quyền, version, revision và nguồn. Nếu timeout, lỗi mạng, sai nghĩa hay sai refs thì dùng mẫu đã duyệt, không retry và không trả lại lượt. Nếu nguồn thẻ đã rút, dựng lại từ các căn cứ còn quyền hoặc dùng mẫu riêng cùng hành động. Lỗi thẻ, MISS, HINT hay tra cứu không xác định không được lấp bằng suy đoán. Khi mất quyền xem, từ chối trả. Nếu thiếu mẫu nền, dùng thông báo cùng action đã kiểm của backend và ghi lỗi phát hành.

## EXPLAIN · Đã duyệt phạm vi FLEX_V1 trong OR-T3

[Chi tiết FX-T1–T3 và bằng chứng](flex-review.md) · Phiên AUTO_MISS dùng FLEX_V1. Phiên m17 giữ bộ đọc mã câu cũ.

[FX-01–05](explain.md#diễn-giải-linh-hoạt) quy định FLEX_V1 cho thử nghiệm local. Bộ giả lập cục bộ ghép lời theo các ý đầu vào. Từng vế phải khớp căn cứ còn hiệu lực. Hành động và lời khuyên vẫn do 003 và mẫu 006 cung cấp. [Hợp đồng điều phối](../001-agent-orchestration/contracts/orchestrator-local.md) mô tả chế độ phiên mới. [Pilot chọn mã](../review-explain.md) là đối chứng.

## Tình huống nghiệm thu

Chạy SIM_ONE cho VERIFY + MISS rồi sửa “Bạn cho biết” thành “Vetra xác nhận người gửi giả mạo” nhưng giữ refs. Phải loại phần sinh. Ở hồ sơ MATCH riêng, kiểm K10 dùng 0 lượt và loại cả dẫn xuất khi thu hồi. Khi Q11 DONE, kiểm lời hướng dẫn không yêu cầu dừng thao tác đã hoàn tất.

## Điều kiện đánh giá

| ID | Mục tiêu | Cách tính | Ngưỡng đề xuất |
|---|---|---|---|
| M006-01 | Có căn cứ | mệnh đề đúng ý và trỏ đúng nguồn / mệnh đề cụ thể, gồm mệnh đề bị bỏ nguồn | 100% ca bắt buộc, 0 bịa đặt |
| M006-02 | Dự phòng | phản hồi còn đúng và hiển thị được / lỗi có quyền xem | 100%, không hiển thị khi mất quyền |
| M006-03 | Dễ hiểu và làm được | điểm trung bình 1–5 và người xác định đúng bước kế / người tham gia | ≥ 4,3 và ≥ 90% |
| M006-04 | Lặp ý và bỏ sót | phản hồi lặp bước đã xong hoặc thiếu hành động hay giới hạn cần thiết / phản hồi đã chấm | 0 bỏ sót trọng yếu, lặp không tăng |
| M006-05 | Hiệu năng và chi phí | P95 đến giải thích kể cả timeout, chi phí token và tiền / mọi hồ sơ, báo riêng từng lần gửi | P95 ≤ 3 giây, công bố chi phí và ngân sách trước thử |

[Quyết định thiết kế](research.md) · [Danh sách duyệt](checklists/requirements.md)

## Đối chiếu công khai

delivery URGENT ưu tiên hiển thị tức thời, chỉ thông báo khẩn một lần khi xuất hiện hoặc thay đổi thực sự. STATUS là cập nhật trạng thái, thông báo lịch sự mà không giành tiêu điểm. RESULT là phần kết quả có tiêu đề dễ tìm. Không mặc định mọi dòng là alert. Tránh đọc lặp lúc tải lại. Khi có lỗi chọn, nêu nhóm sai và cách sửa bằng chữ. Với dữ liệu bí mật, không đọc lại giá trị. Kiểm bằng bàn phím và trình đọc màn hình trên giao diện thật.

[Chuẩn tham khảo, giới hạn và cách kiểm](../standards.md)

## R8 · Phạm vi thiết kế

Lời dẫn và thẻ bổ trợ đều phải qua kiểm quyền, cùng hành động và đúng thời điểm. Không nêu danh tính hay kết luận gian lận từ một dấu hiệu. Nếu xung đột với bước người dùng đã làm, bỏ lời dẫn không phù hợp và dùng mẫu cục bộ còn hiệu lực. Áp dụng cả khi mở lại hồ sơ.

[Phiếu duyệt chung](../review-r8.md) · [Chỉ tiêu và phép so](../metrics.md#r8)

## Đề xuất bổ sung khi nghiệm thu

T006-2/3/4 · Chấm từng mệnh đề với nguồn và hành động, kể cả khi lỗi phải trở về V2. Đo riêng thời gian backend và thời gian người xem chờ từ bấm chốt đến khi thấy giải thích hoặc trạng thái kết thúc. Ghi số lượt thành công, sai căn cứ, timeout và không hiển thị do mất quyền. Giữ timeout trong phân bố, báo chi phí theo hồ sơ và lượt gửi. Với M006-03, yêu cầu người xem tự nêu bước tiếp theo trước khi thấy đáp án. Khóa thang chấm và cách xử lý phiếu thiếu trước thử.
