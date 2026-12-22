# Vee · Nghiên cứu điểm rủi ro và cách báo cảnh báo

**Dự thảo để duyệt · 23/12/2026 · Nghiên cứu thiết kế, chưa đo hiệu quả trên người dùng**

[Điều phối](orchestrator.md) · [14 luật](../003-agent-rule-base/data-model.md) · [24 ca minh họa](scenarios.md) · [Backend Vee](../../../backend/app/vee/engine.py)

## Quyết định đề xuất

Hiện **mức hành động, lý do, việc cần làm** ngay trên hồ sơ. Vùng kỹ thuật hiển thị P1 và các giới hạn riêng. Giữ quyền quyết định ở 003. Một điểm xác suất về hành vi chỉ đáng thử ngoại tuyến nếu cải thiện việc phát hiện ca cần xem xét so với thứ tự Rule hiện hành.

Có ba câu hỏi khác nhau. P1 phản ánh dấu hiệu can thiệp hình hoặc giọng. Rule trả lời người xem có nên tạm dừng thao tác hay xác minh thêm. Rủi ro tổn thất còn phụ thuộc khả năng xảy ra và mức độ hậu quả. Vee chưa có nhãn tổn thất, giá trị giao dịch và xác suất nền đại diện để ước lượng đại lượng cuối. Việc cộng điểm P1 với số luật khớp hoặc độ tương đồng thẻ sẽ trộn các đại lượng khác nghĩa. [NIST AI RMF, Framing Risk](https://airc.nist.gov/airmf-resources/airmf/1-sec-risk/) · [Ràng buộc dữ liệu backend](../../backend/009-backend-foundation/data-model.md)

| Lựa chọn | Điểm mạnh | Sai lệch cần kiểm | Đề xuất |
|---|---|---|---|
| Hành động phân loại theo luật | Giải thích được theo từng yêu cầu, chạy trước khi có P1 | Cùng một nhãn có thể bao gồm nhiều lý do | Dùng ngay trong thiết kế thử |
| Cộng trọng số tín hiệu, quy về 100 | Dễ sắp xếp | PAY lặp ở ASR, OCR và lời khai có thể bị cộng ba lần. Trọng số chưa kiểm định tạo độ chính xác giả | Loại khỏi giao diện |
| Ước lượng xác suất cần tạm dừng qua đánh giá độc lập | Có thể phát hiện bất đồng để kiểm toán luật | Phụ thuộc chất lượng nhãn, phân bố ca và hiệu chuẩn | Chỉ đề cương nghiên cứu ngoại tuyến |

## Hiển thị và thứ tự

| Kết quả 003 | Nhãn chính và kênh thông báo | Ví dụ người xem đọc được |
|---|---|---|
| PAUSE · R01–05 | **Tạm dừng** · URGENT, biểu tượng dừng | “Trong video có yêu cầu đọc mã xác thực. Hãy dừng thao tác và giữ kín mã.” |
| VERIFY · R06–12 | **Cần xác minh** · STATUS, biểu tượng đối chiếu | “Bạn cho biết thông tin thanh toán đã thay đổi. Hãy đối chiếu qua kênh quen thuộc.” |
| INSUFFICIENT · R13 | **Chưa đủ dữ kiện** · STATUS, chỉ rõ phần thiếu | “Vee chưa xác định được yêu cầu trong đoạn này.” |
| NO_MATCH · R14 | **Chưa thấy dấu hiệu khớp luật** · RESULT, nêu giới hạn | “Kết quả này chưa đủ để xác nhận nguồn video.” |

Thứ tự ưu tiên hiển thị là PAUSE → VERIFY → INSUFFICIENT → NO_MATCH. Hai trạng thái cuối mô tả độ phủ thông tin. Không gán điểm 0 hoặc nhãn “an toàn”. Xét từng việc riêng, nếu bằng mức thì ưu tiên rank nhỏ rồi action_ref tăng dần như 003. Rank là thứ tự xét luật. Chỉ một cảnh báo chính nhưng vẫn cho xem căn cứ của từng việc. LLM, tra kho và lời tự khai chưa xác nhận không ghi mức. Vee dùng [phép chiếu tín hiệu theo việc](../../../backend/app/vee/engine.py) và [thứ tự 003](../003-agent-rule-base/data-model.md).

Hiển thị chữ và biểu tượng cùng màu, thông báo trạng thái có thể đọc bằng công nghệ hỗ trợ. Chỉ thông báo khẩn khi mới vào PAUSE hoặc phát sinh việc khẩn mới. Gom thay đổi trong cùng lượt ghi. Giữ cảnh báo nhìn thấy khi tải lại, tránh đọc lặp do P1, GET, thẻ hoặc câu diễn giải về muộn. Khi rút dữ kiện hợp lệ, tính lại và nói rõ căn cứ thay đổi. Đo số thông báo lặp và tỷ lệ người dùng chọn đúng bước tiếp. Nghiên cứu về quen cảnh báo trên phần mềm chỉ gợi ý cách kiểm, hiệu quả trên Vee cần đo riêng. [W3C về màu sắc](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) · [W3C về thông báo](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) · [Vance và cộng sự, SOUPS 2019](https://www.usenix.org/conference/soups2019/presentation/vance)

### Bốn đối chứng bắt buộc

| Tín hiệu kỹ thuật mẫu | Nội dung đủ căn cứ | Kết quả |
|---|---|---|
| P1 thấp | Trực tiếp xin OTP | R01 PAUSE ngay, kể cả khi P1 đổi thành cao |
| P1 cao | Clip minh họa AI, chỉ trích dẫn lời xin OTP | R14 NO_MATCH cho hành vi, hiện kết quả kỹ thuật riêng |
| P1 còn chờ | PAY rồi bổ sung PRESS cùng việc | R06 → R02. Ẩn giải thích cũ ngay. Rút PRESS thì về R06 nếu PAY còn hiệu lực |
| ABSTAIN | Không có nội dung dùng được | P1 trống có lý do, R13 INSUFFICIENT. Nếu có AUTH trực tiếp thì R01 |

Ví dụ kiểm tác động của tỷ lệ nền, giả định 10.000 hồ sơ có 100 ca thật sự cần tạm dừng. Với recall 90% và tỷ lệ báo nhầm 2% sẽ có 90 cảnh báo đúng và 198 cảnh báo nhầm. Precision chỉ đạt 90/288 = 31,25%. Con số minh họa này giải thích vì sao cần báo cả số cảnh báo trên 1.000 hồ sơ, thay vì chỉ theo dõi độ chính xác tổng. [Saito & Rehmsmeier, 2015](https://pubmed.ncbi.nlm.nih.gov/25738806/)

## Nếu nghiên cứu điểm số ở mốc riêng

1. **Đích đo.** Đơn vị là một việc tại lần đầu có đủ căn cứ. Y = 1 khi người đánh giá độc lập kết luận cần tạm dừng ngay theo tiêu chí hậu quả của việc tiếp tục, Y = 0 khi đủ dữ kiện để kết luận chưa cần dừng. Hai người đánh giá độc lập, ẩn nhãn Rule, P1, kết quả kho và câu LLM. Bất đồng chuyển người thứ ba. Thiếu căn cứ ghi chưa phân loại và báo độ phủ. Không dùng đầu ra Rule làm nhãn. Ghi rõ đây là dự đoán nhu cầu tạm dừng theo đánh giá, không phải xác suất lừa đảo.
2. **Đối chứng.** So Rule 003 với mô hình đơn giản có thể giải thích từ tín hiệu cùng việc tại đúng thời điểm. Khử lặp theo nghĩa, phân biệt chưa biết với phủ định. Loại P1, thẻ, nguồn nhận diện, câu sinh và dữ kiện đến sau. Chia theo nguồn video, người và cụm kịch bản, giữ tập muộn theo thời gian. Tách phần học, hiệu chuẩn, chọn ngưỡng và tập kiểm cuối. Không dùng 24 ca minh họa để ước lượng xác suất.
3. **Hiệu chuẩn.** Đo đường tin cậy, số mẫu từng khoảng, Brier trung bình (p − Y)² và log loss. So với dự báo hằng theo tỷ lệ nền và trước hiệu chuẩn. Brier phản ánh cả khả năng phân biệt. So sánh sigmoid với isotonic khi dữ liệu đủ, khóa cách chọn trước kiểm cuối. [Calibration](https://scikit-learn.org/stable/modules/calibration.html) · [Guo và cộng sự, ICML 2017](https://proceedings.mlr.press/v70/guo17a.html)
4. **Tác động.** Với mỗi ngưỡng trên tập phát triển, báo TP, FP, FN, TN, precision, recall, FPR, đường PR, số cảnh báo/1.000 và chi phí giả định C = c_FN × FN + c_FP × FP. Phân tích độ nhạy theo các tỷ lệ chi phí được duyệt trước. So tại cùng mức báo nhầm và cùng ngân sách cảnh báo. Khóa ngưỡng trước kiểm cuối. [Tách dự báo và quyết định](https://scikit-learn.org/stable/modules/classification_threshold.html)
5. **Điều kiện xem xét tiếp.** Báo riêng từng loại yêu cầu, nhóm lành tính, nguồn, chất lượng tiếng, phủ định, trích dẫn và cả ca không phân loại. Báo khoảng tin cậy 95% theo cụm video, cả chênh lệch ghép cặp với Rule. Chỉ đề xuất nghiên cứu tiếp nếu cận dưới cải thiện recall lớn hơn 0 tại cùng trần FPR, không tăng ca khẩn bị bỏ sót ở bất kỳ nhóm bắt buộc nào và dự báo vượt đối chứng hằng trên Brier. Thiếu mẫu thì ghi chưa đủ bằng chứng. Khi dịch chuyển phân bố, đánh giá lại trên lô theo thời gian. Mọi kết quả chỉ dùng phân tích ngoại tuyến.

**Giới hạn quyết định lần này.** Chưa có bằng chứng để chọn điểm cắt hoặc tỷ trọng cho Vetra. Tất cả số giả định ở trên chỉ minh họa phép đo. Không mở thêm trường điểm, migration, tác vụ huấn luyện hay nhãn cảnh báo công khai. Ưu tiên kiểm 0 thay đổi mức do P1, KB hoặc LLM, 0 cảnh báo khẩn lặp khi đọc lại và 100% ca PAUSE bắt buộc hiện ngay trong bộ thử có kiểm soát.
