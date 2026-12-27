# C03 · Hợp đồng xem trước, sửa và rút

[P0 · FR-005–009 · SC-001–004](../spec.md) · [API phiên đang chạy](../../contracts/session-api.md) · [Ma trận 001](../../contracts/orchestrator-local.md) · [Mô hình C01](../data-model.md)

**Phiên thử CONTEXT_V2.** [Web](../../../../backend/009-backend-foundation/contracts/web.openapi.json) và [bearer](../../../../backend/009-backend-foundation/contracts/backend.openapi.json) dùng chung đầu vào và đầu ra. Chỉ `/commands` ghi nghiệp vụ. Đường chọn tay luôn có sẵn. Không cho mô hình gọi API.

## Từ màn hình đến xác nhận

1. Người dùng chọn một dòng “Sửa” hoặc “Rút”, hoặc gõ khi đang có câu hợp lệ. Trên màn hẹp, để mỗi việc và phần trước/sau trên dòng riêng. Nút luôn có chữ, không phân biệt chỉ bằng màu. Giữ bố cục video, tùy chọn hồ sơ và nút xem kết quả của [frontend 001](../../../../frontend/001-frontend-experience/context-chat.md). Khi có cảnh báo sớm, ưu tiên hiển thị ngay theo 001 V2. Đọc bằng bàn phím và trình đọc màn hình theo thứ tự tên việc, hiện tại, sau thay đổi, ảnh hưởng, Xác nhận, Hủy. Không tự gửi khi người dùng xuống dòng.
2. Hiện cùng lúc **giá trị hiện tại**, **đề nghị**, **chi tiết sẽ mất căn cứ** và **phần độc lập được giữ** theo nhãn. Ví dụ “Chia sẻ màn hình · Đã chia sẻ → Rút lời khai. Sau khi rút, Vee chưa biết tiến độ. Yêu cầu chia sẻ vẫn còn.” Khi rút Q11, báo rõ không thể tự mở lại câu tiến độ này cho cùng việc theo hạn mức hiện hành, gợi ý Sửa nếu muốn thay giá trị. Không đoán trước kết quả thẻ. Khi có nhiều trường, cho chọn một trường, không dùng xác nhận cả chuỗi.
3. Nếu chưa rõ ý, chỉ cho chọn từ đáp án hiện có. Q07/Q11 phải được người dùng tự mở bằng `open_context` với thông tin từ `context_options`. Chờ máy chủ trả lần phát trước khi dùng. Không tạo câu để khớp câu chữ. Khi sửa đáp án đã lưu, lấy đích từ `answers[].edit_question` và quyền hiện tại.
4. Xác nhận một lần. Trong lúc gửi, khóa nút gửi lặp. Hủy nháp chưa gửi chỉ xóa tại tab. Sau khi lệnh đã gửi, mất mạng không đồng nghĩa hủy thành công. Đọc lại hoặc gửi nguyên lệnh với cùng khóa, không sinh lệnh ngược. Khi tải lại gỡ lời cũ trước khi hiển thị ảnh mới.
5. Tab đang có nháp giữ nhãn “Chưa xác nhận”. Không để phần nháp che PAUSE hoặc ngăn người dùng dừng. Ẩn phần giải thích phụ đang thay đổi tại tab đó. Chỉ hiển thị lại khi bỏ nháp và kiểm phiên hoặc nhận kết quả đúng phiên bản. Không gắn khóa toàn hệ thống vì một tab đang gõ.

## Biên API

Gốc `/api/v1/deepfake/vee/v2/sessions/{request_id}` cho bearer, thêm `/web` cho web cùng origin. Giữ kiểm chủ và tổ chức cả khi đọc, gửi lại và ngay trước trả. Mọi POST dùng `Idempotency-Key`. Web cần `Origin` và `X-CSRF-Token`. Dùng `Cache-Control: no-store`. Đầu vào đóng, từ chối khóa không biết, cấm client tự khai scope, điểm, source, Fact, rule hoặc thông tin quyền.

