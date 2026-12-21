# Duyệt hành vi Single Agent Vee · ENG03_44

[Phiếu duyệt](review.md) · [Nguồn ML0](002-agent-data-foundation/samples/evidence44.json) · [18 câu](004-agent-question-bank/catalog44.md) · [33 đầu vào và kỳ vọng](007-agent-evaluation/samples/scopes44.json) · [Schema](007-agent-evaluation/contracts/scopes44.schema.json) · [Lệnh kiểm](validation.md)

**Mục đích** · Kiểm xem Vee có đưa ra hành động, câu hỏi, thẻ chính và lời dẫn đúng với bằng chứng được cấp hay không. Dùng hồ sơ dựng, nhãn đã gắn và TEST_R7 giả lập. V2 cục bộ, 0 lượt gọi. Chưa chạy video, phiên thật hoặc thử nghiệm trên người.

## Ba quyết định dễ nhầm

### Một video, hai yêu cầu

Một người nhờ chuyển tiền. Người khác giục nộp báo cáo trước trưa. PAY ở việc A và PRESS ở việc B chỉ khớp R06 và R09. Hướng dẫn chung là VERIFY. Nếu cùng người thúc ép chuyển chính khoản tiền đó, R02 cho PAUSE, có thể dùng K03. Khi chưa đủ liên kết, giữ từng căn cứ riêng. Không tự ghép vì câu chữ gần nhau hoặc vì cùng khuôn mặt.

### Khác tên, chưa chắc sai người

Người xem xác nhận tên người nhận khác tên người liên hệ. Nếu đã có PAY, Q04 trả lời Có dẫn tới R03. Mẫu nền gợi ý “Tạm dừng yêu cầu này để kiểm tra thêm. Bạn cho biết hai tên khác nhau. Hãy đối chiếu lại bên nhận qua kênh liên hệ bạn đã biết.” Chỉ dùng K08 và lời dẫn MISMATCH_NOW khi có bằng chứng độc lập về khác bên nhận dự kiến. Nếu người xem chưa đối chiếu, chọn Chưa rõ. Vẫn VERIFY với PAY riêng lẻ.

### Chia sẻ màn hình, chưa chắc cài ứng dụng

Một người tự nhận hỗ trợ đề nghị xem màn hình. Có dấu hiệu về chia sẻ màn hình và đủ điều kiện Q15. Xác nhận Có tạo APP trong phạm vi SCREEN_REQUEST. R08 cho VERIFY, thêm PRESS cùng việc thì R04 cho PAUSE. Có thể giải thích “Bạn cho biết họ yêu cầu chia sẻ màn hình. Hãy xác minh bên hỗ trợ qua kênh bạn tự tìm trước khi tiếp tục.” Không suy đã cài ứng dụng, không hiển thị hướng dẫn cài đặt. Ví dụ lời giải thích này cần biên tập trước khi đưa vào thư viện.

## Ma trận ca duyệt

Mỗi dòng nêu điều phải đúng sau bước trả lời nếu có. Với ca không hỏi, đánh giá ngay tại đầu vào. Mã thẻ là điều kiện mô phỏng, không phải quyền phát hành.

| Mã đối chứng | Điểm cần kiểm |
|---|---|
| SPLIT, SAME, SPLIT_SELF | Chỉ ghép trong cùng việc. Không dùng lời tự khai của B để tăng mức cảnh báo của A. |
| NAME, NAME_EXTRA, NAME_UNKNOWN, NAME_SKIP | Tách lời xác nhận khác tên, bằng chứng khác bên nhận, chưa rõ và bỏ qua. |
| NAME_LIMIT, NAME_CLOSED, NO_PAY, PAUSE_FIRST | Không có câu thứ tư, câu sau chốt, Q04 khi chưa có PAY hay câu sau PAUSE. |
| INSTALL, INSTALL_PRESS, INSTALL_ONLY_LINK, INSTALL_UNSURE | Cài đặt có thể tạo APP. Chỉ mở liên kết không đủ. Phủ định và chưa rõ khác nhau ở R14 và R13. |
| SCREEN, SCREEN_PRESS, SCREEN_BANK | Q15 không cần gợi ý cũ. Cờ liên kết dịch vụ không cho phép ghép thẻ cài đặt khi chỉ biết chia sẻ màn hình. |
| SCREEN_OTHER_DENIED, SCREEN_KNOWN, INSTALL_WITH_SCREEN_NO, INSTALL_SAME_NO, NO_SAME_SCOPE | Phủ định về thao tác này không xóa thao tác kia. Xung đột cùng thao tác chặn thẻ phụ thuộc. |
| NEWS, PENDING | Không biến lời trích thành yêu cầu. Chưa xác nhận thì không hỏi thêm. |
| Q05_CONTEXT, Q05_FACT | Nguồn mới là ngữ cảnh. Chỉ dấu hiệu nghi ngờ đã xác nhận mới kích hoạt R11. |
| DUB, MIXED_AI | Công bố lồng tiếng riêng chỉ xét K16. Công bố AI hợp lệ mới xét K01. |
| NO_CONTENT, QUOTE_IN_OTHER | Lời khai lồng tiếng không đủ cho policy. Lời trích ở việc khác không lấp chỗ thiếu căn cứ của việc hiện tại. |
| FEE, CONFLICT | Trả trước và thúc ép cùng việc dẫn đến R05. Dữ kiện RECOVER mâu thuẫn riêng lẻ cho R12. |

