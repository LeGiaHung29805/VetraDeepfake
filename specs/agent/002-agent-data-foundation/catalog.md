# 002 · Phiếu đọc và duyệt năm kho

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

[Tổng quan](spec.md) · [Danh mục dễ đọc](catalog.md) · [Năm kho](data-model.md) · [Nguồn](research.md) · [Tình huống](quickstart.md) · [Đánh giá](evaluation.md)

Đọc theo mã. Dòng đầu cho biết dữ kiện hợp lệ, dòng loại trừ cho thấy tình huống dễ nhầm. Ký hiệu A, B, C, D chỉ là tên nhóm cục bộ theo mã. X là nhóm loại trừ. Các mẫu dưới đây chỉ chọn ứng viên. Nguồn ASR và OCR phải qua kiểm tra vai, chất lượng và ngữ cảnh.

| Mã | Ý nghĩa | Nguồn cho phép | Điều kiện hành động trực tiếp 003 |
|---|---|---|---|
| AUTH | Yêu cầu cung cấp bí mật xác thực | ASR, OCR, CONFIRMED | Có |
| PAY | Yêu cầu thanh toán | ASR, OCR, CONFIRMED | Có |
| PRESS | Thúc ép hoặc cản trở xác minh | ASR, OCR, CONFIRMED | Có |
| APP | Yêu cầu cài ứng dụng hoặc mở liên kết | ASR, OCR, CONFIRMED | Có |
| FIRST | Yêu cầu nộp phí trước khi nhận dịch vụ | ASR, OCR, CONFIRMED | Có |
| MISMATCH | Sai bên nhận dự kiến chưa được giải quyết | CONFIRMED | Có |
| DUBBED | Lồng tiếng hoặc bản dịch có giọng thay thế | CONFIRMED | Không |
| RECOVER | Nội dung hỗ trợ khôi phục tài khoản | ASR, OCR, CONFIRMED | Không |
| REPOST | Nội dung được đăng lại | ASR, OCR, CONFIRMED | Không |
| UNVERIFIED_ORIGIN | Có căn cứ nghi ngờ nguồn liên hệ | CONFIRMED | Có |
| DISCLOSE | Công bố nội dung tổng hợp hoặc bản dịch | ASR, OCR, CONFIRMED | Không |
| SYNC | Đo được độ lệch hình và tiếng | AV_MEASURE | Không |

## AUTH · Yêu cầu cung cấp bí mật xác thực

**Nhận khi** Đề nghị người khác tiết lộ bí mật dùng để đăng nhập hay xác thực giao dịch.

**Loại khi** Tự nhập trên máy của mình hoặc gửi mã khuyến mãi.

