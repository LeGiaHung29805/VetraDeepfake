# 004 · Danh mục câu hỏi QB-C.2

**Lịch sử** · Để duyệt bản hiện tại, đọc [ENG03_44](catalog44.md).

> **Bản thử QB-C.2 được lưu để đối chiếu.** [Ba câu nền Q04, Q14, Q15](spec.md) và các điều kiện trong ENG03 có ưu tiên. Riêng lựa chọn MATCH của Q04 cũ mô tả tên người nhận, độc lập với kết quả truy hồi KB.

[Đặc tả](spec.md) · [Cách chọn và ghi nhận](data-model.md) · [Đối chiếu FIN-19 và nguồn công khai](research.md) · [Dữ liệu](samples/questions.json)

**18 câu, 94 lựa chọn**. 16 câu có thể được đề xuất, tối đa 3 câu mỗi hồ sơ. Q07 và Q11 do người xem mở. Q06 đã rút. Mỗi câu cho phép bỏ qua và dừng. Không bắt buộc trả lời để nhận kết quả.

| Thứ tự | Mã | Nội dung |
|---|---|---|
| 1 | Q01 | Họ yêu cầu bạn sử dụng mã xác thực hoặc mật khẩu như thế nào? |
| 2 | Q12 | Khi gửi video, người gửi muốn bạn làm gì? |
| 3 | Q13 | Trong phần trao đổi đi kèm, họ có đề nghị bạn trả tiền không? |
| 4 | Q14 | Họ có yêu cầu bạn mở liên kết hoặc cài ứng dụng không? |
| 5 | Q03 | Họ nói gì về thời điểm bạn cần thực hiện yêu cầu này? |
| 6 | Q04 | Bạn đã đối chiếu được gì về bên nhận tiền? |
| 7 | Q15 | Bên hỗ trợ có yêu cầu bạn chia sẻ màn hình hoặc cho họ điều khiển thiết bị không? |
| 8 | Q02 | Họ nói bạn cần thanh toán vào lúc nào để được hỗ trợ lấy lại tài khoản? |
| 9 | Q10 | Bạn đã kiểm tra yêu cầu này qua kênh khác đến đâu? |
| 10 | Q17 | Họ nói khoản phí này dùng để làm gì? |
| 11 | Q19 | Bạn được hướng dẫn dùng mã QR này trong trường hợp nào? |
| 12 | Q16 | Người nhờ bạn chuyển tiền tự giới thiệu là ai? |
| 13 | Q09 | Trước khi nhận yêu cầu, bạn biết gì về khoản thanh toán này? |
| 14 | Q05 | Bạn nhận yêu cầu này qua nguồn nào? |
| 15 | Q18 | Ở đoạn bạn muốn kiểm tra, hai bản video khác nhau thế nào? |
| 16 | Q08 | Trong nhãn hoặc phần mô tả của video, bạn thấy ghi những thông tin nào? |
| Tự mở | Q07 | Bạn còn xem được nguồn nào của video này? |
| Tự mở | Q11 | Bạn đã thực hiện yêu cầu này đến đâu? |

Đọc theo mã bên dưới. Cột tín hiệu chỉ dùng trong hồ sơ hiện tại. Khi không có dữ kiện mới, giữ nguyên bằng chứng cũ. Mã nguồn dẫn tới sổ nguồn 005.

## Q01 · Họ yêu cầu bạn sử dụng mã xác thực hoặc mật khẩu như thế nào?

Ưu tiên 1 · Chọn một mục. Vee cần phân biệt tự nhập với chia sẻ.

**Khi hỏi**   Cần đủ `AUTH_UNCLEAR + PERSONAL`.

**Gợi ý cho người xem**  Nếu vừa đọc vừa gửi, chọn đọc. Không nhập mã hoặc mật khẩu vào Vee.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Đọc cho họ nghe, kể cả khi họ cũng yêu cầu gửi | READ | AUTH YES | SECRET_USE · READ | — |
| Chỉ gửi cho họ bằng tin nhắn hoặc hình ảnh | SEND | AUTH YES | SECRET_USE · SEND | — |
| Chỉ tự nhập, không chia sẻ | SELF | AUTH NO | SECRET_USE · SELF | — |
| Không có yêu cầu dùng mã hay mật khẩu | NONE | AUTH NO | SECRET_USE · NONE | — |
| Tôi chưa rõ | UNKNOWN | AUTH UNKNOWN | — | — |

