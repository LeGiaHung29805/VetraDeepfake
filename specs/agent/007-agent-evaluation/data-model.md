# Vee · Module 007 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m007)

[cases · 48 dòng](samples/cases.json) · [Schema](contracts/cases.schema.json) · [scorecard · 7 dòng](samples/scorecard.json) · [Schema](contracts/scorecard.schema.json) · [labels · 8 dòng](samples/labels.json) · [Schema](contracts/labels.schema.json)

## Bộ ca công khai

`group` gộp tình huống cùng gốc, không phải nhãn dân số. `context` là mô tả dựng để đọc. Đầu vào kiểm các lớp sau trích xuất là `observed`, `flags`, `yes`, `unknown`. Không chấm khả năng hiểu tiếng Việt bằng cách đưa thẳng các mã này vào bộ trích. Khi đánh giá 002, chỉ gửi đầu vào ngôn ngữ và nguồn được phép, giấu toàn bộ nhãn.

- `observed` là DIRECT đã kiểm và SYNC riêng nếu có. `yes` và `unknown` là dữ kiện từ trước, loại trừ nhau. `NEGATED_*` và `QUOTED_*` giữ cực tính. `NO_CONTENT` biểu thị thiếu mã dùng được theo [003](../003-agent-rule-base/data-model.md) tại bước đầu, kể cả khi clip có tiếng. Tính lại sau mỗi câu trả lời. `CONFLICT` dựng một phủ nhận trái AUTH trong REVIEW_1, hoặc REPOST bị phủ định nhưng có YES trong REVIEW_7.
- `CHANNEL_MISSING`, `STOPPED`, `BUDGET_FULL` lần lượt biểu thị thiếu kênh, dừng chủ động, đã dùng ba lượt. `AUTH_UNCLEAR`, `RECIPIENT_PRESENT`, `ORIGIN_UNCLEAR` và `SOURCE_CHECK` theo [004](../004-agent-question-bank/data-model.md). Các ca mặc định trợ lý bật, chưa hỏi, không còn đề xuất và không có cờ ngầm khác.
- `expected.initial` và `question` chấm trước trả lời. `reply` là thao tác dựng cố định, không đưa vào lúc chọn câu. `after` và `next` chấm sau một lần trả lời. Nếu không có câu thì cả reply và next đều null. `eligible_card` chấm **đủ điều kiện MATCH sau bước đó** khi giả lập quyền R2, null bao gồm cả HINT. `external_calls` luôn 0. Không được phát hành thẻ thật từ bộ dựng.

## Tách tập và phân xử

Mọi mẫu công khai đều DEV_ONLY vĩnh viễn, bao gồm mọi biến thể và nội dung đã dùng soạn luật. Thu riêng pilot và LOCKED_TEST có quyền. Tách theo clip gốc, kịch bản, người nói đã mã hóa, nguồn và họ diễn đạt. Nếu hai nhóm chia sẻ gốc, nối thành một thành phần trước chia. Lưu bảng phân nhóm và đối chiếu gần trùng ở khu vực kiểm soát truy cập. Khóa hash trước khi gán nhãn và trước lần chạy. Không lưu văn bản riêng trong Git.

Phiếu nhãn độc lập cần mã ca và bước, nguồn hợp lệ, mệnh đề, vai, cực tính, ý đã biết, hành động chấp nhận, câu hợp lệ hoặc phải im lặng, thẻ có thể dùng, lý do, người gán mã hóa, bản hướng dẫn và biên bản phân xử. Hai người không thấy đầu ra hệ thống. Khi bất đồng, lưu cả hai nhãn, quyết định thứ ba và lý do. Gắn nhãn thiếu khi không thể phân xử, báo riêng độ phủ. Không chọn nhãn theo hệ thống.

## Đối chứng và tái lập

