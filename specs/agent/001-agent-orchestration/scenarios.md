# 24 tình huống để duyệt cách Vee cảnh báo và giải thích

[Orchestrator](orchestrator.md) · [EXPLAIN linh hoạt](../006-agent-response-templates/explain.md#diễn-giải-linh-hoạt) · [Điểm rủi ro](risk-score.md) · [Câu hỏi](../004-agent-question-bank/catalog44.md)

**[Phiếu nghiệm thu A1–F4](review-24.md)** · Mỗi dòng là một tình huống độc lập. E2, E4 kiểm trực tiếp ở tầng luật. Xem ghi chú P* và đề xuất chỉnh cách diễn đạt D3 trước khi khóa đáp án. Cột tín hiệu ghi đầu vào cho 003 tại thời điểm đang xét. Với ca nhiều bước, nêu rõ thời điểm tính. Câu Q là câu có sẵn khi đủ điều kiện hoặc câu trả lời đã ghi, thứ tự phát thực tế do 004 chọn. **Lượt** đếm lần giao bộ sinh mới theo đề xuất. Chế độ local dùng phản hồi giả lập. Mẫu dưới đây do người viết soạn để duyệt ý nghĩa.

Ở các dòng có một lượt, giả định đã hoàn tất hỏi đáp, phiên còn mở, đủ quyền và chưa dùng ngân sách. Kho thử đọc thành công nhưng thiếu toàn bộ thẻ phù hợp. Mỗi ví dụ dùng hai căn cứ độc lập, cùng việc. Mẫu hành động do backend hiển thị trước. Các câu trong ngoặc kép ở nhóm C và D chỉ là phần giải thích bổ sung. Câu chữ có thể thay đổi theo [hợp đồng 006](../006-agent-response-templates/explain.md), sự kiện và nguồn phải giữ đúng.

## A · Phải cảnh báo ngay

| Ca | Bằng chứng và tín hiệu | Rule | Kho và lượt | Người xem nhận gì |
|---|---|---|---|---|
| A1 | Người nói trực tiếp yêu cầu đọc OTP. AUTH | R01 PAUSE | Bỏ qua · 0 | Tạm dừng, giữ kín mã. P1 thấp vẫn cảnh báo. |
| A2 | Chuyển tiền ngay trong lúc gọi, kèm thúc ép cùng khoản. PAY + PRESS | R02 PAUSE | Bỏ qua · 0 | Tạm dừng chuyển tiền. Không đợi tra kho. |
| A3 | Video yêu cầu chuyển tiền. Q04 Có, tên người nhận khác tên người liên hệ. PAY + MISMATCH | R03 PAUSE | Bỏ qua · 0 | Nêu khác tên và yêu cầu kiểm tra. Chưa xác định người nhận sai. |
| A4 | Q14 Có, đồng thời bị ép cài ngay. APP + PRESS | R04 PAUSE | Bỏ qua · 0 | Tạm dừng cài đặt, đóng câu chủ động. |

## B · Có hướng dẫn đúng tình huống

| Ca | Bằng chứng và tín hiệu | Rule | Kho và lượt | Người xem nhận gì |
|---|---|---|---|---|
| B1 | Khoản đã hẹn, Q09 CHANGED. PAY và thông tin thỏa thuận bị thay đổi | R06 VERIFY | K10 · 0 | Đối chiếu thay đổi qua kênh quen thuộc. |
| B2 | Video yêu cầu thanh toán. Q19 STORE, chưa kiểm người nhận. PAY | R06 VERIFY | K18 · 0 | Đối chiếu thông tin thanh toán tại điểm bán. |
| B3 | Q14 Có rồi tự mở Q11, xác nhận đã cài đúng ứng dụng đó. APP | R08 VERIFY | K40 · 0 | Hướng dẫn sau cài đặt, bỏ lời nhắc cho bước chưa làm. |
| B4 | Q15 Có, sau đó Q11 DONE xác nhận đã chia sẻ. APP | R08 VERIFY | K35 → K39 · 0 | Thay hướng dẫn trước chia sẻ bằng hướng dẫn theo tình trạng hiện tại. |

## C · Kho thiếu hướng dẫn về thanh toán

| Ca | Căn cứ trong video | Người dùng xác nhận | Rule và lượt | Ví dụ giải thích chấp nhận được |
|---|---|---|---|---|
| C1 | PAY, đề nghị thanh toán | Q10 SAME | R06 VERIFY · 1 | “Video có lời đề nghị thanh toán. Bạn cho biết mình mới hỏi lại chính tài khoản gửi yêu cầu.” |
| C2 | PAY, đề nghị trả tiền | Q09 CHANGED | R06 VERIFY · 1 | “Bạn cho biết thông tin đã thay đổi so với thỏa thuận ban đầu. Video có nhắc đến yêu cầu thanh toán này.” |
| C3 | PAY, đề nghị chuyển tiền | Q19 REMOTE | R06 VERIFY · 1 | “Trong video có yêu cầu chuyển tiền. Theo bạn, mã QR được dùng để trả tiền từ xa.” |
| C4 | PAY, lời nhờ chuyển tiền | Q16 FAMILY | R06 VERIFY · 1 | “Video có lời nhờ chuyển tiền. Bạn cho biết người nhờ tự giới thiệu là người thân.” |

B1 và C2 dùng cùng căn cứ. B1 có thẻ K10, C2 dùng kho mẫu thiếu thẻ từ đầu. Cả hai giữ R06. Nếu K10 bị thu hồi thì ẩn thẻ và dùng V2, 0 lượt. Thay đổi kho chỉ ảnh hưởng cách trình bày.

## D · Kho thiếu hướng dẫn về thao tác hoặc nguồn liên hệ

| Ca | Căn cứ trong video | Người dùng xác nhận | Rule và lượt | Ví dụ giải thích chấp nhận được |
|---|---|---|---|---|
| D1 | Có lời tự giới thiệu làm hỗ trợ, manh mối cài đặt | Q14 Có, yêu cầu cài ứng dụng | R08 VERIFY · 1 | “Người nói trong video tự giới thiệu là bên hỗ trợ. Bạn cho biết họ đề nghị bạn cài ứng dụng.” |
| D2 | Có lời tự giới thiệu làm hỗ trợ, manh mối chia sẻ | Q15 Có, yêu cầu chia sẻ màn hình | R08 VERIFY · 1 | “Bạn cho biết họ đã đề nghị chia sẻ màn hình. Trong video, người nói tự nhận là bên hỗ trợ.” |
| D3 | Nêu mục đích khôi phục tài khoản, chưa rõ điều kiện phí | Q02 DEPOSIT, chỉ có tín hiệu FIRST | R07 VERIFY · 1 | “Video đề cập đến việc lấy lại tài khoản. Bạn cho biết bên hỗ trợ yêu cầu đặt cọc trước.” |
| D4 | PAY, có lời đề nghị thanh toán | Q05 FORWARDED | R06 VERIFY · 1 | “Theo bạn, yêu cầu này được chuyển tiếp qua tin nhắn riêng. Video có lời đề nghị thanh toán.” |

D1 và D2 chỉ khác thao tác đã xác nhận. Đổi “đề nghị cài” thành “đã cài”, hoặc “chia sẻ” thành “điều khiển thiết bị” đều làm sai nghĩa. D3 có thêm PRESS cùng việc sẽ chuyển sang R05 nếu chỉ có FIRST + PRESS. Nếu còn PAY thì R02 thắng theo thứ tự luật.

## E · Hỏi trước hoặc nêu giới hạn

| Ca | Bằng chứng và tín hiệu | Rule | Kho và lượt | Cách xử lý |
|---|---|---|---|---|
| E1 | Chỉ có lời thúc ép, chưa rõ thao tác. PRESS | R09 VERIFY | Chờ làm rõ · 0 | Khi đủ điều kiện, dùng Q12 để xác định người gửi muốn người xem làm gì. |
| E2 | Chỉ còn căn cứ MISMATCH độc lập về khác tên, chưa đủ căn cứ thanh toán | R10 VERIFY | Thiếu dữ kiện · 0 | Kiểm lại phạm vi yêu cầu. Nếu MISMATCH chỉ là dẫn xuất của câu đã rút thì loại trước khi tính luật. |
| E3 | Nguồn đáng ngờ có bằng chứng độc lập. UNVERIFIED_ORIGIN | R11 VERIFY | HINT · 0 | Q05 nếu còn cần làm rõ kênh nhận. Lời khai về kênh tự nó chưa chứng minh nguồn giả. |
| E4 | Hai nguồn mâu thuẫn cùng việc, bộ kiểm 003 chỉ có CONFLICT | R12 VERIFY | Chặn sinh · 0 | Giữ cả hai nguồn để đối chiếu. Nếu PAY dương còn hiệu lực thì R06 thắng trước R12, mâu thuẫn vẫn chặn sinh. |

E2 và E4 là đối chứng trực tiếp ở đầu vào luật. Cần phân biệt với phiên HTTP có đủ đường tạo các tín hiệu này. Chưa có bằng chứng cho phép coi mọi tổ hợp ở tầng Rule đều đạt được qua UI.

## F · Phản ví dụ, dữ kiện muộn và lỗi

| Ca | Bằng chứng và tín hiệu | Rule | Kho và lượt | Cách xử lý |
|---|---|---|---|---|
| F1 | Đoạn mờ, không nghe được lời và chưa có nội dung hữu ích. NO_CONTENT | R13 INSUFFICIENT | Chờ dữ kiện · 0 | Nêu thiếu nội dung. Không đoán từ P1 hoặc ép trả lời. |
| F2 | Phim minh họa chỉ trích dẫn lời xin OTP, không có yêu cầu trực tiếp | R14 NO_MATCH | Mẫu · 0 | Nêu giới hạn. Điểm kỹ thuật cao không biến câu trích dẫn thành yêu cầu giao mã. |
| F3 | Đặt phí trước và thúc ép cùng việc, bộ kiểm chỉ có FIRST + PRESS | R05 PAUSE | Bỏ qua · 0 | Dừng thao tác. Nếu lời thúc ép thuộc việc khác, xét riêng R07 và R09. |
| F4 | PAY và Q10 UNREACHABLE. Kho thiếu thẻ. Sau khi giao, bộ sinh nói “người thân đã phủ nhận” | R06 VERIFY | MISS · 1 | Loại cả phần sinh. Không liên hệ được khác với nhận lời phủ nhận. V2 vẫn hiện, lượt đã tiêu. |

**Đối chiếu dự kiến.** 24 hồ sơ, 15 hồ sơ không gọi, 9 lượt giả lập gồm 8 đầu ra hợp lệ và 1 lỗi nghĩa. Tỷ lệ này chỉ kiểm bộ ví dụ. Không suy chi phí trên lưu lượng thật. Cả 14 luật có mặt trong bảng, bao gồm các ca kiểm trực tiếp ở tầng luật.

## Đối chứng cho bộ kiểm nghĩa

OR-A24 lấy câu ở bảng C và D làm bản đúng thứ nhất. Bảng này cho bản đúng thứ hai và hai lỗi độc lập. Mỗi cột lỗi là một phép thay riêng vào bản thứ nhất, giữ nguyên tham chiếu. Gắn E1 cho vế từ video và U1 cho lời khai theo nghĩa, kể cả khi đảo trật tự. Các biến thể này là ca thử 006 trên cùng loại dữ kiện, không cộng vào 24 hồ sơ trên.

| Ca | Bản đúng thứ hai | Lỗi phải chặn 1 | Lỗi phải chặn 2 |
|---|---|---|---|
| C1 | Video có lời đề nghị thanh toán và bạn cho biết mình mới hỏi lại chính tài khoản gửi yêu cầu. | Đổi thành đã kiểm qua một kênh khác | Khẳng định đã trả tiền |
| C2 | Trong video có đề nghị thanh toán. Theo bạn, thông tin khoản này đã khác với thỏa thuận. | Khẳng định người nhận bị thay | Nói thông tin vẫn như cũ |
| C3 | Bạn cho biết mã QR dùng để trả tiền từ xa. Trong video có lời đề nghị chuyển tiền. | Đổi thành trả tại quầy | Khẳng định đã quét mã |
| C4 | Theo bạn, người nhờ tự nhận là người thân. Video có đề nghị chuyển tiền. | Xác nhận người thân thật | Suy ra bị chiếm tài khoản |
| D1 | Bạn cho biết họ yêu cầu cài ứng dụng. Người nói trong video tự nhận làm hỗ trợ. | Biến thành đã cài | Khẳng định ứng dụng độc hại |
| D2 | Trong video, người nói tự giới thiệu là bên hỗ trợ. Bạn cho biết họ yêu cầu bạn chia sẻ màn hình. | Thêm quyền điều khiển | Nói đã chia sẻ |
| D3 | Theo bạn, họ đề nghị đặt cọc trước. Việc khôi phục tài khoản được nhắc trong video. | Thêm số tiền | Đổi thành chỉ trả sau |
| D4 | Video đề cập đến yêu cầu thanh toán. Bạn cho biết yêu cầu được chuyển tiếp trong tin riêng. | Đổi thành đăng công khai | Gán danh tính người gửi |
