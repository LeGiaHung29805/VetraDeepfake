# Phiếu duyệt Vee · ENG03 v4.4

**[Duyệt Vee R8 · K23–K40, ca hợp lệ, đánh giá độc lập và kho thiếu tri thức](review-r8.md)** · Dự thảo, chưa phát hành.

**Điểm cần duyệt trước.** Giữ ML0 và một Vee. 002–005 xử lý tại chỗ, 006 chỉ diễn đạt nếu qua [toàn bộ điều kiện 001](001-agent-orchestration/contracts/orchestration.md). NLP chuyên sâu và kho dữ liệu lớn nằm trong [phụ lục 002](002-agent-data-foundation/spec.md). Các tình huống có mã QB-C.2 bên dưới dùng để đọc lại kịch bản cũ.

**Vì sao càng nhiều tri thức tốt thì có thể gọi ít hơn?** Cùng một lời yêu cầu trả phí thu hồi tiền, khi thiếu thẻ, V3 có thể dùng một lượt nếu đủ điều kiện. Khi K21 hợp lệ đã được phát hành cho hồ sơ mới, Vee dùng mẫu kèm nguồn, tốn 0 lượt. Càng nhiều người dùng có thể gợi ý thêm chủ đề. Việc giảm lượt phụ thuộc số ca được thẻ đã kiểm chứng bao phủ đúng. [Xem ba lần phát lại](007-agent-evaluation/spec.md).

[Hồ sơ 001–007](README.md) · [Câu hỏi nền](004-agent-question-bank/catalog44.md) · [Kế hoạch đo](metrics.md)

## Kết luận rà soát ngày 21/12/2026

Bản này đủ chi tiết để duyệt thiết kế V2. Điểm cải thiện quan trọng nhất là mỗi quyết định phải chỉ ra việc đang xét và giới hạn của bằng chứng. Câu hỏi làm rõ điều người xem biết. Chẳng hạn, Q15 xác nhận có yêu cầu chia sẻ màn hình. Chỉ dựa vào đó, Vee không được nói người xem đã cài ứng dụng. Các [ca ENG03_44](acceptance44.md) kiểm khác biệt này trước khi xem các ví dụ lịch sử bên dưới.

