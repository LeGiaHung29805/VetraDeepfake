# 004 · Dữ liệu và ràng buộc

> **Bản thử QB-C.2 được lưu để đối chiếu.** [Ba câu nền Q04, Q14, Q15](spec.md) và các điều kiện trong ENG03 có ưu tiên. Riêng lựa chọn MATCH của Q04 cũ mô tả tên người nhận, độc lập với kết quả truy hồi KB.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M004](../metrics.md#m004) · [Đọc 18 câu nền](catalog44.md)

PERSONAL cần căn cứ đây là yêu cầu hướng tới người xem. AUTH_UNCLEAR có lời liên quan mã chưa rõ cách dùng. PRESS_GAP chỉ khi có áp lực mơ hồ hoặc phần trao đổi khác người xem có thể biết. RECIPIENT_PRESENT cần có bên nhận cụ thể. ORIGIN_GAP cần biết kênh để chọn bước đối chiếu. CHECK_GAP, AGREEMENT_GAP và DISCLOSURE_GAP lần lượt cần lý do làm rõ kênh xác minh, thỏa thuận hoặc thông tin công bố. POST_VISIBLE cần khả năng xem nhãn hoặc mô tả. OPEN_SOURCE và OPEN_HELP là thao tác rõ ràng. ACTION_BOUND gắn hành động. Thiếu dữ liệu đơn thuần không bật cờ.

Bản QB-C.2 gộp ánh xạ tại options[].fact và context. Khóa là bundle, question và code. Mỗi lựa chọn ghi tối đa một fact và một context, null nghĩa là không ghi. Trùng fact do Q08 được gộp theo phạm vi mô tả. Không suy NO cho mục chưa chọn. NONE chỉ nói về phần nhãn hoặc mô tả đã xem. CHOOSE kiểm issue, revision, chủ và mã, áp dụng nguyên tử. SKIP có answers rỗng. Dừng là lệnh phiên. Cấm nhập bí mật. Nhận diện lần gửi lặp bằng client_event gắn chủ và nội dung. Không dùng quick YES/NO đời trước để ghi thử dữ liệu mới.

## Cặp mẫu và JSON Schema 2020-12

| Tập | Số dòng | Hợp đồng |
|---|---:|---|
| [questions](samples/questions.json) | 18 | [questions.schema.json](contracts/questions.schema.json) |
| [answer](samples/answer.json) | 31 | [answer.schema.json](contracts/answer.schema.json) |

Gói vee-review/0.4 chỉ dùng duyệt nội bộ. Không đưa trực tiếp vào API. Kiểm thêm điều kiện liên tệp, tính duy nhất và nguồn tại [bộ kiểm tĩnh](../validate_review.py).

### Phạm vi Q08 · Rà theo K01 và K16

Cần biết người xem đang đối chiếu nhãn hay mô tả nào. Câu hỏi chỉ ghi điều họ thấy. DISCLOSE không xác định ai gắn nhãn. Khi nhãn AI chung không nói rõ hình hay tiếng, không ép chọn một trong hai. Dùng chưa rõ cho phần chưa biết và giữ nguyên dấu hiệu độc lập đã quan sát. Không ghi phủ định sang phần mô tả khác. Không dùng lời tự khai để tạo SYNC hoặc DUBBED.

## Bộ chọn câu QB-C.2

1. Lấy cùng một phiên bản bộ câu, luật, KB, quyền, hồ sơ và yêu cầu. Tách từng người gửi, khoản thanh toán và đoạn video. Nếu chưa xác định được phạm vi, không nối các dấu hiệu rời nhau. Kiểm tra quyền và lệnh đang chờ trước khi phát câu. Khi hai bảng tự mở cùng có tín hiệu, chờ người xem chọn.
2. Xét dừng, xung đột, tắt trợ lý, đã chốt, PAUSE, hết ngân sách hoặc đang sửa. Câu tự mở không tiêu lượt chủ động, không mở thêm câu chủ động trong cùng thao tác. Chỉ một câu đang hiển thị tại một thời điểm.
3. Chỉ tạo cờ khi có lý do cụ thể và người xem có thể biết. Kiểm tra all, any, blocks, sự kiện target và context_key đã giải quyết, lịch sử đã phát và giới hạn 3. Loại khi đã có đủ dữ kiện từ video, lời người xem hay nhãn đọc được. UNKNOWN và SKIP không ghi phủ định, không thử lại bằng cách đổi câu chữ. Người xem có thể tự sửa.
4. Với card_gates khác rỗng, so thẻ chính hiện tại và thẻ chính nếu thêm từng signal hợp lệ. Chỉ giữ câu nếu có thể chọn thẻ khác thuộc danh sách, đủ điều kiện, ưu tiên, quyền và đúng gói. Không ghi thử vào hồ sơ. Với Q15 và Q18, HINTS_OFF là trạng thái mặc định cho đến khi được duyệt. Trong kiểm tĩnh, khi không có cờ này thì gợi ý được giả lập là sẵn sàng.
5. Chọn rank nhỏ nhất trong tập còn lại. Đặt chỗ và tăng bộ đếm khi phát trong cùng giao dịch, dùng lại issue cũ khi tải lại. Đọc lại phiên bản trước khi ghi. Cùng client_event và nội dung phải trả lại kết quả trước. Cùng mã nhưng nội dung khác thì từ chối. Cập nhật, sửa hoặc rút câu trả lời phải tính lại tín hiệu và thẻ phụ thuộc từ dữ liệu còn hiệu lực. Không hoàn lượt hỏi.
6. options[].signal là tín hiệu dẫn xuất từ ngữ cảnh hiện hành, không phải sự kiện thứ 13. Không nhận giá trị này từ máy khách. Q04 NOT_APPLICABLE chuyển sang REVIEW_SCOPE để xem lại phạm vi, không phủ định PAY. Q10 UNREACHABLE không xác nhận gian lận. Q05 ORG ngăn hỏi lại về vai trò. Chỉ đánh dấu NAME_ONLY nếu có thông tin rõ người xem mới so tên.

| Cờ | Căn cứ tối thiểu | Điều không đủ |
|---|---|---|
| AUDIENCE_GAP, DELIVERY_PRESENT | Có tin đi kèm, chưa xác định người được yêu cầu | Tải video lên |
| PAYMENT_GAP | Trao đổi riêng nhắc khoản thanh toán chưa rõ có yêu cầu trả | Mức giá trong quảng cáo |
| DEVICE_GAP | Có nhắc liên kết hay ứng dụng trong yêu cầu riêng, chưa rõ thao tác | Logo, hình cửa hàng ứng dụng |
| SUPPORT_UNVERIFIED, ACCESS_GAP | Đang được hỗ trợ qua kênh chưa xác minh và có nhắc quyền xem hay thao tác | Chỉ có yêu cầu cài ứng dụng |
| FAMILY_GAP | Chưa rõ quan hệ khi chỉ so tên hoặc không liên hệ được | Khuôn mặt hay giọng quen |
| FEE_REASON_GAP | Có phí mới liên quan vụ mất tiền, chưa rõ mục đích | Mọi giao dịch có phí |
| SECOND_COPY_SEEN, COMPARISON_GAP | Người dùng cho biết đã xem hai bản, muốn so một đoạn chưa đối chiếu được tự động | Chỉ biết video đăng lại |
| QR_PAYMENT_GAP | Có yêu cầu trả tiền và người xem nhắc mã liên quan, chưa rõ nơi hoặc mục đích | Chỉ phát hiện mã trong hình |

GENERAL hoặc QUOTED_ONLY chặn câu cần PERSONAL trong cùng phạm vi. Q12 không tự tạo các cờ còn thiếu. Khi đang nghi ngờ hai diễn giải xung đột, ưu tiên cho xem lại và sửa. Không dùng thứ tự câu để biến nghi ngờ thành bằng chứng.

## Bộ câu dùng cho nền

[questions44](samples/questions44.json) gồm 3 dòng theo [schema](contracts/questions44.schema.json). Ghép theo id để thay nguyên dòng Q04, Q14 và Q15 trong bản thử, giữ 15 câu còn lại và thứ tự ưu tiên. Mỗi câu mới chọn một đáp án. scope tách tên người nhận, cài đặt và chia sẻ màn hình. yes là sự kiện thêm khi có xác nhận dương. NO chỉ phủ định trong scope, UNKNOWN và bỏ qua không bổ sung sự kiện. Khi không còn dữ kiện cùng scope, tính lại từ nguồn độc lập. Không dùng lại help, hint, mã lựa chọn hay giả định của bản thử cho ba câu mới. Ghim phiên bản, luôn kiểm lại quyền và dừng khi đã đủ dữ kiện.

Trong answer, 19 lệnh QB-C.2 được giữ cho lịch sử và 12 lệnh ENG03_44 minh họa ba lựa chọn cùng SKIP của mỗi câu thay đổi. Kiểm cặp bundle và issue trước khi đọc mã. Bản nền có 18 câu và 88 lựa chọn, không tính thao tác bỏ qua.

### Điều kiện của bản nền khi dùng lại tên cờ cũ

Với ENG03_44, DEVICE_GAP cần manh mối cụ thể về việc cài ứng dụng. Việc chỉ đọc được một liên kết không tự mở Q14. ACCESS_GAP cần manh mối chia sẻ màn hình. Hỗ trợ từ xa chung chung không tự mở Q15. HINTS_OFF không khóa Q15 mới. Q18 vẫn cần gợi ý hợp lệ. Các điều kiện lịch sử ở bảng trên chỉ dùng khi tương thích với định nghĩa này.

Xét việc đã biết đúng theo loại thao tác. Ví dụ đã trả lời Không ở Q14 và còn manh mối độc lập về chia sẻ màn hình thì có thể mở Q15. Nếu đã đủ căn cứ, hoặc câu mới không giúp thay đổi hướng dẫn, không phát câu. [Danh mục hiện hành](catalog44.md) ghi nguyên văn lý do và hướng dẫn, gồm ba dòng thay thế.