| Giao tiếp | Phạm vi P0 |
|---|---|
| GET phiên | Khi ghim CONTEXT_V2, có thể trả khối tùy chọn `context` gồm revision, binding mờ, nhãn dữ kiện và liên kết tới issue được sửa, quyền, lựa chọn. Không chứa văn bản gốc, lịch sử vô hiệu, ID bên thứ ba, toàn bộ đồ thị hay nội dung hệ thống. |
| POST `/context-preview` mới, cục bộ | Đọc ảnh có quyền. Nhận một trong hai dạng TEXT hoặc CHOICE. TEXT có câu ngắn và issue tùy chọn. CHOICE có issue, op và lựa chọn nếu cần để kiểm ảnh hưởng trước xác nhận thủ công. Cùng cần version, bundle và binding. Không phát câu, đặt lượt, ghi lịch sử hoặc đọc kho ngoài. |
| POST `/commands` hiện có | Với CONTEXT_V2, `answer`, `replace` và `retract` đi theo quy tắc hiện hành và bắt buộc có binding hiện tại cho cả ba lệnh, kể cả khi chọn tay. Không nhận CHOICE như một lệnh ghi. Với LEGACY giữ nguyên tải tin cũ. |
| GET kiến thức PAUSE, POST `/explanation/withdraw` | Giữ nguyên đường và ý nghĩa. Rút giải thích không rút lời khai. Rút lời khai không cấp lại quyền sinh. |

**Tương thích các thế hệ phiên.** [Backend 009](../../../../backend/009-backend-foundation/contracts/context.md) còn mô tả đường `propose/confirm/reject` ghi mã đề xuất. Bản xem trước ở đây chỉ phục vụ phiên Vee V2 của 001 và không gọi đồng thời đường đó. Xem trước không tạo bản ghi PENDING trong phiên. Nếu nguồn dữ kiện hiện hành đã có trạng thái chờ hoặc xung đột thì 001 vẫn chặn bước phụ thuộc. Không dùng `context_revision` thay cho số lệnh, revision hướng dẫn hoặc số lần chốt của hệ thống nền. Không tự chuyển dữ kiện sang kênh chuyên viên, hàng chờ chủ đề hay kho chung.

**Quy tắc bản xem trước.** Binding do máy chủ cấp cho ảnh phiên, đối chiếu lại cả khi `expected_version` trùng. Đích và ảnh hưởng tính lại từ nội dung lệnh chuẩn, không tin dữ liệu trả ngược từ preview. Nếu ảnh hoặc tập ảnh hưởng đổi thì từ chối và yêu cầu xem lại. Không bắt buộc giữ nội dung nháp để xác nhận. Chỉ lưu dấu chống lặp ngắn hạn của yêu cầu xem trước trong bộ nhớ tiến trình theo chủ và phiên, không lưu câu hay trả lại nội dung cũ. Gửi lại cùng khóa và cùng nội dung có thể tính lại nếu ảnh còn hợp lệ. Tái sử dụng khóa khác nội dung trong thời gian giữ trả 409. Sau hết hạn hoặc khởi động lại, preview có thể tính lại, vẫn không có tác dụng ghi. Không áp dụng ngoại lệ này cho biên nhận `/commands`.

**Dạng hợp lệ của preview.** Khóa chung gồm `mode`, `expected_version`, `bundle_digest` và `binding` của ảnh. TEXT chỉ thêm `text` và `issue` nếu đã chọn đích. CHOICE cần `issue` và `op` là answer, replace hoặc retract. Hai trường hợp đầu cần `selections` theo đích, trường hợp cuối cấm trường này. Không nhận text và selections cùng nhau. Gợi ý không gửi `client_event_id` của lệnh tương lai. Thời gian nháp tối đa 5 phút không hoạt động theo C01. Với preview có văn bản nhạy cảm, cho phép từ chối trước khi tạo bất kỳ dấu chống lặp nào.

**Ví dụ cho phiên mới**, dùng định danh minh họa. Câu văn chỉ đi vào bộ xử lý cục bộ. `binding` trong ví dụ được rút gọn.

