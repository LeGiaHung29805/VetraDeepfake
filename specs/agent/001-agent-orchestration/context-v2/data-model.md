# C01 · Conversation Memory theo hồ sơ

[P0 · FR-001–003, FR-008–009 · SC-001, SC-003–004](spec.md) · [API hiện có](../contracts/session-api.md) · [Dữ liệu 002](../../002-agent-data-foundation/spec.md) · [Sửa và rút](contracts/revision.md)

**Người dùng thấy gì?** Trong cùng hồ sơ có mục “Vee đang dựa vào đâu?”. Mỗi dòng ghi việc, chi tiết, trạng thái và nguồn theo cách đọc thông thường. Chẳng hạn “Chia sẻ màn hình · Bạn cho biết đã chia sẻ · Sửa · Rút”. Tách dòng “Có yêu cầu chia sẻ” khỏi “Bạn đã chia sẻ”. Chỉ hiển thị nút trên lời khai còn quyền sửa. Bằng chứng trực tiếp có nhãn nguồn riêng. Không trình bày điểm Shadow, suy đoán hoặc đoạn nháp như sự thật.

## Một nguồn ghi và ba lớp dữ liệu

| Lớp | Nguồn có thẩm quyền | Lưu ở đâu, dùng đến khi nào |
|---|---|---|
| Gốc | 001 giữ phiên, lần phát câu, đáp án, biên nhận. 002 chuẩn hóa nguồn. P1 và chứng cứ độc lập do máy chủ đọc. | Dùng kho phiên hiện hữu cùng chính sách hồ sơ. Mọi thay đổi nghiệp vụ đi qua giao dịch của 001. |
| Ảnh làm việc | Chiếu lại theo khóa và quan hệ dưới đây. Chỉ chứa mã còn hiệu lực, bằng chứng còn quyền, lần phát còn mở và việc đang xét. | Dựng trong yêu cầu. Đọc lại phải tạo được cùng kết quả. Không gửi toàn bộ hội thoại vào tìm kiếm. |
| Nháp | Câu người dùng đang gõ, đoạn căn cứ, gợi ý và phần xem trước ảnh hưởng. | Chỉ trong bộ nhớ tạm của tab và thời gian xử lý tại dịch vụ Vee cục bộ. Không tự lưu. Hủy khi đổi phiên bản, việc, quyền, tab đóng, đăng xuất hoặc sau 5 phút không hoạt động, tùy điều kiện nào tới trước. |

`MANUAL` là lời thoại được nhập để xem xét. Lời khai người dùng chỉ trở thành `SELF_REPORT` từ lựa chọn hợp lệ đã xác nhận. Một ý đọc được trong văn bản, dù ngôn ngữ rất rõ, không được nâng thành `DIRECT` trong hồ sơ. Bằng chứng độc lập đi qua [hợp đồng dữ kiện](../../002-agent-data-foundation/data-model.md). Giữ nguồn và quan hệ trùng lặp của chúng.

## Từ điển logic

[Phiên thử](../../../../backend/app/vee/context_memory.py) lưu mã trong ảnh bất biến `vee_session_versions` hiện có. Không cần migration mới. Mỗi hàng gắn với một hồ sơ. `memory.facts` là các giá trị đang có căn cứ. `closed` giữ mã và trạng thái đóng của lần thay đổi gần nhất. Đọc các phiên bản liên tiếp để truy lịch sử. `issue_support` giữ những căn cứ đã có khi phát câu hỏi. Câu mới cùng mã không thể dùng lại căn cứ của lần trước. Tên dạng `Entity.field` dùng chung với [công việc](tasks.md).

<a id="memory"></a>

### Memory

| Trường | Quy tắc |
|---|---|
| `Memory.scope` | Khóa nội bộ gồm tổ chức, chủ hồ sơ, `request_id`. Lấy từ xác thực và bản ghi máy chủ. Một hồ sơ có tối đa một phiên V2. Không nhận tổ chức hay chủ từ văn bản. |
| `Memory.profile` | Ghim `LEGACY` hoặc `CONTEXT_V2` lúc tạo phiên. Thiếu trường đọc theo LEGACY. Không đổi giữa chừng. Đây là trục bộ nhớ riêng, không ghi đè profile STANDARD, m17 hoặc AUTO_MISS. Ghim bộ câu, luật, bản kho, cấu hình EXPLAIN và chính sách hiện hành theo 001. |
| `Memory.version` | Số nguyên từ 0. Lệnh hợp lệ theo giao thức phiên tăng đúng một lần kể cả lệnh thay bằng cùng lựa chọn. GET, xem trước, lệnh bị bác, gửi lại và kết quả trễ không cấp số mới. |
| `Memory.context_revision` | Từ 0. Đặt bằng version vừa nhận khi tập lời khai có nghĩa, quan hệ hỗ trợ hoặc trạng thái lệ thuộc thay đổi. Không tăng vì sửa nháp, xem lại, dừng, mở câu, chốt hay thay y hệt. |
| `Memory.binding` | Ràng buộc máy chủ gồm scope, profile, version, context_revision, dấu căn cứ hiện hành từ 002/P1, bản ghim, quyền và hiệu lực tham chiếu. Chỉ đưa mã ràng buộc mờ ra client. Phải kiểm lại nguồn tại thời điểm dùng kể cả khi mã không đổi. |

