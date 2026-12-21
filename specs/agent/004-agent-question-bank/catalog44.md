# Danh mục duyệt ENG03_44 · 18 câu và 88 lựa chọn

[Phiếu duyệt](../review.md) · [Cách chọn](data-model.md) · [Ba câu thay thế](samples/questions44.json) · [Bản thử QB-C.2](catalog.md)

16 câu chủ động xếp theo thứ tự dưới đây, tối đa ba lần phát cho cả hồ sơ. Q07 và Q11 chỉ mở khi người xem yêu cầu. Q06 đã nghỉ. Bỏ qua và dừng là thao tác riêng. Các mã dưới đây dành cho người duyệt. Khi hiển thị, chỉ dùng lời hỏi, lý do, hướng dẫn và nhãn lựa chọn. Không chọn sẵn đáp án.

Q04, Q14 và Q15 thay toàn bộ câu cũ. Mỗi câu có ba lựa chọn và một phạm vi riêng. Với Q08, chọn 1–5 mục tương thích. NONE và UNKNOWN chỉ đứng riêng. Với Q11, gắn đúng một hành động, ẩn lựa chọn thực hiện một phần khi không phù hợp. Không hỏi nếu không thể chỉ rõ việc đang xét.

## Q01 · Họ yêu cầu bạn sử dụng mã xác thực hoặc mật khẩu như thế nào?

Ưu tiên 1 · AUTH

Vee cần phân biệt tự nhập với chia sẻ.

Nếu vừa đọc vừa gửi, chọn đọc. Không nhập mã hoặc mật khẩu vào Vee.

| Lựa chọn | Mã |
|---|---|
| Đọc cho họ nghe, kể cả khi họ cũng yêu cầu gửi | READ |
| Chỉ gửi cho họ bằng tin nhắn hoặc hình ảnh | SEND |
| Chỉ tự nhập, không chia sẻ | SELF |
| Không có yêu cầu dùng mã hay mật khẩu | NONE |
| Tôi chưa rõ | UNKNOWN |

## Q12 · Khi gửi video, người gửi muốn bạn làm gì?

Ưu tiên 2 · Chỉ ngữ cảnh

Vee cần biết lời trong video có liên quan trực tiếp đến bạn không.

Chỉ xét lời nhắn đi kèm lần gửi này. Không cần gửi lại tin nhắn.

| Lựa chọn | Mã |
|---|---|
| Họ đề nghị chính tôi làm theo yêu cầu đi kèm video | FOR_ME |
| Chỉ nhờ tôi kiểm tra nội dung | CHECK_ONLY |
| Chỉ chia sẻ cho tôi xem | SHARE_ONLY |
| Yêu cầu dành cho người khác | OTHER_PERSON |
| Tôi chưa rõ | UNKNOWN |

## Q13 · Trong phần trao đổi đi kèm, họ có đề nghị bạn trả tiền không?

Ưu tiên 3 · PAY

Nhắc đến giá hoặc một khoản tiền chưa chắc là yêu cầu thanh toán.

Chỉ xét việc họ yêu cầu chính bạn thực hiện. Không nhập số tiền hay thông tin tài khoản.

| Lựa chọn | Mã |
|---|---|
| Có, yêu cầu tôi chuyển tiền | TRANSFER |
| Có, yêu cầu tôi trả bằng cách khác | OTHER_PAY |
| Chỉ báo giá, chưa yêu cầu trả | PRICE_ONLY |
| Không yêu cầu tôi trả tiền và cũng không báo giá | NO_REQUEST |
| Tôi chưa rõ | UNKNOWN |

## Q14 · Họ có yêu cầu bạn cài ứng dụng không?

Ưu tiên 4 · APP · INSTALL_REQUEST

Vee cần phân biệt yêu cầu cài ứng dụng với việc chỉ mở liên kết.

Chỉ xét yêu cầu cài đặt. Nếu chỉ được đề nghị mở liên kết, chọn Không. Nếu chưa biết thao tác, chọn Chưa rõ.

| Lựa chọn | Mã |
|---|---|
| Có | YES |
| Không | NO |
| Chưa rõ | UNKNOWN |

## Q03 · Họ nói gì về thời điểm bạn cần thực hiện yêu cầu này?

Ưu tiên 5 · PRESS

Vee cần phân biệt thúc ép với thời hạn đã thỏa thuận.

Nếu có cả đe dọa và thúc giục, chọn mục đe dọa.

| Lựa chọn | Mã |
|---|---|
| Đe dọa nếu tôi không làm ngay | THREAT |
| Giục làm ngay, không cho kiểm tra, không đe dọa | RUSH |
| Có hạn nhưng tôi vẫn được kiểm tra | DEADLINE |
| Tôi tự quyết định thời điểm | FREE_TIME |
| Tôi chưa rõ | UNKNOWN |