| Phần cần ký nhận | Tiêu chí và bằng chứng | Trạng thái |
|---|---|---|
| ML0, V2 và quyền quyết định | Một Vee, bốn hành động, cấm ghép hai việc, P1 độc lập. Kiểm SPLIT, SAME và PAUSE_FIRST. | Chờ chủ dự án duyệt |
| Câu hỏi và nội dung | 16 câu chủ động, 2 bảng tự mở, 0–3 lần phát. Duyệt lời mới của Q04, Q14 và Q15, đặc biệt lựa chọn Chưa rõ. | Chờ duyệt tiếng Việt |
| Tương thích dữ liệu | Khóa nghĩa FIRST, MISMATCH và APP theo phiên bản. Không đọc nhãn cũ qua bộ mới. [Đối chiếu với develop](acceptance44.md#compat). | Chờ duyệt hợp đồng |
| Nguồn và lời giải thích | Kiểm quyền của từng nguồn, thu hồi và mẫu khi mất thẻ. TEST_R7 chỉ mô phỏng. | Chưa cấp quyền dùng thật |
| Đo chất lượng | Tập kín độc lập, nhãn mù và kế hoạch đo theo 007. | NOT_RUN |
| V3, EE1, crawl và dịch vụ ngoài | Duyệt riêng sau khi có bằng chứng cho phần nền. | Ngoài đợt này |

Ghi người duyệt, ngày, commit, phiên bản, quyết định, ngoại lệ và ca phải thử lại cho mỗi dòng được thông qua. Kiểm tĩnh đạt không tự chuyển trạng thái duyệt.

## Bổ sung sau đối chiếu công khai

Đọc [bảng đối chiếu chuẩn](standards.md) và [đối chiếu K01–K40](005-agent-knowledge-base/verification.md). Bản R7 dùng 22 thẻ dự thảo. R8 có thêm 18 thẻ chờ duyệt. TEST_R7 giữ K04 và K05 ở trạng thái thu hồi. Các mẫu có cùng mã TEST_R4 ở đây phục vụ phát lại kịch bản cũ với thứ tự ưu tiên mới. Khi triển khai, luôn tạo định danh phát hành mới cho mọi thay đổi nội dung hoặc ưu tiên. Không sửa bản đã phát hành.

## Những thay đổi cần quyết định

| Phạm vi | Đề xuất | Điều cần kiểm khi duyệt |
|---|---|---|
| Một hồ sơ | 0–1 lượt sinh cho toàn bộ vòng đời, 0–3 câu chủ động | Mất mạng có thể mất lượt, vẫn cần hướng dẫn đầy đủ |
| ENG03_44 | 16 câu chủ động, 2 thao tác tùy chọn, nghỉ Q06 | Tách hướng dẫn chung khỏi yêu cầu đích danh. Bỏ chẩn đoán giọng và truy đoán người đăng đầu tiên |
| Q04, Q14, Q15 | Theo 03, xác nhận khác tên cho MISMATCH, cài ứng dụng hoặc chia sẻ màn hình cho APP | Kiểm [ba câu nền](004-agent-question-bank/spec.md) riêng với lịch sử QB-C.2 |
| Q08 | Xem được mô tả và có lý do bổ sung thông tin thì có thể hỏi | Không yêu cầu Q06 hoặc Q07. Công bố không xác nhận phương pháp làm video |
| Ngữ cảnh | Q05, Q07, Q09–11 chỉ bổ sung cách giải thích | Không tự thay đổi điểm, tạo danh tính hoặc xóa cảnh báo |
| Tri thức | Một thẻ chính, tối đa một thẻ bổ trợ. Biên tập thủ công. Sau thí điểm mới xét lịch 24 giờ | Thử nghiệm trước trên bản phát hành giả lập. Chưa có quyền công bố hay gửi nhà cung cấp |
| LLM | V2 cục bộ mặc định. V3 chỉ xét VERIFY + MISS đủ điều kiện sau xác nhận | MATCH và HINT luôn 0. Timeout mất lượt, trả mẫu. |

## Ví dụ lịch sử QB-C.2

Các câu dưới đây do người biên soạn dựng để duyệt. Cột lượt là tổng số lần gửi **giả lập** trong hồ sơ. Chưa có cuộc gọi thật.

### PAY_A · Bản 1 · LOCAL

REVIEW_4 · PAUSE · MISMATCH_NOW · K08 · 0 lượt

> Tạm dừng chuyển tiền. Bạn cho biết bên nhận khác với dự kiến. Hãy xác minh người nhận và mục đích thanh toán qua kênh bạn tự tìm được trước khi chuyển.

Không bảo người dùng gửi thông tin tài khoản.

### PAY_B · Bản 1 · LOCAL

EXT_1 · VERIFY · PAY_CHECK · K10 · 0 lượt

> Có yêu cầu thanh toán cần được đối chiếu. Bạn cho biết thông tin thanh toán vừa thay đổi. Hãy đối chiếu phần thay đổi với thỏa thuận ban đầu qua thông tin liên hệ bạn có từ trước, ngoài chuỗi tin báo thay đổi.

Không khẳng định gian lận.

### R1 · Bản 1 · MISS đủ điều kiện

EXT_8 · VERIFY · PAY_CHECK · không thẻ · 1 lượt giả lập

> Có yêu cầu thanh toán cần được đối chiếu. Video có lời nhờ thanh toán. Bạn cho biết đã nhận được xác nhận qua kênh quen thuộc.

Q10 là lời người xem xác nhận. Không dùng K10 hoặc tự khẳng định người gửi là thật.

### R1 · Bản 2 · TEMPLATE

Rút CHECK_CONFIRMED · VERIFY · PAY_CHECK · không thẻ · 0 lượt mới, 1 lượt tích lũy

> Có yêu cầu thanh toán cần được đối chiếu.

Đã rút xác nhận về kênh liên hệ. Bỏ lời sinh cũ, giữ lượt đã dùng.

### PAY_C · Bản 1 · LOCAL

EXT_4 · PAUSE · PAID_STOP · K14 · 0 lượt

> Tạm dừng các bước tiếp theo của giao dịch. Bạn cho biết mình đã chuyển tiền. Nếu nghi ngờ giao dịch, hãy liên hệ ngay với ngân hàng hoặc đơn vị chuyển tiền qua kênh chính thức để báo sự việc và hỏi cách xử lý.

Không hứa thu hồi được tiền.

### APP_A · Bản 1 · TEMPLATE

EXT_12 · VERIFY · APP_REVIEW · không thẻ · 0 lượt

> Kiểm tra lại nguồn ứng dụng bạn cho biết đã cài.

Không nhắc kiểm tra trước khi cài.

### MEDIA_A · Bản 1 · LOCAL

MEDIA_2 · INSUFFICIENT · BASE_INSUFFICIENT · K13 · 0 lượt

> Chưa đủ thông tin để kết luận. Vee đo được độ lệch giữa hình và tiếng. Riêng dấu hiệu này chưa cho biết nguyên nhân hoặc chứng minh video bị làm giả.

Không hỏi Q06 hay khẳng định lồng tiếng.

### MEDIA_B · Bản 1 · LOCAL

MEDIA_4 · INSUFFICIENT · BASE_INSUFFICIENT · K12 · 0 lượt

> Chưa đủ thông tin để kết luận. Bản này không có đường tiếng nên Vee chưa thể đánh giá giọng nói. Nếu có bản kèm tiếng, bạn có thể dùng bản đó để kiểm tra.

Không khẳng định có phép đo SYNC.

## Điều kiện chuyển từ tài liệu sang thử nghiệm

1. Chốt nghĩa mã, API phiên bản và quyền dữ liệu. Backend hiện có luật và mẫu riêng. Không lấy việc có tệp JSON làm bằng chứng đã tích hợp ASR, OCR, SYNC hoặc LLM.
2. Chạy cục bộ trước, kiểm 33 ca ENG03_44, chạy riêng 60 ca hồi quy QB-C.2 và thử lỗi nguồn, hai tab, rút dữ liệu. Chỉ thử bộ sinh khi đã có quyền, dữ liệu đã duyệt và bộ kiểm đầu ra.
3. Khóa bộ độc lập và ngân sách chi phí, đo V2 so với V3 theo [007](007-agent-evaluation/spec.md). Thiếu dữ liệu hoặc không đạt thì giữ bản cục bộ.

## Quyết định cần duyệt cho Question Engine

Ở bản thử QB-C.2, [Q12–Q19](004-agent-question-bank/catalog.md) thêm 39 lựa chọn. Dùng [danh mục ENG03_44](004-agent-question-bank/catalog44.md) cho bản nền. Q12 xác định người nhận. Q13 và Q14 làm rõ yêu cầu thanh toán hoặc thao tác thiết bị. Riêng trong thử nghiệm QB-C.2, Q15 và Q18 chỉ hoạt động khi gợi ý tương ứng được phép dùng. Q16, Q17, Q19 cần có khả năng thay đổi thẻ chính. Tổng số câu chủ động mỗi hồ sơ vẫn từ 0 đến 3, được bỏ qua. [Đối chiếu 36 câu FIN-19 và nguồn](004-agent-question-bank/research.md).

Tình huống cần kiểm tra trước tiên là video được chuyển tiếp để hỏi ý kiến. Khi Q12 ghi CHECK_ONLY, Vee không tiếp tục hỏi riêng về trả tiền hoặc cài ứng dụng. Nếu đã biết mục đích ngay từ đầu, không phát Q12.
