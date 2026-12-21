# 002 · Đo chất lượng trích xuất sự kiện

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**Đo ML0 trước.** Kiểm bằng chứng, sai phạm vi, chấp nhận nhầm phủ định và trích dẫn, sai hành động, gọi LLM và thay đổi P1. Tách theo nguồn. Chưa có kênh hoặc chưa có nhãn độc lập thì ghi NOT_RUN. Xem phạm vi từng chỉ số trong [sổ đo](../metrics.md#m002).

## Kế hoạch mở rộng lưu để duyệt

[Đặc tả](spec.md) · [Năm kho](data-model.md) · [52 tình huống](samples/event_evaluation.json) · [Phiếu ghi kết quả](../007-agent-evaluation/samples/scorecard.json)

**Chưa đo trên video thật.** Bộ EE1 chứa ví dụ do người biên soạn tạo và đã xem đáp án. Chỉ dùng để duyệt hành vi và chạy hồi quy. M002-19 là phép kiểm cấu trúc, không thay cho đo khả năng hiểu tiếng Việt.

**Đọc kèm** [quy trình chấm độc lập](governance/EVALUATION_PROTOCOL.md) và [kiểm thiên lệch, rò rỉ](governance/BIAS_LEAKAGE_AUDIT.md). Trang này định nghĩa cách tính 20 chỉ số. Kiểm cấu trúc trên EE1 không đủ để đánh dấu M002-19 đạt trên lô KLTN chưa thu.

## Phân tách dữ liệu

- Gắn nhãn ở ba mức gồm đoạn video, mệnh đề có vai người nói và hành động, quyết định cuối theo từng yêu cầu. Hai người gắn nhãn riêng, không xem dự đoán. Ghi bất đồng và nhờ người thứ ba phân xử. Báo mức nhất trí trước phân xử.
- Lập bảng nguồn, căn cứ sử dụng, ngôn ngữ, thiết bị, chất lượng, thời gian, nhóm người nói ẩn danh, nguồn video gốc và họ biến thể. Gom các bản cắt, lồng tiếng, phụ đề, sao chép, người nói trùng, lời gần trùng và biến thể cùng kịch bản vào cùng nhóm liên thông. Chỉ dùng dấu định danh được phép. Thiếu căn cứ tách nhóm thì giữ ở phát triển.
- Chia theo nhóm thành TRAIN, DEV, CALIBRATION và HOLDOUT trước khi tinh chỉnh. TRAIN cấp ví dụ cho mô hình hoặc chỉ mục. DEV chọn kiến trúc và so lỗi. CALIBRATION hiệu chỉnh điểm và ngưỡng. HOLDOUT khóa đáp án, chỉ dùng sau khi chốt cấu hình. Không nhập câu kiểm, câu gần trùng hoặc lời thoại cùng nguồn vào từ điển hay chỉ mục. Mẫu DEV_ONLY và REVIEW_ONLY trong repo không thuộc HOLDOUT.
- Giữ manifest có phiên bản và hash, quy tắc tách, seed, model, tokenizer, bộ chuẩn hóa, ngưỡng, phương pháp đo, tập nguồn và quyền. Tách bài báo làm căn cứ biên soạn với quyền dùng bản ghi thật. Không lưu OTP, số tài khoản, tên thật hay bản chép lời riêng tư trong kho minh họa.

## Thiết kế thí nghiệm

| Bản | Thành phần | Câu hỏi cần trả lời |
|---|---|---|
| E0 | Regex cũ, giữ nguyên phiên bản, ghi rõ FIRST khác nghĩa | Lỗi cũ nào còn xuất hiện? |
| E1 | Từ điển + mẫu + kiểm nguồn, vai và phủ định | Cải thiện nào do sửa định nghĩa và điều kiện? |
| E2 | E1 thêm truy hồi theo vector câu cục bộ | Có tăng recall cách nói mới mà vẫn giữ precision? |
| E3 tùy chọn | E2 thêm bộ phân loại đã huấn luyện khi có đủ nhãn | Lợi ích thêm có đáng chi phí và số lỗi mới? |

Chạy cùng dữ liệu, cùng luật 003, không gọi LLM sinh văn bản. Đo lần lượt trên bản chép chuẩn, đầu ra ASR/OCR thực và video từ đầu đến cuối. So khác biệt theo từng hồ sơ, cả đúng thành sai và sai thành đúng. Đo p50/p95 thời gian xử lý mỗi phút video, bộ nhớ đỉnh, phần cứng và số đoạn bị bỏ qua. Chọn bản đơn giản nhất đáp ứng các ngưỡng được duyệt.

## Quy ước chấm

1. Đơn vị văn bản là mệnh đề × mã trọng tâm. Với dữ liệu thật, gắn nhãn tất cả ý có trong mệnh đề trước khi suy ABSENT cho ý khác. Không biến mã chưa được gắn nhãn trong bộ FOCUS_ONLY thành âm tính. Đo 11 ý ngôn ngữ riêng với quyền ghi dữ kiện. SYNC chỉ đo ở nhánh kỹ thuật.
2. Một sự kiện dương phải khớp mã, người nói hoặc nguồn, đối tượng, action_ref và đoạn bằng chứng. Với đoạn thời gian, đề xuất giao / hợp thời lượng ≥ 0,5. Ghép một-một tối đa số cặp rồi tối đa tổng độ trùng. Tự khai ghép theo request, action_ref và revision. Thừa là FP, thiếu là FN. Không gộp hai hành động khác nhau chỉ vì cùng người.
3. Với M002-01, chấm F1 từng nhãn theo một lớp so với phần còn lại. F1 = 2TP / (2TP + FP + FN). Báo macro bình quân không trọng số. Với M002-05/06, đếm vi mô sự kiện hợp lệ và báo từng mã. M002-07 chỉ xét mệnh đề có nhãn khác ABSENT. Tách trường hợp hệ thống từ chối vì chất lượng khỏi lỗi đoán UNCERTAIN khi văn bản rõ.
4. WER dùng từ sau tách từ tiếng Việt bằng phiên bản cố định, CER dùng điểm mã Unicode NFC có dấu sau quy ước khoảng trắng. Cộng số phép sửa tối thiểu trên các đoạn rồi chia tổng đơn vị chuẩn. Báo riêng lỗi mất phủ định, nhầm số tiền, mã xác thực, văn bản chèn trên khoảng lặng và chữ mờ. Bản chuẩn chỉ có ở phía chấm.
5. Độ phủ đầu vào = đoạn có kết quả hợp lệ / đoạn dự kiến theo từng kênh. Tỷ lệ từ chối dùng mẫu số đoạn hoặc mệnh đề đủ điều kiện có nhãn. Báo thêm precision và recall khi thay ngưỡng. ECE = tổng tỷ trọng mỗi khoảng nhân với trị tuyệt đối của chênh lệch giữa tỷ lệ đúng và xác suất trung bình trong khoảng. Không dùng cosine thô làm xác suất. Chưa có điểm đã hiệu chỉnh thì chặn báo ECE.
6. Đánh giá cuối bằng hai lần chạy 003 trên sự kiện chuẩn và dự đoán, cùng phiên bản và quyền. M002-18 chỉ tính khác biệt do trích xuất. Báo sai theo cả hai chiều PAUSE và nhóm câu hỏi phát thừa. Tách ASR, OCR, thiếu kênh, lời dẫn, nói chồng, biến thể khẩu ngữ, nhãn AI, tự khai. Giọng vùng miền chỉ dùng phân tích khi có thông tin được phép, không suy danh tính hay rủi ro.
7. Báo số mẫu, tử số, mẫu số, khoảng tin cậy 95% bằng bootstrap theo nhóm video hoặc người nói độc lập, đề xuất 2.000 lần với seed đã lưu. Không có mẫu số thì ghi BLOCKED hoặc NOT_RUN kèm lý do. Khóa tiêu chí về độ phủ, kích thước từng nhóm và ngưỡng còn mở trước khi thử độc lập. Không lấy trung bình để che lỗi sai nguồn, lẫn hồ sơ hay vượt ngân sách.

## Bảng nghiệm thu đề xuất

| Mã | Chỉ số | Cách tính | Điều kiện |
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

Xem [căn cứ và giới hạn phương pháp](research.md). Các ngưỡng là đề xuất dự án, không phải chuẩn do nguồn bên ngoài quy định.