## Q04 · Tên người nhận tiền có khác tên người đang liên hệ với bạn không?

Ưu tiên 6 · MISMATCH · RECIPIENT_NAME

Tên khác nhau là một lý do để đối chiếu trước khi chuyển tiền.

Chỉ so hai tên. Nếu chưa đối chiếu, chọn Chưa rõ. Không nhập tên hay số tài khoản.

| Lựa chọn | Mã |
|---|---|
| Có | YES |
| Không | NO |
| Chưa rõ | UNKNOWN |

## Q15 · Họ có yêu cầu bạn chia sẻ màn hình không?

Ưu tiên 7 · APP · SCREEN_REQUEST

Vee cần biết có yêu cầu cho người khác xem màn hình để hướng dẫn bạn bảo vệ thông tin riêng.

Trả lời về việc chia sẻ màn hình. Nếu chỉ biết có hỗ trợ từ xa mà chưa rõ thao tác, chọn Chưa rõ.

| Lựa chọn | Mã |
|---|---|
| Có | YES |
| Không | NO |
| Chưa rõ | UNKNOWN |

## Q02 · Họ nói bạn cần thanh toán vào lúc nào để được hỗ trợ lấy lại tài khoản?

Ưu tiên 8 · FIRST

Điều kiện trả trước khác với việc chỉ báo giá.

Nếu có cả phí và cọc, chọn đặt cọc. Chỉ mới báo giá thì chọn chưa rõ.

| Lựa chọn | Mã |
|---|---|
| Trả phí trước, không có khoản cọc | UPFRONT |
| Đặt cọc trước, có thể kèm phí | DEPOSIT |
| Chỉ trả sau khi lấy lại được tài khoản | AFTER |
| Họ nói rõ là miễn phí | FREE |
| Tôi chưa rõ | UNKNOWN |

## Q10 · Bạn đã kiểm tra yêu cầu này qua kênh khác đến đâu?

Ưu tiên 9 · Chỉ ngữ cảnh

Vee sẽ tránh đề xuất lại bước bạn đã làm.

Nếu đã thử liên hệ qua cách quen thuộc, chọn theo kết quả lần đó.

| Lựa chọn | Mã |
|---|---|
| Đã liên hệ qua kênh quen thuộc và họ xác nhận | CONFIRMED |
| Đã liên hệ qua kênh quen thuộc và họ phủ nhận | DENIED |
| Chỉ hỏi lại chính tài khoản đã gửi | SAME |
| Chưa thử liên hệ | NOT_YET |
| Đã thử qua kênh quen thuộc nhưng không liên hệ được | UNREACHABLE |
| Tôi chưa rõ | UNKNOWN |

## Q17 · Họ nói khoản phí này dùng để làm gì?

Ưu tiên 10 · Chỉ ngữ cảnh

Vee cần phân biệt phí đòi lại tiền đã mất với chi phí của một giao dịch khác.

Chỉ xét khoản phí mới đang được yêu cầu. Không tính khoản tiền đã chuyển trước đó.

| Lựa chọn | Mã |
|---|---|
| Trả trước để họ giúp lấy lại tiền đã bị lừa | CLAIM_BACK |
| Thanh toán cho đơn hàng hoặc dịch vụ khác | ORDER |
| Họ không nói phí dùng để làm gì | UNEXPLAINED |
| Họ nêu mục đích khác | OTHER |
| Tôi chưa rõ | UNKNOWN |

## Q19 · Bạn được hướng dẫn dùng mã QR này trong trường hợp nào?

Ưu tiên 11 · Chỉ ngữ cảnh

Cách đối chiếu người nhận tại điểm bán khác với việc mở một đường dẫn.

Chỉ dựa vào hướng dẫn bạn đã nhận. Không cần quét mã để trả lời.

| Lựa chọn | Mã |
|---|---|
| Thanh toán ngay tại điểm bán | STORE |
| Trả tiền từ xa, không ở điểm bán | REMOTE |
| Mã chỉ để xem thông tin, không dùng để trả tiền | NONPAY |
| Dùng cho việc khác ngoài các mục trên | OTHER |
| Tôi chưa rõ | UNKNOWN |

## Q16 · Người nhờ bạn chuyển tiền tự giới thiệu là ai?

Ưu tiên 12 · Chỉ ngữ cảnh

Vee muốn chọn cách đối chiếu phù hợp khi bạn chưa xác nhận được yêu cầu.

Chỉ xét vai trò họ tự nhận trong yêu cầu này. Không nhập tên, số điện thoại hay thông tin người thân.

| Lựa chọn | Mã |
|---|---|
| Người thân trong gia đình | FAMILY |
| Người quen ngoài gia đình | KNOWN_OTHER |
| Đại diện một tổ chức | ORG |
| Người khác hoặc không nêu quan hệ | UNSTATED |
| Tôi chưa rõ | UNKNOWN |