```json
{
  "mode": "TEXT",
  "expected_version": 3,
  "bundle_digest": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "binding": "b3-example",
  "issue": 2,
  "text": "Tôi rút phần đã chia sẻ màn hình."
}
```

```json
{
  "decision": "SUGGEST",
  "intent": "RETRACT",
  "reason": "EXPLICIT",
  "issue": 2,
  "selections": [],
  "version": 3,
  "binding": "b3-example",
  "impact": {
    "remove": ["SCREEN_SHARED"],
    "keep": ["SCREEN_REQUEST"],
    "progress_after": null
  }
}
```

Ví dụ trên rút gọn `impact`. Giao diện đọc `before`, `after`, `removed_facts`, `kept_facts` và `closes_progress` để hiện nhãn từng phần. `spans` dùng chỉ số theo điểm mã Unicode của chuỗi NFC. Chỉ khi người dùng đồng ý mới gửi lệnh chuẩn với khóa gửi khác bước xem trước.

```json
{
  "op": "retract",
  "bundle_digest": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "expected_version": 3,
  "client_event_id": "5964fb09-1549-4759-ad5a-06c94c73b282",
  "issue": 2,
  "binding": "b3-example"
}
```

Đối chứng sửa dùng `op=replace`, `selections=["NOT_STARTED"]` và mã sự kiện mới, bắt đầu từ bản sao cùng tiền đề. Không gửi lần lượt hai lệnh vào cùng phiên bản để tạo cặp. `retract` không có selections. `replace` không nhận SKIP. Mã sự kiện, khóa và binding của hồ sơ thật không xuất hiện trong trace nội dung.


## Giao dịch ở Orchestrator V2

| Bước | Điều bắt buộc khi xác nhận |
|---|---|
| OR-T1 · Nhận lệnh | Xác thực, khóa bản phiên theo giao dịch hiện có, kiểm quyền trên hồ sơ hiện thời rồi kiểm lặp. Cùng sự kiện và nội dung trả `accepted_version` ban đầu cùng ảnh **hiện tại**. Sau đó mới xét phiên bản cho lệnh mới. |
| OR-T2 · Chiếu lại | Kiểm bản ghim, version, binding, quyền sửa, issue, thao tác, tập lựa chọn và hỗ trợ còn hiệu lực. Lập thay đổi trên bản tạm. Tính đóng phụ thuộc theo thuật toán bên dưới. Chạy lại 003 trên từng việc, ưu tiên PAUSE, rồi mới đến 004. |
| OR-T3 · Tri thức | Gỡ kết quả gắn căn cứ cũ. Với PAUSE bỏ qua tra đồng bộ. Trường hợp khác tra lại khi đủ điều kiện, kiểm lại quyền, phiên bản và không có xung đột. Một gợi ý hợp lệ có thể trả 004 tối đa một lần. |
| OR-T4 · Lượt phụ | Dùng điều kiện cũ và kiểm ràng buộc căn cứ. Ghi phiên, đáp án, ánh xạ phiên bản, biên nhận, vô hiệu dẫn xuất và trạng thái đặt lượt đủ điều kiện trong cùng giao dịch. Sau commit mới giao việc nền. Lỗi ghi thì rollback toàn bộ. Không giữ khóa trong lúc chờ mạng, embedding hay model. |

**Khi còn câu khác đang mở.** Sau sửa hoặc rút, kiểm lần phát hiện có trước khi xét phát thêm. Nếu còn hợp lệ, giữ nguyên issue và số đã phát. Nếu mất điều kiện, đóng lần đó, không hoàn lượt. Không giữ hai câu mở. Khi PAUSE hoặc stopped, dừng mọi câu chủ động. Với Q07/Q11 chỉ giữ lần tự mở hợp lệ của chủ. Không tự mở lại câu đã bị đóng khi căn cứ quay về.

**Phép sửa.** Chọn đích hiện hành của chủ. Chuẩn hóa lựa chọn cùng tập không phụ thuộc thứ tự. Nếu không đổi nội dung, giữ ID, revision căn cứ, tập con và lượt đã dùng. Áp dụng version, biên nhận theo hợp đồng lệnh thành công hiện hành. Khi đổi, đánh dấu phiên bản cũ SUPERSEDED. Tạo phiên bản mới cùng lần phát và nguồn xác nhận mới, lưu liên kết ngược. Với câu nhiều lựa chọn, so từng thành phần theo nghĩa. Giữ ID các thành phần thật sự không đổi.