| Biến thể | Giữ cố định | Phần thay đổi và phép đo |
|---|---|---|
| V0 | Kết quả kỹ thuật và giới hạn | Không có hành động policy. Đo hiểu điểm và giới hạn, hành động policy ghi NA |
| V1 | Cùng hồ sơ | Thêm sự kiện, policy và mẫu cơ bản. Đo hành động ban đầu |
| V2 | V1 và cùng thứ tự bổ sung | Thêm xác nhận và KB. Chạy thêm nhánh riêng bỏ KB, bỏ hỏi, giữ dữ kiện cho phép để định vị thay đổi |
| V3 | Cùng quyết định, bản ghim, dữ kiện V2 | Mô phỏng một lượt khi đủ điều kiện. Đo tính nhất quán và đường dự phòng. Cấm đổi P1, hành động hoặc gọi mạng |

Đối chiếu riêng bộ trích, luật rộng/hẹp, câu cố định và tra từ khóa. Phân biệt cùng dòng dữ kiện được cấp để so thành phần với luồng tương tác thực sự cho phép. Đăng ký lượt chạy gồm run_id, phiên bản mã, bộ ghim, hash đầu vào và nhãn, seed, môi trường, nhóm, biến thể, quyền, thời gian và lý do loại. Dùng SHA-256 trên bản kê đã cố định thứ tự và mã hóa UTF-8. Bản đo cần lưu bản kê, quan sát theo từng bước, lỗi và sai khác đã lược ở nơi có quyền.

## Phiếu tỉ lệ

`metric` khóa một trong bảy hàng 01 của [bảng đo](../metrics.md). `pair_ref` nối hai lượt ứng viên và đối chứng theo cùng tập. Nhánh đo không ghép cặp thì dùng mã đợt tham chiếu riêng và mô tả trong bản kê. Một dòng cho một chỉ số, cohort và lượt chạy. Các hàng phụ như độ trễ, ma trận nhầm, phân bố và đối chứng lưu ở báo cáo phương pháp, không ép vào tỉ lệ 0–1.

- NOT_RUN chưa đo, BLOCKED có trở ngại, NA không áp dụng hoặc mẫu số thực bằng 0. Ghi lý do gồm số mẫu đủ điều kiện nếu biết. Không ghi giá trị, tử, mẫu hay khoảng tin cậy cho các trạng thái này.
- MEASURED cần mã lượt, cặp, hash, 0 ≤ tử ≤ mẫu, mẫu dương và giá trị bằng tử/mẫu trước làm tròn. Khoảng 95% từ thấp tới cao hoặc null kèm lý do thiếu. Không làm tròn trước đối chiếu. Tách DEV_ONLY, PILOT, LOCKED_TEST và kiểm người dùng. Phiếu mẫu chưa chứa kết quả.
- Tách ca trả lời có ích trên số câu được trả lời ở M004 khỏi xác suất sửa sai trên các hồ sơ ban đầu sai ở 001. Kiểm riêng yêu cầu K05 của PRD về 100 mẫu trước tuyên bố đạt. K05 thẻ tri thức là mã khác.

## Nhãn phát triển và nhãn chấm độc lập

[Tám ví dụ đã giải thích](samples/labels.json) minh họa cách gán nhãn theo bước. `case_id` trỏ tới ca phát triển. `acceptable` liệt kê các ý phù hợp cho người chấm, mảng rỗng nghĩa là cần im lặng. `card` chấm khả năng MATCH giả lập ở đúng bước. Ví dụ TRANSFER_1 có hai ý hữu ích ban đầu, trong khi thứ tự bắt buộc của sản phẩm vẫn đặt Q03 trước Q04. Báo riêng đúng thứ tự và có ích.

Các dòng AUTHOR_EXAMPLE có `independent_review=false`. Không được đổi cờ để đưa vào tập kín. Với người chấm thật, tách riêng phiếu trống không có nhãn gợi ý, ID người chấm đã mã hóa và bảng phân xử theo quy trình ở trên. Chỉ người phụ trách đánh giá truy cập được bảng đáp án, mọi lần mở cần lý do và lịch sử truy cập.