`context_revision` theo dõi lời khai trong phiên. P1 đến muộn, quyền thay đổi hay mất nguồn có thể thay ảnh đọc **mà không có lệnh**. Vì vậy so mỗi số revision là thiếu. Không lạm dụng `risk_revision` để buộc người dùng tải lại. Shadow tiếp tục theo phép so sánh đầu vào của [Risk](../risk-score.md). Câu nguồn Q07, thao tác mở hoặc nháp không tự sinh một lần tính điểm. Sự kiện P1 không do LLM ghi.

<a id="fact"></a>

### Fact

| Trường | Quy tắc |
|---|---|
| `Fact.id` | Định danh bất biến trong scope, được cấp cho **một phiên bản** giá trị. Có thể dẫn xuất từ mã sự kiện, lần phát, vị trí trường và revision. Không dùng lại ID sau khi thay giá trị. |
| `Fact.target` | Bộ `action_ref + operation nếu có + vai trò + trường + mốc/sự kiện`. Việc, câu, lựa chọn và thao tác lấy từ máy chủ. Không dùng tên riêng, số tài khoản, quan hệ suy đoán hoặc mốc người dùng kể làm khóa. |
| `Fact.value` | Chỉ chứa mã của lựa chọn trong bundle ghim, bao gồm UNKNOWN nếu có. Giữ cả tập lựa chọn chuẩn hóa cho câu nhiều lựa chọn. Vắng dữ kiện không tương đương NO, UNKNOWN, SKIP hay NOT_STARTED. |
| `Fact.origin` | Loại nguồn, `origin_ref`, mã lệnh chuẩn, version, issue và mã câu cho tự khai. Với chứng cứ máy, giữ tham chiếu nguồn hợp lệ từ 002. Mọi kết luận dẫn xuất phải chỉ ra các ID đầu vào. |
| `Fact.state` | `CURRENT` được chiếu khi đủ căn cứ và quyền. `SUPERSEDED` đã thay, `RETRACTED` đã rút, `INVALIDATED` mất điều kiện. Ba trạng thái sau không quay lại CURRENT. Đề xuất chưa xác nhận không tạo Fact. |
| `Fact.parents` | Quan hệ phụ thuộc theo nhóm điều kiện cần. Mỗi nhóm có ít nhất một căn cứ độc lập phù hợp đã được gắn lúc xác nhận. Tham chiếu chính xác phiên bản. Đồ thị không chu trình, không cạnh qua scope. |
| `Fact.predecessor` | Chỉ trỏ ngược phiên bản cùng đích được thay. Dùng cho lịch sử tối thiểu, không phải quan hệ chứng minh, không đi ngược để phục hồi tự động. |

**Ảnh minh họa rút gọn**, không phải tải tin API. Cả hai nút thuộc cùng một scope. `SCREEN_SHARED` chỉ là cờ dẫn xuất từ nút thứ hai trong khi nút thứ nhất còn đủ điều kiện.

```json
{
  "version": 3,
  "context_revision": 3,
  "facts": [
    {"id":"s1","target":["A","SCREEN_REQUEST","REQUESTER","REQUEST","e1"],"value":["YES"],"origin":{"kind":"SELF_REPORT","event":"c1","issue":0,"question":"Q15","version":1},"state":"CURRENT","parents":[],"predecessor":null},
    {"id":"s2","target":["A","SCREEN_REQUEST","SELF","PROGRESS","e1"],"value":["DONE"],"origin":{"kind":"SELF_REPORT","event":"c3","issue":2,"question":"Q11","version":3},"state":"CURRENT","parents":[["s1"]],"predecessor":null}
  ]
}
```

`A`, `e1`, `s1`, `s2` và `c1` chỉ là ký hiệu trên giấy. C01 không cấp API cho client dựng Fact. Khi không thể xác định mốc, dùng định danh sự kiện của lần phát và giới hạn tái sử dụng trong việc đó. Không gộp hai lần chuyển vì cùng tên. Không tự tạo việc mới từ đại từ.


## Gắn phụ thuộc khi nhận câu trả lời

