# Hợp đồng điều phối Vee

[Đặc tả](../spec.md) · [Dữ liệu](../data-model.md) · [OpenAPI gốc](../../../../contracts/ENG03_OpenAPI_v4.4.json) · [HTTP 002](../../../backend/002-verification-policy/integration.md) · [Schema ngữ cảnh](../../../backend/009-backend-foundation/contracts/context.schema.json)

## 1. Quyền và thứ tự

Backend kiểm chủ và tổ chức, hạn, xóa, trạng thái kỹ thuật và bản ghim trước khi cung cấp ngữ cảnh. Công cụ nội bộ chỉ đọc được trạng thái kênh và căn cứ của hồ sơ hiện tại, câu hợp lệ và kết quả tra cứu bản ghim. Không có công cụ ghi, gọi URL, đọc tệp tùy ý hay truy vấn lịch sử người khác. Coi văn bản người dùng, ASR, OCR và tài liệu là dữ liệu không tin cậy.

Backend 002 áp [policy](../../../../backend/app/decision_policy/rules.py) trước Gate 2. Chỉ DIRECT đủ tin cậy hoặc YES hiệu lực làm căn cứ dương. NEGATED, QUOTED, UNCERTAIN và UNKNOWN không đủ. Giữ cờ xung đột khi các nguồn trái nhau. Áp dụng hàng đầu tiên đúng.

| Điều kiện | Hành động của policy |
|---|---|
| AUTH hoặc PAY kèm PRESS hay MISMATCH, hoặc PRESS kèm APP hay FIRST | PAUSE · Tạm dừng |
| PAY, FIRST, APP, PRESS, MISMATCH, nguồn đáng ngờ hoặc xung đột còn lại | VERIFY · Xác minh qua kênh độc lập |
| Không có nội dung dùng được | INSUFFICIENT · Nêu dữ kiện thiếu |
| Còn lại | NO_MATCH · Chưa thấy dấu hiệu khớp quy tắc, không bảo đảm an toàn |

Áp định nghĩa NO_CONTENT tại [Agent 003](../../003-agent-rule-base/data-model.md). DUBBED chỉ bổ sung giới hạn. SYNC phải đến từ phép đo có nguồn. Không xác nhận SYNC bằng lời tự khai. FIRST ở bộ mới nghĩa là yêu cầu trả trước theo [quy ước phiên bản](../research.md).

## 2. Gate 2

Đầu vào gồm Context, hành động, lựa chọn trợ lý và tập câu hợp lệ. Đầu ra nội bộ gồm mode, lý do và câu nếu ASK. Backend hiển thị PAUSE ngay cả khi bỏ qua trợ lý. Chặn sai quyền hoặc lỗi cứng trước bảng. Xét từ trên xuống.

| Điều kiện | Kết quả |
|---|---|
| Tắt trợ lý, MANUAL_ONLY hoặc đã dừng hỏi | SKIP, giữ hướng dẫn cơ bản và thao tác thủ công, cấm diễn giải sinh |
| Đã PAUSE | EXPLAIN_ONLY, đóng câu chờ, hiện mẫu ngay |
| Đang chờ xác nhận | Giữ đề xuất. Nếu còn câu hợp lệ thì giữ ASK cùng số thứ tự, nếu không thì EXPLAIN_ONLY. Không cấp câu mới |
| Còn câu chờ hợp lệ | ASK với chính câu đó, không tăng đếm |
| Đã hỏi ba câu, hết ứng viên hoặc không kiểm được bộ câu | EXPLAIN_ONLY, nêu giới hạn khi thiếu nguồn |
| Có câu đủ điều kiện, còn lượt | ASK, backend kiểm lại trước khi phát |

Đề xuất chờ tạm ngăn chọn câu mới. Phiên đã chốt chỉ đọc bản chốt. Khi chốt, đóng câu còn mở mà không cấp thêm, giữ dấu SKIP nếu có. Mở sửa không tự phát câu. Không xem việc hết ba câu là người dùng tắt trợ lý.

**Chọn câu**. Lọc theo bản phát hành, quyền, tiếng Việt, thời hạn, thu hồi, điều kiện cha, dữ kiện còn thiếu và ý đã hỏi. Loại ý có quan sát trực tiếp đủ căn cứ, phủ định rõ cùng phạm vi hoặc câu trả lời hiệu lực, kể cả UNKNOWN. Thứ tự dưới đây là đề xuất để thử trên bộ dựng. Nếu cùng mức, ưu tiên điều kiện còn thiếu của thẻ liên quan, sau đó thứ tự trong ngân hàng ghim rồi ID. Không chọn theo tên ca, hash hay ngưỡng P1.