**Phép rút.** Chỉ đánh dấu RETRACTED trên đáp án còn hiệu lực của người dùng. Loại đầu vào tự khai đó khỏi ảnh. Không ghi đáp án phủ định, UNKNOWN, SKIP hoặc phục hồi giá trị trước lần sửa. Không xóa bằng chứng DIRECT hay lịch sử tối thiểu theo chính sách.

**Đóng phụ thuộc.** Ở P0, lần phát được đánh số tăng dần và con chỉ được trỏ về cha có trước. [Bộ nhớ](../../../../../backend/app/vee/context_memory.py) duyệt theo thứ tự đó, nên chỉ một lượt đã đủ loại hết các con mất căn cứ. Kiểm lại toàn bộ nhóm cha, cùng thao tác, việc, vai và mốc theo [C01](../data-model.md#fact). Còn đủ căn cứ độc lập đã gắn thì giữ. Thiếu một nhóm bắt buộc thì đánh dấu INVALIDATED, loại cờ dẫn xuất và không cấp căn cứ đó cho các con xét sau. Không xóa theo quy tắc “mọi câu về sau cùng việc”. Nếu cùng một thao tác xuất hiện lại với bằng chứng mới, không tự nối đáp án đã mất. Không tự cấp lại Q11 đã thấy. Khi chưa có đường hợp lệ để xác nhận lại thì hiển thị chưa biết.

### Phản ứng theo thay đổi

| Tình huống | Phải giữ | Phải bỏ hoặc tính lại |
|---|---|---|
| Q11 SCREEN đổi DONE sang NOT_STARTED | Yêu cầu chia sẻ và Q07 | Cờ SCREEN_SHARED, thẻ đòi cờ này, phần giải thích dựa trên DONE. |
| Rút Q15 là căn cứ duy nhất của Q11 | Việc khác, Q07, sổ lần phát | Q11 lệ thuộc, cả cờ, thẻ và câu mở không còn đủ điều kiện. |
| Rút tự khai Q15 nhưng còn bằng chứng cùng lần, đã gắn độc lập | Bằng chứng độc lập và Q11 nếu còn đủ tất cả nhóm cha | Nguồn tự khai và trích dẫn cũ. Không đổi căn cứ sang sự kiện khác. |
| Đổi bên nhận làm mất phạm vi đã đối chiếu | Kiểm tra độc lập của việc khác | Kết quả xác minh riêng của đích cũ. Không tự tạo MISMATCH. |
| Thêm lời phủ định trái DIRECT | Cả hai nguồn còn quyền, P1 kỹ thuật | Tính xung đột theo 003. Không hạ PAUSE còn căn cứ. |
| Rút sau khi chốt | Từ chối cho tới khi chủ chọn mở lại | Sau reopen giữ stopped, seen, asked và ngân sách cũ. Không khởi động lại lượt tự động. |

## Lỗi và cạnh tranh

- **404** theo 001 khi hồ sơ bị xóa, hết hạn, sai chủ hoặc tổ chức. Không trả chi tiết phiên. **409** với mã hiện hành cho sai bundle, phiên bản cũ, sự kiện xung đột, câu đóng, đáp án đã mất, phiên chốt hoặc điều kiện kỹ thuật chưa đạt. Dùng `VEE_CONTEXT_CHANGED` cho binding cũ ở phiên thử. Không ghi, gỡ nháp, đọc lại nếu còn quyền.
- **422** cho hình dạng sai, lựa chọn cấm hoặc vượt giới hạn. Không phản chiếu giá trị. **503** cho trạng thái không thể đọc an toàn. Dừng chức năng bổ sung. Không dựng câu trả lời giả. Lỗi ngữ nghĩa của câu hợp lệ trả kết quả CHOOSE hoặc READ_ONLY, không biến thành lỗi máy chủ.
- Hai lệnh khác ID cùng version chỉ một lệnh được chấp nhận. Replay lệnh thành công sau một sửa tiếp theo không được trả ảnh cũ. Khác nội dung cùng mã trả xung đột. Không vẽ lại nháp đã hủy do phản hồi preview chậm.
- Trên mỗi lần gửi mới, đổi việc, nhận phiên bản mới hoặc mất quyền, tăng số thứ tự yêu cầu tại tab và hủy lượt đọc cũ. Khi nhận phản hồi so quyền, request, thứ tự và binding trước khi hiển thị. Khi tab lấy lại tiêu điểm, kiểm GET trước khi giữ phần bổ sung. Không hứa thu hồi tức thời dữ liệu đã hiển thị trên một thiết bị ngoại tuyến.


## Các giới hạn không được đổi

- **P1 và PAUSE.** 003 giữ thứ tự PAUSE, VERIFY, INSUFFICIENT, NO_MATCH và thứ tự luật đang ghim. Trả PAUSE ngay cả khi P1 đang chờ. Không chờ preview, thẻ, embedding hay Gemini. Trả `knowledge=null`, chỉ đặt `knowledge_deferred=true` theo điều kiện hiện hành. Sau khi đã thấy cảnh báo, GET `?include_pause_knowledge=true` kiểm lại phiên, quyền, nguồn. Không gọi sinh. Không bỏ chặn `VEE_TECHNICAL_PENDING` cho lệnh mà m20 yêu cầu đã gắn kết quả.
- **004.** Tối đa một câu chủ động mở, tối đa ba lần phát trong cả hồ sơ. Không hoàn lượt vì sửa, rút, bỏ qua, dừng, PAUSE hay hết hiệu lực. Kiểm lại câu còn mở. Chỉ xét phát câu mới sau khi giao dịch đã xác định được ảnh mới và đường 001 cho phép. Không phát lại câu đã thấy. Q07 và Q11 do chủ mở, không kích chuỗi hỏi chủ động. Không dùng “xác nhận” để hỏi thêm dữ kiện ngoài điều người dùng vừa đề nghị.
- **AUTO_MISS.** Tối đa một lần đặt trong hồ sơ theo [hợp đồng hiện hành](../../contracts/orchestrator-local.md). Trong luồng người dùng, chỉ `answer` hoặc `replace` thật sự đổi căn cứ, không SKIP, trước lần chốt đầu, không dừng, không còn câu mở, đúng VERIFY, đủ căn cứ, tra hoàn chỉnh MISS/NO_CARD và qua toàn bộ cổng cũ mới được xét. `EVIDENCE_UPDATE` là đường máy chủ riêng theo 001. Không cấp từ TEXT, GET, replay, retract, reopen hoặc việc P1 chỉ đổi trạng thái. Không dùng Gemini thử nghiệm để tiêu lượt này.
- **Xử lý bất đồng bộ.** Xác minh tại đặt, lấy việc, hoàn tất và đọc. So bản ghim, quyền, revision căn cứ, tập fact ID và tiến độ thực sự hỗ trợ kết quả. Kiểm riêng cờ xung đột, thiếu quyền và đang chờ thay vì chỉ đọc `Scope.signals`. Binding của UI có thể đổi do P1, còn khóa diễn giải chỉ đổi khi căn cứ liên quan đổi. Tôn trọng lượt đã đặt trước chốt nếu 001 còn cho phép. Khi mất điều kiện thì gỡ, bỏ kết quả muộn, không trả lại lượt. Không áp dụng quy tắc “khác version luôn hủy” cho công việc được phép đi qua finalize.
- **006, Shadow và 008.** Giữ [FLEX_V1](../../../006-agent-response-templates/generation-contract.md), dự phòng V2 và kiểm quyền nguồn. Shadow chỉ đổi theo đầu vào hợp lệ của chính nó. Dùng mã bước và lý do hiện có nơi phù hợp. Không ghi câu văn, đoạn hỗ trợ, prompt, fact ID thật, mã bí mật hoặc phản hồi mô hình vào trace.
