# 40 thẻ tri thức tiếng Việt · Dự thảo 21/12/2026

[Đọc K23–K40](#r8) · [Quy tắc dùng TEST_R8](release-r8.md) · [Bốn phần chờ duyệt](../review-r8.md)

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

<a id="r8"></a>
## K23–K40 · TEST_R8

Bổ sung 18 thẻ phiên bản 1. Các điều kiện dưới đây là nhãn đầu vào của thử nghiệm. Mỗi thẻ cần đủ quyền và đúng căn cứ. Tất cả đang ở DRAFT.

## K23 · Công bố AI và tín hiệu kỹ thuật cao

> Bản đăng có công bố về AI. Tín hiệu kỹ thuật cao cũng không cho biết mục đích sử dụng. Hãy xem phần nào được người đăng hoặc nền tảng ghi chú.

- Cần đủ `AI_DECLARED DISCLOSE TECH_HIGH` trên cùng phạm vi. Hành động được phép `NO_MATCH`. Chặn nếu có `CONFLICT LABEL_DISPUTED`.
- Ví dụ · Phim có nhãn hình ảnh AI và kết quả kỹ thuật cao đã được cấp.
- Phản ví dụ · Chỉ có điểm cao hoặc chỉ có nhãn bản dịch.
- Giới hạn · Không suy gian lận hay kết luận nhãn giải thích mọi khung hình. [Đối chiếu nguồn](verification.md#k23)

## K24 · Điểm thấp vẫn cần xem xét yêu cầu

> Tín hiệu kỹ thuật thấp chưa xác minh người gửi. Hãy ưu tiên cảnh báo về yêu cầu cụ thể và kiểm tra qua kênh bạn đã biết.

- Cần đủ `TECH_LOW RISK_REQUEST` trên cùng phạm vi. Hành động được phép `PAUSE VERIFY`. Chặn nếu có `CONFLICT TECH_ABSTAIN`.
- Ví dụ · Điểm thấp nhưng có yêu cầu chia sẻ mã.
- Phản ví dụ · Điểm thấp trên video phong cảnh.
- Giới hạn · Gắn sau hướng dẫn hành động. Không tự tạo PAUSE. [Đối chiếu nguồn](verification.md#k24)

## K25 · Bản nén làm giảm chi tiết

> Bản đang xem bị hạn chế chi tiết. Nếu có bản gốc rõ hơn, bạn có thể phân tích lại để đối chiếu.

- Cần đủ `COMPRESSION_LIMIT` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH`. Chặn nếu có `CONFLICT ORIGINAL_CLEAR`.
- Ví dụ · Báo cáo kỹ thuật chỉ rõ giới hạn do nén.
- Phản ví dụ · Chỉ biết video đến từ mạng xã hội.
- Giới hạn · Không suy bị sửa từ chất lượng thấp. [Đối chiếu nguồn](verification.md#k25)

## K26 · Không đủ vùng mặt để đánh giá

> Hệ thống chưa có đủ hình ảnh khuôn mặt rõ để đánh giá phần này. Bạn có thể xem giới hạn của kênh còn lại nếu có.

- Cần đủ `FACE_INSUFFICIENT` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH`. Chặn nếu có `CONFLICT FACE_USABLE`.
- Ví dụ · Mặt nhỏ hoặc bị che, bộ kiểm chất lượng báo không đủ.
- Phản ví dụ · Người đeo kính nhưng kênh hình vẫn dùng được.
- Giới hạn · Không xác định danh tính hay suy thuộc tính cá nhân. [Đối chiếu nguồn](verification.md#k26)

## K27 · Có tiếng nhưng không đủ chất lượng

> Tệp có đường tiếng nhưng chất lượng chưa đủ để đánh giá giọng. Nếu có, hãy thử bản ít nhiễu hơn.

- Cần đủ `AUDIO_UNREADABLE` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH`. Chặn nếu có `CONFLICT NO_AUDIO AUDIO_USABLE`.
- Ví dụ · Có luồng âm thanh và cờ chất lượng không đạt.
- Phản ví dụ · Tệp hoàn toàn không có đường tiếng, xét K12.
- Giới hạn · Không áp ngưỡng SNR từ bài báo cho Vetra. [Đối chiếu nguồn](verification.md#k27)

## K28 · Kết quả hai kênh chưa thống nhất

> Dấu hiệu ở hình và tiếng chưa thống nhất. Hãy xem giới hạn của từng kênh và tìm bản gốc trước khi kết luận.

- Cần đủ `CHANNEL_DISAGREEMENT BOTH_USABLE` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH VERIFY`. Chặn nếu có `CONFLICT CHANNEL_MISSING TECH_ABSTAIN`.
- Ví dụ · Có kết quả hợp lệ của cả hai kênh và báo cáo bất đồng.
- Phản ví dụ · Một kênh không chạy hoặc chỉ có lệch thời gian.
- Giới hạn · Không tự chọn kênh đúng, tính trung bình hay sửa P1. [Đối chiếu nguồn](verification.md#k28)

## K29 · Đối chiếu câu nói được gán cho người khác

> Hãy tìm bản phát biểu đầy đủ từ nơi công bố gốc và đối chiếu đúng câu. Tên trên hình chưa xác nhận ai đã nói.

- Cần đủ `ATTRIBUTION_GAP` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH VERIFY`. Chặn nếu có `CONFLICT ORIGINAL_CONFIRMED`.
- Ví dụ · Lời gán cho một diễn giả chưa có bản đầy đủ đối chiếu.
- Phản ví dụ · Chỉ thấy một gương mặt quen.
- Giới hạn · Không nhận diện người trong video. [Đối chiếu nguồn](verification.md#k29)

## K30 · Ngày đăng và thời điểm sự kiện

> Hãy đối chiếu mốc thời gian, địa điểm và chú thích với bản đăng trước. Ngày đăng lại chưa chứng minh ngày quay.

- Cần đủ `DATE_CONTEXT_GAP` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH VERIFY`. Chặn nếu có `CONFLICT DATE_RESOLVED`.
- Ví dụ · Chú thích hôm nay khác mốc thời gian ở một bản khác.
- Phản ví dụ · Video đã cũ nhưng ghi đúng ngày.
- Giới hạn · Không tự gửi khung hình ra ngoài. Khác ngày chưa chứng minh giả. [Đối chiếu nguồn](verification.md#k30)

## K31 · Đoạn trích thiếu ngữ cảnh

> Bạn có thể xem đoạn ngay trước và sau lời trích để kiểm tra điều kiện, phủ định hoặc lời đính chính bị bỏ sót.

- Cần đủ `CLIP_CONTEXT_GAP` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH VERIFY`. Chặn nếu có `CONFLICT FULL_CONTEXT_CHECKED`.
- Ví dụ · Có bản dài hơn với phần câu chưa nghe hết.
- Phản ví dụ · Bản rút gọn đã giữ nguyên ý và không có nhu cầu so.
- Giới hạn · Không suy động cơ cắt ghép. [Đối chiếu nguồn](verification.md#k31)

## K32 · Quảng cáo gắn tên chuyên gia

> Hãy kiểm tra thông tin bảo trợ qua kênh do chính người hoặc tổ chức đó công bố. Hình ảnh trong quảng cáo chưa đủ xác nhận họ đồng ý.

- Cần đủ `ENDORSEMENT_GAP` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH VERIFY`. Chặn nếu có `CONFLICT ENDORSEMENT_CHECKED`.
- Ví dụ · Bài quảng cáo viện dẫn chuyên gia, chưa tìm được xác nhận.
- Phản ví dụ · Bài giảng không có tuyên bố bảo trợ.
- Giới hạn · Không kết luận sản phẩm hoặc cá nhân gian lận. [Đối chiếu nguồn](verification.md#k32)

## K33 · Phụ đề và lời gốc có thể khác nhau

> Hãy so phần phụ đề với lời gốc hoặc một bản dịch đáng tin cậy, nhất là các từ phủ định và điều kiện.

- Cần đủ `TRANSLATION_GAP` trên cùng phạm vi. Hành động được phép `INSUFFICIENT NO_MATCH VERIFY`. Chặn nếu có `CONFLICT TRANSLATION_CHECKED`.
- Ví dụ · Có thông tin cụ thể về câu dịch cần đối chiếu.
- Phản ví dụ · Chỉ biết có nhiều ngôn ngữ.
- Giới hạn · Không coi giọng địa phương hay phụ đề tự động là bằng chứng sai. [Đối chiếu nguồn](verification.md#k33)

## K34 · Châm biếm và cảnh tái dựng

> Hãy xem mô tả và mục đích của bản dựng trước khi dùng đoạn này làm bằng chứng về một sự kiện.

- Cần đủ `STAGED_CONTEXT` trên cùng phạm vi. Hành động được phép `NO_MATCH INSUFFICIENT`. Chặn nếu có `CONFLICT LABEL_DISPUTED`.
- Ví dụ · Mô tả ghi rõ đây là cảnh minh họa.
- Phản ví dụ · Chỉ cảm thấy tình huống có vẻ hài hước.
- Giới hạn · Không suy nhãn châm biếm chứng minh mọi chi tiết đều hư cấu. [Đối chiếu nguồn](verification.md#k34)

## K35 · Yêu cầu chia sẻ màn hình

> Hãy hoãn chia sẻ màn hình với bên hỗ trợ chưa xác minh. Tự liên hệ dịch vụ qua kênh chính thức trước khi tiếp tục.

- Cần đủ `SCREEN_REQUEST APP` trên cùng phạm vi. Hành động được phép `VERIFY PAUSE`. Chặn nếu có `CONFLICT SCREEN_SHARED CHECK_COMPLETE`.
- Ví dụ · Q15 Có, cùng việc và chưa ghi nhận đã chia sẻ.
- Phản ví dụ · Chỉ yêu cầu cài ứng dụng hoặc buổi hướng dẫn chung.
- Giới hạn · Xem màn hình không đồng nghĩa điều khiển thiết bị. [Đối chiếu nguồn](verification.md#k35)

## K36 · Chuyển sang kênh liên lạc khác

> Nếu được đề nghị đổi nơi liên lạc, hãy xác nhận lại qua kênh cũ mà bạn đã biết trước khi làm theo yêu cầu mới.

- Cần đủ `CHANNEL_SWITCH_GAP PERSONAL` trên cùng phạm vi. Hành động được phép `VERIFY INSUFFICIENT NO_MATCH`. Chặn nếu có `CONFLICT CHECK_COMPLETE`.
- Ví dụ · Đề nghị chuyển sang ứng dụng khác và chưa rõ nguồn liên hệ.
- Phản ví dụ · Nhóm đã thống nhất đổi phòng họp từ trước.
- Giới hạn · Đổi kênh không tự tạo rủi ro hoặc đổi hành động. [Đối chiếu nguồn](verification.md#k36)

## K37 · Bị ngăn kiểm tra với người khác

> Nếu bị ngăn kiểm tra với người khác, hãy dừng cuộc trao đổi để tự xác minh qua một đầu mối tin cậy.

- Cần đủ `ISOLATION_REQUEST PERSONAL` trên cùng phạm vi. Hành động được phép `VERIFY PAUSE INSUFFICIENT NO_MATCH`. Chặn nếu có `CONFLICT CONFIDENTIALITY_ONLY`.
- Ví dụ · Yêu cầu cắt liên lạc với gia đình để làm theo hướng dẫn.
- Phản ví dụ · Nhắc bảo mật mật khẩu hoặc thông tin riêng.
- Giới hạn · Không tự suy PRESS từ yêu cầu giữ kín. [Đối chiếu nguồn](verification.md#k37)

## K38 · Người liên hệ tự nhận đại diện tổ chức

> Hãy tìm thông tin liên hệ công khai của đơn vị và hỏi lại về yêu cầu. Tên hiển thị hoặc chức danh chưa xác minh tư cách người gửi.

- Cần đủ `CONTACT_ORG ORG_CHECK_GAP` trên cùng phạm vi. Hành động được phép `VERIFY PAUSE INSUFFICIENT NO_MATCH`. Chặn nếu có `CONFLICT CHECK_COMPLETE`.
- Ví dụ · Tự xưng là nhân viên và còn thiếu xác minh.
- Phản ví dụ · Thông báo công khai không nhắm vào người xem.
- Giới hạn · Không khẳng định quy trình của mọi tổ chức giống nhau. [Đối chiếu nguồn](verification.md#k38)

## K39 · Đã chia sẻ màn hình

> Nếu phiên chia sẻ vẫn mở, hãy dừng chia sẻ. Kiểm tra thông tin có thể đã hiện và liên hệ dịch vụ liên quan qua kênh chính thức nếu cần hỗ trợ.

- Cần đủ `SCREEN_SHARED SCREEN_REQUEST APP` trên cùng phạm vi. Hành động được phép `VERIFY PAUSE`. Chặn nếu có `CONFLICT INCIDENT_CLOSED`.
- Ví dụ · Người xem xác nhận đã chia sẻ đúng phiên đang xét.
- Phản ví dụ · Chỉ nhận lời đề nghị hoặc chỉ cài phần mềm.
- Giới hạn · Không khẳng định đã mất tiền, lộ mã hay bị điều khiển. [Đối chiếu nguồn](verification.md#k39)

## K40 · Đã cài ứng dụng theo yêu cầu

> Hãy ngừng làm theo chỉ dẫn chưa xác minh. Kiểm tra ứng dụng với bộ phận hỗ trợ chính thức và dùng công cụ bảo vệ phù hợp với thiết bị.

- Cần đủ `APP_INSTALLED INSTALL_REQUEST APP` trên cùng phạm vi. Hành động được phép `VERIFY PAUSE`. Chặn nếu có `CONFLICT INCIDENT_CLOSED`.
- Ví dụ · Người xem xác nhận đã cài đúng ứng dụng được yêu cầu.
- Phản ví dụ · Chỉ mở trang tải hoặc chỉ chia sẻ màn hình.
- Giới hạn · Không suy có mã độc, không chỉ dẫn xóa dữ liệu hoặc đặt lại thiết bị. [Đối chiếu nguồn](verification.md#k40)