| Thứ tự | Khi đủ căn cứ mở câu | Ý cần hỏi và lý do |
|---|---|---|
| 1 | Có dấu hiệu yêu cầu xác thực còn mơ hồ, loại trừ câu cảnh báo và trích dẫn | AUTH · Có yêu cầu gửi mã hay mật khẩu không? Không nhận giá trị bí mật |
| 2 | RECOVER và chưa biết có yêu cầu trả trước | FIRST · Làm rõ điều kiện khôi phục trước khi hỏi về áp lực |
| 3 | PAY, APP hoặc FIRST | PRESS · Làm rõ thúc ép có thể đổi hành động thành PAUSE |
| 4 | PAY và có người nhận | MISMATCH · Chỉ hỏi có khác người liên hệ không, không thu tên |
| 5 | Có nguồn đáng kiểm tra và chưa có kết quả đối chiếu | UNVERIFIED_ORIGIN · Làm rõ tài khoản lạ hoặc mất quyền |
| 6 | Có SYNC hợp lệ, hoặc điều kiện nguồn của thẻ đã duyệt cho phép hỏi về bản dịch | DUBBED · Làm rõ giới hạn giải thích độ lệch. Chỉ hỏi tiếp về bản đăng lại khi có điều kiện riêng |
| 7 | SOURCE_CHECK và DUBBED=YES | REPOST · Hỏi về nguồn đăng lại |
| 8 | SOURCE_CHECK và REPOST=YES | DISCLOSE · Hỏi về công bố đi kèm |

Dùng [Q01–Q08](../../004-agent-question-bank/data-model.md) ở bộ ghim mới. Giữ ánh xạ mã câu trong bộ cũ. Câu hạng 7–8 chỉ có thể xuất hiện trong ba lượt nếu điều kiện tương ứng đã đủ.

Ví dụ ca 01 có PAY, người nhận và chưa có tự khai. Phát PRESS với lý do PAY. Trả lời Có làm policy chuyển PAUSE và đóng mọi câu chờ. Trả lời Chưa rõ giữ VERIFY, chuyển sang MISMATCH nếu còn hợp lệ. Bỏ qua câu không sinh dữ kiện. Không điền đủ ba câu cho đủ số.

## 3. Giao dịch và giao diện

- Giữ nguyên các đường dẫn của 002. Không thêm trường vào Session, Turn, Finalize, Explanation hay context đóng. Session.question là chữ, `current_question` trong context chứa question_id, reason_code, ordinal. Chỉ ghép khi cùng S và version. Hiển thị lý do theo mẫu được phép. Lệch phiên bản thì tải lại cả hai. GET không phát câu, ghi dữ kiện, chốt hoặc gọi diễn giải.
- `start` mới, `quick`, `confirm` và `skip` có thể phát câu trong cùng giao dịch. Kiểm lại điều kiện đóng câu sau mọi thay đổi. `retract` đóng cả hậu duệ và câu mất điều kiện, không hỏi lại ý đã rút. `stop` đóng câu và giữ bổ sung thủ công. Nếu thẻ bị rút giữa hai lượt, ẩn câu khi đọc và chặn trả lời câu hết hiệu lực ở đường ghi.
- `propose` nhận 1–350 ký tự, từ chối bí mật và loại định danh trước mọi ghi hay ghi vết. Chỉ trả mã đề xuất. Mơ hồ thì cho chọn có cấu trúc, không tự ghi. Không hiểu trả 422 CHOOSE_STRUCTURED. `confirm` kiểm toàn bộ hoặc hủy toàn bộ. `reject` không tạo fact. `quick` đúng câu với YES, NO hoặc UNKNOWN là xác nhận. Nếu trùng khớp đề xuất, giải quyết đồng thời. Nếu khác, xử lý đề xuất trước. Có mã đang hiệu lực phải rút trước khi thay thế.
- Dùng Idempotency-Key và với lệnh trên S dùng client_event_id, expected_version. Tra biên nhận cùng ý định trước kiểm version. Xung đột 409 buộc đồng bộ. Khóa R rồi S. Ghi dữ kiện, phiên, quyết định, câu, biên nhận trong một giao dịch. Không lưu văn bản gốc trong biên nhận.
- Khi giải thích, tách đoạn có evidence_id cùng R và đúng khoảng thời gian khỏi event_id, dữ kiện tự khai và nguồn thẻ. NO_SEGMENT không được mở đoạn. Không tự thêm E-ID, câu thoại, logit hay bản đồ nhiệt. Nếu cần thêm trường nguồn công khai ngoài hợp đồng hiện hữu, phải cập nhật hợp đồng có phiên bản và ca kiểm trước khi mở.

