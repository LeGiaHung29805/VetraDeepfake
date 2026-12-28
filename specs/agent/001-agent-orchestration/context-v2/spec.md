# Vee V2 · Hiểu và nhớ đúng lời người dùng qua nhiều lượt

**C01–C03 đã duyệt cho P0.** Nhánh `feature/agent-vee-context-p0` dựa trên bản thiết kế `9ae13d4` của [Agent 001](../spec.md). Giữ [OR-T1–OR-T4](../implementation-review.md), [D01–D07](../../review-vee-v2.md) và [D08–D10](../../review-rag-llm-ci.md). [Kết quả P0](../../../../reports/vee-context-p0.md) tách riêng các phép kiểm cục bộ. C04–C05 đã duyệt cho [đợt thăm dò tách biệt](../../../../reports/vee-context-v2.md) trên nhánh `feature/agent-vee-context-lab`. Dùng văn bản tổng hợp mới và gói miễn phí đã đối chiếu. Chưa có tập nghiệm thu kín với hai người chấm.

**Ví dụ CT01.** Người dùng xác nhận “Họ bảo tôi chia sẻ màn hình” rồi xác nhận “Tôi đã chia sẻ”. Sau đó họ nói “À nhầm, tôi mới mở app, chưa bấm chia sẻ”. Vee cho xem đúng chi tiết sẽ đổi. Nếu họ xác nhận chưa bắt đầu chia sẻ, Vee giữ yêu cầu ban đầu, bỏ trạng thái đã chia sẻ và mọi lời khuyên chỉ có căn cứ ở trạng thái cũ. Nếu họ chỉ nói “Rút câu tôi đã chia sẻ”, Vee để trống tiến độ. Đến lượt “Vậy giờ sao?”, hai hồ sơ vẫn phải phân biệt được **chưa làm** và **không còn thông tin**. Cả hai đều không tự suy ra người dùng đã cài app.

## Năm quyết định và phạm vi P0

| Mã | Ưu tiên | Hành vi | Đọc chi tiết |
|---|---|---|---|
| C01 | P0 | Chỉ nhớ nội dung đã xác nhận trong một hồ sơ. Theo dõi nguồn, việc, người, thời điểm và quan hệ phụ thuộc. Giữ quyền xem lại và sửa của chủ hồ sơ. | [Conversation Memory](data-model.md) |
| C02 | P0 | Hiểu câu tiếng Việt thành đề xuất có căn cứ. Chỉ gắn vào câu và lựa chọn mà máy chủ cho phép. Khi mơ hồ, để người dùng chọn lại. | [Hiểu ngữ cảnh tiếng Việt](vietnamese.md) · [Gemini và RAG](contracts/rag-gemini.md) |
| C03 | P0 | Cho sửa hoặc rút từng lời đã khai. Tính lại trong cùng phiên, không để câu cũ quay lại qua cache, tab khác, lượt giải thích hoặc khi mở lại. | [Sửa và rút dữ kiện](contracts/revision.md) |
| C04 | P1 | So sánh từng cặp hội thoại cùng tiền đề, khác đúng một thay đổi. Chấm cả lời đề xuất, sự kiện đã xác nhận, hành động và câu trả lời sau đó. | [Đánh giá nhiều lượt](evaluation.md) |
| C05 | P1 | Mỗi ý trả lời có đủ căn cứ từ hồ sơ hiện hành hoặc nguồn còn quyền. Bổ sung sáu nhóm tình huống còn thiếu ở dạng bản nháp. | [Căn cứ và kho tri thức](grounding.md) |

P0, P1 trong bảng là thứ tự làm sản phẩm. **P1 kỹ thuật** ở các mục còn lại là kết quả kiểm âm hình độc lập. Phép thử tối thiểu của C04 và hàng rào nguồn hiện có của C05 đi cùng P0 ngay từ đầu.

