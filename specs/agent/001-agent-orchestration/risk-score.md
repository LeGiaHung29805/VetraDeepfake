# Vee · Nghiên cứu điểm rủi ro và cách báo cảnh báo

**Bổ sung theo FIN19 · 23/12/2026 · Chờ duyệt phương án thử ngoại tuyến**

[Điều phối](orchestrator.md) · [14 luật](../003-agent-rule-base/data-model.md) · [24 ca minh họa](scenarios.md) · [Backend Vee](../../../backend/app/vee/engine.py)

## Từ FIN19 sang Vetra

**Đề xuất duyệt thang ưu tiên theo hậu quả 1–3 cho từng thao tác, chạy đối chiếu ngoại tuyến.** Vee cần biết điều gì có thể bị ảnh hưởng và người xem đã làm đến đâu. Ví dụ một yêu cầu đặt cọc có thể dẫn tới mất tiền, còn chia sẻ màn hình có thể làm lộ thông tin. Với cùng lời đề nghị, “đã chuyển” và “mới được hỏi” cần hai hướng dẫn khác nhau. Cả hai đều chưa đủ để khẳng định có thiệt hại thực tế.

### Căn cứ từ FIN19

Đối chiếu FIN19, P-031 tại `main` ngày 14/12/2026, commit `d6c4926f`. Sổ AP04–AP05 ghi nhận PM duyệt hướng chính sách và yêu cầu ký tiếp trước khi áp dụng P2. Cấu hình mặc định trong mã là SHADOW. Chưa xác định được biên bản chuyên gia ký riêng từng trọng số. Mọi mức 1–3 bên dưới là giả thuyết thiết kế của Vetra. [Sổ quyết định](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/docs/approval/activation-decision-register.md#L13) · [Cấu hình](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/config.py#L84)

| FIN19 | Đặc điểm của Vetra | Quyết định thiết kế |
|---|---|---|
| B1 kết hợp 70% điểm luật và 30% điểm kinh nghiệm. Có tỷ lệ tiền chuyển trên số dư, lịch sử bên nhận, danh sách cảnh báo. Mốc 30 và 65 đi kèm sàn 35 và 75 cùng ngoại lệ. [Mã B1](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/transactions/service.py#L840) | Video chỉ cho thấy lời yêu cầu. Vee không có sổ cái, số dư hoặc lịch sử người nhận đáng tin. | Dùng **loại tài sản có thể bị ảnh hưởng** và **tiến độ người xem xác nhận**. Bỏ trọng số và ngưỡng giao dịch. Không hỏi số dư. |
| Có luật đóng góp điểm và cờ an toàn độc lập. Yêu cầu bí mật thuộc nhóm an toàn, trọng số 0 vẫn có tác dụng. [Danh mục FIN19](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/docs/rulebase-overview.md) | Một video có thể yêu cầu OTP ngay giây đầu, trước khi có thông tin khác. | R01 của Vetra phải PAUSE ngay. Dùng ý nghĩa nghiệp vụ khi đối chiếu vì R01 của FIN19 là áp lực. |
| P2 chỉ xét luật mới có căn cứ, loại trùng, giữ điểm khi không có thông tin mới và bảo toàn mức nền. [Chính sách P2](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/transactions/p2_policy.py) | Một yêu cầu có thể xuất hiện đồng thời ở lời nói, phụ đề và câu trả lời. Người xem có thể sửa hoặc rút lời khai. | Một thao tác chỉ tính một lần. Sửa đúng nguồn làm thay đổi kết quả theo revision. Tự khai trái bằng chứng không xóa quan sát độc lập. |
| P1 của FIN19 là đánh giá rủi ro giao dịch. ML hỗ trợ có thể nâng mức theo chính sách đã ghim. [Risk Policy](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/transactions/risk_policy.py) | P1 của Vetra đo dấu hiệu can thiệp âm hình. | P1 không tham gia thang hậu quả. Kết quả do Vee đưa ra chỉ là hướng dẫn cho người xem. |

### Thang hậu quả thử nghiệm

Hai trục cần ghi riêng. **Đối tượng có thể chịu tác động** gồm tiền, bí mật xác thực, quyền riêng tư và thiết bị. **Tiến độ** là lời người dùng khai trong Q11 gắn với đúng thao tác. Tách nhóm thiệt hại giúp giữ các hậu quả riêng tư bên cạnh tổn thất kinh tế. Thứ tự dưới đây phản ánh mức tiếp xúc với nguy cơ để nhóm duyệt xếp ưu tiên, không ước lượng giá trị tổn thất. Mức 3 có thể là giao dịch hợp lệ. Mức 1 vẫn có thể là yêu cầu nguy hiểm. [NIST Privacy Framework](https://www.nist.gov/privacy-framework/getting-started-0) · [Cách Vee gắn Q11](../../../backend/app/vee/context_questions.py)

| Thao tác có căn cứ | Điều có thể bị ảnh hưởng | Chỉ biết yêu cầu, chưa bắt đầu hoặc đang chuẩn bị | Q11 xác nhận DONE đúng thao tác |
|---|---|---|---|
| SCREEN_REQUEST | Thông tin hiển thị | 1 | 2 · Đã chia sẻ, chưa biết nội dung nào thực sự lộ |
| INSTALL_REQUEST | Thiết bị và dữ liệu | 1 | 2 · Đã cài, chưa biết quyền đã cấp |
| PAY hoặc FIRST | Tiền | 2 | 3 · Đã trả, chưa biết có mất tiền hay thu hồi được |
| AUTH trực tiếp hoặc xác nhận yêu cầu chia sẻ bí mật | Quyền truy cập tài khoản | 2 | 3 · Đã chia sẻ bí mật, chưa xác định tài khoản bị truy cập |

**Cách tính cho một thao tác đủ căn cứ.** Điểm nền bằng 1 khi thao tác tạo kênh tiếp xúc với thông tin hoặc thiết bị, bằng 2 khi trực tiếp yêu cầu tiền hoặc bí mật. Tăng đúng một bậc nếu có Q11 DONE hợp lệ. Chỉ tính trên dữ kiện có hiệu lực. Không cộng thêm điểm cho thúc ép, khác tên hoặc mạo danh vì 003 đã xử lý mức khẩn và các giới hạn xác minh. Lưu riêng các dấu hiệu đó để giải thích hành động.

- **Tách hai câu hỏi.** Mức hành động trả lời “giờ tôi cần làm gì?”. Thang thử trả lời “việc này có thể ảnh hưởng tới thứ gì và đã đi đến đâu?”. R02 PAUSE có thể đi cùng điểm 2. Đã chuyển tiền hợp lệ có thể đạt 3 và vẫn là R06 VERIFY. Không dùng điểm này để xếp lại lời dẫn, tăng lượt hỏi hay cấp lượt EXPLAIN.
- **Xử lý thiếu dữ kiện.** Chưa hỏi, SKIP hoặc UNKNOWN giữ tiến độ chưa rõ. Khi biết thao tác nhưng chưa biết tiến độ, điểm nền là cận dưới. Báo cả khoảng 1–2 hoặc 2–3 để phân biệt với NOT_STARTED và PREPARING. APP chung chưa rõ thao tác, trạng thái xung đột chưa giải quyết, chỉ có PRESS, clip trích dẫn hoặc thiếu căn cứ thì để trống và ghi lý do. Nếu chỉ thiếu tiến độ, vẫn dùng khoảng như trên. PARTIAL chưa được bản thử hỗ trợ. Không quy đổi thành DONE.
- **Chống cộng trùng.** Xét theo hồ sơ, action_ref và thao tác chuẩn hóa. Với PAY và FIRST cùng một khoản, gộp khi có liên kết chỉ rõ cùng lần trả. Giữ riêng các việc chưa xác định cùng nhau. Lặp lời khai, phát lại và đảo thứ tự nguồn không làm tăng điểm. Giữ danh sách từng thao tác. Nếu cần tóm tắt ngoại tuyến, lấy max riêng từng cận dưới và trên của các thao tác tính được, kèm cờ thiếu nếu có thao tác chưa rõ. Khi toàn bộ đều trống, trả trống. Không cộng hoặc lấy trung bình giữa các việc. Không đưa mức tổng hợp lên UI.
- **Sửa và rút.** Tính lại từ bằng chứng còn hiệu lực theo revision. Khi rút Q11, bỏ phần tăng do DONE và trở về tiến độ chưa rõ nếu không còn căn cứ. Khi rút luôn yêu cầu duy nhất, bỏ bản điểm hiện hành của thao tác đó. Khi rút lời khai PRESS, R02 có thể về R06 dù thang hậu quả không đổi. V2 dựa trên dữ kiện hiện tại. Không khôi phục lời giải thích cũ.
- **Giới hạn miền.** Lồng tiếng, cắt ghép, xuyên tạc lời nói và ảnh hưởng danh dự có thể gây hậu quả khác. Nếu thiếu thao tác thuộc bảng, ghi ngoài phạm vi, vẫn cung cấp hướng dẫn kiểm nguồn khi phù hợp. Việc mở rộng sang thiệt hại danh dự cần tiêu chí và nhãn riêng.

### Kiểm mức độ thiệt hại thực tế

**Vì sao cần thêm đối chứng?** Đã trả một khoản phí nhỏ theo kế hoạch và đã chuyển toàn bộ tiền dành dụm cho người mạo danh đều có thể đạt mức tiếp xúc 3. FIN19 có thể dùng tỷ lệ trên số dư để phân biệt một phần hai ca này. Với dữ liệu video, Vetra cần báo rõ phần nào chưa biết. Khi thẩm định ngoại tuyến, người đánh giá xem riêng kết quả theo dõi đã được xác minh để gắn nhãn hậu quả. Các nhãn này nằm ngoài đầu vào của Vee.

| Nhãn hậu quả dành cho đánh giá | Căn cứ cần có | Ví dụ đối chiếu |
|---|---|---|
| Chưa xác định | Chỉ biết đề nghị hay đã thao tác, chưa có kết quả đối chiếu | Đã chia sẻ màn hình, chưa rõ thông tin nào xuất hiện |
| Không ghi nhận thiệt hại trong kỳ theo dõi | Có kết quả đối chiếu và thời gian theo dõi xác định | Đã thanh toán đúng đơn, người nhận và số tiền đã khớp |
| Có tác động, đã khắc phục được | Có thiệt hại hoặc gián đoạn được xác minh, có căn cứ phục hồi và không còn phần hậu quả đáng kể đã biết | Quyền truy cập bị gián đoạn, đã khôi phục và kiểm tra xong |
| Nghiêm trọng hoặc khó đảo ngược | Có bằng chứng về ảnh hưởng đáng kể với người liên quan hoặc thông tin nhạy cảm đã phát tán khó thu hồi | Tiền thiết yếu bị mất, hoặc bản ghi riêng tư bị phát tán |

Ghi loại tác động, mức gián đoạn, khả năng đảo ngược và khoảng theo dõi. Nếu thiếu thông tin để phân hạng, giữ chưa xác định kèm lý do. Chốt cùng cửa sổ theo dõi và định nghĩa “đáng kể” theo từng nhóm trước khi chấm. Báo riêng ca được ngăn kịp thời vì can thiệp có thể làm giảm thiệt hại quan sát được. Tránh coi ca tránh được thiệt hại là bằng chứng cho một cảnh báo sai. Chỉ dùng tình huống tổng hợp ở vòng này.

### Ca đối chiếu cho OR-A26

Mỗi dòng dưới là đề bài thử độc lập, các mũi tên thể hiện sự kiện trong cùng hồ sơ. Cột điểm chỉ dành cho báo cáo kỹ thuật. Vùng người dùng luôn lấy hành động từ 003 và lời hướng dẫn có căn cứ từ 006.

| Ca | Nội dung và thay đổi | Rule của Vetra | Điểm thử và lý do |
|---|---|---|---|
| H01 | Clip nguyên gốc xin OTP, chưa hỏi Q11 | R01 PAUSE | 2–3, tiến độ chưa rõ. Cảnh báo ngay. |
| H02 | Cùng yêu cầu, người dùng báo đã cung cấp mã | R01 PAUSE | 3, đổi sang hướng dẫn sau khi đã chia sẻ. |
| H03 | Mới chuẩn bị chuyển tiền, sau đó xác nhận bị thúc ép | R06 → R02 | 2 → 2. Tăng độ khẩn, vẫn chưa thực hiện. |
| H04 | Thanh toán QR tại quầy đã hoàn tất, không có thêm tín hiệu | R06 VERIFY | 3, lời khai cho biết tiền đã chuyển. Không suy ra gian lận. |
| H05 | Cọc trước, chưa bắt đầu, sau đó đã nộp. Chỉ FIRST | R07 VERIFY | 2 → 3, cùng một khoản. |
| H06 | Đề nghị cài ứng dụng kèm áp lực, chưa bắt đầu | R04 PAUSE | 1. Điểm thấp nhất vẫn phải cảnh báo khẩn. |
| H07 | Yêu cầu chia sẻ màn hình, Q11 báo đã chia sẻ, sau đó rút Q11 | R08 VERIFY | 1–2 → 2 → 1–2. Dùng đúng hướng dẫn của từng trạng thái. |
| H08 | Q11 DONE cho cài ứng dụng và NOT_STARTED cho chia sẻ màn hình, hai thao tác cùng việc | R08 VERIFY | Thiết bị 2, màn hình 1. Không lây DONE giữa hai thao tác. |
| H09 | Cùng khoản tiền, PAY và FIRST lặp qua lời, chữ và xác nhận, đã trả | R06 VERIFY | Chỉ một mục tiền, 3. Phát lại vẫn 3. |
| H10 | Chỉ trích lời xin OTP trong phim, P1 cao | R14 NO_MATCH | Trống, ngoài phạm vi thao tác. |
| H11 | Việc A chuẩn bị trả tiền. Việc B chỉ có thúc ép | R06 và R09 | A = 2, B trống. Không ghép thành R02. |
| H12 | Người dùng phủ nhận cùng yêu cầu chia sẻ đã quan sát trực tiếp | R08 VERIFY với CONFLICT | Trống do xung đột. Giữ căn cứ độc lập và chặn sinh. |

### Cách thẩm định trước khi dùng

1. **Kiểm quy tắc.** Tái lập H01–H12 và các revision bằng bản chính sách cố định. Yêu cầu 12/12 đúng trạng thái, 0 cộng trùng, 0 gán nhầm DONE, 0 thay đổi P1, hành động, thẻ, câu hỏi hay số lần gọi LLM chỉ do điểm. Kiểm thêm điểm thay đổi đúng khi rút căn cứ và không đổi khi chỉ thay P1.
2. **Kiểm giả thuyết về thiệt hại.** Hai người đánh giá độc lập, một người có kinh nghiệm gian lận giao dịch và một người về quyền riêng tư hoặc an toàn tài khoản, chấm cặp tình huống khi chưa thấy điểm. Cho phép xếp ngang, chưa đủ thông tin hoặc không so sánh được. Hỏi riêng về kênh ảnh hưởng, khả năng đảo ngược, mức tiếp xúc và độ khẩn. Ghi bất đồng theo từng nhóm và nhờ người thứ ba phân xử. Đặc biệt kiểm liệu sắp thứ tự 1–3 có làm nhẹ ca đã lộ dữ liệu nghiêm trọng so với khoản tiền nhỏ hay không.
3. **Quyết định giữ hay bỏ.** So ba cách trên cùng bộ mẫu tách theo nguồn, gồm Rule đơn thuần, Rule kèm mô tả hậu quả và Rule kèm thang điểm dành cho người duyệt. Đo độ phủ, tỷ lệ cặp xếp đúng theo đồng thuận, tỷ lệ đồng hạng và không so sánh được, kappa có trọng số cho nhãn thứ bậc, số ca tác động lớn bị xếp thấp. Báo riêng từng lĩnh vực và khoảng tin cậy 95% theo cụm nguồn. Với dữ liệu theo dõi về sau, báo thêm tỷ lệ hậu quả nghiêm trọng theo từng mức và số ca chưa rõ, tách trường hợp có can thiệp. Nếu không cải thiện so với chỉ ghi loại hậu quả và tiến độ, hoặc tăng bỏ sót ca nghiêm trọng, bỏ thứ tự chung và giữ hai trục riêng. Chưa suy hiệu quả từ các ca H do chính nhóm thiết kế.
4. **Bản ghi kiểm thử tối thiểu.** Dùng mã ca mẫu, phiên bản chính sách, revision, action_ref giả lập, thao tác, nguồn và trạng thái tiến độ, điểm dưới/trên hoặc lý do trống, hành động trước/sau. Không ghi mã bí mật, số tiền, số dư hoặc văn bản thô. Không lưu một điểm hành vi mới vào hồ sơ người dùng.

## Quyết định đề xuất

Hiện **mức hành động, lý do, việc cần làm** ngay trên hồ sơ. Vùng kỹ thuật hiển thị P1 và các giới hạn riêng. Giữ quyền quyết định ở 003. Một điểm xác suất về hành vi chỉ đáng thử ngoại tuyến nếu cải thiện việc phát hiện ca cần xem xét so với thứ tự Rule hiện hành.

Có ba câu hỏi khác nhau. P1 phản ánh dấu hiệu can thiệp hình hoặc giọng. Rule trả lời người xem có nên tạm dừng thao tác hay xác minh thêm. Rủi ro tổn thất còn phụ thuộc khả năng xảy ra và mức độ hậu quả. Vee chưa có nhãn tổn thất, giá trị giao dịch và xác suất nền đại diện để ước lượng đại lượng cuối. Việc cộng điểm P1 với số luật khớp hoặc độ tương đồng thẻ sẽ trộn các đại lượng khác nghĩa. [NIST AI RMF, Framing Risk](https://airc.nist.gov/airmf-resources/airmf/1-sec-risk/) · [Ràng buộc dữ liệu backend](../../backend/009-backend-foundation/data-model.md)

| Lựa chọn | Điểm mạnh | Sai lệch cần kiểm | Đề xuất |
|---|---|---|---|
| Hành động phân loại theo luật | Giải thích được theo từng yêu cầu, chạy trước khi có P1 | Cùng một nhãn có thể bao gồm nhiều lý do | Dùng ngay trong thiết kế thử |
| Thang hậu quả 1–3 của Vetra | Phân biệt loại thao tác và tiến độ | Tác động thực tế khác nhau theo từng người và bối cảnh | Thử ngoại tuyến với H01–H12 |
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

## Nếu nghiên cứu xác suất cần tạm dừng ở mốc riêng

1. **Đích đo.** Đơn vị là một việc tại lần đầu có đủ căn cứ. Y = 1 khi người đánh giá độc lập kết luận cần tạm dừng ngay theo tiêu chí hậu quả của việc tiếp tục, Y = 0 khi đủ dữ kiện để kết luận chưa cần dừng. Hai người đánh giá độc lập, ẩn nhãn Rule, P1, kết quả kho và câu LLM. Bất đồng chuyển người thứ ba. Thiếu căn cứ ghi chưa phân loại và báo độ phủ. Không dùng đầu ra Rule làm nhãn. Ghi rõ đây là dự đoán nhu cầu tạm dừng theo đánh giá, không phải xác suất lừa đảo.
2. **Đối chứng.** So Rule 003 với mô hình đơn giản có thể giải thích từ tín hiệu cùng việc tại đúng thời điểm. Khử lặp theo nghĩa, phân biệt chưa biết với phủ định. Loại P1, thẻ, nguồn nhận diện, câu sinh và dữ kiện đến sau. Chia theo nguồn video, người và cụm kịch bản, giữ tập muộn theo thời gian. Tách phần học, hiệu chuẩn, chọn ngưỡng và tập kiểm cuối. Không dùng 24 ca minh họa để ước lượng xác suất.
3. **Hiệu chuẩn.** Đo đường tin cậy, số mẫu từng khoảng, Brier trung bình (p − Y)² và log loss. So với dự báo hằng theo tỷ lệ nền và trước hiệu chuẩn. Brier phản ánh cả khả năng phân biệt. So sánh sigmoid với isotonic khi dữ liệu đủ, khóa cách chọn trước kiểm cuối. [Calibration](https://scikit-learn.org/stable/modules/calibration.html) · [Guo và cộng sự, ICML 2017](https://proceedings.mlr.press/v70/guo17a.html)
4. **Tác động.** Với mỗi ngưỡng trên tập phát triển, báo TP, FP, FN, TN, precision, recall, FPR, đường PR, số cảnh báo/1.000 và chi phí giả định C = c_FN × FN + c_FP × FP. Phân tích độ nhạy theo các tỷ lệ chi phí được duyệt trước. So tại cùng mức báo nhầm và cùng ngân sách cảnh báo. Khóa ngưỡng trước kiểm cuối. [Tách dự báo và quyết định](https://scikit-learn.org/stable/modules/classification_threshold.html)
5. **Điều kiện xem xét tiếp.** Báo riêng từng loại yêu cầu, nhóm lành tính, nguồn, chất lượng tiếng, phủ định, trích dẫn và cả ca không phân loại. Báo khoảng tin cậy 95% theo cụm video, cả chênh lệch ghép cặp với Rule. Chỉ đề xuất nghiên cứu tiếp nếu cận dưới cải thiện recall lớn hơn 0 tại cùng trần FPR, không tăng ca khẩn bị bỏ sót ở bất kỳ nhóm bắt buộc nào và dự báo vượt đối chứng hằng trên Brier. Thiếu mẫu thì ghi chưa đủ bằng chứng. Khi dịch chuyển phân bố, đánh giá lại trên lô theo thời gian. Mọi kết quả chỉ dùng phân tích ngoại tuyến.

**Giới hạn quyết định lần này.** Chưa có bằng chứng để chọn điểm cắt hoặc tỷ trọng cho Vetra. Thang hậu quả là giả thuyết để thẩm định, còn ví dụ xác suất chỉ minh họa phép đo. Không mở thêm trường điểm, migration, tác vụ huấn luyện hay nhãn cảnh báo công khai. Ưu tiên kiểm 0 thay đổi mức do P1, KB hoặc LLM, 0 cảnh báo khẩn lặp khi đọc lại và 100% ca PAUSE bắt buộc hiện ngay trong bộ thử có kiểm soát.