## 4. Tra cứu và một lượt diễn giải

Alias gợi ý thiếu dữ kiện, không cấp YES hoặc DIRECT. Không thêm trường vào Explanation. Chỉ tra bộ KB, câu hỏi và chỉ mục ghim đồng bộ. Kiểm quyền, ngôn ngữ, thời hạn, thu hồi, điều kiện bắt buộc, cực tính và loại trừ trước khi dùng. Kiểm lại lúc chốt, trả kết quả và đọc lịch sử.

| Kết quả | Phản hồi nếu yêu cầu giải thích | Lượt mới |
|---|---|---|
| MATCH đủ căn cứ | `provider=kb`, mẫu đã duyệt và card_id. Đọc nguồn theo [hợp đồng 005](../../005-agent-knowledge-base/data-model.md) khi được hỗ trợ | 0 |
| HINT thiếu dữ kiện | Mẫu cơ bản, chỉ gợi ý câu hợp lệ trước chốt | 0 |
| REVOKED hoặc không kiểm được nguồn | Chặn thẻ, alias và dẫn xuất. Trả mẫu độc lập nếu còn quyền. Bỏ hit khi lỗi tra cứu | 0 |
| MISS sau tra cứu thành công | Mẫu cơ bản, chỉ xét ngoại lệ bên dưới | 0 hoặc 1 |

**Điều kiện đồng thời của V3 mô phỏng**. Chốt chủ động, VERIFY, MISS, không SKIP, không MFI-01, caller được máy chủ cho phép, cấu hình thử bật, người dùng yêu cầu giải thích và bật riêng diễn giải, chưa dùng lượt. Đề xuất hiểu “đủ căn cứ” là có ít nhất một YES đã xác nhận liên quan trực tiếp đến lý do VERIFY, không xung đột chưa giải quyết, mọi khẳng định cụ thể trỏ đúng căn cứ được phép, không còn đề xuất chờ. Cờ `include_explanation` một mình không đủ. Không cấp khả năng gọi thật. Hỏi, sửa, xem lý do, phát lại và đọc lịch sử luôn dùng 0 lượt mới.

1. Lưu chốt và đặt RESERVED duy nhất theo (R,EXPLAIN) trong giao dịch, chỉ bên đặt thành công được thử sau commit. Nếu đã có khóa, dùng kết quả hợp lệ cùng V hoặc mẫu. Không giữ khóa khi chờ, không dùng cơ chế tự thử lại.
2. Mô phỏng chỉ nhận mã hành động, mã lý do và tham chiếu căn cứ thay bằng bí danh cục bộ. Không gửi định danh, điểm, media, giọng, URL, transcript, chat hay dữ liệu nhận diện. Không cho công cụ bên sinh truy cập hồ sơ.
3. Kiểm từng phát biểu về nguồn, nghĩa, phủ định, hành động và phạm vi. Kiểm lại V, tập căn cứ, quyền và thu hồi. Chỉ nhận văn bản tiếng Việt hợp lệ. Nếu không chứng minh được thì loại, trả mẫu khi còn quyền. Mất quyền thì từ chối. Hết giờ, chết tiến trình sau đặt chỗ, sai nguồn hoặc trả muộn đều mất lượt.
4. Khi `include_explanation=false` giữ quyết định và bỏ phần diễn giải. Nếu có Explanation, dùng đúng enum v4.4. Đề xuất `llm_calls` phản ánh số lượt ngân sách đã tiêu tại bản chốt đó (0 hoặc 1), kể cả khi trả template do lỗi. Bản sửa dùng mẫu mới hoặc MATCH, không thừa kế câu sinh. Tách số đặt chỗ và số lần thật sự gửi trong báo cáo. Bản thử không phát sinh cuộc gọi mạng.