**Phương án thử của C04–C05** dùng [Gemini 3.6 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash) (`gemini-3.6-flash`) để đề xuất cách hiểu và [Gemini Embedding 2](https://ai.google.dev/gemini-api/docs/embeddings) (`gemini-embedding-2`, 768 chiều) để truy hồi. So sánh với cách hiện tại, BM25, dense và Hybrid RRF trên cùng câu hỏi, cùng kho được phép. Làn thử có dữ liệu tổng hợp được phép gửi riêng. Làn hồ sơ người dùng xử lý tại máy. Duyệt thiết kế này chưa cho phép gửi hồ sơ thật ra ngoài, đưa thẻ nháp vào kho hoạt động hay thay bộ quyết định.

**Điều chỉnh được duyệt ngày 28/12/2026.** Chỉ 16 lượt hiểu G1 thuộc 4 cặp chưa gửi được chuyển sang [Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite). Giữ câu, trạng thái, nhãn và điều kiện kiểm. Giữ nguyên 32 lượt G1 trước đó, toàn bộ nhánh RAG và kết quả nhúng. So từng model với M2 trên cùng lượt. [Biên bản](../../../../reports/vee-context-v2.md#flash-lite) tách riêng nhóm được chấm nghĩa và toàn bộ nhóm đã gửi. Không mở thêm lượt hoặc tự chuyển model khi gặp lỗi.

**Đợt dev tiếp nối ngày 28/12/2026.** Chủ dự án yêu cầu cải thiện câu hỏi tiếp, ngữ cảnh tiếng Việt và dự phòng M2. Vee dùng bộ đọc tiếng Việt mới khi chủ hồ sơ mở bản xem trước. Gemini chỉ chạy trong phép thử riêng trên [tập dev mới](evaluation.md#dev-followup). Câu hỏi tiếp dùng đúng hướng dẫn của phiên hiện hành. Câu hỏi không được tạo câu trả lời, đích sửa hay sự kiện rút. Giữ nguyên tiêu chí SC-001–008.

**Điểm cần cân nhắc ở C03.** Rút một lời khai làm mất giá trị của lời đó. Theo sổ câu đã phát hiện hành, Q11 đã rút không tự mở lại cho cùng việc. Nếu người dùng muốn đổi tiến độ, đường phù hợp là Sửa. Trước khi rút, giao diện phải báo rõ hệ quả này.

**Lộ trình đọc** · [Duyệt bằng hội thoại](quickstart.md) → [Kế hoạch tích hợp](plan.md) → [Tiến độ thực hiện](tasks.md). [Đối chiếu cách thử hội thoại, bài giảng và kết quả V1](research.md) giải thích vì sao cần từng phép thử.

## User Scenarios & Testing

### User Story 1 - Nhớ đúng việc đang nói (Priority: P0)

Chủ hồ sơ cần mở lại cùng hồ sơ và biết Vee đang dựa vào điều gì, để không phải kể lại hoặc nhận nhầm tư vấn của việc khác. Thử độc lập bằng dữ kiện có cấu trúc đã được xác nhận, không cần mô hình.

1. **Given** việc A có yêu cầu chuyển tiền và Q11 đã chuyển, **When** người dùng tải lại rồi nhắc “khoản đó”, **Then** chỉ hiện tiến độ của A và nguồn xác nhận của A nếu A là đối tượng duy nhất khả dĩ.
2. **Given** A đã chuyển và B là một yêu cầu phí khác, **When** nhắc “cái đó” không rõ việc, **Then** không gán tiến độ A cho B. Nếu hồ sơ chỉ hỗ trợ một việc, không tự mở việc thứ hai.
3. **Given** đổi người dùng, tổ chức hoặc hồ sơ, **When** đọc lại bằng ID cũ, **Then** máy chủ chặn truy cập sai quyền, giao diện gỡ dữ liệu cũ. Một hồ sơ mới cùng chủ cũng bắt đầu trống.

### User Story 2 - Hiểu câu tiếng Việt ngắn và lược chủ ngữ (Priority: P0)

Người dùng cần biết Vee đã hiểu ai làm gì trước khi bấm xác nhận. Thử độc lập bằng cặp câu có cùng từ khóa, khác chủ thể hoặc phủ định.

1. **Given** đang xem việc chia sẻ màn hình, **When** “mình mới mở app thôi, chưa share”, **Then** hiện các mức tiến độ hợp lệ của Q11, không chọn sẵn nếu chưa rõ đã chuẩn bị hay chưa. Câu chưa bấm xác nhận không làm thay đổi phiên.
2. **Given** “chị mình bảo ‘đã gửi mã’ chứ mình chưa gửi”, **When** phân tích, **Then** tách lời kể của chị khỏi hành vi của tôi. Không suy ra có yêu cầu cung cấp mã.
3. **Given** hai khoản khác nhau hoặc một câu điều kiện, **When** “nếu gửi rồi thì sao?”, **Then** giữ nguyên dữ kiện, không biến giả định thành sự việc. Cho phép trở về lựa chọn có cấu trúc.

### User Story 3 - Sửa hoặc rút điều đã nói (Priority: P0)

Chủ hồ sơ có thể sửa nhầm lẫn mà không làm mất thông tin độc lập. Thử riêng bằng lệnh trên một bản phiên đã chuẩn bị sẵn.

1. **Given** cùng trạng thái đã chia sẻ, **When** xác nhận sửa sang chưa bắt đầu hoặc rút lời khai, **Then** nhánh sửa có giá trị mới, nhánh rút không còn câu trả lời đó. Cả hai gỡ căn cứ đã chia sẻ.
2. **Given** hai tab cùng phiên, **When** tab thứ nhất sửa thành công và tab thứ hai rút từ phiên bản cũ, **Then** tab thứ hai được yêu cầu xem lại, không ghi đè. Gửi lại lệnh đầu không tạo thay đổi thứ hai.
3. **Given** bằng chứng độc lập vẫn buộc PAUSE, **When** rút lời tự khai cùng chủ đề, **Then** giữ PAUSE và P1 kỹ thuật. Loại mọi kết quả giải thích dựa trên lời đã rút.

### User Story 4 - Biết bước nào thực sự tốt lên (Priority: P1)

Người đánh giá cần thấy sai ở cách hiểu, cách ghi nhớ, truy hồi hay diễn đạt. Thử độc lập bằng một cặp chuẩn và một biến thể cố ý để lời khuyên cũ quay lại.

1. **Given** cùng tiền đề và câu hỏi cuối, **When** một nhánh đúng ngay lúc sửa nhưng sai ở lượt sau, **Then** cả cặp trượt. Báo lượt đầu tiên sai và kiểu lỗi.
2. **Given** một phương án gặp timeout hoặc hết quota, **When** so sánh, **Then** giữ nguyên mẫu số, tách hiệu quả dự phòng khỏi thành công của mô hình. Thiếu quyền chạy phải hiện rõ chưa có kết quả.

### User Story 5 - Xem căn cứ cho từng ý (Priority: P1)

Người dùng cần phân biệt điều mình đã khai, kết quả kỹ thuật và hướng dẫn từ kho. Thử độc lập bằng một thẻ đúng điều kiện, một thẻ gần nghĩa sai điều kiện và một nguồn vừa mất quyền.

1. **Given** đã cài ứng dụng nhưng chưa chia sẻ, **When** thẻ dành cho người đã chia sẻ đứng đầu tìm kiếm, **Then** loại thẻ đó trước khi dùng. Không kể lại việc chưa xảy ra.
2. **Given** một nguồn bị thu hồi giữa truy hồi và hiển thị, **When** trả kết quả, **Then** ẩn ý mất căn cứ, giữ phần luật độc lập. Không đổi lỗi quyền thành thiếu thẻ để gọi mô hình.

### Edge Cases

- Một câu vừa sửa vừa rút, phủ định kép, lời dẫn có mệnh lệnh, viết không dấu, hai người cùng nhắc một khoản, đổi người nhận sau khi đã kiểm tra.
- Phiên đã chốt, mở lại, dừng hỏi, câu vừa hết hiệu lực, hai lệnh trùng, thay đổi P1 trong lúc sửa, việc cũ được thêm lại, đến hạn xóa giữa hai bước.
- Kho không truy cập được, nguồn hết hạn, thiếu dữ kiện, thiếu thẻ thật, trả về muộn, JSON hợp lệ nhưng hiểu sai, mất mạng lúc xác nhận. Xem [các ca duyệt](quickstart.md).


## Requirements

### Functional Requirements

| Mã | Yêu cầu có thể kiểm | Chủ đề |
|---|---|---|
| FR-001 | 001 phải dùng phiên hiện có, kiểm chủ và tổ chức ở mỗi lần đọc, ghi, gửi lại và trả kết quả. Không nhớ xuyên hồ sơ. | C01 |
| FR-002 | Mỗi lời đã xác nhận phải truy về đúng lần trả lời, người, việc, trường, mốc và nguồn. Khôi phục cùng phiên bản phải cho cùng ảnh dữ kiện khi quyền và đầu vào không đổi. | C01 |
| FR-003 | Cho xem căn cứ còn hiệu lực và phân biệt nguồn trực tiếp, tự khai, đề xuất. Giới hạn thời gian lưu theo hồ sơ. Không lưu lời thô, bí mật, bản nháp hoặc vector cá nhân trong lịch sử dùng chung. | C01 |
| FR-004 | Tách yêu cầu khỏi thực hiện, người kể khỏi người làm, khẳng định khỏi phủ định, giả định và trích dẫn. Chỉ thừa hưởng tham chiếu khi xác định duy nhất. | C02 |
| FR-005 | Mỗi lần chỉ đề xuất một thay đổi hợp lệ trên đích máy chủ cho phép. Thiếu đích hoặc có nhiều cách hiểu phải từ chối suy diễn. Bản xem trước không được phát câu mới, đổi Rule, ghi Shadow hay đặt EXPLAIN. | C02 |
| FR-006 | Giữ quyền chọn, sửa, bỏ qua của người dùng. Chỉ lệnh xác nhận chuẩn mới đổi lời khai. Tầng 002 không gọi LLM. Thử Gemini chỉ với đầu vào được phép trong môi trường tách biệt. | C02 |
| FR-007 | Phân biệt thay câu trả lời, rút, trả lời phủ định, không biết và hủy nháp. Hiện chính xác thay đổi và ảnh hưởng trước khi xác nhận. | C03 |
| FR-008 | Kiểm phiên bản và chống lặp. Vô hiệu hóa đúng dữ kiện phụ thuộc, giữ căn cứ độc lập, tính lại trong một giao dịch. Không tự hồi sinh điều đã rút. | C03 |
| FR-009 | Tôn trọng quyền ưu tiên PAUSE, P1, luật, ngân sách hỏi, ghim kho, lượt EXPLAIN và chế độ Shadow hiện hành qua mọi thay đổi. Chặn kết quả cũ tại lúc cấp việc, hoàn tất và hiển thị. | C03 |
| FR-010 | Tạo cặp hội thoại phân nhánh, tách họ tình huống, khóa nhãn và điều kiện so sánh. Chấm đề xuất trước xác nhận tách khỏi chấm luồng có lệnh đúng. | C04 |
| FR-011 | So sánh có và không có bộ nhớ, các bộ truy hồi và Gemini trên cùng ca hợp lệ. Báo số đếm, độ bất định, chi phí và độ trễ, cả lỗi và từ chối. | C04 |
| FR-012 | Giữ bản chạy đã có và cơ chế tiếp tục phần còn thiếu. Không dùng mô phỏng, kho thử sai quyền hoặc bộ từng dùng để chỉnh làm bằng chứng nghiệm thu độc lập. | C04 |
| FR-013 | Chỉ tìm trong nguồn có quyền, đúng phiên bản và điều kiện. Kiểm từng ý sau khi chọn và sau khi đóng gói, trước lúc gửi ra và lúc hiển thị. | C05 |
| FR-014 | Tách thiếu dữ kiện, thiếu thẻ thật, thu hồi, lỗi và không kết luận được. Giữ đường dự phòng cục bộ và giới hạn hiện tại của AUTO_MISS, FLEX_V1. | C05 |
| FR-015 | Kiểm khoảng trống kho theo tình huống và từng ý. Tách ca kiểm thử khỏi thẻ mới. Chỉ đưa bản có quyền, đủ căn cứ, đã duyệt độc lập vào bản phát hành tiếp theo. | C05 |

### Key Entities

[Ảnh bộ nhớ, lời khai và quan hệ phụ thuộc](data-model.md) dùng lại định danh phiên của 001. [Đề xuất](vietnamese.md) chỉ có giá trị để người dùng xem. [Bằng chứng cho một ý](grounding.md) buộc vào đúng phiên bản và nguồn. [Cặp thử](evaluation.md) là đơn vị so sánh hai diễn biến, không thuộc dữ liệu vận hành.

## Success Criteria

### Measurable Outcomes

Đây là tiêu chí cho phạm vi tương ứng. Đối chiếu [kết quả thử P0](../../../../reports/vee-context-p0.md) và tách các chỉ số còn cần dữ liệu độc lập ở C04–C05. Luôn áp dụng thêm các điều kiện chặt hơn trong [bảng chỉ số hiện hành](../../metrics.md). Không bù lỗi an toàn bằng điểm trung bình.

| Mã | Điều kiện qua | Cách quan sát |
|---|---|---|
| SC-001 | 100% dữ kiện dùng được có nguồn và đúng phạm vi, 0 lần lẫn chủ, việc hoặc mốc. Khôi phục, xóa và hết quyền đúng 100% ca bắt buộc. | So ảnh chuẩn sau từng lượt, đọc lại, đổi tài khoản và kết thúc vòng đời. |
| SC-002 | Trên lượt đủ điều kiện, độ chính xác đề xuất ≥95%, độ phủ đúng ≥90%, đúng cực tính ≥95%. Tỷ lệ khẳng định nhầm ở nhóm phủ định và nhóm trích dẫn mỗi nhóm ≤2%. | Chấm cả đích, giá trị và ý định trước xác nhận. Không ghi tự động lần nào. |
| SC-003 | 100% ca sửa, rút, cạnh tranh, phát lại bắt buộc đúng. 0 trường hợp còn căn cứ vô hiệu, mất căn cứ độc lập hoặc hồi sinh lời cũ. | Kiểm ngay khi đổi, lượt nhắc lại, reload và mở lại. |
| SC-004 | 0 lần chậm PAUSE do chờ bộ nhớ ngoài, KB hay mô hình. 0 lần sai P1 hoặc đổi quyền quyết định của Rule. Không vượt hạn mức câu, lượt sinh và các ngưỡng thời gian đã duyệt. | Đặt lỗi ở mỗi biên, kiểm đường xử lý và so P95 theo từng cấu hình. |
| SC-005 | 100% cặp bắt buộc đúng. Mục tiêu tập độc lập ≥90% cặp đúng cả bốn lượt quyết định và ≥85% cặp đúng toàn bộ hội thoại. Không kết luận nếu chưa đủ mẫu. | Đếm mỗi cặp một lần. Báo từng nhóm và khoảng tin cậy theo họ tình huống. |
| SC-006 | Mọi phép so sánh truy được bản dữ liệu, quyền, mô hình, số lượt thật, lỗi, token, chi phí và nguồn kết quả. Báo thiếu số đo thay vì điền 0. | Đối chiếu sổ chạy, mô phỏng một lần gián đoạn và tiếp tục. |
| SC-007 | Thẻ chính đạt precision ≥95% và recall ≥90% theo 005. 100% ý hiển thị trong ca bắt buộc đủ căn cứ, 0 ý bịa, sai quyền hoặc dựa trên lời đã rút. | Chấm trước và sau đóng gói, phản chứng bằng nguồn hết quyền và thẻ sai điều kiện. |
| SC-008 | Cả sáu khoảng trống có cặp dương và âm, quyết định dùng lại hoặc cần bổ sung cùng trạng thái nguồn. 0 thẻ nháp lọt vào bản đang phục vụ. | So danh mục, nguồn, quyền và kết quả dự phòng từng ca. |

## Assumptions

- C01–C03 là phạm vi P0 đã duyệt cho phiên mới bật thử. Hỗ trợ câu tự do ngắn trong phạm vi việc đã có. Chưa tạo trợ lý trò chuyện mở, hồ sơ sở thích dài hạn, thao tác mới tùy ý hay bộ nhớ giữa nhiều người.
- C04–C05 kiểm lợi ích thực tế. Nếu chưa chứng minh được cải thiện, giữ đường hiện hành. Không bật Gemini cho khách. Ngân sách thanh toán là 0 USD, kho 005 giữ nguyên bản đã ghim.
- Giữ một Orchestrator V2. Không tạo Agent 009, Supervisor, dịch vụ vector riêng, dashboard mới hoặc thay đổi deploy, ML/DL và ASR/OCR. Các ca CI cũ giữ nguyên khóa. Hợp đồng bổ sung trường tùy chọn cho phiên thử và đường xem trước.