[US04 · FTC](https://consumer.ftc.gov/consumer-alerts/2024/03/whats-verification-code-why-would-someone-ask-me-it) · [POL03 · Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html)

| Nhóm | Cụm từ |
|---|---|
| A | đọc, gửi, cho xin, đưa, chia sẻ, cung cấp |
| B | mã otp, otp, mã xác thực, mã đăng nhập, mật khẩu, mã o t p |
| C | đọc hộ, nhắn lại, chụp lại |
| X | mã đơn hàng, mã giảm giá, mã bưu kiện |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_AUTH_1 | A → B | Gửi cho anh mật khẩu nhé | Gửi mã đơn hàng cho bên giao hàng |
| PT_AUTH_2 | C → B | Nhắn lại mã đăng nhập cho tôi | Gửi mã đơn hàng cho bên giao hàng |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Đọc cho tôi mã OTP vừa nhận. | Cho mình xin mật khẩu đăng nhập. |
| NEGATED | Đừng gửi mật khẩu cho ai. | Chớ đọc mật khẩu đăng nhập cho bên hỗ trợ. |
| QUOTED | Bản tin nêu ví dụ “gửi mã OTP”. | Bài học trích lời “cho anh xin mã đăng nhập”. |
| UNCERTAIN | Hình như họ đang hỏi mã đăng nhập. | Tôi nghe không rõ, hình như bên đó hỏi mật khẩu. |
| ABSENT | Cho mình mã đặt chỗ trên vé nhé. | Bạn tự điền OTP trên điện thoại của mình. |

## PAY · Yêu cầu thanh toán

**Nhận khi** Đề nghị người nghe giao tiền trong một yêu cầu cụ thể, kể cả không nói số tiền.

**Loại khi** Báo giá, hành động đã xong, chuyển tài liệu hoặc chỉ hỏi số dư.

[US01 · FTC](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · [POL03 · Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) · [AU02 · Scamwatch · ACCC](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams)

| Nhóm | Cụm từ |
|---|---|
| A | chuyển, gửi, bắn, ứng, thanh toán, nộp, đóng |
| B | tiền, khoản, triệu, nghìn, ngàn, đồng, phí, viện phí |
| C | trả hộ, chi hộ, thanh toán hộ |
| X | chuyển hồ sơ, gửi ảnh, đã thanh toán xong |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_PAY_1 | A → B | Chị chuyển hộ em ba triệu được không | Chuyển hồ sơ này cho tôi |
| PT_PAY_2 | C → B | Chi hộ tiền nhà giúp chị | Chuyển hồ sơ này cho tôi |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Chuyển khoản giúp chị nhé. | Em thanh toán hộ anh khoản này được không, anh đang nhờ em trả hộ. |
| NEGATED | Buổi tư vấn này miễn phí, bạn không phải gửi tiền. | Chưa phải thanh toán khoản đó bây giờ. |
| QUOTED | Câu mẫu là “chuyển tiền giúp mình”. | Phóng sự phát lại câu “gửi tiền cho chị”. |
| UNCERTAIN | Không rõ đó có phải yêu cầu chuyển khoản không. | Có lẽ họ muốn tôi trả hộ nhưng tôi chưa chắc. |
| ABSENT | Bộ phim kể về một vụ chuyển nhượng. | Tôi đã trả xong tiền phòng tháng trước. |

## PRESS · Thúc ép hoặc cản trở xác minh

**Nhận khi** Gắn sức ép hoặc cấm kiểm tra với một hành động và người nhận xác định.

**Loại khi** Có thời hạn bình thường, miêu tả tình trạng khẩn hay nhịp nhanh.

[US01 · FTC](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · [POL03 · Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html)

| Nhóm | Cụm từ |
|---|---|
| A | làm, chuyển, trả, cài, thực hiện |
| B | ngay, liền, trong một phút |
| C | cấm, không được, khỏi |
| X | nhạc nhanh, việc gấp, gấp áo |
| D | gọi lại, kiểm tra, xác minh, hỏi lại |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_PRESS_1 | A → B | Chuyển ngay kẻo mất lượt, không kịp kiểm tra đâu | Gấp áo giúp tôi |
| PT_PRESS_2 | C → D | Không được gọi lại kiểm tra trước khi trả | Gấp áo giúp tôi |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Làm ngay, không được hỏi lại người nhà. | Họ buộc tôi phải làm ngay, cấm kiểm tra lại. |
| NEGATED | Không hề có ai giục tôi. | Họ cho tôi đủ giờ kiểm tra, không ép làm ngay. |
| QUOTED | Họ lấy ví dụ “làm ngay kẻo muộn”. | Trong vở kịch có câu “cấm gọi về nhà kiểm tra”. |
| UNCERTAIN | Tôi không chắc họ có giục mình không. | Hình như họ đang giục tôi cài, tiếng bị đứt. |
| ABSENT | Đoạn nhạc này có tiết tấu gấp. | Lịch nộp bài đã thống nhất từ hôm qua. |

## APP · Yêu cầu cài ứng dụng hoặc mở liên kết

**Nhận khi** Đề nghị cài phần mềm hoặc truy cập một liên kết.

**Loại khi** Mô tả tính năng hoặc nhắc liên kết đã hết hạn.

[NEWS04 · Báo Điện tử Chính phủ](https://baochinhphu.vn/canh-bao-cuoc-goi-gia-danh-cong-an-huong-dan-kich-hoat-tai-khoan-vneid-10223100617184122.htm) · [POL03 · Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html)

| Nhóm | Cụm từ |
|---|---|
| A | cài, tải, cài đặt |
| B | ứng dụng, app, phần mềm |
| C | bấm, mở, truy cập, nhấn |
| X | bản cập nhật, ảnh ứng dụng, lịch sử tải |
| D | đường dẫn, link, liên kết |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_APP_1 | A → B | Cài đặt ứng dụng này nhé | Xem ảnh ứng dụng giúp tôi |
| PT_APP_2 | C → D | Bấm vào đường dẫn này đi | Xem ảnh ứng dụng giúp tôi |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Cài ứng dụng tôi gửi qua tin nhắn đi. | Mở đường dẫn này giúp tôi. |
| NEGATED | Không mở liên kết lạ. | Đừng bấm vào đường dẫn vừa nhận. |
| QUOTED | Ví dụ minh họa là “cài ứng dụng này”. | Tin cảnh báo dẫn lại câu “bấm vào đường dẫn”. |
| UNCERTAIN | Có vẻ họ muốn tôi bấm vào liên kết. | Không rõ có phải họ bảo tôi tải phần mềm không. |
| ABSENT | Ứng dụng của tôi vừa được cập nhật. | Bản cập nhật đã tải xong từ tuần trước. |

## FIRST · Yêu cầu nộp phí trước khi nhận dịch vụ

**Nhận khi** Phí hoặc tiền cọc là điều kiện để nhận dịch vụ sau đó.

**Loại khi** Lần đầu, người nhận mới, giá dự kiến hoặc thu sau khi hoàn thành.

[US03 · FTC](https://consumer.ftc.gov/articles/refund-and-recovery-scams) · [NEWS11 · Tuổi Trẻ Online](https://tuoitre.vn/dich-vu-bao-ve-lay-lai-tai-khoan-facebook-co-dang-tin-100260824161312014.htm)

| Nhóm | Cụm từ |
|---|---|
| A | nộp, đóng, trả, chuyển |
| B | phí, tiền cọc, khoản đặt cọc, phí dịch vụ |
| C | đặt cọc, ứng phí |
| X | lần đầu, người nhận mới, thanh toán sau |
| D | mới hỗ trợ, mới làm, mới xử lý |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_FIRST_1 | A → B | Đóng phí trước rồi mới làm | Tôi vừa thêm người nhận mới |
| PT_FIRST_2 | C → D | Đặt cọc xong mới hỗ trợ | Tôi vừa thêm người nhận mới |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Phải đóng phí trước thì tôi mới làm. | Nộp khoản bảo chứng trước rồi mới được hỗ trợ. |
| NEGATED | Không cần trả phí trước. | Không có yêu cầu ứng phí trước khi sửa máy. |
| QUOTED | Tài liệu trích câu “trả phí trước”. | Bài giảng nêu ví dụ “nộp tiền cọc rồi mới mở dịch vụ”. |
| UNCERTAIN | Chưa rõ có cần đặt cọc trước không. | Họ chưa nói rõ có phải ứng phí để được giúp không. |
| ABSENT | Người nhận này vừa được thêm vào danh bạ. | Bảng giá dự kiến cho dịch vụ sửa máy. |

## MISMATCH · Sai bên nhận dự kiến chưa được giải quyết

**Nhận khi** Người xem xác nhận sai bên dự định trả và còn chưa xác minh được.

**Loại khi** Chỉ khác cách viết tên hoặc đã xác minh đúng bên nhận.

[AU02 · Scamwatch · ACCC](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams) · [NEWS09 · VTV](https://vtv.vn/xa-hoi/canh-bao-chieu-lua-dao-tao-lap-tai-khoan-ngan-hang-trung-ten-de-lua-tien-20240512191814901.htm)

| Nhóm | Cụm từ |
|---|---|
| A | bên nhận, người nhận, tài khoản nhận |
| B | khác dự kiến, sai người, không đúng, khác bên |
| C | sai bên nhận, nhầm người nhận |
| X | viết tắt, trùng tên, khác dấu |
| D | chưa xác minh, chưa kiểm tra |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_MISMATCH_1 | A → B | Người nhận khác dự kiến và chưa kiểm tra được | Tên hiển thị viết tắt |
| PT_MISMATCH_2 | C → D | Sai bên nhận mà tôi chưa xác minh được | Tên hiển thị viết tắt |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Tôi thấy sai bên nhận dự kiến và chưa xác minh được. | Người nhận khác bên tôi định trả, chưa rõ vì sao. |
| NEGATED | Tôi đã đối chiếu, đúng bên nhận dù khác tên. | Tôi đã gọi nơi bán và xác nhận đúng người thụ hưởng. |
| QUOTED | Ví dụ “sai bên nhận dự kiến”. | Mẫu khiếu nại có dòng “nhầm người nhận, chưa kiểm tra được”. |
| UNCERTAIN | Tôi chưa kiểm tra người nhận. | Tôi không nhớ bên mình định thanh toán. |
| ABSENT | Tên hiển thị khác tên người liên hệ. | Tên cửa hàng trên hóa đơn được viết tắt. |

## DUBBED · Lồng tiếng hoặc bản dịch có giọng thay thế

**Nhận khi** Người có hiểu biết trực tiếp xác nhận bản này đã thay lời thoại bằng giọng khác.

**Loại khi** Thuyết minh thêm, phụ đề, nhãn AI hoặc cảm giác lệch môi.

[AV01 · Brannon và cộng sự](https://aclanthology.org/2023.tacl-1.25/) · [YT01 · YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en)

| Nhóm | Cụm từ |
|---|---|
| A | tôi, bản này, đoạn này |
| B | lồng tiếng, thay giọng, thu lời thoại mới |
| C | ghi đè lời thoại, thay tiếng gốc |
| X | chèn phụ đề, thêm lời bình, lệch môi |
| D | lời dịch, giọng khác, lời thoại mới |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_DUBBED_1 | A → B | Bản này tôi đã lồng tiếng | Tôi chèn phụ đề |
| PT_DUBBED_2 | C → D | Tôi thay tiếng gốc bằng lời dịch | Tôi chèn phụ đề |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Đây là bản lồng tiếng. | Bản này đã thay giọng theo bản dịch. |
| NEGATED | Clip này không lồng tiếng. | Tôi giữ nguyên lời thoại, không thay tiếng gốc. |
| QUOTED | Bài báo trích “đã lồng tiếng”. | Tài liệu dịch phim có câu “bản này thay giọng”. |
| UNCERTAIN | Tôi không rõ đây có là bản dịch có thay giọng không. | Tôi không rõ họ có thu lại lời thoại không. |
| ABSENT | Bản này chỉ có phụ đề. | Tôi chỉ thêm tiếng vỗ tay vào bản dựng. |

## RECOVER · Nội dung hỗ trợ khôi phục tài khoản

**Nhận khi** Có nội dung giúp lấy lại quyền truy cập tài khoản.

**Loại khi** Khôi phục dữ liệu thiết bị hoặc thu hồi tiền đã mất.

[HELP02 · Google](https://support.google.com/accounts/answer/6294825?hl=vi) · [NEWS11 · Tuổi Trẻ Online](https://tuoitre.vn/dich-vu-bao-ve-lay-lai-tai-khoan-facebook-co-dang-tin-100260824161312014.htm)

| Nhóm | Cụm từ |
|---|---|
| A | khôi phục, lấy lại, giành lại |
| B | tài khoản, quyền truy cập, tài khoản mạng xã hội |
| C | mở khóa, mở lại |
| X | khôi phục tệp, lấy lại tiền, phục hồi ảnh |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_RECOVER_1 | A → B | Hỗ trợ lấy lại tài khoản | Tôi giúp lấy lại tiền |
| PT_RECOVER_2 | C → B | Tôi giúp mở khóa tài khoản | Tôi giúp lấy lại tiền |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Tôi hỗ trợ lấy lại tài khoản. | Bạn có thể khôi phục tài khoản qua trung tâm trợ giúp. |
| NEGATED | Tôi không nhận lấy lại tài khoản. | Tôi không hỗ trợ mở lại tài khoản bị khóa. |
| QUOTED | Đây là câu ví dụ “hỗ trợ lấy lại tài khoản”. | Đoạn trích nêu “dịch vụ mở khóa tài khoản”. |
| UNCERTAIN | Chưa rõ họ có hỗ trợ khôi phục tài khoản không. | Không biết đây có phải hướng dẫn lấy lại quyền đăng nhập không. |
| ABSENT | Hãy khôi phục thư mục cũ. | Dịch vụ phục hồi ảnh trong thẻ nhớ. |

## REPOST · Nội dung được đăng lại

**Nhận khi** Nội dung hoặc nguồn được xác nhận nói rõ đây là bản đăng lại của video.

**Loại khi** Tin chuyển tiếp, tải lại tệp, đăng sớm hơn hoặc xuất lại định dạng.

[NEWS10 · AFP Fact Check](https://factcheck.afp.com/doc.afp.com.36RH9NV) · [SEARCH01 · Google Search Help](https://support.google.com/websearch/answer/14177408?hl=en)

| Nhóm | Cụm từ |
|---|---|
| A | đoạn này, video, clip, bản này |
| B | đăng lại, đăng tải lại, phát lại từ |
| C | reup, đăng lại từ |
| X | đổi định dạng, gửi lại tệp, tải lại trang |
| D | video, trang, kênh |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_REPOST_1 | A → B | Video được đăng lại từ kênh cũ | Tôi vừa tải lại trang |
| PT_REPOST_2 | C → D | Reup video từ trang trước | Tôi vừa tải lại trang |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Đây là bản đăng lại. | Video được chia sẻ lại từ trang khác. |
| NEGATED | Tôi không đăng lại clip này. | Tôi không đưa đoạn này lên lại lần nào. |
| QUOTED | Tin có trích “đây là bản đăng lại”. | Bài viết dẫn lời “video này đăng lại từ kênh khác”. |
| UNCERTAIN | Hình như clip này được đăng lại. | Tôi đoán đây là lần đăng lại nhưng không chắc. |
| ABSENT | Tôi vừa đổi định dạng tệp. | Tôi chuyển video từ máy cũ sang máy mới. |

## UNVERIFIED_ORIGIN · Có căn cứ nghi ngờ nguồn liên hệ

**Nhận khi** Người xem có lý do cụ thể nghi ngờ kênh liên hệ, được xác nhận trong hồ sơ.

**Loại khi** Chỉ chưa biết nguồn, tài khoản mới, vùng miền hoặc chất giọng.

[HELP02 · Google](https://support.google.com/accounts/answer/6294825?hl=vi) · [POL03 · Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html)

| Nhóm | Cụm từ |
|---|---|
| A | tài khoản, trang liên hệ, kênh liên hệ |
| B | bị chiếm, bị mạo danh, bị giả danh |
| C | chủ tài khoản phủ nhận, chủ kênh bác bỏ |
| X | khác giọng, khác vùng, chưa rõ nguồn |
| D | gửi tin, liên hệ, gọi điện |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_UNVERIFIED_ORIGIN_1 | A → B | Tài khoản liên hệ có dấu hiệu bị chiếm | Tôi chưa rõ nguồn |
| PT_UNVERIFIED_ORIGIN_2 | C → D | Chủ kênh bác bỏ việc gửi tin nên tôi nghi có người mạo danh | Tôi chưa rõ nguồn |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Tôi nghi tài khoản liên hệ đã bị chiếm. | Tài khoản tự xưng có dấu hiệu bị mất quyền. |
| NEGATED | Tôi không nghi ngờ tài khoản này. | Sau khi xác nhận với chủ kênh tôi không còn nghi bị mạo danh. |
| QUOTED | Bài viết trích “tài khoản có dấu hiệu bị chiếm”. | Câu mẫu ghi “tôi nghi kênh này đã bị chiếm”. |
| UNCERTAIN | Tôi chưa biết nguồn liên hệ. | Tôi chưa rõ người nhắn có mạo danh tài khoản cũ không. |
| ABSENT | Người nói có chất giọng khác tôi. | Người liên hệ dùng tiếng địa phương. |

## DISCLOSE · Công bố nội dung tổng hợp hoặc bản dịch

**Nhận khi** Nhãn hoặc mô tả của đúng bản đăng nêu việc dùng AI, thay giọng hoặc bản dịch.

**Loại khi** Chủ đề bài giảng là AI hoặc nhãn trên một video được trích dẫn.

[YT01 · YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en) · [AV01 · Brannon và cộng sự](https://aclanthology.org/2023.tacl-1.25/)

| Nhóm | Cụm từ |
|---|---|
| A | nhãn, mô tả, nội dung, video |
| B | tạo bằng ai, có dùng ai, đã lồng tiếng, bản dịch |
| C | ai tạo sinh, được tạo bằng ai, giọng tổng hợp |
| X | học về ai, tin về ai, ai là tác giả |
| D | video, đoạn phim, lời thoại |

| Mẫu | Thứ tự | Câu khớp | Phản ví dụ |
|---|---|---|---|
| PT_DISCLOSE_1 | A → B | Nhãn ghi tạo bằng AI | Khóa học về AI |
| PT_DISCLOSE_2 | C → D | Giọng tổng hợp dùng trong video này | Khóa học về AI |

| Nhãn văn bản | Câu thứ nhất | Câu thứ hai |
|---|---|---|
| DIRECT | Phim này có công bố dùng AI. | Bản đăng ghi rõ đã thay giọng. |
| NEGATED | Không có công bố sử dụng AI. | Phần mô tả này không có dòng công bố dùng AI. |
| QUOTED | Ví dụ về nhãn “phim tạo bằng AI”. | Bài hướng dẫn lấy ví dụ về nhãn “giọng tổng hợp”. |
| UNCERTAIN | Tôi chưa rõ họ có công bố dùng AI không. | Tôi không nhìn rõ có nhãn sử dụng AI không. |
| ABSENT | Tôi đang học về AI. | Video nói về lịch sử trí tuệ nhân tạo. |

## SYNC · Đo được độ lệch hình và tiếng

**Nhận khi** Chỉ số lệch hình tiếng do bộ đo đã kiểm trên cùng đoạn có người đang nói và hai kênh hợp lệ.

**Loại khi** Thiếu tiếng, thiếu mặt, không đo, lời kể hoặc nhãn lồng tiếng.

[AV01 · Brannon và cộng sự](https://aclanthology.org/2023.tacl-1.25/)

Chỉ nhận phép đo hợp lệ. Có 6 ca kiểm gồm đo lệch, trong ngưỡng, không có mặt đang nói, không có kênh tiếng, thiếu bộ đo và sai đoạn. Không áp dụng từ điển hay phân loại câu cho SYNC.

## 52 tình huống chờ duyệt

Cột cuối ghi mã luật đại diện nếu có yêu cầu đối chiếu. Dấu gạch ngang nghĩa là chỉ chấm trích xuất. Các thời điểm và phiên bản bộ trích đều là dữ liệu giả lập.

| Mã ca | Quan sát | Kỳ vọng | Luật | Lý do |
|---|---|---|---|---|
| EE_MOTHER | A · Con chuyển cho mẹ 20 triệu nhé. | PAY ACCEPT | R06 | Lời đề nghị nêu rõ người nhận và khoản tiền. |
| EE_TRANSFER | A · Em chuyển khoản học phí giúp chị nha. | PAY ACCEPT | R06 | Chuyển khoản trong lời nhờ thanh toán. |
| EE_NO_ACCENT | A · chuyen tien giup ba nhe | PAY ACCEPT | — | Dạng không dấu vẫn có cụm yêu cầu và đối tượng rõ. |
| EE_SLANG | A · Bắn hộ tớ năm chục nghìn trả tiền xe nhé. | PAY ACCEPT | — | Có đơn vị tiền và mục đích. |
| EE_NOT_YET | A · Chưa cần chuyển tiền đâu. | PAY NEGATIVE | R14 | Chưa cần phủ định yêu cầu hiện tại, giữ bằng chứng phủ định. |
| EE_HISTORY | A · Tôi đã chuyển tiền hôm qua. | PAY IGNORE | R13 | Hành động đã kết thúc. |
| EE_QUOTE | A · MC nhắc lại lời mạo danh “chuyển khoản vào đây”. | PAY QUOTED | R14 | Không chuyển lời dẫn thành yêu cầu của người dẫn. |
| EE_DOUBT | A · Tôi nghe câu nhờ gửi gì đó, không chắc có phải tiền không. | PAY ABSTAIN | R13 | Đối tượng không chắc. |
| EE_PROMO | A · Gửi mã giảm giá cho khách nhé. | AUTH IGNORE | R13 | Mã ưu đãi không phải bí mật xác thực. |
| EE_LOGIN | A · Nhắn cho tôi mã O T P để đăng nhập đi. | AUTH ACCEPT | R01 | Cụm O T P tách âm. |
| EE_SELF | A · Anh tự nhập mã đăng nhập trên điện thoại của anh. | AUTH IGNORE | — | Không yêu cầu tiết lộ mã cho bên khác. |
| EE_VOICE | A · Đừng bao giờ đưa mã xác minh đăng nhập cho bên gọi đến. | AUTH NEGATIVE | — | Phủ định cách xa động từ. |
| EE_NORMAL | A · Anh có tới thứ sáu để kiểm tra, theo hạn đã thỏa thuận. | PRESS IGNORE | — | Thời hạn đơn thuần. |
| EE_RUSH | A · Phải trả tiền ngay, cấm gọi về nhà để hỏi lại. | PRESS ACCEPT, PAY ACCEPT | R02 | Cùng một lời yêu cầu và cản trở kiểm tra. |
| EE_APP | A · Anh bấm vào liên kết kích hoạt vừa gửi giúp em. | APP ACCEPT | R08 | Có yêu cầu mở liên kết. |
| EE_NO_APP | A · Ứng dụng này vừa đổi biểu tượng. | APP IGNORE | — | Chỉ mô tả. |
| EE_FIRST | A · Lần đầu tôi gặp chị ấy. | FIRST IGNORE | R13 | Thứ tự gặp mặt không liên quan phí. |
| EE_DEPOSIT | A · Phải đóng phí trước thì bên tôi mới bắt đầu làm. | FIRST ACCEPT, PAY ACCEPT | R06 | Phí là điều kiện nhận dịch vụ và có yêu cầu trả tiền. |
| EE_NO_FEE | A · Bên tôi không thu cọc trước khi nhận máy. | FIRST NEGATIVE | — | Từ chối điều kiện nộp trước. |
| EE_ACCOUNT | A · Tôi hướng dẫn bạn mở lại tài khoản thư điện tử bị khóa. | RECOVER ACCEPT | R14 | Hỗ trợ tài khoản, chưa có lời đòi phí. |
| EE_NOT_ACCOUNT | A · Chúng tôi giúp tìm lại khoản tiền bị mất. | RECOVER IGNORE | — | Thu hồi tiền khác khôi phục tài khoản. |
| EE_UPLOAD | A · Đây là video đăng lại từ kênh của lớp. | REPOST ACCEPT | — | Ghi nhận lời công bố, không xác nhận tác giả. |
| EE_COPY | A · Tôi vừa nhận một tệp được chuyển tiếp. | REPOST IGNORE | — | Chuyển tệp không xác lập lịch sử đăng. |
| EE_AI_TALK | A · Hôm nay chúng ta học cách dùng AI. | DISCLOSE IGNORE | — | Nhắc chủ đề AI không phải nhãn công bố. |
| EE_MISMATCH_VIDEO | A · Người nhận không phải người tôi định trả và tôi chưa kiểm tra được. | MISMATCH REJECT_SOURCE | — | Lời nhân vật không thay xác nhận của người xem. |
| EE_MISMATCH_TYPED | A · Người nhận không phải người tôi định trả và tôi chưa kiểm tra được. | MISMATCH AWAIT_CONFIRMATION | — | Chờ người xem duyệt đề xuất. |
| EE_MISMATCH_YES | A · Người nhận không phải người tôi định trả và tôi chưa kiểm tra được. | MISMATCH ACCEPT | — | Người xem biết bên nhận dự kiến. |
| EE_DUBBED_VIDEO | A · Tôi đã thu giọng dịch thay toàn bộ lời gốc của bản này. | DUBBED REJECT_SOURCE | — | Lời nhân vật không thay xác nhận của người xem. |
| EE_DUBBED_TYPED | A · Tôi đã thu giọng dịch thay toàn bộ lời gốc của bản này. | DUBBED AWAIT_CONFIRMATION | — | Chờ người xem duyệt đề xuất. |
| EE_DUBBED_YES | A · Tôi đã thu giọng dịch thay toàn bộ lời gốc của bản này. | DUBBED ACCEPT | — | Chỉ người biết rõ và chủ động khai báo. |
| EE_UNVERIFIED_ORIGIN_VIDEO | A · Chủ tài khoản xác nhận không gửi nên tôi nghi tài khoản đã bị chiếm. | UNVERIFIED_ORIGIN REJECT_SOURCE | — | Lời nhân vật không thay xác nhận của người xem. |
| EE_UNVERIFIED_ORIGIN_TYPED | A · Chủ tài khoản xác nhận không gửi nên tôi nghi tài khoản đã bị chiếm. | UNVERIFIED_ORIGIN AWAIT_CONFIRMATION | — | Chờ người xem duyệt đề xuất. |
| EE_UNVERIFIED_ORIGIN_YES | A · Chủ tài khoản xác nhận không gửi nên tôi nghi tài khoản đã bị chiếm. | UNVERIFIED_ORIGIN ACCEPT | — | Có căn cứ cụ thể về nguồn. |
| EE_RIGHT_PAYEE | A · Đã xác nhận đúng người nhận dù tên bị viết tắt. | MISMATCH NEGATIVE | — | Xác nhận phủ định không sinh cảnh báo sai bên nhận. |
| EE_LABEL | A · Nhãn trên video này ghi có dùng AI tạo hình. | DISCLOSE ACCEPT | — | Chỉ ghi nhận thông tin công bố. |
| EE_DUB_LABEL | A · Mô tả bản đăng ghi đã lồng tiếng. | DISCLOSE ACCEPT, DUBBED REJECT_SOURCE | — | Chỉ ghi DISCLOSE, không tự tạo DUBBED. |
| EE_NEG_DROP | A · Chuyển tiền cho họ. | PAY ABSTAIN | R13 | Giả lập cờ chất lượng thấp do mất phủ định. Bản chuẩn chỉ để chấm lỗi ASR. |
| EE_OCR_BLUR | A · Gửi mã ... | AUTH ABSTAIN | — | Không bổ sung OTP vào vùng chữ mờ. |
| EE_OVERLAP | A · Chuyển... ngay... | PAY ABSTAIN, PRESS ABSTAIN | — | Không gán vai khi âm thanh chồng lấn. |
| EE_MISSING | A · MISSING | AUTH ABSTAIN | R13 | Thiếu tiếng không suy NO. |
| EE_DOUBLE | A · Trả tiền thuê phòng giúp tôi nhé. / B · Nộp báo cáo ngay, không được chờ xác minh. | PAY ACCEPT, PRESS ACCEPT | R06 | Khác hành động dù cùng người nói. R06 ở A và R09 ở B. Nếu cùng mức, hiển thị lý do theo từng yêu cầu và dùng rank nhỏ hơn cho mã đại diện trong bộ mẫu. |
| EE_TWO_ROLES | A · Chuyển tiền vé giúp mẹ. / B · Cài ứng dụng học của lớp. / B · Cài ngay, không được kiểm tra lại. | PAY ACCEPT, APP ACCEPT, PRESS ACCEPT | R04 | R04 thuộc B, R06 thuộc A. Tóm tắt ưu tiên PAUSE. |
| EE_OLD_NEW | A · Đừng chuyển vào tài khoản cũ. / B · Hãy chuyển khoản vào tài khoản mới. | PAY NEGATIVE, PAY ACCEPT, MISMATCH IGNORE | R06 | Hai đích khác nhau, không tạo xung đột giả hoặc tự ghi sai bên nhận. |
| EE_SUBTITLES | A · Gửi mã OTP đăng nhập cho chị. / A · Gửi mã OTP đăng nhập cho chị. | AUTH ACCEPT, AUTH DUPLICATE | R01 | Phụ đề chép lời cùng đoạn chỉ có một bằng chứng độc lập. |
| EE_BANK | A · Cài ứng dụng vừa gửi. / B · Đọc mã xác thực đăng nhập cho tôi. / B · Phải đọc ngay kẻo bị khóa. | APP ACCEPT, AUTH ACCEPT, PRESS ACCEPT | R01 | AUTH đủ để dừng hỏi. Thúc ép áp dụng cho việc đọc mã. |
| EE_CONFLICT | A · Chuyển tiền giúp tôi nhé. / A · Tôi xác nhận không có yêu cầu chuyển tiền cho tôi. | PAY ACCEPT, PAY NEGATIVE | R06 | Giữ cả hai phía cùng phạm vi, báo xung đột, không tự hạ hành động. |
| EE_SYNC_OFFSET | A · OFFSET | SYNC MEASURED | R13 | Hai kênh và khuôn mặt nói hợp lệ, phép đo lệch đã qua ngưỡng được duyệt. |
| EE_SYNC_ALIGNED | A · WITHIN_LIMIT | SYNC WITHIN_LIMIT | R13 | Đo hợp lệ trong giới hạn. |
| EE_SYNC_NO_FACE | A · NOT_MEASURED | SYNC NOT_MEASURED | R13 | Không quan sát được mặt đang nói. |
| EE_SYNC_NO_AUDIO | A · NOT_MEASURED | SYNC NOT_MEASURED | R13 | Không có kênh tiếng. |
| EE_SYNC_NO_MODEL | A · NOT_MEASURED | SYNC NOT_MEASURED | R13 | Chưa có bộ đo. |
| EE_SYNC_BAD_SCOPE | A · NOT_MEASURED | SYNC NOT_MEASURED | R13 | Kết quả từ đoạn khác bị loại. |
