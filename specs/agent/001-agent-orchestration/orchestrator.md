# Agent 001 · Orchestrator của Single Agent Vee

**Thiết kế lần 3 · Chủ dự án đã duyệt phạm vi OR-T1–OR-T4 trên localhost.** [Chi tiết cần chốt trước khi viết mã](../review-vee-v2.md) · [Cách chạy và ghi kết quả 24 ca](review-24.md).

[Hợp đồng trạng thái và dữ liệu](contracts/orchestrator-local.md) · [Nghiệm thu EXPLAIN đã có](../../../reports/vee-explain-acceptance.md) · [API phiên Vee v2](contracts/session-api.md)

## Quyết định kiến trúc

**Đã chốt ngày 27/12/2026** · Orchestrator 001 giữ quyền điều phối phiên và kiểm điều kiện của từng bước. Không tách Supervisor riêng. Các bước hỏi, tra kho, xác minh và trả lời phụ thuộc cùng hồ sơ và ngân sách. Thêm một nơi quyết định sẽ tạo hai đường có thể cùng phát câu, giữ lượt hoặc chấp nhận kết quả muộn.

**Cách áp dụng chờ review** · [Kiểm trước khi giao và trước khi dùng kết quả](implementation-review.md#một-nơi-điều-phối). Dùng các hợp đồng hiện có. 001 không tự chấm rủi ro, tự xếp thẻ hay kiểm nghĩa lần hai. Giữ quyền chuyển trạng thái tập trung kể cả khi nhiều tiến trình cùng xử lý. Không thêm API, kho trạng thái, bộ đếm, hàng đợi hoặc tác vụ nền để giám sát.

## Nguyên tắc đã duyệt cho thử nghiệm local

**Thiếu dữ kiện thì hỏi trước. Đủ căn cứ để xác minh mà kho thực sự thiếu thẻ thì Vee tự gọi LLM một lần để giải thích.** Đề xuất kích hoạt ngay tại lần cập nhật hợp lệ đầu tiên đủ điều kiện, trước khi người dùng chốt hồ sơ. Người dùng thấy hướng dẫn cơ bản ngay, có thể tiếp tục bổ sung ngữ cảnh hoặc chốt mà không cần bấm “Giải thích thêm”.

Phiên mới ghim AUTO_MISS dùng [FLEX_V1 của 006](../006-agent-response-templates/explain.md#diễn-giải-linh-hoạt). LLM viết lời giải thích bằng tiếng Việt, được nối ý và đổi cách diễn đạt theo ngữ cảnh. Mọi ý phải truy về đúng nguồn. Rule 003 quyết định cảnh báo và V2 cung cấp bước tiếp theo. Phiên m17 dùng [pilot chọn mã khi chốt](explain.md#đối-chứng-explain-sau-khi-chốt). Đợt đầu chỉ kiểm bằng phản hồi giả lập trên localhost.

**Đọc để duyệt** · [24 tình huống thuộc sáu nhóm](scenarios.md) · [Risk Policy v1.0 đã duyệt](risk-score.md) · [Hợp đồng EXPLAIN](../006-agent-response-templates/explain.md) · [Ma trận nghiệm thu](contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất)

Ví dụ người xem cho biết chỉ hỏi lại chính tài khoản gửi yêu cầu thanh toán. Vee có thể giải thích “Trong video có lời đề nghị thanh toán. Bạn cho biết mình mới hỏi lại chính tài khoản đã gửi yêu cầu.” Khi cùng yêu cầu có thêm thúc ép, R02 chuyển sang PAUSE, phần giải thích cũ hết hiệu lực.

## Kết quả cần đạt

Người dùng có một luồng Vee liền mạch từ gửi video mẫu tới xem hướng dẫn, trả lời hoặc bỏ qua câu hỏi, chốt và xem lại. Orchestrator là phần backend của Agent 001, điều phối các mô-đun đã có. Nó quyết định bước nào được chạy, dùng bản dữ liệu nào và phần nào được hiển thị. Quyết định an toàn vẫn do Agent 003 tính từ căn cứ có cấu trúc. Mục tiêu của mốc là hoàn thiện luồng điều phối local và kiểm hồi quy trước khi bổ sung nguồn thật.

### Bắt đầu từ mã đang có

| Có thể tái sử dụng | Phần đề xuất hoàn thiện |
|---|---|
| Phiên Vee v2 có lưu PostgreSQL, khóa hồ sơ, khóa chống lặp, Q07/Q11 và khôi phục sau tải lại. | Một ảnh chụp điều phối dùng chung cho đường đọc, đường lệnh và công việc đến muộn. Tách phiên bản lệnh, revision hướng dẫn và trạng thái kỹ thuật. |
| Policy xác định hành động riêng theo từng việc. P1 lấy từ kết quả đã lưu. | Ghi rõ ưu tiên PAUSE khi P1 còn chờ. Một lỗi đọc thành phần bổ trợ không được trì hoãn cảnh báo. |
| TEST_R8 và nhóm phát hành riêng đều đã có đường chiếu thẻ. Pilot thanh toán có kết quả MISS cố định. | Một hợp đồng kết quả tra cứu có mã nguyên nhân, thay vì suy từ trường knowledge rỗng. Dẫn Q07/Q11, thẻ và câu giải thích theo cùng phạm vi việc. |
| EXPLAIN giả lập chạy localhost và đã kiểm lượt giữ, giao, hết hạn, rút quyền. | Ghim chế độ theo phiên và đặt lượt tự động trên lần cập nhật đủ căn cứ. Kiểm sửa, chốt, thu hồi và hai tab đang chờ. |

## Trách nhiệm các mô-đun

| Phần | Đầu vào và đầu ra mà Orchestrator sử dụng |
|---|---|
| 001 · Điều phối | Nhận hồ sơ đã kiểm quyền, sự kiện kỹ thuật/căn cứ và lệnh của chủ hồ sơ. Trả trạng thái phiên, hành động, câu đang mở, thẻ và lời dẫn phù hợp. |
| 002 · Dữ kiện | Cung cấp mệnh đề chuẩn hóa theo từng việc, nguồn, cực tính và hiệu lực. Dùng adapter fixture đang có trong lượt này. |
| 003 · Chính sách | Nhận mệnh đề còn hiệu lực theo từng việc. Trả hành động, luật và căn cứ quyết định. |
| 004 · Câu hỏi | Xét phạm vi còn thiếu và ngân sách. Trả một câu đủ điều kiện hoặc lý do giữ im lặng. |
| 005 · Tri thức | Đọc đúng bản đã ghim và quyền nguồn hiện tại. Trả kết quả tra cứu kèm trạng thái, lý do và tham chiếu nếu có. |
| 006 · Lời hướng dẫn | Dựng hướng dẫn V2 từ hành động và căn cứ. Kiểm phần giải thích giả lập trước hiển thị. |
| 007 · Đánh giá | Dùng báo cáo kỹ thuật và fixture có phiên bản để tái lập ca kiểm sau này. Đánh giá độc lập vẫn là mốc riêng. |
| 008 · Quan sát | Đọc các mốc có bằng chứng và lý do đã lược. Không quyết định hành động hay hồi phục lượt. Lỗi ghi quan sát riêng không làm hỏng giao dịch nghiệp vụ. |
| Operations · Tiến trình | Quản lý tình trạng worker và phục hồi job theo hợp đồng riêng. Không chuyển retry của job thành quyền giao lại EXPLAIN. |

## Từ upload tới kết quả

Sau khi kiểm quyền và tiếp nhận video, hai luồng có thể bắt đầu song song. Mốc local phát sự kiện từ dữ kiện mẫu để kiểm cả hai thứ tự hoàn tất.

| Luồng | Công việc | Khi có kết quả |
|---|---|---|
| Phân tích kỹ thuật | Backend phân tích hình, giọng và sự đồng bộ theo kênh khả dụng bằng ML/DL. | Gắn trạng thái và điểm kỹ thuật P1 vào đúng hồ sơ. Thiếu kênh, thất bại hoặc từ chối chấm có lý do riêng. |
| Nội dung và hành động | 002 nhận lời nói từ ASR, chữ trên hình từ OCR hoặc dữ kiện người dùng xác nhận. Gắn nguồn, đoạn, đối tượng và hành động. 003 chạy Rule khi có căn cứ dùng được. | 006 trả hướng dẫn cục bộ V2. Mỗi khi có căn cứ mới, tính lại việc bị ảnh hưởng. Ví dụ lời thúc ép cùng việc chia sẻ có thể chuyển R08 sang R04. |

Vee kế thừa cách FIN19 kiểm điều kiện trước từng bước tốn chi phí. Trong Vetra, Rule trả lời “người xem nên làm gì?”, còn P1 đo dấu hiệu can thiệp hình hoặc giọng. Video nguyên gốc cũng có thể chứa yêu cầu đọc OTP. Vee có thể hiện cảnh báo PAUSE trước khi có điểm. Sau cảnh báo, luồng kỹ thuật tiếp tục phân tích video để trả kết quả về hình và giọng. Khi P1 về trước, hiển thị vùng kỹ thuật trước và tiếp tục chờ căn cứ nội dung. Theo [hiến chương](../../../.specify/memory/constitution.md), backend phải ghi kết quả kỹ thuật và phiên bản trước đối thoại. Cho phép hiển thị cảnh báo sớm khi P1 còn chờ. Trong phép thử P1 đến muộn, kết quả và phiên bản mẫu được cố định trước đối thoại, sự kiện đến muộn chỉ thay thời điểm hiển thị. Với dữ liệu thật, trạng thái đang chờ chưa đủ để nhận lời khai trước khi có bản ghi kỹ thuật hợp lệ.

Một Vee điều phối cả phiên. 004 chọn câu từ ngân hàng câu hỏi. 005 **tra kho** theo điều kiện, còn 006 hiển thị mẫu kèm thẻ đã duyệt nếu có. Trong RAG, mô hình có thể viết câu trả lời từ tài liệu truy hồi. Vee tiết kiệm lượt sinh bằng cách hiển thị trực tiếp thẻ phù hợp. Khi kho thiếu thẻ, LLM viết lời giải thích từ các mệnh đề đã kiểm. 006 kiểm nghĩa từng vế trước khi hiển thị. Hành động vẫn thuộc 003.

## Yêu cầu chức năng đã duyệt cho local

| ID | Yêu cầu có thể kiểm được |
|---|---|
| OR-01 | Xác thực chủ hồ sơ, tổ chức, hạn và trạng thái xóa trước khi đọc, ghi, trả biên nhận hoặc nhận kết quả muộn. Kiểm lại khi đổi quyền giữa lượt. Hồ sơ ngoài quyền không trả quyết định, nguồn, P1 hay bản dự phòng của hồ sơ. |
| OR-02 | Gắn đúng kết quả kỹ thuật từ backend phân tích. QUEUED/RUNNING hiện đang chờ, lỗi hiện không có kết quả, và ABSTAIN giữ đúng trạng thái kỹ thuật và P1 rỗng theo bản lưu. Ghi P1 qua đường kỹ thuật hiện có. Hội thoại, thẻ và EXPLAIN không ghi điểm hay kích hoạt chạy lại mô hình. |
| OR-03 | Mỗi dữ kiện thuộc một việc cụ thể với mã phạm vi ổn định. Phân biệt điều quan sát, người dùng xác nhận, phủ định, trích dẫn, không chắc và xung đột. Tính luật riêng từng việc, ưu tiên PAUSE → VERIFY → INSUFFICIENT → NO_MATCH. Khi có PAUSE, dựng và trả lời dẫn khẩn cục bộ ngay, kể cả P1 đang chờ hoặc KB gián đoạn. |
| OR-04 | Nếu thiếu thông tin có thể đổi hành động hoặc hướng dẫn, 004 chọn một câu hợp lệ, đúng việc và chưa hỏi. Tối đa một câu chủ động đang mở, ba lần phát cả phiên. Đọc lại, gửi lặp, sửa, rút và bỏ qua không hoàn lượt. PAUSE hoặc dừng hỏi khóa câu chủ động. Q07/Q11 do người dùng mở khi đủ điều kiện, ngoài ngân sách chủ động. |
| OR-05 | Tra 005 theo hành động, phạm vi, dữ kiện liên quan và bản ghim. MATCH dùng thẻ hợp lệ. HINT chuyển về 004. Chỉ MISS với NO_CARD sau một lần tra thành công mới được xét tự động. Kiểm lại quyền và thu hồi kể cả khi dùng lại kết quả. |
| OR-06 | Với AUTO_MISS, ngay khi một cập nhật đủ [điều kiện tự động](#điều-kiện-tự-động), lưu V2 và đặt một lượt EXPLAIN trong cùng giao dịch. Trả V2 trước, giao giả lập sau commit. Giới hạn 2,5 giây cho adapter và 3 giây từ lúc giữ lượt. Một lượt tối đa cho hồ sơ gốc, kể cả lỗi. |
| OR-07 | Phân biệt phiên bản lệnh, revision hướng dẫn và tham chiếu kết quả kỹ thuật. Lưu lệnh và phiên bản nguyên tử. Hai tab không cùng ghi một phiên bản. Replay cùng ý định trả biên nhận đã nhận và bản chiếu hiện hành sau khi kiểm quyền. Lệnh cũ có nội dung khác báo xung đột và cho đồng bộ lại. |
| OR-08 | Mở sửa giữ lịch sử lượt hỏi, ngân sách và P1. Rút dữ kiện chỉ giữ các suy dẫn còn căn cứ, tối thiểu áp dụng quy tắc hiện hành vô hiệu nội dung phụ thuộc trong cùng việc. Bản được ghim không tự đổi trong phiên. Dữ kiện hoặc quyền đổi làm vô hiệu câu giải thích phụ thuộc, kể cả phản hồi đến muộn, replay và lịch sử. |
| OR-09 | Hỗ trợ tắt tính năng và quay lui mà phiên cũ vẫn đọc đúng bản tương thích. Chế độ EXPLAIN mặc định tắt. Trong mốc này chỉ mở trên loopback, bằng fixture, schema test riêng. Log chỉ lưu mã sự kiện, trạng thái và thời gian. |
| OR-10 | Ghi bằng chứng kỹ thuật theo phiên bản fixture và điểm bắt đầu/kết thúc đo. Ghi riêng khoảng trống của phần chưa có đường chạy, số đo backend và số đo giao diện. Chỉ gọi tính năng hoàn tất khi ca bắt buộc, nguyên tắc P1, quyền, ngân sách và khả năng tương thích đều đạt. |
| OR-11 | Chỉ 003 quyết định mức. Hiện nhãn và lý do theo [bảng cảnh báo](risk-score.md#hiển-thị-và-thứ-tự). Tách P1, tránh phát lặp khi đọc lại. Đối chiếu [Risk Policy v1.0](risk-score.md) theo từng thao tác ở chế độ Shadow. Không dùng điểm để phát câu, đổi thẻ hoặc gọi LLM. |
| OR-12 | Ghim FLEX_V1, lưu phần giải thích đã kiểm cùng tham chiếu có hiệu lực. Chặn mọi thay đổi hành động, lời khuyên mới, câu thiếu nguồn hoặc diễn đạt sai trạng thái. |

## Risk Policy v1.0 · Đã duyệt cho Shadow

003 quyết định trước. 001 trả V2 ngay và chuyển ảnh chụp chỉ đọc sang nhánh Shadow sau khi lưu. [Điểm ưu tiên](risk-score.md#công-thức-đã-duyệt) bằng **70 khi PAUSE hoặc 35 khi VERIFY, cộng 10/20 cho loại thao tác và 0/3/7/10 theo tiến độ**. R13–14 không chấm. Khi thiếu tiến độ giữ khoảng, khi thiếu loại chỉ giữ nền. Xung đột giữ lý do và chặn tổng điểm. LOW 0–34 dự phòng, MEDIUM 35–69, HIGH 70–100. P1 và điểm ưu tiên luôn tách riêng.

Khi người xem xác nhận thúc ép cùng khoản tiền, R06 có thể chuyển thành R02. Điểm thử đi từ 55–65 lên 90–100 và đạt 100 khi Q11 xác nhận đã chuyển. Nếu rút bằng chứng thúc ép duy nhất thì tính lại trên revision mới. [36 ca minh họa và 12 ca chuyển trạng thái](risk-score.md#ca-đối-chiếu-cho-or-a26) mô tả điểm thiếu và ca đối chứng. Khi Shadow hỏng hoặc bị tắt, 001 tiếp tục trả hướng dẫn bình thường. Riêng Shadow đã có [bản chạy mẫu và số đo](../../../reports/vee-risk-shadow.md). AUTO_MISS và FLEX_V1 vẫn thuộc phần đề xuất.

## Thứ tự điều phối

```mermaid
flowchart TD
    A["Upload hợp lệ và đã kiểm quyền"] --> B["ML/DL phân tích kỹ thuật"]
    B --> C["Gắn trạng thái và P1 khi có"]
    A --> D["Dữ kiện nội dung theo đoạn và theo việc"]
    D --> E["003 tính Rule, 006 hiện hướng dẫn cục bộ"]
    E -.-> S["Shadow 70/30 ghi báo cáo riêng"]
    E --> F{"PAUSE?"}
    F -->|Có| G["Cảnh báo ngay, đóng câu, bỏ qua kho và LLM"]
    F -->|Không| H{"Còn thiếu dữ kiện có ích?"}
    H -->|Có| I{"004 còn câu hợp lệ và được hỏi?"}
    I -->|Có| J["Hỏi một câu"]
    J -->|Có cập nhật| D
    I -->|Không| K["Giữ V2, nêu giới hạn"]
    H -->|Không| L["005 kiểm kết quả còn hiệu lực hoặc tra kho"]
    L -->|MATCH| M["Dùng mẫu và thẻ"]
    L -->|HINT hoặc thiếu căn cứ| I
    L -->|Lỗi hoặc thu hồi| K
    L -->|MISS NO_CARD| N{"Đủ cổng tự động?"}
    N -->|Không| K
    N -->|Có| O["Giữ một lượt, trả V2, giao EXPLAIN"]
    O --> P{"006 kiểm đúng căn cứ, quyền và thời hạn?"}
    P -->|Có| Q["Hiện giải thích dưới hướng dẫn"]
    P -->|Không| K
```

Mọi nhánh hiển thị đều cần quyền xem hiện hành. Nếu mất quyền, từ chối trả dữ liệu hồ sơ. Khi chốt, lưu hướng dẫn hiện hành và đóng câu đang chờ. Người dùng có thể xem lại, mở sửa hoặc rút dữ kiện theo quyền.

### Điều kiện tự động

Tất cả điều kiện sau phải cùng đúng trên một bản ghi nhất quán của phiên.

1. Phiên STANDARD đang tương tác, ghim AUTO_MISS và bật giả lập local. Sự kiện ANSWER, REPLACE trước chốt hoặc EVIDENCE_UPDATE bổ sung căn cứ mới. Tập dữ kiện đã có xác nhận của người dùng, còn quyền và phiên bản hợp lệ. Phiên chưa từng chốt, chưa dừng và chưa rút diễn giải.
2. Hành động chính là VERIFY. Đã giải quyết các câu, đề xuất và mâu thuẫn liên quan. Có 2–6 mệnh đề phân biệt cùng việc, ít nhất một do người dùng xác nhận. Từng mệnh đề có nguồn, còn hiệu lực, đủ để giải thích lý do và được biểu diễn bằng mã nghĩa của FLEX_V1.
3. Kho đọc thành công, đúng bản ghim, đã xét hết thẻ liên quan và trả `MISS/NO_CARD`. Lỗi, hết hạn, cách ly, mất quyền, thu hồi, kết quả rỗng chưa rõ lý do hoặc thiếu căn cứ đều khóa lượt. `NO_MATCH` của Rule cũng khóa lượt.
4. Hồ sơ chưa dùng ngân sách. Backend tự giữ lượt, kể cả khi người dùng chưa bấm chốt. Lệnh chốt không tạo lượt mới. Nếu đã giữ, chốt cùng căn cứ vẫn nhận được lời giải thích đúng hạn. Khi sửa, rút, phát sinh cảnh báo hoặc mất quyền, vô hiệu phần phụ thuộc.

Nếu thiếu dữ kiện, ưu tiên câu hỏi có thể thay đổi cách xử lý. Khi người dùng chọn “Chưa rõ”, bỏ qua, dừng, hết ba câu hoặc không còn câu phù hợp, Vee nêu phần chưa rõ và trả hướng dẫn hiện có. Chỉ hỏi tiếp khi có một câu khác thực sự hữu ích. Tránh hỏi cho đủ số mệnh đề của bộ sinh.

## Các đường xử lý điển hình

| Nhóm | Căn cứ mới | Chuyển trạng thái |
|---|---|---|
| Thanh toán | Khoản đã thỏa thuận có thay đổi | R06. Có K10 thì dùng thẻ. Nếu kho thiếu thẻ và đủ hai căn cứ, tự giải thích điều đã thay đổi theo lời người dùng. |
| Khôi phục tài khoản | Q02 xác nhận đặt cọc trước | R07 khi chỉ có FIRST. Nếu bị thúc ép cùng việc, chuyển R05 và đóng nhánh sinh. |
| Hỗ trợ thiết bị | Q14 xác nhận yêu cầu cài và Q11 xác nhận đã cài | Dùng K40 khi phù hợp. Yêu cầu cài và đã cài là hai trạng thái riêng. |
| Nguồn liên hệ | Q16 cho biết người nhờ chuyển tự nhận là người thân | Giữ cách nói “tự nhận”. Câu hỏi về quan hệ chỉ bổ sung bối cảnh cho PAY. |
| Lời trích dẫn | Đoạn hội thoại chỉ được trích trong phim | Không biến lời trích thành yêu cầu trực tiếp, kể cả khi P1 cao. |

## Q15 khi kho thiếu K35

**Minh họa D2 trong [sáu nhóm tình huống](scenarios.md).** Video mẫu có lời “Tôi bên hỗ trợ. Anh có thấy nút chia sẻ màn hình không?”. Lời này có manh mối để hỏi, chưa chứng minh người nói yêu cầu thao tác. Kho thử riêng được tạo từ đầu với danh mục hợp lệ thiếu K35. Hai mệnh đề dưới đây là dữ liệu minh họa đề xuất.

| Bước | Điều người xem thấy | Xử lý và chi phí tăng thêm |
|---|---|---|
| 1. Upload | Vùng kỹ thuật có thể còn đang phân tích. | 002 ghi nhận E1, người nói tự giới thiệu là bên hỗ trợ. Đây là lời quan sát được, danh tính còn chưa xác minh. Manh mối về nút chia sẻ chỉ dùng để chọn câu. |
| 2. Thiếu thao tác cụ thể | Vee hỏi Q15 “Họ có yêu cầu bạn chia sẻ màn hình không?” | 004 chọn câu có sẵn. 0 lượt tra thẻ, 0 lượt LLM. |
| 3. Người dùng chọn Có | **Cần xác minh.** “Hãy hoãn chia sẻ màn hình và tự liên hệ dịch vụ qua kênh chính thức để xác minh yêu cầu.” | U1 xác nhận yêu cầu chia sẻ. R08 chọn VERIFY. 005 tra một lần và trả MISS/NO_CARD. Hướng dẫn hiển thị do mẫu V2 cung cấp. |
| 4. Tự diễn giải | **Vì sao Vee đề nghị xác minh?** “Trong video, người nói tự giới thiệu là bên hỗ trợ. Bạn cho biết họ đã yêu cầu bạn chia sẻ màn hình.” | E1 và U1 cùng việc, đủ điều kiện. Tự giao một lượt giả lập ngay sau khi lưu câu trả lời. 006 đối chiếu từng vế với E1 và U1. Người dùng có thể chốt trong lúc chờ. |
| 5. Xem lại hoặc chốt | Cùng hướng dẫn nếu dữ kiện còn đúng. | 0 lượt sinh mới. Khi P1 về chỉ cập nhật vùng kỹ thuật. |

**Đối chứng cùng video.** Nếu chỉ có Q15 Có và thiếu E1 hợp lệ thì yêu cầu chia sẻ vẫn có thể đủ cho R08. APP là tín hiệu suy từ U1, không được đếm thành căn cứ thứ hai. Nếu còn khoảng trống có thể giải quyết thì hỏi trước, nếu không thì dùng V2. Q15 Không chỉ phủ định yêu cầu chia sẻ. Chưa rõ hoặc bỏ qua không xác nhận yêu cầu.

### Nếu kho có thẻ hoặc người dùng bổ sung ngữ cảnh

Ví dụ người dùng hỏi “Sao lúc đầu bảo hoãn mà giờ bảo dừng?”. Khi Q11 xác nhận đã làm, Vee có thể dùng mẫu “Lúc đầu bạn cho biết họ yêu cầu chia sẻ màn hình. Bạn vừa xác nhận đã chia sẻ, nên hướng dẫn hiện tại dành cho phiên đã mở.” Chỉ cần hai trạng thái liên tiếp cùng việc để giải thích thay đổi.

| Sự kiện cùng hồ sơ | Vee làm gì | Lượt LLM mới |
|---|---|---|
| Kho có K35 và Q15 Có | R08 → VERIFY. Mẫu xác nhận “Bạn cho biết họ có yêu cầu chia sẻ màn hình.” rồi hiển thị [hướng dẫn K35](../005-agent-knowledge-base/samples/cards.json). | 0 |
| Gửi lại cùng câu hoặc chỉ bổ sung chi tiết không ảnh hưởng thẻ | Kiểm quyền và hiệu lực. Dùng lại kết quả khi khóa tra cứu còn khớp. | 0 |
| Người dùng mở Q11 và xác nhận đã chia sẻ đúng lần này | Loại K35, tra lại để chọn K39 nếu có. Hiện “Nếu phiên chia sẻ vẫn mở, hãy dừng chia sẻ.” Giải thích thay đổi bằng mẫu dựa trên trạng thái đã làm. | 0 khi K39 khớp. Khi kho thiếu cả K39, xét lại cổng nếu còn lượt và chưa chốt. |
| Thêm lời thúc ép đã xác nhận cùng yêu cầu chia sẻ | R04 → PAUSE, hiện cảnh báo ngay, ẩn diễn giải cũ. PRESS thuộc việc khác được xét riêng. | 0 |
| Mở sửa và rút Q15 | Loại U1, các dẫn xuất Q11 phụ thuộc, thẻ và giải thích mất căn cứ. Giữ quan sát và Q07 độc lập nếu còn hợp lệ. | 0 |

**So sánh trên 100 hồ sơ giả định.** Nếu 80 hồ sơ khớp thẻ, 12 hồ sơ đủ cổng tự động và 8 hồ sơ còn thiếu dữ kiện, Vee dự kiến giao 12 lượt khi mọi việc thành công. Viết lại cả 80 thẻ bằng LLM sẽ tăng thêm 80 lượt. Mẫu giữ cách diễn đạt nhất quán và trả ngay. Viết lại có thể nối nhiều chi tiết nhưng cần kiểm lỗi suy diễn như biến “được yêu cầu” thành “đã làm”. Đây là phép tính minh họa chi phí theo số lượt. Thử nghiệm local dùng 0 lượt dịch vụ ngoài.

Sau khi chốt, việc góp chủ đề thiếu chỉ được xét khi người dùng đồng ý riêng và đủ điều kiện theo [quy trình 005](../005-agent-knowledge-base/gaps.md). Vee vẫn diễn giải khi người dùng từ chối góp dữ liệu. Nội dung do bộ sinh đề xuất không tự trở thành thẻ phát hành.

### Các ca còn lại

- **Video yêu cầu đọc OTP.** R01 → PAUSE ngay khi có căn cứ rõ, kể cả khi P1 còn chờ hoặc kho lỗi. 0 câu hỏi, 0 tra kho, 0 lượt sinh cho cảnh báo.
- **Thanh toán và lời thúc ép thuộc hai việc.** Giữ hai phạm vi. Không ghép lời thúc ép vào việc thanh toán. Với fixture thanh toán Q10 đủ căn cứ và MISS thật, thử cả chế độ tự động và pilot chọn lúc chốt.
- **Thiếu nội dung hoặc sai căn cứ.** Clip thiếu nội dung có thể cần hỏi thêm. Nếu bộ sinh trả sai nguồn hay trễ hạn, giữ V2 và đóng lượt.

## Lộ trình sau khi duyệt

| Việc | Kết quả bàn giao | Yêu cầu |
|---|---|---|
| OR-T1 · Hợp đồng và tương thích | DTO nội bộ, bản ghim, phiên bản, trạng thái và kiểm quyền. Đối chiếu m15–m19. Giữ biên nhận hợp lệ, kiểm lại quyền khi phát lại lệnh cũ. | OR-01, OR-02, OR-07, OR-09 |
| OR-T2 · Đường điều phối | Chiếu căn cứ, policy, cảnh báo sớm và ngân sách câu hỏi theo một snapshot. Không lặp hỏi và tra trên cùng trạng thái, không đợi Shadow hay trace. | OR-02, OR-03, OR-04, OR-07, OR-11 |
| OR-T3 · KB và EXPLAIN | Chuẩn hóa kết quả tra cứu, ghim AUTO_MISS, ghép hợp đồng FLEX_V1 của 006, kiểm chốt trong lúc chờ, thu hồi, một lần giao và [ưu tiên khi có nhiều lỗi](contracts/orchestrator-local.md#thứ-tự-khi-nhiều-điều-kiện-cùng-sai). | OR-05, OR-06, OR-08, OR-12 |
| OR-T4 · Nghiệm thu và bàn giao | Chạy ma trận Orchestrator, 24 ca theo nhóm, hồi quy EXPLAIN, kiểm hai tab, tách chi phí chưa đo và đối soát số lượt với 008 kể cả khi mất quan sát. | OR-01 đến OR-12 |

## Điều kiện nghiệm thu local

- **Risk Policy v1.0.** Nghiệm thu theo [M001-05–12](../metrics.md#risk-policy-v10). Đo riêng đường tính điểm với P95 ≤ 50 ms. Mọi trường hợp bật hoặc tắt Shadow phải bảo toàn quyết định, P1, ngân sách và quyền.
- **Hành động và điểm.** Tất cả ca PAUSE bắt buộc hiện kịp thời, 0 lỗi ghép việc, 0 lần P1 bị đổi do hội thoại. Báo riêng mẫu số theo hành động và kết quả kỹ thuật.
- **Câu hỏi và ghi nhận.** 0 câu chủ động thứ tư, 0 cấp lượt khi đọc hoặc replay, 0 lần trả lời câu hết hiệu lực. Một lệnh ghi thành công trên hai lệnh cùng phiên bản. Cả hai đường cùng nguồn và bearer giữ quyền tương đương.
- **Tri thức và quyền.** 0 thẻ/lời giải thích phụ thuộc lọt sau thu hồi, 0 dữ liệu của hồ sơ khác hiện ở lỗi, kết quả muộn hoặc cache. Mất xác thực trả lỗi truy cập. Bản ghim cũ còn tương thích đọc đúng.
- **Hiệu năng và mức gọi.** Đo P50/P95 tới hành động đầu và nhóm PAUSE riêng, cùng fixture và chế độ so sánh với V2. Ngưỡng đề xuất P95 không tăng quá 10%. Báo backend EXPLAIN từ lúc giữ lượt, P95 ≤ 3 giây và báo thời gian giao diện riêng. 0 gửi mạng và 0 lượt vượt ngân sách.
- **Chất lượng diễn giải.** Trên các ca hợp lệ giữ đủ điều kiện tới lúc hiển thị và không tiêm lỗi, 100% trường hợp đủ cổng có đúng một lượt giao và giải thích đúng căn cứ. Trên các ca bị chặn có 0 lượt đặt mới. Trên mọi ca, 0 lần đổi hành động, thêm sự kiện, lộ nguồn đã rút hoặc chấp nhận câu sai. Báo cả tử số và mẫu số, mẫu rỗng ghi NOT_RUN.
- **Độ trễ và chi phí.** Từ lúc nhận xong upload, đo riêng tới hướng dẫn đầu, cảnh báo đầu nếu có và kết quả kỹ thuật. Với câu trả lời, đo thêm từ lúc nhận lệnh tới hướng dẫn mới. Tách thời gian chờ người dùng. Ghi số lần tra kho thực, dùng lại, đặt, giao, hiển thị và dự phòng trên 100 hồ sơ theo từng nhóm. Đo token và chi phí thực khi có mô hình thật. Đo tỷ lệ người xem chọn đúng bước tiếp theo trong đợt khảo sát riêng.
- **Phạm vi cuối.** Nghiệm thu local dùng dữ kiện mẫu. ASR/OCR thật, nhà cung cấp thật, ML/DL và đánh giá độc lập đi theo mốc riêng.

## Sáu điểm thuộc phạm vi OR-T1–OR-T4

1. Phạm vi đợt này hoàn thiện điều phối trong **một Vee**, chạy local với fixture và hợp đồng hiện hành.
2. Trả cảnh báo PAUSE ưu tiên ngay. Phần bổ trợ có thể đến sau trên cùng hồ sơ đã kiểm quyền.
3. Hỏi trước khi thiếu dữ kiện. Tự gọi EXPLAIN tại cập nhật đủ cổng đầu tiên, tối đa một lượt cho hồ sơ. Dùng mẫu khi có thẻ.
4. Áp một hợp đồng nội bộ có mã trạng thái cho KB và snapshot. Giữ đường dẫn và hợp đồng ENG03 v4.4, rà tương thích V2 trước khi đề xuất trường hiển thị mới.
5. Duyệt FLEX_V1 với lời Việt linh hoạt có kiểm nghĩa. Hiện nhãn cảnh báo theo Rule. Công thức Risk Policy v1.0 đã duyệt. Đối chiếu [kết quả Shadow](../../../reports/vee-risk-shadow.md) trước khi xem xét mở rộng.
6. Hoàn tất bốn nhóm việc OR-T1 đến OR-T4 và dùng các ngưỡng nghiệm thu ở trên. [Ma trận và ví dụ JSON chi tiết](contracts/orchestrator-local.md).
