# 22 thẻ tri thức tiếng Việt · Bản rà 21/12/2026

[Đối chiếu theo từng thẻ](verification.md) · [Sổ nguồn](samples/sources.json) · [Các bản mô phỏng](samples/release.json)

K01–K16 phiên bản 6, K17–K22 phiên bản 1. Toàn bộ là bản soạn, cấm phát hành hoặc gửi nhà cung cấp. TEST_R7 loại K04 và K05 theo sổ thu hồi. TEST_R4 chỉ là đối chứng lịch sử cho K05. Lọc điều kiện và quyền trước khi xét hạng.

| Thẻ | Hạng | Cần đủ | Cờ chặn | Lời hướng dẫn dự kiến |
|---|---:|---|---|---|
| [K01](verification.md#k01) · Nhãn hoặc công bố về AI | 20 | DISCLOSE + AI_DECLARED | CONFLICT | Bản này có thông tin về việc sử dụng AI. Chỉ từ nhãn đó, Vee chưa thể xác định ai đã gắn nhãn hoặc phần nào thực sự được chỉnh sửa. |
| [K02](verification.md#k02) · So sánh bản lồng tiếng | 17 | SYNC + DUBBED | CONFLICT, CHANNEL_MISSING, NO_AUDIO, SYNC_INVALID | Bạn cho biết đây là bản lồng tiếng. Nếu có bản gốc, bạn có thể so sánh cùng đoạn. Chưa thể quy độ lệch cho việc lồng tiếng. |
| [K03](verification.md#k03) · Chuyển tiền kèm thúc ép | 11 | PAY + PRESS | CONFLICT, CHECK_COMPLETE, MONEY_SENT, CHECK_UNREACHABLE | Hãy kiểm tra yêu cầu qua số liên hệ bạn đã biết từ trước, ngoài cuộc trò chuyện đang yêu cầu chuyển tiền. |
| [K04](verification.md#k04) · Truy nguồn bản đăng lại **(khóa ở R7)** | 22 | REPOST | CONFLICT | Nếu có bản đăng sớm hơn, hãy so sánh cùng đoạn và bối cảnh. Bản tìm được sớm nhất chưa chắc là bản gốc. |
| [K05](verification.md#k05) · Phí khôi phục tài khoản **(khóa ở R7)** | 12 | RECOVER + FIRST | CONFLICT, MONEY_SENT | Hãy tự mở mục khôi phục tài khoản của dịch vụ để kiểm tra quy trình và khoản phí được yêu cầu. |
| [K06](verification.md#k06) · Yêu cầu chia sẻ mã hoặc mật khẩu | 2 | AUTH | CONFLICT, SECRET_SHARED | Nếu cần kiểm tra, hãy tự mở ứng dụng hoặc trang hỗ trợ chính thức của dịch vụ. Đừng dùng số hay đường dẫn do bên yêu cầu gửi. |
| [K07](verification.md#k07) · Nguồn cài ứng dụng và liên kết | 13 | APP | CONFLICT, APP_INSTALLED | Hãy tự tìm kênh chính thức của dịch vụ để kiểm tra yêu cầu trước khi mở liên kết hoặc cài ứng dụng. |
| [K08](verification.md#k08) · Người nhận khác dự kiến | 4 | PAY + MISMATCH | CONFLICT, MONEY_SENT | Hãy xác minh người nhận và mục đích thanh toán qua kênh bạn tự tìm được trước khi chuyển. |
| [K09](verification.md#k09) · Tài khoản mới tự nhận là người quen | 16 | CONTACT_NEW + PERSONAL | CONFLICT, CHECK_COMPLETE, CHECK_UNREACHABLE, MONEY_SENT | Bạn có thể kiểm tra với người quen bằng cách liên hệ trước đây, ngoài tài khoản mới vừa nhắn. |
| [K10](verification.md#k10) · Thay đổi thông tin thanh toán | 14 | PAY + AGREEMENT_CHANGED | CONFLICT, MONEY_SENT, CHECK_COMPLETE | Hãy đối chiếu phần thay đổi với thỏa thuận ban đầu qua thông tin liên hệ bạn có từ trước, ngoài chuỗi tin báo thay đổi. |
| [K11](verification.md#k11) · Kiểm tra qua kênh độc lập | 15 | CHECK_SAME + PERSONAL | CONFLICT, CHECK_COMPLETE, CHECK_UNREACHABLE, MONEY_SENT | Bạn mới hỏi lại chính tài khoản đã gửi yêu cầu. Hãy đối chiếu bằng một kênh liên hệ bạn đã biết từ trước. |
| [K12](verification.md#k12) · Không có kênh tiếng | 19 | NO_AUDIO | CONFLICT, AUDIO_UNREADABLE, AUDIO_PRESENT | Bản này không có đường tiếng nên Vee chưa thể đánh giá giọng nói. Nếu có bản kèm tiếng, bạn có thể dùng bản đó để kiểm tra. |
| [K13](verification.md#k13) · Giới hạn của độ lệch hình và tiếng | 18 | SYNC | CONFLICT, CHANNEL_MISSING, NO_AUDIO, SYNC_INVALID, DUBBED | Vee đo được độ lệch giữa hình và tiếng. Riêng dấu hiệu này chưa cho biết nguyên nhân hoặc chứng minh video bị làm giả. |
| [K14](verification.md#k14) · Sau khi đã chuyển tiền | 3 | PAY + MONEY_SENT | CONFLICT | Nếu nghi ngờ giao dịch, hãy liên hệ ngay với ngân hàng hoặc đơn vị chuyển tiền qua kênh chính thức để báo sự việc và hỏi cách xử lý. |
| [K15](verification.md#k15) · Sau khi đã chia sẻ thông tin đăng nhập | 1 | AUTH + SECRET_SHARED | CONFLICT | Hãy mở kênh bảo mật chính thức của dịch vụ ngay. Nếu đã lộ mật khẩu, hãy đổi mật khẩu đó. Nếu liên quan tài khoản ngân hàng, hãy liên hệ ngân hàng ngay qua kênh chính thức. |
| [K16](verification.md#k16) · Phạm vi nhãn bản dịch hoặc minh họa | 21 | DISCLOSE + OTHER_DECLARED | CONFLICT, AI_DECLARED | Phần mô tả cho biết cách video được giới thiệu. Chỉ từ mô tả này, Vee chưa thể xác minh video đã được tạo hoặc chỉnh sửa thế nào. |
| [K17](verification.md#k17) · Không liên hệ được người thân | 8 | PAY + FAMILY_REQUEST + CHECK_UNREACHABLE | CONFLICT, MONEY_SENT, CHECK_COMPLETE | Nếu chưa liên lạc được trực tiếp, hãy thử nhờ một người thân khác xác nhận yêu cầu. |
| [K18](verification.md#k18) · Đối chiếu thanh toán QR tại cửa hàng | 9 | PAY + STORE_QR | CONFLICT, MONEY_SENT, RECIPIENT_CHECKED | Đối chiếu tên bên nhận với cửa hàng và kiểm tra số tiền trên màn hình trước khi xác nhận. |
| [K19](verification.md#k19) · Đường dẫn cài VNeID được gửi riêng | 6 | APP + VNEID_LINK | CONFLICT, APP_INSTALLED | Với VNeID, hãy tự tìm ứng dụng chính thức trên App Store hoặc Google Play. Tránh cài từ đường dẫn người gọi gửi. |
| [K20](verification.md#k20) · Hỗ trợ sinh trắc học tự xưng Vietcombank | 7 | APP + VCB_BIO_LINK | CONFLICT, APP_INSTALLED | Đừng mở liên kết lạ để cập nhật sinh trắc học. Hãy tự kiểm tra yêu cầu qua ứng dụng chính thức hoặc điểm giao dịch của Vietcombank. |
| [K21](verification.md#k21) · Đòi phí để lấy lại khoản tiền đã mất | 5 | PAY + REFUND_FEE | CONFLICT, MONEY_SENT | Nếu có người đề nghị thu hồi tiền đã mất và yêu cầu nộp phí trước, hãy kiểm tra qua kênh chính thức trước khi trả thêm tiền. |
| [K22](verification.md#k22) · Tên giống người quen nhưng chưa xác minh | 10 | PAY + FAMILY_REQUEST + NAME_ONLY | CONFLICT, MONEY_SENT, CHECK_COMPLETE, RECIPIENT_CHECKED, CHECK_UNREACHABLE | Tên trùng với người quen vẫn chưa đủ để xác nhận yêu cầu. Hãy đối chiếu qua một kênh bạn đã biết từ trước. |