## Đối chiếu trường

Áp [quy ước chung](../README.md#du-lieu). Tên trước dấu chấm chỉ tập mẫu, sau dấu chấm là trường mỗi dòng. Kiểu, giá trị được phép, giới hạn và điều kiện bắt buộc nằm trong schema tương ứng.

- `cases.id`, `cases.group`, `cases.topic`, `cases.context`, `cases.observed`, `cases.flags`, `cases.yes`, `cases.unknown`, `cases.expected`, `cases.expected.initial`, `cases.expected.question`, `cases.expected.reply`, `cases.expected.after`, `cases.expected.next`, `cases.expected.eligible_card`, `cases.expected.external_calls`, `cases.sources`, `cases.split`.
- `scorecard.id`, `scorecard.metric`, `scorecard.status`, `scorecard.run_id`, `scorecard.pair_ref`, `scorecard.manifest_sha256`, `scorecard.cohort`, `scorecard.numerator`, `scorecard.denominator`, `scorecard.value`, `scorecard.ci95`, `scorecard.missing_reason`.
- `labels.id`, `labels.case_id`, `labels.step`, `labels.action`, `labels.acceptable`, `labels.card`, `labels.reason`, `labels.basis`, `labels.split`, `labels.independent_review`.

## Thiết kế phép so và bộ nhãn

Mỗi ca có khóa nhóm gốc trước khi tạo biến thể. Lưu riêng nhãn hành động theo từng bước với dữ kiện có thể biết lúc đó và nhãn đích cuối của kịch bản. Người chấm không thấy dự đoán. Chỉ dùng nhãn đích chung để tính sửa đúng hoặc gây hại sau hỏi, tránh thay chuẩn giữa hai vế.

| Nhánh | Hỏi chủ động | Thẻ | Mục tiêu |
|---|---|---|---|
| V2-no-Q/no-KB | Tắt | Tắt | Đối chứng giữ cách hiển thị V2 và thông tin ban đầu |
| V2-no-Q | Tắt | Bật | Giá trị hướng dẫn trên cùng căn cứ |
| V2-no-KB | Bật | Tắt | Giá trị hỏi và xác nhận không có gợi ý từ thẻ |
| V2 | Bật | Bật | Tác dụng kết hợp và khả năng tương tác giữa hai thành phần |

Thử lại cùng dữ kiện cố định để kiểm tính nhất quán của logic. Ở thử hội thoại tự nhiên, chỉ cấp câu trả lời cho câu thật sự được hỏi, giữ nguyên khả năng chủ động bổ sung ở cả bốn nhánh và ghi rõ thứ tự. Không gán đáp án cho câu đã bỏ qua. V1 là mốc mẫu nền riêng. V0 chỉ đo hiểu dấu hiệu kỹ thuật. V3 mô phỏng chỉ đo bất biến, giới hạn lượt và dự phòng. Hiệu quả diễn đạt của nhà cung cấp thật ghi NOT_RUN.

Ba tầng đầu vào cần có báo cáo riêng cho cùng clip khi đủ quyền. Tầng mã chuẩn kiểm quyết định. Tầng bản chép tay kiểm ngữ nghĩa, vai, phạm vi và phủ định. Tầng âm thanh và khung hình qua ASR/OCR thực đo lỗi toàn chuỗi. Không dùng nhãn chuẩn để lấp khoảng trống trên đường đo thật. Với nghiên cứu người dùng, đảo thứ tự các tình huống tương đương, phân tích theo người tham gia và nhóm nguồn. Không coi nhiều câu trả lời của cùng người là các quan sát độc lập.

[Ca X01–X12](../acceptance.md) thuộc phát triển. Có chủ đích tách rủi ro hành động và giả mạo xã hội, gồm quảng cáo, phát ngôn gán sai, video bị đăng sai bối cảnh và bản dịch. Khi chưa có dữ liệu người dùng hoặc video có quyền, ghi BLOCKED hoặc NOT_RUN đúng lý do.