## Q09 · Trước khi nhận yêu cầu, bạn biết gì về khoản thanh toán này?

Ưu tiên 13 · Chỉ ngữ cảnh

Giúp xác định cần đối chiếu giao dịch hay thay đổi mới phát sinh.

Xét đúng giao dịch đang được nhắc tới.

| Lựa chọn | Mã |
|---|---|
| Đã thống nhất và thông tin không đổi | PLANNED |
| Đã thống nhất nhưng thông tin đã thay đổi | CHANGED |
| Có liên quan đến tôi nhưng yêu cầu bất ngờ | SURPRISE |
| Tôi không liên quan đến giao dịch | UNRELATED |
| Tôi chưa rõ | UNKNOWN |

## Q05 · Bạn nhận yêu cầu này qua nguồn nào?

Ưu tiên 14 · Chỉ ngữ cảnh

Cách nhận giúp chọn kênh kiểm tra phù hợp.

Xét nơi bạn trực tiếp nhận. Với tin riêng được chuyển tiếp, chọn chuyển tiếp. Với tin nhắn trực tiếp khác, xét người gửi tự giới thiệu là ai.

| Lựa chọn | Mã |
|---|---|
| Tài khoản cá nhân quen dùng gửi trực tiếp | KNOWN |
| Tài khoản mới tự nhận là người quen gửi trực tiếp | NEW |
| Người tự xưng đại diện tổ chức gửi trực tiếp | ORG |
| Nội dung được chuyển tiếp trong tin riêng | FORWARDED |
| Bài đăng công khai tôi tự xem | PUBLIC |
| Tôi chưa rõ | UNKNOWN |

## Q18 · Ở đoạn bạn muốn kiểm tra, hai bản video khác nhau thế nào?

Ưu tiên 15 · Chỉ ngữ cảnh

Vee có thể chỉ ra phần nên đối chiếu mà chưa cần xác định bản nào là gốc.

Chỉ chọn nếu bạn đã xem cả hai bản. Nếu có nhiều điểm khác, ưu tiên lời nói, sau đó đến đoạn mở đầu hoặc kết thúc.

| Lựa chọn | Mã |
|---|---|
| Lời nói về cùng sự việc khác nhau | WORDS |
| Lời giống nhau nhưng một bản thiếu đoạn trước hoặc sau | CUT |
| Tôi chỉ thấy tiêu đề hoặc chú thích khác | CAPTION |
| Tôi không nhận thấy khác biệt ở phần đó | SAME |
| Tôi chưa rõ | UNKNOWN |

## Q08 · Trong nhãn hoặc phần mô tả của video, bạn thấy ghi những thông tin nào?

Ưu tiên 16 · DISCLOSE

Nhãn có thể do nền tảng tự gắn. Vee dùng thông tin này để giải thích phạm vi đánh giá.

Chọn tất cả mục được ghi rõ. Không thấy công bố và chưa rõ chỉ được chọn riêng.

| Lựa chọn | Mã |
|---|---|
| Hình ảnh tạo hoặc sửa bằng AI | AI_IMAGE |
| Giọng nói tạo bằng AI | AI_VOICE |
| Có lồng tiếng hoặc dịch | DUB |
| Có thêm thuyết minh | NARRATION |
| Dựng lại hoặc minh họa | STAGED |
| Tôi đã xem phần đang đối chiếu và không thấy những thông tin trên | NONE |
| Tôi chưa rõ | UNKNOWN |

## Q07 · Bạn còn xem được nguồn nào của video này?

Người xem tự mở · Chỉ ngữ cảnh

Vee sẽ gợi ý cách đối chiếu dựa trên những gì bạn còn xem được.

Nếu còn nhiều nguồn, chọn mục đầu tiên phù hợp. Không cần biết ai đăng đầu tiên.

| Lựa chọn | Mã |
|---|---|
| Xem được bài đăng | POST |
| Chỉ xem được cuộc trò chuyện kèm video | CHAT |
| Chỉ còn file video | FILE |
| Không còn xem được nguồn hoặc file | LOST |
| Tôi chưa rõ | UNKNOWN |

## Q11 · Bạn đã thực hiện yêu cầu này đến đâu?

Người xem tự mở · Chỉ ngữ cảnh

Vee dùng thông tin này để tránh hướng dẫn lại bước bạn đã làm.

Chỉ xét thao tác đã chọn. Có thể bỏ qua nếu không muốn trả lời.

| Lựa chọn | Mã |
|---|---|
| Tôi chưa bắt đầu chuẩn bị | NOT_STARTED |
| Đang chuẩn bị, chưa thực hiện | PREPARING |
| Đã thực hiện một phần | PARTIAL |
| Đã thực hiện xong | DONE |
| Tôi chưa rõ | UNKNOWN |
