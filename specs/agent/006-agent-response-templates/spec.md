# Agent 006 · Câu trả lời cục bộ, LLM và mẫu dự phòng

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