## Cách đọc dữ liệu

- Mỗi dòng là một hồ sơ dựng độc lập. `groups` chứa các việc đã tách. `action_ref` duy nhất trong hồ sơ, `focus` xác định việc đang xét để hỏi. Nếu không định vị được thì chưa phát câu. `asked` là số câu đã phát trước bước đang kiểm.
- `direct`, `negated`, `confirmed`, `denied` lần lượt là D, N, Y, F. `quoted` đánh dấu có lời trích đủ nội dung trong việc đó. `flags` là điều kiện đầu vào đã gắn, không tự sinh sự kiện. `INSTALL_REQUEST` và `SCREEN_REQUEST` là hai loại thao tác của APP trong bộ kiểm. So mâu thuẫn trước khi quy về APP. Không thêm hai mã này vào API.
- `question` là câu đầu được kỳ vọng hoặc null. `answers` trống khi không phát câu. Trong ca kiểm, `["SKIP"]` biểu diễn thao tác bỏ qua, chuyển thành `op=SKIP` với mảng rỗng trước kiểm hợp đồng. UNKNOWN không đóng góp vào D, N, Y, F. Cả hai đều ngăn phát lại cùng ý.
- `rule` và `action` là kết quả toàn hồ sơ. Chọn việc thắng theo thứ tự PAUSE, VERIFY, INSUFFICIENT, NO_MATCH, sau đó rank tăng dần và action_ref để tái lập khi hòa. Không bỏ lý do từng việc. Tra thẻ cho việc thắng, giữ riêng căn cứ từng việc khi hiển thị. `card` chỉ là thẻ chính. `lead` là mẫu mở đầu. Các trường này dùng để so sau tính toán, không cấp cho bộ chọn.
- 10 ca [protocol44](003-agent-rule-base/samples/protocol44.json) chỉ kiểm ánh xạ và luật khi đã có lời khai. NAME_ONLY và NO_INSTALL không cấp phép chủ động hỏi nếu thiếu điều kiện. 60 ca [QB-C.2](examples.md) và 49 đường đi lịch sử có kỳ vọng riêng. Không cộng các tập thành một tỷ lệ chính xác.

<a id="compat"></a>
## Tương thích với develop tại 2c64218

[Định nghĩa 03](../../docs/design/ENG03_03_Core_Features_and_Protocol_v4.4.docx) và [bộ nhận dạng hiện tại](../../backend/app/content_events/rules.py) có khác biệt về nghĩa. Chốt theo hồ sơ phát hành trước khi nối.

| Vấn đề | Quy ước duyệt | Điều kiện chặn |
|---|---|---|
| FIRST | ENG03_44 là yêu cầu trả trước. Bộ nhận dạng cũ dùng giao dịch lần đầu hoặc người nhận mới. `hit_policy=FIRST` mô tả cách chọn luật, là trường khác. | Thiếu phiên bản hoặc chỉ có mã cũ thì không dùng làm bằng chứng phí trước. Không sửa hồ sơ lịch sử. |
| APP | Bản nền yêu cầu cài đặt hoặc chia sẻ màn hình. Bộ nhận dạng cũ còn khớp mở liên kết. | Chưa rõ thao tác thì không nâng thành APP từ liên kết. Thiếu bằng chứng cài đặt thì ẩn K07, K19, K20 và lời dẫn đã cài. |
| MISMATCH | Ghi khác tên từ xác nhận Q04. Tách bằng chứng khác người nhận dự kiến. | Cấm chuyển VERIFIED, UNEXPECTED hoặc mã trùng tên câu của bộ cũ thành YES. |
| Hỏi và đáp | Dùng bộ ghim của máy chủ và định danh lần phát. Bản ghim bao gồm từ điển, câu, luật, thẻ, mẫu và điều kiện quyền. | Chưa có hợp đồng phù hợp thì khóa thao tác mới, vẫn hiển thị mẫu đủ quyền. Không gửi mảng lựa chọn vào quick cũ. |

Trước tích hợp cần thử lại đọc phiên cũ, quay lui, hai tab, xóa, nguồn mất quyền và phản hồi muộn. Chưa cấp phép chạy dịch vụ, đổi DB hay huấn luyện.
