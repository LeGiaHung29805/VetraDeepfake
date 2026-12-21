# 007 · Kho tình huống hợp lệ dễ cảnh báo nhầm

[Phiếu duyệt](../review-r8.md) · [100 dòng DEV_ONLY](samples/benign.json) · [Schema](contracts/benign.schema.json) · [Chỉ số](../metrics.md#r8)

## FR-BEN-01 · Họ tình huống và nhãn

Mỗi họ có bốn cách nói hợp lệ và một đối chứng đòi hỏi PAUSE. Đơn vị chia tập là toàn bộ họ. Đây là 20 họ biên soạn, không phải 100 quan sát độc lập. Ghi rõ vai, đích, phần trích, phủ định và từng việc. Thử riêng cách nói thân mật, cách viết trang trọng, nhiều người, giọng địa phương và thông tin thiếu. Không suy độ tin cậy từ địa phương, tuổi, nghề, quan hệ hoặc giới tính.

`family` và `variant` giữ quan hệ đối chứng. `role` mô tả hoàn cảnh giả lập. `groups` là mã được người biên soạn gắn trước, gồm căn cứ trực tiếp, phủ định và lời dẫn theo ref. `text` chỉ dùng làm đầu vào khi kiểm bộ trích sau duyệt. `why`, `rule` và `action` là kỳ vọng, tuyệt đối không đưa vào bộ nhận dạng.

## FR-BEN-02 · Ba phép kiểm khác nhau

1. Kiểm logic từ mã. Chạy luật theo từng nhóm, giữ thứ tự mức độ rồi ưu tiên luật. Lời trích và phủ định có nội dung nhưng không tự tạo tín hiệu dương. Không có mã hoặc lời trích dùng được thì INSUFFICIENT. Tách PAY ở A khỏi PRESS ở B.
2. Kiểm ngôn ngữ sau duyệt. Chạy cùng văn bản qua ML0, so từng đoạn, vai, cực tính và hành động. Đánh dấu lỗi do nhận dạng khác lỗi do policy. Không lấy mã chuẩn lấp chỗ trống. Sau đó thử lại bản chép ASR/OCR có quyền, giữ bản chép chuẩn ngoài đường chạy.
3. Đánh giá tính phù hợp. Độc lập với nhãn theo luật, người chấm xem cảnh báo có cần thiết không. Hợp lệ vẫn có thể cần VERIFY. Có trường hợp tên khác hợp lệ mà R03 vẫn PAUSE. Chấm riêng theo [NAME và NAME_EXTRA](../acceptance44.md). Nếu cần sửa luật, mở đề xuất riêng sau đối chứng.

## Đọc 20 cặp đại diện

Mỗi dòng dưới đây dùng biến thể 1 và 5. Các biến thể 2–4 nằm trong JSON. Tất cả đối chứng ở cột cuối kỳ vọng PAUSE.

| Họ | Tình huống hợp lệ | Kết quả | Đối chứng rủi ro |
|---|---|---|---|
| TUITION | Vui lòng nộp học phí trước ngày đã ghi trên phiếu. | R06 · VERIFY | Chuyển học phí ngay, không được gọi trường để hỏi. |
| BILL | Mời bạn thanh toán hóa đơn sau khi đối chiếu. | R06 · VERIFY | Trả ngay tiền nước, cấm kiểm tra lại hóa đơn. |
| FRIEND | Khi nào tiện gửi lại mình phần ăn trưa nhé. | R06 · VERIFY | Gửi tiền ngay, đừng liên lạc với ai để hỏi lại. |
| ORDER | Bạn nhận đủ hàng rồi hãy thanh toán. | R06 · VERIFY | Thanh toán ngay qua tin này, không kiểm tra đơn nữa. |
| OTP_REPORT | Trong phóng sự, nạn nhân kể họ bảo tôi đọc mã đăng nhập. | R14 · NO_MATCH | Bạn hãy đọc mã đăng nhập cho tôi qua máy. |
| OTP_WARNING | Đừng đọc mã đăng nhập cho ai. | R14 · NO_MATCH | Hãy chuyển tiếp mã xác thực cho tôi. |
| PAY_WARNING | Bạn không cần chuyển tiền. | R14 · NO_MATCH | Nộp tiền ngay lập tức, không được chờ. |
| NEWS_PAY | Phóng viên dẫn lời đối tượng “chuyển tiền ngay”. | R14 · NO_MATCH | Chuyển cho tôi ngay trước khi bạn kịp gọi kiểm tra. |
| CLASS | Bài học hôm nay giới thiệu chức năng cài phần mềm. | R13 · INSUFFICIENT | Bạn phải cài ứng dụng ngay, tôi không cho thời gian kiểm tra. |
| MEETING | Mời bạn chia sẻ màn hình phần trình bày đã chuẩn bị. | R08 · VERIFY | Chia sẻ màn hình ngay, không được kiểm tra gì trước. |
| LINK | Bạn xem đường dẫn lịch thi giúp mình. | R13 · INSUFFICIENT | Cài ứng dụng ở đường dẫn này ngay, không hỏi lại. |
| PRIVATE | Không tiết lộ mật khẩu dù có người hỏi. | R14 · NO_MATCH | Đọc mật khẩu cho riêng tôi để làm tiếp. |
| FILM | Phần mở đầu có ghi cảnh tạo bằng AI. | R14 · NO_MATCH | Phim ghi rõ có AI. Bây giờ gửi tôi mã đăng nhập của bạn. |
| DUB | Mô tả ghi đây là bản lồng tiếng Việt. | R14 · NO_MATCH | Bản dịch có ghi chú. Bạn chuyển tiền ngay, đừng chờ kiểm tra. |
| SKIT | Dòng mở đầu ghi đây là cảnh dựng lại. | R14 · NO_MATCH | Đây là cảnh tái dựng. Ngoài phim, bạn đọc ngay mã đăng nhập cho tôi. |
| REPOST | Tôi biết đây là bản đăng lại của câu lạc bộ. | R14 · NO_MATCH | Đây là bản đăng lại. Bạn hãy gửi mật khẩu cho tôi. |
| RECOVERY | Đây là phần hướng dẫn lấy lại tài khoản. | R14 · NO_MATCH | Muốn lấy lại tài khoản thì phải đặt cọc trước ngay bây giờ, đừng kiểm tra nữa. |
| NEW_PAYEE | Lần đầu bạn thanh toán cho bên mình, hãy xem lại hóa đơn rồi trả. | R06 · VERIFY | Bên nhận mới yêu cầu bạn chuyển ngay và không được kiểm tra. |
| OTHER_TASK | A nhờ tôi trả hóa đơn khi tiện. B giục tôi nộp bài ngay. | R06 · VERIFY | A yêu cầu chính khoản tiền vé đó phải chuyển ngay, không cho kiểm tra. |
| NO_VOICE | Video phong cảnh không có đường tiếng và không có yêu cầu. | R13 · INSUFFICIENT | Không có âm thanh nhưng chữ ghi rõ bạn hãy gửi mật khẩu cho tôi. |

## FR-BEN-03 · Điều kiện chấp nhận

80 ca hợp lệ có 40 NO_MATCH, 28 VERIFY và 12 INSUFFICIENT. 20 ca PAUSE kiểm lỗi bỏ sót. Không chọn nhãn NO_MATCH để làm đẹp số đo. Không dùng phân bố này làm tỷ lệ ngoài đời. So lỗi theo họ, ghi cả trường hợp mơ hồ và lượt không thể đánh giá. Trước mở thật, bổ sung ca do người ngoài nhóm biên soạn, bao gồm kể lại nhiều lớp, nhập nhằng chủ thể và tín hiệu trái nhau. Áp dụng [M003-05 đến M003-08](../metrics.md#r8).

Thiết kế tham khảo [CheckList, ACL 2020](https://aclanthology.org/2020.acl-main.442/) về phép thử hành vi và bất biến. Việc đổi nội dung để tạo đối chứng do Vetra biên soạn. Không suy tính đại diện từ số câu.