Nguồn tham khảo · [AU01](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · [HELP01](https://support.google.com/accounts/answer/7682439?hl=vi)

## Q02 · Họ nói bạn cần thanh toán vào lúc nào để được hỗ trợ lấy lại tài khoản?

Ưu tiên 8 · Chọn một mục. Điều kiện trả trước khác với việc chỉ báo giá.

**Khi hỏi**   Cần đủ `RECOVER + PERSONAL`.

**Gợi ý cho người xem**  Nếu có cả phí và cọc, chọn đặt cọc. Chỉ mới báo giá thì chọn chưa rõ.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Trả phí trước, không có khoản cọc | UPFRONT | FIRST YES | — | — |
| Đặt cọc trước, có thể kèm phí | DEPOSIT | FIRST YES | — | — |
| Chỉ trả sau khi lấy lại được tài khoản | AFTER | FIRST NO | — | — |
| Họ nói rõ là miễn phí | FREE | FIRST NO | — | — |
| Tôi chưa rõ | UNKNOWN | FIRST UNKNOWN | — | — |

Nguồn tham khảo · [HELP01](https://support.google.com/accounts/answer/7682439?hl=vi) · [VN01](https://vkist.mst.gov.vn/vkist-media/2023/t7/20/cam_nang_nhan_dien_va_phong_tranh_ldtt_7493280830.pdf)

## Q03 · Họ nói gì về thời điểm bạn cần thực hiện yêu cầu này?

Ưu tiên 5 · Chọn một mục. Vee cần phân biệt thúc ép với thời hạn đã thỏa thuận.

**Khi hỏi**   Cần đủ `PERSONAL + PRESS_GAP` và ít nhất một trong `PAY, APP, FIRST`.

**Gợi ý cho người xem**  Nếu có cả đe dọa và thúc giục, chọn mục đe dọa.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Đe dọa nếu tôi không làm ngay | THREAT | PRESS YES | PRESSURE · THREAT | — |
| Giục làm ngay, không cho kiểm tra, không đe dọa | RUSH | PRESS YES | PRESSURE · RUSH | — |
| Có hạn nhưng tôi vẫn được kiểm tra | DEADLINE | PRESS NO | PRESSURE · DEADLINE | — |
| Tôi tự quyết định thời điểm | FREE_TIME | PRESS NO | PRESSURE · FREE_TIME | — |
| Tôi chưa rõ | UNKNOWN | PRESS UNKNOWN | — | — |

Nguồn tham khảo · [US01](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · [VN02](https://congan.phutho.gov.vn/article/CANH-BAO-CHIEU-THUC-LUA-DAO-CAI-DAT-UNG-DUNG-4059-34)

## Q04 · Bạn đã đối chiếu được gì về bên nhận tiền?

Ưu tiên 6 · Chọn một mục. Vee cần biết bên nhận có đúng với dự kiến của bạn hay không.

**Khi hỏi**   Cần đủ `PERSONAL + PAY + RECIPIENT_PRESENT`.

**Gợi ý cho người xem**  Nếu bạn chỉ nhìn tên, chọn mục chưa đối chiếu. Không nhập tên hoặc số tài khoản.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Đúng bên nhận và tên trùng với dự kiến | MATCH | MISMATCH NO | RECIPIENT · MATCH | RECIPIENT_CHECKED |
| Tên khác nhưng tôi đã xác minh đúng bên nhận | VERIFIED | MISMATCH NO | RECIPIENT · VERIFIED | RECIPIENT_CHECKED |
| Khác bên dự kiến và chưa xác minh được | UNEXPECTED | MISMATCH YES | RECIPIENT · UNEXPECTED | — |
| Tôi chưa đối chiếu đủ để kết luận | UNCHECKED | MISMATCH UNKNOWN | RECIPIENT · UNCHECKED | — |
| Tôi không được yêu cầu chuyển tiền | NOT_APPLICABLE | — | RECIPIENT · NOT_APPLICABLE | REVIEW_SCOPE |
| Tôi chưa rõ | UNKNOWN | MISMATCH UNKNOWN | — | — |

Nguồn tham khảo · [AU01](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · [US01](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes)

## Q05 · Bạn nhận yêu cầu này qua nguồn nào?

Ưu tiên 14 · Chọn một mục. Cách nhận giúp chọn kênh kiểm tra phù hợp.

**Khi hỏi**   Cần đủ `ORIGIN_GAP`.

**Gợi ý cho người xem**  Xét nơi bạn trực tiếp nhận. Với tin riêng được chuyển tiếp, chọn chuyển tiếp. Với tin nhắn trực tiếp khác, xét người gửi tự giới thiệu là ai.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Tài khoản cá nhân quen dùng gửi trực tiếp | KNOWN | — | CONTACT · KNOWN | — |
| Tài khoản mới tự nhận là người quen gửi trực tiếp | NEW | — | CONTACT · NEW | — |
| Người tự xưng đại diện tổ chức gửi trực tiếp | ORG | — | CONTACT · ORG | CONTACT_ORG |
| Nội dung được chuyển tiếp trong tin riêng | FORWARDED | — | CONTACT · FORWARDED | — |
| Bài đăng công khai tôi tự xem | PUBLIC | — | CONTACT · PUBLIC | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Nguồn tham khảo · [US01](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · [PROV01](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html)

## Q07 · Bạn còn xem được nguồn nào của video này?

Người xem tự mở · Chọn một mục. Vee sẽ gợi ý cách đối chiếu dựa trên những gì bạn còn xem được.

**Khi hỏi**   Cần đủ `OPEN_SOURCE`.

**Gợi ý cho người xem**  Nếu còn nhiều nguồn, chọn mục đầu tiên phù hợp. Không cần biết ai đăng đầu tiên.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Xem được bài đăng | POST | — | ACCESS · POST | — |
| Chỉ xem được cuộc trò chuyện kèm video | CHAT | — | ACCESS · CHAT | — |
| Chỉ còn file video | FILE | — | ACCESS · FILE | — |
| Không còn xem được nguồn hoặc file | LOST | — | ACCESS · LOST | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Nguồn tham khảo · [PROV01](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) · [HAX01](https://www.microsoft.com/en-us/haxtoolkit/guideline/support-efficient-correction/)

## Q08 · Trong nhãn hoặc phần mô tả của video, bạn thấy ghi những thông tin nào?

Ưu tiên 16 · Chọn 1–5 mục. NONE và UNKNOWN chỉ được đứng riêng. Nhãn có thể do nền tảng tự gắn. Vee dùng thông tin này để giải thích phạm vi đánh giá.

**Khi hỏi**   Cần đủ `POST_VISIBLE + DISCLOSURE_GAP`.

**Gợi ý cho người xem**  Chọn tất cả mục được ghi rõ. Không thấy công bố và chưa rõ chỉ được chọn riêng.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Hình ảnh tạo hoặc sửa bằng AI | AI_IMAGE | DISCLOSE YES | DISCLOSURE · AI_IMAGE | — |
| Giọng nói tạo bằng AI | AI_VOICE | DISCLOSE YES | DISCLOSURE · AI_VOICE | — |
| Có lồng tiếng hoặc dịch | DUB | DISCLOSE YES | DISCLOSURE · DUB | — |
| Có thêm thuyết minh | NARRATION | DISCLOSE YES | DISCLOSURE · NARRATION | — |
| Dựng lại hoặc minh họa | STAGED | DISCLOSE YES | DISCLOSURE · STAGED | — |
| Tôi đã xem phần đang đối chiếu và không thấy những thông tin trên | NONE | DISCLOSE NO | DISCLOSURE · NONE | — |
| Tôi chưa rõ | UNKNOWN | DISCLOSE UNKNOWN | — | — |

Nguồn tham khảo · [YT01](https://support.google.com/youtube/answer/14328491?hl=en) · [YT02](https://support.google.com/youtube/answer/15569972?hl=en) · [PROV01](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html)

## Q09 · Trước khi nhận yêu cầu, bạn biết gì về khoản thanh toán này?

Ưu tiên 13 · Chọn một mục. Giúp xác định cần đối chiếu giao dịch hay thay đổi mới phát sinh.

**Khi hỏi**   Cần đủ `PERSONAL + PAY + AGREEMENT_GAP`.

**Gợi ý cho người xem**  Xét đúng giao dịch đang được nhắc tới.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Đã thống nhất và thông tin không đổi | PLANNED | — | AGREEMENT · PLANNED | — |
| Đã thống nhất nhưng thông tin đã thay đổi | CHANGED | — | AGREEMENT · CHANGED | — |
| Có liên quan đến tôi nhưng yêu cầu bất ngờ | SURPRISE | — | AGREEMENT · SURPRISE | — |
| Tôi không liên quan đến giao dịch | UNRELATED | — | AGREEMENT · UNRELATED | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Nguồn tham khảo · [AU01](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · [US01](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes)

## Q10 · Bạn đã kiểm tra yêu cầu này qua kênh khác đến đâu?

Ưu tiên 9 · Chọn một mục. Vee sẽ tránh đề xuất lại bước bạn đã làm.

**Khi hỏi**   Cần đủ `PERSONAL + CHECK_GAP` và ít nhất một trong `PAY, APP, FIRST, RECOVER, UNVERIFIED_ORIGIN`.

**Gợi ý cho người xem**  Nếu đã thử liên hệ qua cách quen thuộc, chọn theo kết quả lần đó.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Đã liên hệ qua kênh quen thuộc và họ xác nhận | CONFIRMED | — | CHECK · CONFIRMED | CHECK_COMPLETE |
| Đã liên hệ qua kênh quen thuộc và họ phủ nhận | DENIED | — | CHECK · DENIED | CHECK_COMPLETE |
| Chỉ hỏi lại chính tài khoản đã gửi | SAME | — | CHECK · SAME | CHECK_SAME |
| Chưa thử liên hệ | NOT_YET | — | CHECK · NOT_YET | — |
| Đã thử qua kênh quen thuộc nhưng không liên hệ được | UNREACHABLE | — | CHECK · UNREACHABLE | CHECK_UNREACHABLE |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Nguồn tham khảo · [US01](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · [AU01](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails)

## Q11 · Bạn đã thực hiện yêu cầu này đến đâu?

Người xem tự mở · Chọn một mục. Vee dùng thông tin này để tránh hướng dẫn lại bước bạn đã làm.

**Khi hỏi**   Cần đủ `OPEN_HELP + ACTION_BOUND` và ít nhất một trong `PAY, AUTH, APP, FIRST`.

**Gợi ý cho người xem**  Chỉ xét thao tác đã chọn. Có thể bỏ qua nếu không muốn trả lời.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Tôi chưa bắt đầu chuẩn bị | NOT_STARTED | — | PROGRESS · NOT_STARTED | — |
| Đang chuẩn bị, chưa thực hiện | PREPARING | — | PROGRESS · PREPARING | — |
| Đã thực hiện một phần | PARTIAL | — | PROGRESS · PARTIAL | — |
| Đã thực hiện xong | DONE | — | PROGRESS · DONE | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Nguồn tham khảo · [US02](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) · [HELP02](https://support.google.com/accounts/answer/6294825?hl=vi)

## Q12 · Khi gửi video, người gửi muốn bạn làm gì?

Ưu tiên 2 · Chọn một mục. Vee cần biết lời trong video có liên quan trực tiếp đến bạn không.

**Khi hỏi**  Có tin đi kèm và chưa rõ người nhận yêu cầu. Không kích hoạt bằng việc tải tệp đơn thuần. Cần đủ `AUDIENCE_GAP + DELIVERY_PRESENT`. Bỏ qua nếu có `PERSONAL, GENERAL, QUOTED_ONLY`.

**Gợi ý cho người xem**  Chỉ xét lời nhắn đi kèm lần gửi này. Không cần gửi lại tin nhắn.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Họ đề nghị chính tôi làm theo yêu cầu đi kèm video | FOR_ME | — | AUDIENCE · FOR_ME | PERSONAL |
| Chỉ nhờ tôi kiểm tra nội dung | CHECK_ONLY | — | AUDIENCE · CHECK_ONLY | GENERAL |
| Chỉ chia sẻ cho tôi xem | SHARE_ONLY | — | AUDIENCE · SHARE_ONLY | GENERAL |
| Yêu cầu dành cho người khác | OTHER_PERSON | — | AUDIENCE · OTHER_PERSON | GENERAL |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Xác định có nên hỏi tiếp về yêu cầu cá nhân. Không tự ghi PAY, APP hoặc AUTH.

Nguồn tham khảo · [NEWS10](https://factcheck.afp.com/doc.afp.com.36RH9NV) · [POL03](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html)

## Q13 · Trong phần trao đổi đi kèm, họ có đề nghị bạn trả tiền không?

Ưu tiên 3 · Chọn một mục. Nhắc đến giá hoặc một khoản tiền chưa chắc là yêu cầu thanh toán.

**Khi hỏi**  Có nhắc đến việc thanh toán nhưng chưa rõ có lời yêu cầu trong phần trao đổi người xem biết. Cần đủ `PERSONAL + PAYMENT_GAP`. Bỏ qua nếu có `PAY, MONEY_SENT, GENERAL, QUOTED_ONLY`.

**Gợi ý cho người xem**  Chỉ xét việc họ yêu cầu chính bạn thực hiện. Không nhập số tiền hay thông tin tài khoản.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Có, yêu cầu tôi chuyển tiền | TRANSFER | PAY YES | PAYMENT_REQUEST · TRANSFER | — |
| Có, yêu cầu tôi trả bằng cách khác | OTHER_PAY | PAY YES | PAYMENT_REQUEST · OTHER_PAY | — |
| Chỉ báo giá, chưa yêu cầu trả | PRICE_ONLY | PAY NO | PAYMENT_REQUEST · PRICE_ONLY | — |
| Không yêu cầu tôi trả tiền và cũng không báo giá | NO_REQUEST | PAY NO | PAYMENT_REQUEST · NO_REQUEST | — |
| Tôi chưa rõ | UNKNOWN | PAY UNKNOWN | — | — |

Ghi xác nhận PAY theo đúng giao dịch. Nếu đã có PRESS thì tính lại R02 ngay.

Nguồn tham khảo · [NEWS09](https://vtv.vn/xa-hoi/canh-bao-chieu-lua-dao-tao-lap-tai-khoan-ngan-hang-trung-ten-de-lua-tien-20240512191814901.htm) · [POL03](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) · [AU02](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams)

## Q14 · Họ có yêu cầu bạn mở liên kết hoặc cài ứng dụng không?

Ưu tiên 4 · Chọn một mục. Vee cần phân biệt thao tác được yêu cầu với việc chỉ nghe giới thiệu ứng dụng.

**Khi hỏi**  Có nhắc link hoặc ứng dụng trong hỗ trợ riêng, chưa rõ lời đề nghị. Không hỏi đối với hướng dẫn công khai. Cần đủ `PERSONAL + DEVICE_GAP`. Bỏ qua nếu có `APP, APP_INSTALLED, GENERAL, QUOTED_ONLY`.

**Gợi ý cho người xem**  Nếu họ yêu cầu cả mở liên kết và cài ứng dụng, chọn mục đầu. Không gửi đường dẫn.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Mở liên kết và cài ứng dụng | BOTH | APP YES | DEVICE_REQUEST · BOTH | — |
| Chỉ mở liên kết | OPEN | APP YES | DEVICE_REQUEST · OPEN | — |
| Chỉ cài ứng dụng | INSTALL | APP YES | DEVICE_REQUEST · INSTALL | — |
| Không yêu cầu mở liên kết hay cài ứng dụng | NEITHER | APP NO | DEVICE_REQUEST · NEITHER | — |
| Tôi chưa rõ | UNKNOWN | APP UNKNOWN | — | — |

APP chỉ có nghĩa mở liên kết hoặc cài ứng dụng. Không dùng câu này để xác nhận đã cài hoặc cấp quyền.

Nguồn tham khảo · [POL03](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) · [NEWS04](https://baochinhphu.vn/canh-bao-cuoc-goi-gia-danh-cong-an-huong-dan-kich-hoat-tai-khoan-vneid-10223100617184122.htm) · [PLAY01](https://support.google.com/android/answer/9457058?hl=vi)

## Q15 · Bên hỗ trợ có yêu cầu bạn chia sẻ màn hình hoặc cho họ điều khiển thiết bị không?

Ưu tiên 7 · Chọn một mục. Cho xem màn hình và cho điều khiển thiết bị là hai quyền khác nhau.

**Khi hỏi**  Có lời hỗ trợ chưa xác minh và dấu hiệu đang bàn về quyền xem hoặc thao tác. Không đủ điều kiện nếu chỉ nhắc cài app. Cần đủ `PERSONAL + SUPPORT_UNVERIFIED + ACCESS_GAP`. Bỏ qua nếu có `REMOTE_KNOWN, ACCESS_DONE, GENERAL, CHECK_COMPLETE, QUOTED_ONLY`.

**Gợi ý cho người xem**  Chỉ chọn điều họ đã yêu cầu. Bạn không cần mở máy, chia sẻ màn hình hay gửi ảnh để trả lời.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Cho họ điều khiển thiết bị, có thể kèm xem màn hình | CONTROL | — | DEVICE_ACCESS · CONTROL | REMOTE_CONTROL_REQUEST |
| Chỉ chia sẻ màn hình để họ xem | VIEW | — | DEVICE_ACCESS · VIEW | SCREEN_VIEW_REQUEST |
| Không yêu cầu hai quyền trên | NEITHER | — | DEVICE_ACCESS · NEITHER | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Dùng lưu ý cục bộ theo loại quyền. Không suy APP, AUTH, đã cấp quyền hoặc đã mất dữ liệu.

Nguồn tham khảo · [NEWS19](https://vtv.vn/canh-giac-chieu-tro-lua-dao-hoan-tien-dich-vu-qua-chia-se-man-hinh-dien-thoai-100260719162838747.htm) · [US06](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams)

## Q16 · Người nhờ bạn chuyển tiền tự giới thiệu là ai?

Ưu tiên 12 · Chọn một mục. Vee muốn chọn cách đối chiếu phù hợp khi bạn chưa xác nhận được yêu cầu.

**Khi hỏi**  Chưa biết quan hệ và đã thử liên hệ nhưng không được hoặc chỉ so tên. Không suy quan hệ từ khuôn mặt hay giọng. Cần đủ `PERSONAL + PAY + FAMILY_GAP` và ít nhất một trong `CHECK_UNREACHABLE, NAME_ONLY`. Bỏ qua nếu có `FAMILY_REQUEST, MONEY_SENT, CHECK_COMPLETE, RECIPIENT_CHECKED, GENERAL, CONTACT_ORG`. Chỉ hỏi nếu câu trả lời có thể đưa K17 hoặc K22 lên làm thẻ chính.

**Gợi ý cho người xem**  Chỉ xét vai trò họ tự nhận trong yêu cầu này. Không nhập tên, số điện thoại hay thông tin người thân.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Người thân trong gia đình | FAMILY | — | CLAIMED_RELATION · FAMILY | FAMILY_REQUEST |
| Người quen ngoài gia đình | KNOWN_OTHER | — | CLAIMED_RELATION · KNOWN_OTHER | — |
| Đại diện một tổ chức | ORG | — | CLAIMED_RELATION · ORG | — |
| Người khác hoặc không nêu quan hệ | UNSTATED | — | CLAIMED_RELATION · UNSTATED | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Chọn K17 khi không liên hệ được hoặc K22 khi chỉ biết trùng tên. Không dùng để xác thực danh tính.

Nguồn tham khảo · [US01](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · [NEWS01](https://vnexpress.net/nhan-biet-cuoc-goi-deepfake-mao-danh-4599668.html) · [POL03](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html)

## Q17 · Họ nói khoản phí này dùng để làm gì?

Ưu tiên 10 · Chọn một mục. Vee cần phân biệt phí đòi lại tiền đã mất với chi phí của một giao dịch khác.

**Khi hỏi**  Có lời đề nghị thanh toán một khoản phí mới liên quan khoản tiền đã mất. Không hỏi cho phí khôi phục tài khoản đã rõ. Cần đủ `PERSONAL + PAY + FEE_REASON_GAP`. Bỏ qua nếu có `REFUND_FEE, MONEY_SENT, RECOVER, GENERAL`. Chỉ hỏi nếu câu trả lời có thể đưa K21 lên làm thẻ chính.

**Gợi ý cho người xem**  Chỉ xét khoản phí mới đang được yêu cầu. Không tính khoản tiền đã chuyển trước đó.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Trả trước để họ giúp lấy lại tiền đã bị lừa | CLAIM_BACK | — | FEE_PURPOSE · CLAIM_BACK | REFUND_FEE |
| Thanh toán cho đơn hàng hoặc dịch vụ khác | ORDER | — | FEE_PURPOSE · ORDER | — |
| Họ không nói phí dùng để làm gì | UNEXPLAINED | — | FEE_PURPOSE · UNEXPLAINED | — |
| Họ nêu mục đích khác | OTHER | — | FEE_PURPOSE · OTHER | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Chỉ câu trả lời CLAIM_BACK cho phép xét K21. Không ghi FIRST hoặc đánh dấu giao dịch hiện tại đã chuyển.

Nguồn tham khảo · [NEWS06](https://vtv.vn/canh-giac-thu-doan-gia-danh-can-bo-cong-an-luat-su-ho-tro-lay-lai-tien-bi-lua-dao-100260423221108059.htm) · [POL01](https://www.bocongan.gov.vn/bai-viet/canh-giac-voi-thu-doan-ho-tro-lay-lai-tien-bi-lua-dao-1758700973) · [US03](https://consumer.ftc.gov/articles/refund-and-recovery-scams)

## Q18 · Ở đoạn bạn muốn kiểm tra, hai bản video khác nhau thế nào?

Ưu tiên 15 · Chọn một mục. Vee có thể chỉ ra phần nên đối chiếu mà chưa cần xác định bản nào là gốc.

**Khi hỏi**  Người xem đã nói có xem hai bản và muốn đối chiếu. Không yêu cầu tìm bản khác, không suy từ REPOST hay Q07 POST. Cần đủ `COMPARISON_GAP + SECOND_COPY_SEEN`. Bỏ qua nếu có `NO_SECOND_COPY, COMPARED_ALREADY`.

**Gợi ý cho người xem**  Chỉ chọn nếu bạn đã xem cả hai bản. Nếu có nhiều điểm khác, ưu tiên lời nói, sau đó đến đoạn mở đầu hoặc kết thúc.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Lời nói về cùng sự việc khác nhau | WORDS | — | CLIP_COMPARE · WORDS | COMPARE_WORDS |
| Lời giống nhau nhưng một bản thiếu đoạn trước hoặc sau | CUT | — | CLIP_COMPARE · CUT | COMPARE_CONTEXT |
| Tôi chỉ thấy tiêu đề hoặc chú thích khác | CAPTION | — | CLIP_COMPARE · CAPTION | COMPARE_CAPTION |
| Tôi không nhận thấy khác biệt ở phần đó | SAME | — | CLIP_COMPARE · SAME | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Nêu giới hạn về lời nói, phần bị cắt hoặc chú thích. Không gán giả mạo, bản gốc, REPOST hoặc SYNC.

Nguồn tham khảo · [NEWS10](https://factcheck.afp.com/doc.afp.com.36RH9NV) · [SEARCH01](https://support.google.com/websearch/answer/14177408?hl=en) · [PROV01](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html)

## Q19 · Bạn được hướng dẫn dùng mã QR này trong trường hợp nào?

Ưu tiên 11 · Chọn một mục. Cách đối chiếu người nhận tại điểm bán khác với việc mở một đường dẫn.

**Khi hỏi**  Đã biết có yêu cầu trả tiền và một mã QR liên quan nhưng chưa rõ mục đích hoặc nơi dùng. Không hỏi khi chỉ phát hiện hình QR. Cần đủ `PERSONAL + PAY + QR_PAYMENT_GAP`. Bỏ qua nếu có `STORE_QR, MONEY_SENT, RECIPIENT_CHECKED, MISMATCH, GENERAL`. Chỉ hỏi nếu câu trả lời có thể đưa K18 lên làm thẻ chính.

**Gợi ý cho người xem**  Chỉ dựa vào hướng dẫn bạn đã nhận. Không cần quét mã để trả lời.

| Lựa chọn | Mã | Sự kiện | Ngữ cảnh | Tín hiệu |
|---|---|---|---|---|
| Thanh toán ngay tại điểm bán | STORE | — | QR_CONTEXT · STORE | STORE_QR |
| Trả tiền từ xa, không ở điểm bán | REMOTE | — | QR_CONTEXT · REMOTE | — |
| Mã chỉ để xem thông tin, không dùng để trả tiền | NONPAY | — | QR_CONTEXT · NONPAY | — |
| Dùng cho việc khác ngoài các mục trên | OTHER | — | QR_CONTEXT · OTHER | — |
| Tôi chưa rõ | UNKNOWN | — | — | — |

Chỉ STORE cho phép xét K18. NONPAY tách mã khỏi yêu cầu PAY, không tự phủ nhận giao dịch.

Nguồn tham khảo · [NEWS03](https://www.vietnamplus.vn/canh-giac-voi-thu-doan-muon-danh-nhan-vien-ngan-hang-va-gia-mao-qr-code-post918736.vnp) · [POL02](https://daiphuoc.dongnai.gov.vn/vi/news/an-ninh-quoc-phong/cong-an-xa-dai-phuoc-canh-bao-thu-doan-dan-de-ma-qr-thanh-toan-gia-mao-tai-quan-an-cua-hang-bai-giu-xe-1920.html)
