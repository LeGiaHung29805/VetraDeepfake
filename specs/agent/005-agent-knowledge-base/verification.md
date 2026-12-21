# Đối chiếu căn cứ · K01–K40

[Danh mục](catalog.md) · [Dữ liệu kiểm chứng](samples/claims.json) · [Sổ nguồn](samples/sources.json) · [Kiểm điều kiện K01–K16](../007-agent-evaluation/samples/card_review.json)

## Kết quả vòng 21/12/2026

Rà trực tiếp **16 thẻ cũ** với 33 tài liệu, gồm 15 bài báo. Cột nguồn tính số nhóm phát ngôn sau khi gộp bài dẫn lại. Một bài báo và một trang sản phẩm có thể cùng mô tả một thông báo. Con số này không chứng nhận độc lập biên tập. Các thẻ K17–K22 giữ nguyên kết quả ngày 20/12 và không được tính vào 16 thẻ vừa rà.

| Thẻ | Xử lý | Điều cần lưu ý | Nhóm nguồn |
|---|---|---|---:|
| [K01](#k01) | Sửa nguồn gắn nhãn | Nhãn có thể do nền tảng tự thêm. Bỏ suy diễn rằng người đăng đã tự khai. | 2 |
| [K02](#k02) | Sửa giới hạn | Tách phép đo của hệ thống khỏi lời xác nhận của người xem. | 3 |
| [K03](#k03) | Bổ sung điều kiện chặn | Không nhắc lại cách gọi đã thất bại hoặc bước phòng ngừa khi đã chuyển. | 3 |
| [K04](#k04) | Giữ thu hồi | Bỏ giả định video đã bị thay đổi. Duy trì đối chứng thu hồi ở mọi bản. | 3 |
| [K05](#k05) | Giữ thu hồi ở R5–R7 | Giữ nguyên điều kiện và phạm vi thu hồi. Không đánh đồng với K21. | 3 |
| [K06](#k06) | Sửa hướng dẫn | Lời dẫn AUTH_NOW đã yêu cầu ngừng chia sẻ. Thẻ chỉ bổ sung cách kiểm tra. Nếu đã lộ, chuyển hướng K15. | 3 |
| [K07](#k07) | Mở rộng sang liên kết | Bổ sung trường hợp chỉ yêu cầu mở liên kết. Không gán mọi liên kết là độc hại. | 3 |
| [K08](#k08) | Tách trước và sau chuyển | Tách sai bên nhận khỏi khác tên đơn thuần. Sau khi gửi chuyển sang K14. | 3 |
| [K09](#k09) | Thu hẹp phạm vi | Không biến việc đổi tài khoản thành bằng chứng mạo danh. | 3 |
| [K10](#k10) | Sửa bước xác minh | So với thỏa thuận cũ là chưa đủ khi chính chuỗi thông báo có thể bị can thiệp. | 2 |
| [K11](#k11) | Nêu lý do đổi kênh | Làm rõ vì sao bước đã thực hiện chưa độc lập. | 2 |
| [K12](#k12) | Đổi căn cứ kỹ thuật | Bỏ nguồn HAX vốn chỉ hướng dẫn trải nghiệm. Tách thiếu kênh khỏi chất lượng kém và lỗi xử lý. | 1 |
| [K13](#k13) | Tách đo và phát lại | Phân biệt lỗi đồng bộ trong tệp với độ trễ khi phát. Khi có xác nhận lồng tiếng ưu tiên K02. | 3 |
| [K14](#k14) | Thêm kênh ngân hàng | Thêm kênh ngân hàng tại Việt Nam và giới hạn không bảo đảm lấy lại tiền. | 3 |
| [K15](#k15) | Tách mật khẩu và OTP | Tách xử lý khi lộ mật khẩu khỏi khi lộ mã. Không dùng lời khuyên đổi mật khẩu như biện pháp duy nhất cho OTP ngân hàng. | 5 |
| [K16](#k16) | Sửa nguồn gắn nhãn | Không mặc định người đăng tự ghi, không chuyển DUB thành DUBBED hay SYNTHETIC. | 2 |

**Phạm vi xác minh** · Báo chí minh họa tình huống. Tài liệu chính thức, hỗ trợ sản phẩm hoặc công trình nghiên cứu xác định phần có thể dùng. Căn cứ kỹ thuật của Vetra còn phải đến từ hồ sơ đúng phiên. Không tự kết luận người gửi phạm tội, nguồn gốc AI, danh tính hoặc khả năng lấy lại tiền. Ngày đăng chỉ ghi khi xác định được đến ngày. Ngày đối chiếu ghi ở từng thẻ.

**Giới hạn** · K01 và K12 có các bài cùng dựa vào thông báo của một nền tảng. K05 chưa kiểm trực tiếp được trang trợ giúp Facebook do trang chuyển sang đăng nhập. Vì vậy chỉ giữ chỉ dẫn tìm kênh hỗ trợ của chính dịch vụ. Các nguồn BANK01 và VN02 của vòng trước không tải lại được trong lần thử ngày 21/12. Sổ nguồn VN02 dùng ngày kiểm thực tế 20/12 của lần đọc K19, không ghi lần tải lỗi ngày 21/12 thành một lần kiểm thành công. Không lấy hai trang đó làm bằng chứng mới cho K01–K16. Cần kiểm lại trước phát hành K18 và K19. Không có thẻ nào được cấp quyền dùng thật.

<a id="k01"></a>

## K01 · Nhãn hoặc công bố về AI

**Điểm chỉnh** · Nhãn có thể do nền tảng tự thêm. Bỏ suy diễn rằng người đăng đã tự khai.

Bản trước ghi “Đối chiếu bản được công bố với bản gốc nếu có. Nhãn AI chỉ cho biết điều người đăng khai báo.”

**Lời đề xuất**

> Bản này có thông tin về việc sử dụng AI. Chỉ từ nhãn đó, Vee chưa thể xác định ai đã gắn nhãn hoặc phần nào thực sự được chỉnh sửa.

- **Khi dùng** · Nhãn ghi rõ hình hoặc giọng có sử dụng AI.
- **Khi loại** · Chỉ có điểm mô hình hoặc dòng giới thiệu bản dịch.
- **Giới hạn** · TechCrunch và YouTube cùng nói về tính năng của YouTube. C2PA giải thích giới hạn của thông tin nguồn gốc, không kiểm chứng nhãn cụ thể.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · YT | TechCrunch · [YouTube will now automatically label AI videos · TechCrunch](https://techcrunch.com/2026/05/27/youtube-will-now-automatically-label-ai-videos/) · 2026-05-27 | Mục mở đầu về gắn nhãn tự động. Nhãn có thể được hệ thống tạo, không đủ để quy cho người đăng. |
| Nguồn gốc · YT | YouTube Help · [Disclosing use of GenAI content - Android phone & tablet - YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en) | Automatic detection of AI content. YouTube có thể tự gắn nhãn AI. Chỉ dùng làm ví dụ về nguồn gắn nhãn. |
| Nguồn gốc · C2PA | C2PA · [C2PA Explainer 1.4](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) | mục 3.3. Tách bằng chứng xuất xứ và tính đúng của nội dung. Vee không xác minh chữ ký trong mốc này. |

Đối chiếu 2026-12-21 · 3 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

<a id="k02"></a>

## K02 · So sánh bản lồng tiếng

**Điểm chỉnh** · Tách phép đo của hệ thống khỏi lời xác nhận của người xem.

Bản trước ghi “Đối chiếu cùng đoạn ở bản ngôn ngữ gốc. Lồng tiếng có thể ảnh hưởng độ khớp, chưa xác định nguyên nhân.”

**Lời đề xuất**

> Bạn cho biết đây là bản lồng tiếng. Nếu có bản gốc, bạn có thể so sánh cùng đoạn. Chưa thể quy độ lệch cho việc lồng tiếng.

- **Khi dùng** · Có phép đo lệch hợp lệ và xác nhận riêng rằng lời gốc đã được thay.
- **Khi loại** · Chỉ ghi có bản dịch, thêm thuyết minh hoặc chưa đo đồng bộ.
- **Giới hạn** · Nghiên cứu TACL bàn về khớp môi khi lồng tiếng. The Guardian mô tả một trường hợp chỉnh hình môi. YouTube minh họa cách xem hai đường tiếng. Không nguồn nào xác định nguyên nhân của video đang xét.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · GUARDIAN | The Guardian · [Watch the Skies review – see the lips move in alien abduction sci-fi with pioneering AI · Film · The Guardian](https://www.theguardian.com/film/2025/jul/08/watch-the-skies-review-alien-abduction-sci-fi-ai-vlubbing) · 2025-07-08 | Mô tả kỹ thuật chỉnh chuyển động môi trong Watch the Skies. Ví dụ về bản đổi ngôn ngữ có điều chỉnh hình miệng. Không dùng một bộ phim để suy ra nguyên nhân độ lệch. |
| Nguồn gốc · TACL | Brannon và cộng sự · [Dubbing in Practice](https://aclanthology.org/2023.tacl-1.25/) | TACL 2023, abstract. Lồng tiếng có các ràng buộc thời gian. Không quy mọi độ lệch cho biên dịch hoặc giả mạo. |
| Nguồn gốc · YT | YouTube Help · [Use automatic dubbing - Android phone & tablet - YouTube Help](https://support.google.com/youtube/answer/15569972?hl=en) | Đoạn mở đầu và chuyển giữa bản gốc, bản lồng tiếng. Nhãn auto-dubbed có thể xuất hiện ở phần mô tả. Nếu có thể, so hai đường tiếng. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k03"></a>

## K03 · Chuyển tiền kèm thúc ép

**Điểm chỉnh** · Không nhắc lại cách gọi đã thất bại hoặc bước phòng ngừa khi đã chuyển.

Bản trước ghi “Đối chiếu yêu cầu qua số bạn đã lưu trước đây.”

**Lời đề xuất**

> Hãy kiểm tra yêu cầu qua số liên hệ bạn đã biết từ trước, ngoài cuộc trò chuyện đang yêu cầu chuyển tiền.

- **Khi dùng** · Đề nghị thanh toán đi kèm áp lực trong cùng giao dịch.
- **Khi loại** · Hai người nói về hai giao dịch khác nhau, đã chuyển tiền hoặc đã đối chiếu độc lập.
- **Giới hạn** · VnExpress mô tả tình huống. Công an Vĩnh Long và FTC hỗ trợ nguyên tắc dùng liên hệ có từ trước. Không kết luận deepfake qua giọng hay thời lượng.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · NEWS01 | VnExpress · [Nhận biết cuộc gọi deepfake mạo danh - Báo VnExpress](https://vnexpress.net/nhan-biet-cuoc-goi-deepfake-mao-danh-4599668.html) · 2023-05-02 | Đoạn kết, xác nhận qua bên liên quan. Tình huống giả giọng, gọi video liên quan vay tiền. Không dùng thời lượng cuộc gọi làm ngưỡng phát hiện. |
| Nguồn gốc · VLPOL | Công an tỉnh Vĩnh Long · [Cảnh giác thủ đoạn chiếm đoạt tài khoản mạng xã hội, giả mạo người thân để lừa đảo - Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) · 2026-10-20 | Các khuyến cáo về liên lạc độc lập, người nhận mới và ứng dụng lạ. Xác minh qua số lưu từ trước, kiểm bên nhận và không cài ứng dụng theo tin nhắn lạ. |
| Nguồn gốc · FTC | FTC · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · 2023-03-20 | Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k04"></a>

## K04 · Truy nguồn bản đăng lại

**Điểm chỉnh** · Bỏ giả định video đã bị thay đổi. Duy trì đối chứng thu hồi ở mọi bản.

Bản trước ghi “Tìm bản đăng ban đầu để đối chiếu phần đã thay đổi.”

**Lời đề xuất** · Chỉ xem khi duyệt, không hiển thị tại TEST_R7

> Nếu có bản đăng sớm hơn, hãy so sánh cùng đoạn và bối cảnh. Bản tìm được sớm nhất chưa chắc là bản gốc.

- **Khi dùng** · Đã xác nhận đây là bản đăng lại, chỉ dùng kiểm điều kiện trong môi trường tách biệt.
- **Khi loại** · Chỉ có file chuyển tiếp, chưa biết lần đăng hoặc thẻ đã bị thu hồi.
- **Giới hạn** · AFP dùng khung hình để tìm bản trước. Google mô tả thời điểm hệ thống tìm thấy hình, không chứng minh tác giả. Không tự gửi hình người dùng ra ngoài.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · AFP | AFP Fact Check · [How to find the source of a video (or, how to do a reverse video search) · Fact Check](https://factcheck.afp.com/doc.afp.com.36RH9NV) · 2024-12-26 | Ví dụ đối chiếu khung hình với các bản đăng năm 2016. Tìm bản trước và ngữ cảnh. Không xem kết quả sớm nhất là bằng chứng chắc chắn về tác giả. |
| Nguồn gốc · GOOGLE_SEARCH | Google Search Help · [Learn more about an image - Google Search Help](https://support.google.com/websearch/answer/14177408?hl=en) | When Google first found the image. Tìm phiên bản hình ảnh xuất hiện sớm hơn. Ngày lập chỉ mục không xác định người tạo. |
| Nguồn gốc · C2PA | C2PA · [C2PA Explainer 1.4](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) | mục 3.3. Tách bằng chứng xuất xứ và tính đúng của nội dung. Vee không xác minh chữ ký trong mốc này. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k05"></a>

## K05 · Phí khôi phục tài khoản

**Điểm chỉnh** · Giữ nguyên điều kiện và phạm vi thu hồi. Không đánh đồng với K21.

Bản trước ghi “Tự mở kênh hỗ trợ chính thức của dịch vụ để kiểm tra điều kiện khôi phục.”

**Lời đề xuất** · Chỉ xem khi duyệt, không hiển thị tại TEST_R7

> Hãy tự mở mục khôi phục tài khoản của dịch vụ để kiểm tra quy trình và khoản phí được yêu cầu.

- **Khi dùng** · Có điều kiện nộp phí hoặc cọc trước khi khôi phục tài khoản.
- **Khi loại** · Chỉ báo giá, đã nộp tiền hoặc yêu cầu lấy lại tiền bị lừa.
- **Giới hạn** · Tuổi Trẻ nêu trường hợp Facebook. FTC chỉ đến kênh khôi phục của từng nền tảng, gồm Facebook và Google. Trang Google chỉ mô tả chính sách Google. Không suy dịch vụ bên ngoài đều gian lận.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · TUOITRE | Tuổi Trẻ Online · [Dịch vụ 'bảo vệ, lấy lại tài khoản Facebook' có đáng tin? - Tuổi Trẻ Online](https://tuoitre.vn/dich-vu-bao-ve-lay-lai-tai-khoan-facebook-co-dang-tin-100260824161312014.htm) · 2026-08-24 | Phí dịch vụ, thông tin nhạy cảm và quy trình khiếu nại. Tình huống Facebook. Không khẳng định mọi dịch vụ khôi phục đều gian lận. |
| Nguồn gốc · GOOGLE_ACCOUNT | Google Account Help · [Cách khôi phục Tài khoản Google hoặc Gmail](https://support.google.com/accounts/answer/7682439?hl=vi) | Khôi phục tài khoản và giới hạn hỗ trợ. Mô phỏng đường hỗ trợ chính thức, không khái quát quy trình Google cho mọi nền tảng. |
| Nguồn gốc · FTC | FTC · [How To Recover Your Hacked Email or Social Media Account](https://consumer.ftc.gov/articles/how-recover-your-hacked-email-or-social-media-account) | Các bước khôi phục tài khoản qua nhà cung cấp. Hướng dẫn khôi phục của từng dịch vụ, gồm Facebook và Google. Không xác nhận phí hoặc cam kết khôi phục. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k06"></a>

## K06 · Yêu cầu chia sẻ mã hoặc mật khẩu

**Điểm chỉnh** · Lời dẫn AUTH_NOW đã yêu cầu ngừng chia sẻ. Thẻ chỉ bổ sung cách kiểm tra. Nếu đã lộ, chuyển hướng K15.

Bản trước ghi “Kiểm tra yêu cầu bằng kênh liên hệ quen thuộc.”

**Lời đề xuất**

> Nếu cần kiểm tra, hãy tự mở ứng dụng hoặc trang hỗ trợ chính thức của dịch vụ. Đừng dùng số hay đường dẫn do bên yêu cầu gửi.

- **Khi dùng** · Người liên hệ yêu cầu đọc hoặc gửi bí mật đăng nhập cho họ.
- **Khi loại** · Tự nhập trên kênh của mình, chỉ nghe lời cảnh báo hoặc đã chia sẻ.
- **Giới hạn** · VietnamPlus và FTC đề cập mã ngân hàng. Google phân biệt khôi phục tài khoản với tiết lộ thông tin bí mật. Không xác nhận bất kỳ liên kết nào là an toàn.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · ABBANK | VietnamPlus · TTXVN · [Cảnh giác với thủ đoạn mượn danh nhân viên ngân hàng và giả mạo QR code](https://www.vietnamplus.vn/canh-giac-voi-thu-doan-muon-danh-nhan-vien-ngan-hang-va-gia-mao-qr-code-post918736.vnp) · 2024-01-01 | Khuyến cáo đối chiếu chủ cửa hàng sau quét mã. Đối chiếu người nhận đúng điểm thanh toán. Bài dẫn ABBANK, cùng họ nguồn với BANK01. |
| Nguồn gốc · FTC | FTC · [What’s a verification code and why would someone ask me for it? · Consumer Advice](https://consumer.ftc.gov/consumer-alerts/2024/03/whats-verification-code-why-would-someone-ask-me-it) | Phần mã xác thực và liên hệ ngân hàng. Không chia sẻ mã xác thực. Dùng thông tin liên hệ tự kiểm chứng. |
| Nguồn gốc · GOOGLE_ACCOUNT | Google Account Help · [Cách khôi phục Tài khoản Google hoặc Gmail](https://support.google.com/accounts/answer/7682439?hl=vi) | Khôi phục tài khoản và giới hạn hỗ trợ. Mô phỏng đường hỗ trợ chính thức, không khái quát quy trình Google cho mọi nền tảng. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k07"></a>

## K07 · Nguồn cài ứng dụng và liên kết

**Điểm chỉnh** · Bổ sung trường hợp chỉ yêu cầu mở liên kết. Không gán mọi liên kết là độc hại.

Bản trước ghi “Kiểm tra nguồn ứng dụng qua kênh chính thức trước khi thao tác.”

**Lời đề xuất**

> Hãy tự tìm kênh chính thức của dịch vụ để kiểm tra yêu cầu trước khi mở liên kết hoặc cài ứng dụng.

- **Khi dùng** · Người liên hệ yêu cầu truy cập liên kết hoặc cài ứng dụng.
- **Khi loại** · Bài hướng dẫn chung, lời trích hoặc đã cài ứng dụng.
- **Giới hạn** · Báo Chính phủ minh họa VNeID. Công an Vĩnh Long nêu cả hai hành vi. Android Help chỉ hướng dẫn tải trên Android.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · NEWS04 | Báo Điện tử Chính phủ · [Cảnh báo cuộc gọi giả danh công an 'hướng dẫn kích hoạt tài khoản VNeID'](https://baochinhphu.vn/canh-bao-cuoc-goi-gia-danh-cong-an-huong-dan-kich-hoat-tai-khoan-vneid-10223100617184122.htm) · 2023-10-06 | Khuyến cáo cài đặt VNeID từ nguồn chính thống. Cuộc gọi hướng dẫn cài ứng dụng giả. Không gán mọi cuộc gọi là giả. |
| Nguồn gốc · VLPOL | Công an tỉnh Vĩnh Long · [Cảnh giác thủ đoạn chiếm đoạt tài khoản mạng xã hội, giả mạo người thân để lừa đảo - Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) · 2026-10-20 | Các khuyến cáo về liên lạc độc lập, người nhận mới và ứng dụng lạ. Xác minh qua số lưu từ trước, kiểm bên nhận và không cài ứng dụng theo tin nhắn lạ. |
| Nguồn gốc · ANDROID | Android Help · [Tải ứng dụng xuống thiết bị Android - Android Trợ giúp](https://support.google.com/android/answer/9457058?hl=vi) | Khuyến nghị tải ứng dụng từ Google Play. Ví dụ kênh phân phối Android, không bảo đảm ứng dụng an toàn. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k08"></a>

## K08 · Người nhận khác dự kiến

**Điểm chỉnh** · Tách sai bên nhận khỏi khác tên đơn thuần. Sau khi gửi chuyển sang K14.

Bản trước ghi “Đối chiếu lại bên nhận dự kiến qua kênh bạn đã biết.”

**Lời đề xuất**

> Hãy xác minh người nhận và mục đích thanh toán qua kênh bạn tự tìm được trước khi chuyển.

- **Khi dùng** · Người xem xác nhận sai bên nhận dự kiến, chưa giải quyết.
- **Khi loại** · Chỉ khác cách viết tên nhưng đã xác minh đúng bên nhận hoặc đã gửi tiền.
- **Giới hạn** · VietnamPlus đề cập kiểm bên nhận tại điểm bán. Công an Vĩnh Long và Scamwatch hỗ trợ việc đối chiếu với bên dự định trả.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · ABBANK | VietnamPlus · TTXVN · [Cảnh giác với thủ đoạn mượn danh nhân viên ngân hàng và giả mạo QR code](https://www.vietnamplus.vn/canh-giac-voi-thu-doan-muon-danh-nhan-vien-ngan-hang-va-gia-mao-qr-code-post918736.vnp) · 2024-01-01 | Khuyến cáo đối chiếu chủ cửa hàng sau quét mã. Đối chiếu người nhận đúng điểm thanh toán. Bài dẫn ABBANK, cùng họ nguồn với BANK01. |
| Nguồn gốc · VLPOL | Công an tỉnh Vĩnh Long · [Cảnh giác thủ đoạn chiếm đoạt tài khoản mạng xã hội, giả mạo người thân để lừa đảo - Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) · 2026-10-20 | Các khuyến cáo về liên lạc độc lập, người nhận mới và ứng dụng lạ. Xác minh qua số lưu từ trước, kiểm bên nhận và không cài ứng dụng theo tin nhắn lạ. |
| Nguồn gốc · ACCC | Scamwatch · ACCC · [Scam alert: Fake business invoice scams · Scamwatch](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams) · 2024-04-04 | How the scam works và Protect yourself. Phản hồi cùng chuỗi tin có thể đến người mạo danh. Xác minh thay đổi qua liên hệ độc lập. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k09"></a>

## K09 · Tài khoản mới tự nhận là người quen

**Điểm chỉnh** · Không biến việc đổi tài khoản thành bằng chứng mạo danh.

Bản trước ghi “Kiểm tra lời tự giới thiệu qua cách liên hệ trước đây.”

**Lời đề xuất**

> Bạn có thể kiểm tra với người quen bằng cách liên hệ trước đây, ngoài tài khoản mới vừa nhắn.

- **Khi dùng** · Có yêu cầu cá nhân, tài khoản mới tự nhận là người quen và hành động đã là VERIFY hoặc PAUSE.
- **Khi loại** · Chỉ có tài khoản mới, không có căn cứ hành động, đã kiểm tra hoặc không liên hệ được.
- **Giới hạn** · VTV minh họa tài khoản giống người quen. Công an Vĩnh Long và FTC khuyến nghị dùng liên hệ đã biết. Việc tài khoản mới là thông tin do người dùng cung cấp.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · VTV_QN | VTV · [Cảnh báo chiêu lừa đảo tạo lập tài khoản ngân hàng trùng tên để lừa tiền](https://vtv.vn/xa-hoi/canh-bao-chieu-lua-dao-tao-lap-tai-khoan-ngan-hang-trung-ten-de-lua-tien-20240512191814901.htm) · 2024-05-13 | Thông tin Công an Quảng Ninh và khuyến cáo xác minh trước chuyển tiền. Tài khoản trông giống người quen không thay được đối chiếu độc lập. |
| Nguồn gốc · VLPOL | Công an tỉnh Vĩnh Long · [Cảnh giác thủ đoạn chiếm đoạt tài khoản mạng xã hội, giả mạo người thân để lừa đảo - Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) · 2026-10-20 | Các khuyến cáo về liên lạc độc lập, người nhận mới và ứng dụng lạ. Xác minh qua số lưu từ trước, kiểm bên nhận và không cài ứng dụng theo tin nhắn lạ. |
| Nguồn gốc · FTC | FTC · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · 2023-03-20 | Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k10"></a>

## K10 · Thay đổi thông tin thanh toán

**Điểm chỉnh** · So với thỏa thuận cũ là chưa đủ khi chính chuỗi thông báo có thể bị can thiệp.

Bản trước ghi “Đối chiếu phần thông tin vừa thay đổi với thỏa thuận ban đầu.”

**Lời đề xuất**

> Hãy đối chiếu phần thay đổi với thỏa thuận ban đầu qua thông tin liên hệ bạn có từ trước, ngoài chuỗi tin báo thay đổi.

- **Khi dùng** · Người xem xác nhận đã có thỏa thuận và thông tin thanh toán vừa đổi.
- **Khi loại** · Chỉ có giao dịch mới, đã chuyển tiền hoặc đã đối chiếu độc lập.
- **Giới hạn** · ABC News Australia và Scamwatch minh họa thay đổi chi tiết thanh toán. Chỉ dùng nguyên tắc xác minh, không áp quy định pháp lý Úc.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · ABC_AU | ABC News Australia · [Scammers target Australian real estate sales through payment redirection scams - ABC News](https://www.abc.net.au/news/2024-07-17/scammers-target-australian-property-sales/104103298) · 2024-07-17 | Vụ việc thanh toán bất động sản và khuyến cáo gọi xác nhận. Minh họa thay đổi thông tin chuyển tiền. Không áp dụng quy định tài chính Úc tại Việt Nam. |
| Nguồn gốc · ACCC | Scamwatch · ACCC · [Scam alert: Fake business invoice scams · Scamwatch](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams) · 2024-04-04 | How the scam works và Protect yourself. Phản hồi cùng chuỗi tin có thể đến người mạo danh. Xác minh thay đổi qua liên hệ độc lập. |

Đối chiếu 2026-12-21 · 2 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

<a id="k11"></a>

## K11 · Kiểm tra qua kênh độc lập

**Điểm chỉnh** · Làm rõ vì sao bước đã thực hiện chưa độc lập.

Bản trước ghi “Hãy đối chiếu qua một kênh khác mà bạn đã biết từ trước.”

**Lời đề xuất**

> Bạn mới hỏi lại chính tài khoản đã gửi yêu cầu. Hãy đối chiếu bằng một kênh liên hệ bạn đã biết từ trước.

- **Khi dùng** · Người dùng chọn chỉ hỏi lại cùng tài khoản trong một yêu cầu cá nhân.
- **Khi loại** · Đã xác nhận hoặc phủ nhận độc lập, hoặc đã thử nhưng không liên hệ được.
- **Giới hạn** · Người Lao Động khuyến nghị kiểm tra qua kênh chính thức. Scamwatch giải thích rủi ro trả lời cùng chuỗi tin. Hai bài Scamwatch chỉ tính một nhóm.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · NLDO | Người Lao Động qua Tuổi Trẻ · [Cần làm gì khi bị lừa đảo trực tuyến?](https://tuoitre.vn/nld/can-lam-gi-khi-bi-lua-dao-truc-tuyen-196260309141450763.htm) · 2026-03-09 | Các bước kiểm tra thông tin và xử lý khi lỡ cung cấp dữ liệu. Xác minh qua kênh chính thức, bảo vệ thông tin và liên hệ ngân hàng. Không dùng thử thách video làm bằng chứng danh tính. |
| Nguồn gốc · ACCC | Scamwatch · ACCC · [Scam alert: Fake business invoice scams · Scamwatch](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams) · 2024-04-04 | How the scam works và Protect yourself. Phản hồi cùng chuỗi tin có thể đến người mạo danh. Xác minh thay đổi qua liên hệ độc lập. |
| Nguồn gốc · ACCC | National Anti-Scam Centre · Scamwatch · [Scammers impersonating banks](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · 2024-10-18 | Stop, Check, Protect. So yêu cầu mã, thao tác ngân hàng và kiểm tra qua kênh độc lập. Không áp quy trình pháp lý Úc. |

Đối chiếu 2026-12-21 · 3 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

<a id="k12"></a>

## K12 · Không có kênh tiếng

**Điểm chỉnh** · Bỏ nguồn HAX vốn chỉ hướng dẫn trải nghiệm. Tách thiếu kênh khỏi chất lượng kém và lỗi xử lý.

Bản trước ghi “Bản đang xem thiếu âm thanh. Bạn có thể thử bản có tiếng nếu muốn kiểm tra giọng nói.”

**Lời đề xuất**

> Bản này không có đường tiếng nên Vee chưa thể đánh giá giọng nói. Nếu có bản kèm tiếng, bạn có thể dùng bản đó để kiểm tra.

- **Khi dùng** · Bộ đọc tệp đã xác nhận không có đường âm thanh.
- **Khi loại** · Có đường tiếng nhưng im lặng, nhiễu, lỗi giải mã hoặc chưa chạy mô hình.
- **Giới hạn** · TechCrunch và ElevenLabs mô tả cùng một họ sản phẩm cần mẫu âm thanh. Điều kiện NO_AUDIO là quy tắc kỹ thuật của Vetra, không phải kết quả kiểm thử M2 và không yêu cầu gửi file cho ElevenLabs.
- **Căn cứ Vetra** · [Mẫu trạng thái kênh](../../../backend/app/evidence/media.py) ghi NO_TRACK khi thiếu đường tiếng. Không dùng kết quả của sản phẩm khác để suy ra hiệu năng M2.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · ELEVEN | TechCrunch · [Voice-generating platform ElevenLabs raises $19M, launches detection tool · TechCrunch](https://techcrunch.com/2023/06/20/voice-generating-platform-elevenlabs-raises-19m-launches-detection-tool/?tpcc=tcplustwitter) · 2023-06-20 | Đoạn giới thiệu AI Speech Classifier. Ví dụ một công cụ nhận mẫu âm thanh. Không suy ra khả năng hay độ chính xác của Vetra. |
| Nguồn gốc · ELEVEN | ElevenLabs Documentation · [How can I check whether a piece of audio was generated by ElevenLabs? · ElevenLabs Documentation](https://elevenlabs.io/docs/help-center/legal/audio-detector/how-can-i-check-whether-a-piece-of-audio-was-generated-by-eleven-labs) | Phần hướng dẫn kiểm tra tệp âm thanh. Công cụ này cần tệp âm thanh và chỉ kiểm dấu vết thuộc phạm vi sản phẩm của họ. |

Đối chiếu 2026-12-21 · 2 tài liệu · 1 nhóm nguồn · Chờ duyệt độc lập.

<a id="k13"></a>

## K13 · Giới hạn của độ lệch hình và tiếng

**Điểm chỉnh** · Phân biệt lỗi đồng bộ trong tệp với độ trễ khi phát. Khi có xác nhận lồng tiếng ưu tiên K02.

Bản trước ghi “Chỉ từ độ lệch này chưa xác định được nguyên nhân.”

**Lời đề xuất**

> Vee đo được độ lệch giữa hình và tiếng. Riêng dấu hiệu này chưa cho biết nguyên nhân hoặc chứng minh video bị làm giả.

- **Khi dùng** · Có đoạn đo được độ lệch hợp lệ, đúng người đang nói.
- **Khi loại** · Chỉ thấy lệch khi phát trên thiết bị, không có phép đo trong tệp hoặc thiếu kênh.
- **Giới hạn** · The Guardian minh họa độ trễ thiết bị. YouTube nêu khác biệt thời lượng hai đường dữ liệu. TACL bàn về bản dịch. Đây là các khả năng, không phải chẩn đoán của clip.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · GUARDIAN | The Guardian · [That sync'ing feeling – when your soundbar lets you down · Money · The Guardian](https://www.theguardian.com/money/2020/sep/06/that-syncing-feeling-when-your-soundbar-lets-you-down) · 2020-09-06 | Phần mô tả âm thanh đến trước hoặc sau hình ảnh. Ví dụ lệch khi phát qua thiết bị, phân biệt với sai lệch đã đo trong tệp. |
| Nguồn gốc · YT | YouTube Help · [Troubleshoot audio or video issues with uploads on YouTube - YouTube Help](https://support.google.com/youtube/answer/58134?hl=en) | Audio and video are out of sync. Sai khác thời lượng hai đường dữ liệu có thể ảnh hưởng đồng bộ. Không khẳng định đây là nguyên nhân của clip cụ thể. |
| Nguồn gốc · TACL | Brannon và cộng sự · [Dubbing in Practice](https://aclanthology.org/2023.tacl-1.25/) | TACL 2023, abstract. Lồng tiếng có các ràng buộc thời gian. Không quy mọi độ lệch cho biên dịch hoặc giả mạo. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k14"></a>

## K14 · Sau khi đã chuyển tiền

**Điểm chỉnh** · Thêm kênh ngân hàng tại Việt Nam và giới hạn không bảo đảm lấy lại tiền.

Bản trước ghi “Nếu nghi ngờ giao dịch, hãy liên hệ ngay với đơn vị chuyển tiền qua kênh chính thức để hỏi cách xử lý.”

**Lời đề xuất**

> Nếu nghi ngờ giao dịch, hãy liên hệ ngay với ngân hàng hoặc đơn vị chuyển tiền qua kênh chính thức để báo sự việc và hỏi cách xử lý.

- **Khi dùng** · Người dùng xác nhận đã chuyển một phần hoặc toàn bộ trong giao dịch đang xét.
- **Khi loại** · Mới nhận yêu cầu hoặc đang chuẩn bị, giao dịch cũ không liên quan.
- **Giới hạn** · VTV và sổ tay lưu trên cổng An Giang hỗ trợ xử lý sớm. FTC chỉ đối chiếu cách báo đơn vị chuyển tiền, không suy thời hạn hoặc quyền hoàn tiền tại Việt Nam.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · VTV_QN | VTV · [Lừa đảo sử dụng trí tuệ nhân tạo (AI): Cách nhận biết và phòng tránh](https://vtv.vn/lua-dao-su-dung-tri-tue-nhan-tao-ai-cach-nhan-biet-va-phong-tranh-10026073015274304.htm) · 2026-07-30 | Khuyến cáo của Công an Quảng Ninh khi đã chuyển tiền hoặc cung cấp dữ liệu. Hành động sớm qua ngân hàng, không cam kết thu hồi tiền. |
| Nguồn gốc · VN_HANDBOOK | Sở KH&CN An Giang · bản lưu sổ tay · [Sổ tay kỹ năng nhận diện và phòng chống lừa đảo trực tuyến](https://skhcn.angiang.gov.vn/sites/default/files/2024-10/Handbook_Ky_nang_nhan_dien_va_phong_chong_LDTT.pdf#page=22) | PDF trang 22–23, xử lý sau lừa đảo. Liên hệ ngân hàng khi bị lừa chuyển tiền hoặc lộ thông tin tài chính, thay mật khẩu. |
| Nguồn gốc · FTC | FTC · [What To Do if You Were Scammed](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) | Bank transfers, wire transfers và phần cung cấp thông tin tài khoản. Đối chiếu bước báo ngân hàng hoặc đơn vị chuyển tiền và đổi mật khẩu bị lộ. Không áp dụng luật hoàn tiền Hoa Kỳ. |

Đối chiếu 2026-12-21 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k15"></a>

## K15 · Sau khi đã chia sẻ thông tin đăng nhập

**Điểm chỉnh** · Tách xử lý khi lộ mật khẩu khỏi khi lộ mã. Không dùng lời khuyên đổi mật khẩu như biện pháp duy nhất cho OTP ngân hàng.

Bản trước ghi “Mở kênh bảo mật chính thức của dịch vụ để kiểm tra hoạt động tài khoản.”

**Lời đề xuất**

> Hãy mở kênh bảo mật chính thức của dịch vụ ngay. Nếu đã lộ mật khẩu, hãy đổi mật khẩu đó. Nếu liên quan tài khoản ngân hàng, hãy liên hệ ngân hàng ngay qua kênh chính thức.

- **Khi dùng** · Đã xác nhận chia sẻ bí mật đăng nhập của yêu cầu hiện tại.
- **Khi loại** · Chỉ nhận mã, tự nhập hoặc chưa chia sẻ cho bên liên hệ.
- **Giới hạn** · VTV và sổ tay trong nước hỗ trợ nhánh ngân hàng. FTC và Google hỗ trợ đổi mật khẩu, kiểm tra tài khoản. Không suy mất quyền hay thiệt hại khi người dùng chưa xác nhận.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · VTV | VTV · [Người dân cần làm gì khi bị lừa đảo trực tuyến?](https://vtv.vn/cong-nghe/nguoi-dan-can-lam-gi-khi-bi-lua-dao-truc-tuyen-20230623163123885.htm) · 2023-06-23 | Khuyến cáo khi đã mất tiền hoặc thông tin bị rò rỉ. Liên hệ ngân hàng, thay mật khẩu đã lộ và theo dõi tài khoản. |
| Báo chí · VTV_QN | VTV · [Lừa đảo sử dụng trí tuệ nhân tạo (AI): Cách nhận biết và phòng tránh](https://vtv.vn/lua-dao-su-dung-tri-tue-nhan-tao-ai-cach-nhan-biet-va-phong-tranh-10026073015274304.htm) · 2026-07-30 | Khuyến cáo của Công an Quảng Ninh khi đã chuyển tiền hoặc cung cấp dữ liệu. Hành động sớm qua ngân hàng, không cam kết thu hồi tiền. |
| Nguồn gốc · VN_HANDBOOK | Sở KH&CN An Giang · bản lưu sổ tay · [Sổ tay kỹ năng nhận diện và phòng chống lừa đảo trực tuyến](https://skhcn.angiang.gov.vn/sites/default/files/2024-10/Handbook_Ky_nang_nhan_dien_va_phong_chong_LDTT.pdf#page=22) | PDF trang 22–23, xử lý sau lừa đảo. Liên hệ ngân hàng khi bị lừa chuyển tiền hoặc lộ thông tin tài chính, thay mật khẩu. |
| Nguồn gốc · FTC | FTC · [What To Do if You Were Scammed](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) | Bank transfers, wire transfers và phần cung cấp thông tin tài khoản. Đối chiếu bước báo ngân hàng hoặc đơn vị chuyển tiền và đổi mật khẩu bị lộ. Không áp dụng luật hoàn tiền Hoa Kỳ. |
| Nguồn gốc · GOOGLE_ACCOUNT | Google · [Bảo vệ tài khoản Google bị tấn công](https://support.google.com/accounts/answer/6294825?hl=vi) | Bước 2. Ví dụ kiểm tra hoạt động bảo mật trên tài khoản Google. Không suy ra tài khoản đã bị chiếm. |

Đối chiếu 2026-12-21 · 5 tài liệu · 5 nhóm nguồn · Chờ duyệt độc lập.

<a id="k16"></a>

## K16 · Phạm vi nhãn bản dịch hoặc minh họa

**Điểm chỉnh** · Không mặc định người đăng tự ghi, không chuyển DUB thành DUBBED hay SYNTHETIC.

Bản trước ghi “Thông tin trên mô tả là lời công bố của người đăng. Điều đó chưa xác minh cách tạo video.”

**Lời đề xuất**

> Phần mô tả cho biết cách video được giới thiệu. Chỉ từ mô tả này, Vee chưa thể xác minh video đã được tạo hoặc chỉnh sửa thế nào.

- **Khi dùng** · Mô tả ghi có dịch, thuyết minh hoặc dựng minh họa, không kèm nhãn AI cụ thể.
- **Khi loại** · Không xem được mô tả hoặc đồng thời có thông tin AI được xác nhận.
- **Giới hạn** · TechCrunch và YouTube chỉ xác minh tính năng đường tiếng. C2PA hỗ trợ giới hạn suy luận. Với nội dung dựng minh họa hoặc thuyết minh, Vee chỉ thuật lại nhãn, chưa xác minh kỹ thuật.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · YT | TechCrunch · [YouTube launches a multi-language audio feature for dubbing videos, previously tested by MrBeast · TechCrunch](https://techcrunch.com/2023/02/23/youtube-launches-a-multi-language-audio-feature-for-dubbing-videos-previously-tested-by-mr-beast/) · 2023-02-23 | Phần mô tả nhiều bản âm thanh trên cùng video. Ví dụ cách hiển thị bản dịch theo ngôn ngữ, không chứng thực hình ảnh hoặc tác giả. |
| Nguồn gốc · YT | YouTube Help · [Use automatic dubbing - Android phone & tablet - YouTube Help](https://support.google.com/youtube/answer/15569972?hl=en) | Đoạn mở đầu và chuyển giữa bản gốc, bản lồng tiếng. Nhãn auto-dubbed có thể xuất hiện ở phần mô tả. Nếu có thể, so hai đường tiếng. |
| Nguồn gốc · C2PA | C2PA · [C2PA Explainer 1.4](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) | mục 3.3. Tách bằng chứng xuất xứ và tính đúng của nội dung. Vee không xác minh chữ ký trong mốc này. |

Đối chiếu 2026-12-21 · 3 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

<a id="k17"></a>

## K17 · Không liên hệ được người thân

**Lời đề xuất**

> Nếu chưa liên lạc được trực tiếp, hãy thử nhờ một người thân khác xác nhận yêu cầu.

- **Khi dùng** · Có lời tự nhận là người thân trong cùng yêu cầu. Không suy từ giọng giống nhau.
- **Khi loại** · Chưa thử gọi hoặc đã xác minh qua kênh độc lập.
- **Giới hạn** · Không lặp bước gọi đã thử. FTC nêu phương án nhờ người thân khác. VnExpress mô tả bối cảnh và việc đối chiếu.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · NEWS01 | VnExpress · [Nhận biết cuộc gọi deepfake mạo danh - Báo VnExpress](https://vnexpress.net/nhan-biet-cuoc-goi-deepfake-mao-danh-4599668.html) · 2023-05-02 | Đoạn kết, xác nhận qua bên liên quan. Tình huống giả giọng, gọi video liên quan vay tiền. Không dùng thời lượng cuộc gọi làm ngưỡng phát hiện. |
| Nguồn gốc · FTC | FTC · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · 2023-03-20 | Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc. |

Đối chiếu 2026-12-20 · 2 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

<a id="k18"></a>

## K18 · Đối chiếu thanh toán QR tại cửa hàng

**Lời đề xuất**

> Đối chiếu tên bên nhận với cửa hàng và kiểm tra số tiền trên màn hình trước khi xác nhận.

- **Khi dùng** · Có yêu cầu thanh toán tại điểm bán bằng QR. Không suy từ hình mã QR.
- **Khi loại** · QR chỉ dẫn đến thực đơn hoặc đã đối chiếu đúng người nhận.
- **Giới hạn** · VietnamPlus dẫn ABBANK, tính chung một họ. Công an Đại Phước bổ sung bước đối chiếu số tiền.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · ABBANK | VietnamPlus · TTXVN · [Cảnh giác với thủ đoạn mượn danh nhân viên ngân hàng và giả mạo QR code](https://www.vietnamplus.vn/canh-giac-voi-thu-doan-muon-danh-nhan-vien-ngan-hang-va-gia-mao-qr-code-post918736.vnp) · 2024-01-01 | Khuyến cáo đối chiếu chủ cửa hàng sau quét mã. Đối chiếu người nhận đúng điểm thanh toán. Bài dẫn ABBANK, cùng họ nguồn với BANK01. |
| Nguồn gốc · ABBANK | ABBANK · [CẢNH BÁO – Lừa đảo bằng mã QR khi thanh toán · ABBank](https://abbank.vn/tin-tuc/canh-bao-ndashnbsplua-dao-bang-ma-qr-khi-thanh-toan.html) · 2025-01-24 | Khuyến cáo kiểm tra kỹ thông tin. Đối chiếu chủ tài khoản khi thanh toán bằng QR. |
| Nguồn gốc · POL02 | Công an xã Đại Phước · Đồng Nai · [Công an xã Đại Phước cảnh báo thủ đoạn dán đè mã qr thanh toán giả mạo tại quán ăn, cửa hàng, bãi giữ xe](https://daiphuoc.dongnai.gov.vn/vi/news/an-ninh-quoc-phong/cong-an-xa-dai-phuoc-canh-bao-thu-doan-dan-de-ma-qr-thanh-toan-gia-mao-tai-quan-an-cua-hang-bai-giu-xe-1920.html) · 2026-12-05 | Khuyến cáo mục 2 về tên người nhận và số tiền. Kiểm người nhận và số tiền tại điểm thanh toán. |

Đối chiếu 2026-12-20 · 3 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

<a id="k19"></a>

## K19 · Đường dẫn cài VNeID được gửi riêng

**Lời đề xuất**

> Với VNeID, hãy tự tìm ứng dụng chính thức trên App Store hoặc Google Play. Tránh cài từ đường dẫn người gọi gửi.

- **Khi dùng** · Đề nghị cài VNeID từ đường dẫn do người liên hệ cung cấp.
- **Khi loại** · Hướng dẫn chung hoặc đã cài đặt.
- **Giới hạn** · Báo Chính phủ và Công an Phú Thọ nêu kênh cài đặt. Không kết luận người gọi là giả danh.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · NEWS04 | Báo Điện tử Chính phủ · [Cảnh báo cuộc gọi giả danh công an 'hướng dẫn kích hoạt tài khoản VNeID'](https://baochinhphu.vn/canh-bao-cuoc-goi-gia-danh-cong-an-huong-dan-kich-hoat-tai-khoan-vneid-10223100617184122.htm) · 2023-10-06 | Khuyến cáo cài đặt VNeID từ nguồn chính thống. Cuộc gọi hướng dẫn cài ứng dụng giả. Không gán mọi cuộc gọi là giả. |
| Nguồn gốc · PHUTHO | Công an tỉnh Phú Thọ · [Cảnh báo chiêu thức lừa đảo cài đặt ứng dụng VNeID giả mạo](https://congan.phutho.gov.vn/article/CANH-BAO-CHIEU-THUC-LUA-DAO-CAI-DAT-UNG-DUNG-4059-34) · 2024-04-15 | Mô tả yêu cầu cài đặt. Tạo đối chứng giữa lời dụ cài ứng dụng và lời cảnh báo. Không gán rủi ro theo tên ứng dụng. |

Đối chiếu 2026-12-20 · 2 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

<a id="k20"></a>

## K20 · Hỗ trợ sinh trắc học tự xưng Vietcombank

**Lời đề xuất**

> Đừng mở liên kết lạ để cập nhật sinh trắc học. Hãy tự kiểm tra yêu cầu qua ứng dụng chính thức hoặc điểm giao dịch của Vietcombank.

- **Khi dùng** · Đủ ba chi tiết gồm tự nhận đại diện Vietcombank, hỗ trợ sinh trắc học và liên kết lạ.
- **Khi loại** · Ngân hàng khác, không rõ tổ chức hoặc đã cài.
- **Giới hạn** · Bài báo dẫn chính ngân hàng, tính là một họ nguồn. Chỉ áp dụng cho kênh của đơn vị nêu tên, cần kiểm lại trước phát hành.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · VCB | Tuổi Trẻ Online · [Không có chuyện nhân viên ngân hàng gọi hỗ trợ cài đặt sinh trắc học - Tuổi Trẻ Online](https://tuoitre.vn/khong-co-chuyen-nhan-vien-ngan-hang-goi-ho-tro-cai-dat-sinh-trac-hoc-20240703180537437.htm) · 2024-07-03 | Khuyến nghị Vietcombank về cập nhật sinh trắc học. Đối chiếu kênh cập nhật của Vietcombank. Cùng họ nguồn với BANK02. |
| Nguồn gốc · VCB | Vietcombank · [Vietcombank cảnh báo hình thức lừa đảo mạo danh nhân viên ngân hàng hỗ trợ cập nhật sinh trắc học nhằm đánh cắp thông tin dịch vụ ngân hàng](https://www.vietcombank.com.vn/vi-VN/Trang-thong-tin-dien-tu/Articles/2024/07/01/20240701_canh-bao-gia-mao-nhan-vien-xac-thuc-sinh-trac-hoc) · 2024-07-01 | Đường dẫn cài ứng dụng và khuyến cáo khách hàng. Không làm theo liên kết lạ nhận qua cuộc gọi hỗ trợ cập nhật sinh trắc học. |

Đối chiếu 2026-12-20 · 2 tài liệu · 1 nhóm nguồn · Chờ duyệt độc lập.

<a id="k21"></a>

## K21 · Đòi phí để lấy lại khoản tiền đã mất

**Lời đề xuất**

> Nếu có người đề nghị thu hồi tiền đã mất và yêu cầu nộp phí trước, hãy kiểm tra qua kênh chính thức trước khi trả thêm tiền.

- **Khi dùng** · Lời đề nghị thu hồi tiền đã mất do lừa đảo đi kèm khoản phí ứng trước. Tách giao dịch cũ khỏi yêu cầu trả phí mới.
- **Khi loại** · Phí khôi phục tài khoản hoặc hoàn hàng bình thường.
- **Giới hạn** · VTV nêu dấu hiệu yêu cầu phí. Bộ Công an ghi nhận yêu cầu chuyển khoản tiếp. FTC đối chiếu thủ đoạn, không dùng quy định pháp lý Mỹ.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · NEWS06 | VTV · [Cảnh giác thủ đoạn giả danh cán bộ công an, luật sư “hỗ trợ lấy lại tiền bị lừa đảo”](https://vtv.vn/canh-giac-thu-doan-gia-danh-can-bo-cong-an-luat-su-ho-tro-lay-lai-tien-bi-lua-dao-100260423221108059.htm) · 2026-04-24 | Mục thủ đoạn và dấu hiệu nhận diện, phí xử lý hồ sơ. Người tự nhận có thể thu hồi tiền yêu cầu chuyển phí trước. |
| Nguồn gốc · POL01 | Bộ Công an · [Cảnh giác với thủ đoạn hỗ trợ lấy lại tiền bị lừa đảo](https://www.bocongan.gov.vn/bai-viet/canh-giac-voi-thu-doan-ho-tro-lay-lai-tien-bi-lua-dao-1758700973) · 2025-09-24 | Vụ việc tại Lâm Đồng, yêu cầu chuyển khoản tiếp. Kiểm chứng thủ đoạn hỗ trợ lấy lại tiền. Không dùng làm căn cứ xác định một cá nhân có tội. |
| Nguồn gốc · US03 | FTC · [Refund and Recovery Scams · Consumer Advice](https://consumer.ftc.gov/articles/refund-and-recovery-scams) | How Refund and Recovery Scams Work. Thủ đoạn đòi phí để lấy lại tiền. Không chuyển quy định Hoa Kỳ sang Việt Nam. |

Đối chiếu 2026-12-20 · 3 tài liệu · 3 nhóm nguồn · Chờ duyệt độc lập.

<a id="k22"></a>

## K22 · Tên giống người quen nhưng chưa xác minh

**Lời đề xuất**

> Tên trùng với người quen vẫn chưa đủ để xác nhận yêu cầu. Hãy đối chiếu qua một kênh bạn đã biết từ trước.

- **Khi dùng** · Người xem xác nhận chỉ thấy tên giống nhau. Không dùng tên thật, không chuyển thành MISMATCH.
- **Khi loại** · Đã xác minh độc lập hoặc thực sự sai người nhận.
- **Giới hạn** · Vụ việc báo chí cho thấy trùng tên vẫn có thể bị mạo danh. FTC hỗ trợ bước liên hệ độc lập.

| Loại · nhóm | Tài liệu · ngày đăng nếu xác định | Phần đối chiếu |
|---|---|---|
| Báo chí · NEWS02 | VnExpress · [Mua tài khoản ngân hàng trùng tên khi lừa chuyển khoản](https://vnexpress.net/mua-tai-khoan-ngan-hang-trung-ten-khi-lua-chuyen-khoan-4580370.html) · 2023-03-12 | Đoạn mở đầu vụ việc ở Huế. Một vụ sử dụng tài khoản ngân hàng trùng tên. Không suy tỷ lệ phổ biến. |
| Nguồn gốc · FTC | FTC · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · 2023-03-20 | Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc. |

Đối chiếu 2026-12-20 · 2 tài liệu · 2 nhóm nguồn · Chờ duyệt độc lập.

## Rà K23–K40

Nguồn kỹ thuật có thể là nghiên cứu gốc và tài liệu kỹ thuật. Bài kiểm chứng tình huống là ví dụ, không ước lượng tỷ lệ phổ biến. PRIMARY chỉ vai trò tài liệu trực tiếp gồm nghiên cứu, hướng dẫn hay khuyến cáo của cơ quan. Ngày xuất bản để null nếu chưa chuẩn hóa. Mỗi lời hướng dẫn là nội dung Vetra soạn. Với K23–K40, phép kiểm hai họ cho phép cùng loại tài liệu. Hai nghiên cứu hoặc hai bài kiểm chứng có thể dùng chung dữ liệu. Kiểm mối quan hệ đó trước khi duyệt. Riêng K29 và K31 dùng cùng hai bài, cần xem lại bằng chứng gốc và phân biệt rõ câu hỏi ai đã nói với câu hỏi đoạn trích thiếu gì. Tất cả nguồn mới chỉ được tham khảo. Không chuyển quyền sang sản phẩm hoặc nhà cung cấp.

<a id="k23"></a>
## K23 · Công bố AI và tín hiệu kỹ thuật cao

Bản đăng có công bố về AI. Tín hiệu kỹ thuật cao cũng không cho biết mục đích sử dụng. Hãy xem phần nào được người đăng hoặc nền tảng ghi chú.

Không suy gian lận hay kết luận nhãn giải thích mọi khung hình. Đối chiếu 2026-12-21 · 3 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [T01 · NIST](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-4.pdf#page=33) | NIST | 3.2.2.2 và 3.2.2.3, giới hạn bộ phát hiện | Đọc điểm theo kênh và điều kiện. Không chuyển kết quả sang ngưỡng Vetra. |
| [YT01 · YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en) | YT | Automatic detection of AI content | YouTube có thể tự gắn nhãn AI. Chỉ dùng làm ví dụ về nguồn gắn nhãn. |
| [PROV01 · C2PA](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) | C2PA | mục 3.3 | Tách bằng chứng xuất xứ và tính đúng của nội dung. Vee không xác minh chữ ký trong mốc này. |

<a id="k24"></a>
## K24 · Điểm thấp vẫn cần xem xét yêu cầu

Tín hiệu kỹ thuật thấp chưa xác minh người gửi. Hãy ưu tiên cảnh báo về yêu cầu cụ thể và kiểm tra qua kênh bạn đã biết.

Gắn sau hướng dẫn hành động. Không tự tạo PAUSE. Đối chiếu 2026-12-21 · 3 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [T01 · NIST](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-4.pdf#page=33) | NIST | 3.2.2.2 và 3.2.2.3, giới hạn bộ phát hiện | Đọc điểm theo kênh và điều kiện. Không chuyển kết quả sang ngưỡng Vetra. |
| [US01 · FTC](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) | FTC | Khuyến cáo trong bài gốc | Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc. |
| [D09 · Công an Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-bao-thu-doan-lua-dao-qua-cuoc-goi-gia-giong-bang-ai-7254.html) | MPS | Khuyến cáo xác minh khi được yêu cầu chuyển tiền | Kiểm tra người gửi qua kênh đã biết. Không suy danh tính từ giọng nói. |

<a id="k25"></a>
## K25 · Bản nén làm giảm chi tiết

Bản đang xem bị hạn chế chi tiết. Nếu có bản gốc rõ hơn, bạn có thể phân tích lại để đối chiếu.

Không suy bị sửa từ chất lượng thấp. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [T01 · NIST](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-4.pdf#page=33) | NIST | 3.2.2.2 và 3.2.2.3, giới hạn bộ phát hiện | Đọc điểm theo kênh và điều kiện. Không chuyển kết quả sang ngưỡng Vetra. |
| [T02 · Rössler và cộng sự](https://arxiv.org/abs/1901.08971) | FFPP | Tóm tắt, các mức nén trong đánh giá | Biến thiên chất lượng video. Không nhận dạng cá nhân. |

<a id="k26"></a>
## K26 · Không đủ vùng mặt để đánh giá

Hệ thống chưa có đủ hình ảnh khuôn mặt rõ để đánh giá phần này. Bạn có thể xem giới hạn của kênh còn lại nếu có.

Không xác định danh tính hay suy thuộc tính cá nhân. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [T03 · NIST](https://pages.nist.gov/frvt/html/frvt_quality.html) | NIST | Các yếu tố chất lượng, góc mặt và biên ảnh | Căn cứ chọn ca chất lượng mặt. Đây không phải kiểm định Deepfake. |
| [T08 · Google AI Edge](https://ai.google.dev/edge/mediapipe/solutions/vision/face_detector) | MEDIAPIPE | Tổng quan và cấu hình phát hiện mặt | Định vị mặt là bước riêng. Không sao chép ngưỡng mặc định. |

<a id="k27"></a>
## K27 · Có tiếng nhưng không đủ chất lượng

Tệp có đường tiếng nhưng chất lượng chưa đủ để đánh giá giọng. Nếu có, hãy thử bản ít nhiễu hơn.

Không áp ngưỡng SNR từ bài báo cho Vetra. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [T04 · Nhóm tác giả arXiv 2512.13744](https://arxiv.org/abs/2512.13744) | SNR | Tóm tắt, thực nghiệm theo SNR | Bản thảo về nhiễu. Không dùng kết quả làm ngưỡng cho tiếng Việt. |
| [T06 · Pan và cộng sự · ISCA](https://www.isca-archive.org/interspeech_2022/pan22_interspeech.html) | ISCA22 | Tóm tắt, ảnh hưởng của nhiễu | Kiểm độ nhạy với tiếng nền, không lấy kết quả thay cho đánh giá trên Vetra. |

<a id="k28"></a>
## K28 · Kết quả hai kênh chưa thống nhất

Dấu hiệu ở hình và tiếng chưa thống nhất. Hãy xem giới hạn của từng kênh và tìm bản gốc trước khi kết luận.

Không tự chọn kênh đúng, tính trung bình hay sửa P1. Đối chiếu 2026-12-21 · 3 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [T05 · Nhóm tác giả arXiv 2307.14491](https://arxiv.org/abs/2307.14491) | MODAL | Tóm tắt, giả mạo theo kênh | Phân biệt kênh bị tác động. Không xác nhận kênh nào đúng trong một clip. |
| [T07 · Nhóm tác giả arXiv 2310.02234](https://arxiv.org/abs/2310.02234) | MISAV | Tóm tắt, biểu diễn chung và riêng theo kênh | Giới hạn tổng hợp tín hiệu âm thanh và hình ảnh. |
| [T01 · NIST](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-4.pdf#page=33) | NIST | 3.2.2.2 và 3.2.2.3, giới hạn bộ phát hiện | Đọc điểm theo kênh và điều kiện. Không chuyển kết quả sang ngưỡng Vetra. |

<a id="k29"></a>
## K29 · Đối chiếu câu nói được gán cho người khác

Hãy tìm bản phát biểu đầy đủ từ nơi công bố gốc và đối chiếu đúng câu. Tên trên hình chưa xác nhận ai đã nói.

Không nhận diện người trong video. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [V01 · AFP Fact Check](https://factcheck.afp.com/doc.afp.com.36JN9JC) | AFP | Đối chiếu bản dài và lời phát biểu | Ví dụ về tác động của việc cắt đoạn. Không gán động cơ. |
| [V04 · Full Fact](https://fullfact.org/politics/sadiq-khan-labour-antisemitic/) | FULLFACT | So đoạn rút gọn với bản đủ | Kiểm phần trước và sau phát biểu. |

<a id="k30"></a>
## K30 · Ngày đăng và thời điểm sự kiện

Hãy đối chiếu mốc thời gian, địa điểm và chú thích với bản đăng trước. Ngày đăng lại chưa chứng minh ngày quay.

Không tự gửi khung hình ra ngoài. Khác ngày chưa chứng minh giả. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [V03 · AFP Fact Check](https://factcheck.afp.com/doc.afp.com.33DR3EP) | AFP | Truy thời điểm và ngữ cảnh đoạn cũ | Ngày đăng lại khác ngày ghi hình. |
| [PROV01 · C2PA](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) | C2PA | mục 3.3 | Tách bằng chứng xuất xứ và tính đúng của nội dung. Vee không xác minh chữ ký trong mốc này. |
| [NEWS10 · AFP Fact Check](https://factcheck.afp.com/doc.afp.com.36RH9NV) | AFP | Ví dụ đối chiếu khung hình với các bản đăng năm 2016 | Tìm bản trước và ngữ cảnh. Không xem kết quả sớm nhất là bằng chứng chắc chắn về tác giả. |

<a id="k31"></a>
## K31 · Đoạn trích thiếu ngữ cảnh

Bạn có thể xem đoạn ngay trước và sau lời trích để kiểm tra điều kiện, phủ định hoặc lời đính chính bị bỏ sót.

Không suy động cơ cắt ghép. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [V04 · Full Fact](https://fullfact.org/politics/sadiq-khan-labour-antisemitic/) | FULLFACT | So đoạn rút gọn với bản đủ | Kiểm phần trước và sau phát biểu. |
| [V01 · AFP Fact Check](https://factcheck.afp.com/doc.afp.com.36JN9JC) | AFP | Đối chiếu bản dài và lời phát biểu | Ví dụ về tác động của việc cắt đoạn. Không gán động cơ. |

<a id="k32"></a>
## K32 · Quảng cáo gắn tên chuyên gia

Hãy kiểm tra thông tin bảo trợ qua kênh do chính người hoặc tổ chức đó công bố. Hình ảnh trong quảng cáo chưa đủ xác nhận họ đồng ý.

Không kết luận sản phẩm hoặc cá nhân gian lận. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [V06 · FTC](https://consumer.ftc.gov/consumer-alerts/2024/04/did-celebrity-really-endorse-maybe-not) | FTC | Phần chính trước bình luận | Kiểm chứng tuyên bố bảo trợ trong quảng cáo. |
| [V07 · Cổng thông tin an toàn thông tin Nghệ An](https://naict.tttt.nghean.gov.vn/attt/series-diem-tin-tuan-09-09-15-09-2024-lua-dao-chiem-doat-tai-san-ngay-cang-tinh-vi-1190.html) | CHORAY | Mục mạo danh bác sĩ Bệnh viện Chợ Rẫy | Tình huống quảng cáo mạo danh tại Việt Nam. Không xác minh chuyên môn. |

<a id="k33"></a>
## K33 · Phụ đề và lời gốc có thể khác nhau

Hãy so phần phụ đề với lời gốc hoặc một bản dịch đáng tin cậy, nhất là các từ phủ định và điều kiện.

Không coi giọng địa phương hay phụ đề tự động là bằng chứng sai. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [V02 · AFP Fact Check](https://factcheck.afp.com/doc.afp.com.36X39BM) | AFP | Đối chiếu tiếng gốc và phụ đề | Minh họa sai lệch phụ đề, không khái quát theo ngôn ngữ. |
| [YT02 · YouTube Help](https://support.google.com/youtube/answer/15569972?hl=en) | YT | Đoạn mở đầu và chuyển giữa bản gốc, bản lồng tiếng | Nhãn auto-dubbed có thể xuất hiện ở phần mô tả. Nếu có thể, so hai đường tiếng. |

<a id="k34"></a>
## K34 · Châm biếm và cảnh tái dựng

Hãy xem mô tả và mục đích của bản dựng trước khi dùng đoạn này làm bằng chứng về một sự kiện.

Không suy nhãn châm biếm chứng minh mọi chi tiết đều hư cấu. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [V05 · Full Fact](https://fullfact.org/online/satirical-video-wef-davos-swearing/) | FULLFACT | Đối chiếu tác giả và ngữ cảnh hài | Phân biệt minh họa với ghi hình sự kiện. |
| [YT01 · YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en) | YT | Automatic detection of AI content | YouTube có thể tự gắn nhãn AI. Chỉ dùng làm ví dụ về nguồn gắn nhãn. |

<a id="k35"></a>
## K35 · Yêu cầu chia sẻ màn hình

Hãy hoãn chia sẻ màn hình với bên hỗ trợ chưa xác minh. Tự liên hệ dịch vụ qua kênh chính thức trước khi tiếp tục.

Xem màn hình không đồng nghĩa điều khiển thiết bị. Đối chiếu 2026-12-21 · 3 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [D02 · Financial Conduct Authority](https://www.fca.org.uk/consumers/screen-sharing-scams) | FCA | What are screen sharing scams, How to protect yourself | Rủi ro lộ thông tin trong cuộc gọi bất ngờ. Không dùng thủ tục tố cáo của Anh ở Việt Nam. |
| [US06 · FTC](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams) | FTC | What tech support scams look like | Yêu cầu cho phép điều khiển thiết bị từ xa trong cuộc gọi hỗ trợ bất ngờ. Không đồng nhất xem màn hình và điều khiển. |
| [D03 · Australian Signals Directorate · ACSC](https://www.cyber.gov.au/alert/australian-businesses-targeted-with-fake-it-support-calls) | ASD | Alert, mô tả giả danh hỗ trợ và truy cập từ xa | Ca tổ chức tại Úc. Không đồng nhất chia sẻ màn hình với quyền điều khiển. |

<a id="k36"></a>
## K36 · Chuyển sang kênh liên lạc khác

Nếu được đề nghị đổi nơi liên lạc, hãy xác nhận lại qua kênh cũ mà bạn đã biết trước khi làm theo yêu cầu mới.

Đổi kênh không tự tạo rủi ro hoặc đổi hành động. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [D04 · Scamwatch](https://www.scamwatch.gov.au/types-of-scams/relationship-scams) | ACCC | Chuyển từ nền tảng ban đầu sang ứng dụng nhắn tin | Tình huống đặc thù quan hệ trực tuyến. Chuyển kênh riêng lẻ chưa đủ kết luận. |
| [D07 · Scamwatch](https://www.scamwatch.gov.au/stop-check-protect) | ACCC | Check và Protect | Xác minh qua kênh độc lập trước hành động. Không sử dụng số nóng nước ngoài. |
| [D08 · Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-bat-coc-online-nham-vao-nguoi-tre-1793524412) | MPS | Khuyến cáo khi bị ép giữ bí mật và cô lập | Phân biệt chỉ dẫn cắt liên lạc với bảo vệ thông tin riêng tư. |

<a id="k37"></a>
## K37 · Bị ngăn kiểm tra với người khác

Nếu bị ngăn kiểm tra với người khác, hãy dừng cuộc trao đổi để tự xác minh qua một đầu mối tin cậy.

Không tự suy PRESS từ yêu cầu giữ kín. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [D01 · Công an Hà Tĩnh](https://congan.hatinh.gov.vn/tin-tuc-su-kien/an-ninh-trat-tu/canh-giac-voi-thu-doan-lua-dao-mao-danh-cong-an-yeu-cau-chuyen-tien-1745490536.caht) | MPS | Đoạn yêu cầu giữ bí mật | Ví dụ cô lập kết hợp yêu cầu hành động. Không coi bảo mật thông thường là gian lận. |
| [D08 · Bộ Công an](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-bat-coc-online-nham-vao-nguoi-tre-1793524412) | MPS | Khuyến cáo khi bị ép giữ bí mật và cô lập | Phân biệt chỉ dẫn cắt liên lạc với bảo vệ thông tin riêng tư. |
| [D05 · FTC](https://consumer.ftc.gov/articles/how-avoid-government-impersonation-scam) | FTC | Kiểm tra liên hệ qua kênh tìm độc lập | Nguyên tắc đối chiếu, không suy quy trình pháp lý Việt Nam. |

<a id="k38"></a>
## K38 · Người liên hệ tự nhận đại diện tổ chức

Hãy tìm thông tin liên hệ công khai của đơn vị và hỏi lại về yêu cầu. Tên hiển thị hoặc chức danh chưa xác minh tư cách người gửi.

Không khẳng định quy trình của mọi tổ chức giống nhau. Đối chiếu 2026-12-21 · 3 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [D05 · FTC](https://consumer.ftc.gov/articles/how-avoid-government-impersonation-scam) | FTC | Kiểm tra liên hệ qua kênh tìm độc lập | Nguyên tắc đối chiếu, không suy quy trình pháp lý Việt Nam. |
| [D01 · Công an Hà Tĩnh](https://congan.hatinh.gov.vn/tin-tuc-su-kien/an-ninh-trat-tu/canh-giac-voi-thu-doan-lua-dao-mao-danh-cong-an-yeu-cau-chuyen-tien-1745490536.caht) | MPS | Đoạn yêu cầu giữ bí mật | Ví dụ cô lập kết hợp yêu cầu hành động. Không coi bảo mật thông thường là gian lận. |
| [D07 · Scamwatch](https://www.scamwatch.gov.au/stop-check-protect) | ACCC | Check và Protect | Xác minh qua kênh độc lập trước hành động. Không sử dụng số nóng nước ngoài. |

<a id="k39"></a>
## K39 · Đã chia sẻ màn hình

Nếu phiên chia sẻ vẫn mở, hãy dừng chia sẻ. Kiểm tra thông tin có thể đã hiện và liên hệ dịch vụ liên quan qua kênh chính thức nếu cần hỗ trợ.

Không khẳng định đã mất tiền, lộ mã hay bị điều khiển. Đối chiếu 2026-12-21 · 2 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [D02 · Financial Conduct Authority](https://www.fca.org.uk/consumers/screen-sharing-scams) | FCA | What are screen sharing scams, How to protect yourself | Rủi ro lộ thông tin trong cuộc gọi bất ngờ. Không dùng thủ tục tố cáo của Anh ở Việt Nam. |
| [US02 · FTC](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) | FTC | Bank transfers, wire transfers và phần cung cấp thông tin tài khoản | Đối chiếu bước báo ngân hàng hoặc đơn vị chuyển tiền và đổi mật khẩu bị lộ. Không áp dụng luật hoàn tiền Hoa Kỳ. |
| [US06 · FTC](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams) | FTC | What tech support scams look like | Yêu cầu cho phép điều khiển thiết bị từ xa trong cuộc gọi hỗ trợ bất ngờ. Không đồng nhất xem màn hình và điều khiển. |

<a id="k40"></a>
## K40 · Đã cài ứng dụng theo yêu cầu

Hãy ngừng làm theo chỉ dẫn chưa xác minh. Kiểm tra ứng dụng với bộ phận hỗ trợ chính thức và dùng công cụ bảo vệ phù hợp với thiết bị.

Không suy có mã độc, không chỉ dẫn xóa dữ liệu hoặc đặt lại thiết bị. Đối chiếu 2026-12-21 · 3 họ nguồn · Chờ người thứ hai duyệt.

| Tài liệu | Họ | Vị trí | Phạm vi tham khảo |
|---|---|---|---|
| [US02 · FTC](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) | FTC | Bank transfers, wire transfers và phần cung cấp thông tin tài khoản | Đối chiếu bước báo ngân hàng hoặc đơn vị chuyển tiền và đổi mật khẩu bị lộ. Không áp dụng luật hoàn tiền Hoa Kỳ. |
| [D06 · Google Account Help](https://support.google.com/accounts/answer/9924802?hl=en) | GOOGLE_ACCOUNT | Hướng dẫn theo thiết bị và kiểm tra phần mềm | Chỉ tham khảo theo nền tảng phù hợp. Không tự kết luận ứng dụng độc hại. |
| [D03 · Australian Signals Directorate · ACSC](https://www.cyber.gov.au/alert/australian-businesses-targeted-with-fake-it-support-calls) | ASD | Alert, mô tả giả danh hỗ trợ và truy cập từ xa | Ca tổ chức tại Úc. Không đồng nhất chia sẻ màn hình với quyền điều khiển. |