| Dữ kiện | Điều kiện còn hiệu lực | Khi mất điều kiện |
|---|---|---|
| Q07, nguồn người dùng còn xem được | Thuộc hồ sơ và nguồn đã chọn. Độc lập với yêu cầu thanh toán hoặc chia sẻ. | Gỡ khi chính nguồn này bị rút hoặc hồ sơ mất quyền. Không suy ra REPOST. |
| Q11, tiến độ | Đúng cặp `action_ref, operation` còn được hỗ trợ bởi căn cứ trực tiếp hoặc tự khai đã xác nhận cho chính lần đó. | Bỏ đáp án và cờ DONE phụ thuộc. Đổi INSTALL thành SCREEN không mang theo tiến độ. |
| Q04, tên nhận khác người liên hệ | Cùng đích chuyển và người liên hệ đã được so sánh, cùng điều kiện phát câu của 004. | Khi đích đổi, kết quả đối chiếu cũ không còn dùng được. Không tự suy ra tên khác. |
| Q10, cách đối chiếu | Còn đúng việc, bên được xác minh, thời điểm và phạm vi xác minh gốc. | Khi thay đối tượng cần kiểm, không mang kết quả “đã xác minh” sang. Giữ kết quả độc lập thuộc việc khác. |
| Câu khác | Dựa trên điều kiện nghĩa của câu trong [004](../../004-agent-question-bank/catalog44.md), gồm điều kiện bắt buộc và loại trừ. Thứ tự phát hoặc cùng chủ đề riêng lẻ không đủ để tạo cạnh. | Nếu chưa có khai báo phụ thuộc đã kiểm, khóa chế độ mới cho tổ hợp đó. Không đoán độc lập và cũng không lặng lẽ xóa hàng loạt. |

Ví dụ `[[p1,p2],[r1]]` yêu cầu ít nhất một trong p1, p2 cùng với r1. Chỉ giữ p2 khi chứng minh cùng việc, cùng đối tượng và cùng nội dung cần thiết. Nếu cả hai biến mất, bổ sung p3 sau này không phục hồi câu phụ thuộc. Bằng chứng thay thế cùng câu nhưng khác ý nghĩa cần xác nhận lại qua đường được phép. Không suy “liên quan” bằng khoảng cách embedding.

## Dựng lại và giới hạn

1. Kiểm quyền và bản ghim. Lấy căn cứ gốc hiện hành. Đọc tập trả lời chuẩn của phiên cùng chỉ mục nguồn và quan hệ. Không nhét lời khai vào `base`. [service.py](../../../../backend/app/vee/service.py) phục hồi `base` sau lệnh và có đường cập nhật căn cứ riêng.
2. Loại bản không CURRENT, sai phạm vi, sai phiên bản hỗ trợ hoặc hết quyền. Duyệt cha trước con, cùng mức theo lần phát rồi ID. Nếu có chu trình, khóa lạ hay đứt tính toàn vẹn, chặn phần phụ thuộc, không gọi sinh. Giữ cảnh báo từ căn cứ hợp lệ độc lập. Ghi lý do kỹ thuật hữu hạn, không tự sửa tại GET.
3. Dựng `Session.project()` theo việc từ tập còn hiệu lực. Giữ nguồn phủ định và khẳng định độc lập, chuyển xung đột cho 003 như hiện hành. Hợp nhất trùng nguồn theo `origin_ref`. Không “lấy tin cuối thắng” giữa các nguồn. Chỉ gọi `apply_choices` cho tập lựa chọn hợp lệ một lần.
4. Phân biệt `signals` cho luật với `guidance_signals` cho thẻ và lời dẫn. Q11 DONE thêm cờ đúng thao tác. Q07 đổi chỉ dẫn về nguồn. Cả hai không tự đổi quyết định 003. Không ghép áp lực ở A với trả tiền ở B. Chỉ dùng liên kết PAY/FIRST đã được máy chủ chứng minh.
5. Chỉ đưa việc được chọn và các đích hợp lệ vào bước hiểu. Ưu tiên đích người dùng vừa chọn, sau đó câu đang mở, sau đó tham chiếu duy nhất tương thích. Nếu hai căn cứ tranh nhau, quay về lựa chọn thủ công. Không dùng tóm tắt sinh để cắt mất phủ định. Không cắt bớt bằng chứng khi xét luật.

**Giới hạn P0.** Bộ diễn giải cục bộ nhận tối đa 8 đích hợp lệ và một câu đang xử lý. Nếu còn căn cứ bắt buộc chưa đưa vào được, chuyển chọn tay. Không chọn tùy tiện 8 mục đầu. Ràng buộc này chỉ áp dụng đầu vào bước hiểu, không giới hạn dữ liệu đúng của phiên. Giới hạn lưu do chính sách hồ sơ hiện có quyết định, không kéo dài nhờ đọc lại. Nháp không vào localStorage, URL, công cụ phân tích, trace, model cache hoặc hàng đợi.

**Xóa và khôi phục.** Khi mất quyền, chặn đọc ngay, loại ảnh, cache và đầu việc liên quan. Khi xóa vật lý, xóa lịch sử phụ thuộc, ánh xạ và bản tạm theo hồ sơ cùng cơ chế hiện hữu. Chỉ lưu biên nhận tối thiểu trong thời hạn cho phép. Rút một lời là vô hiệu hóa nghiệp vụ, khác thao tác xóa hồ sơ. Replay thông qua biên nhận phải dựng ảnh còn quyền hiện tại. Mất bản ghim thì dùng lỗi tương thích của 001, không tự lấy kho mới hoặc phục dựng từ hội thoại.
