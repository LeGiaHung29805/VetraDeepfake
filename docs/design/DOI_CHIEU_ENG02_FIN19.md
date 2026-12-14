# Vệt · Đối chiếu thiết kế ENG03 v4.4

**Quyết định chính**. Đối tượng nghiên cứu là video có thể bị can thiệp ở khuôn mặt, giọng nói hoặc cả hai. Hệ thống phân tích nhiều kênh để phát hiện các can thiệp này. Tầng nội dung trả lời câu hỏi riêng về hành động mà người xem được yêu cầu thực hiện. Tách hai câu hỏi giúp kiểm thử được cả phim tạo sinh hợp lệ và lời yêu cầu nguy hiểm trong video nguyên gốc.

Mở [Workbench](ENG03_Workbench_v4.4.html) để thử, [luồng màn hình](ENG03_05_UI_Workflow_v4.4.html) để rà 18 HAX và [hướng dẫn](README.md) để tra đủ bộ hồ sơ. Đây là bảng đối chiếu yêu cầu và thiết kế. Các mức hiệu quả mô hình, độ trễ và chi phí cần được đo trên hệ thống triển khai.

## 1. Đối chiếu bộ ENG02 v4.1 OneCall

Dùng các tài liệu cùng số trong ENG02_v4.1_OneCall_Full.zip. Mỗi hàng cho biết phần kế thừa, thay đổi theo miền dữ liệu và cách nghiệm thu ENG03.

| Nguồn | Quyết định cho ENG03 | Nơi đối chiếu hoặc thử |
|---|---|---|
| 01 PRD | Giữ tuần tự tiếp nhận, kiểm tra, định tuyến, hỏi thêm và hướng dẫn. Người dùng được dừng hỏi và xóa hồ sơ. | Mở ca 01, xem khuyến nghị trước khi chat. Thử dừng hỏi, quay lại từ lịch sử. |
| 02 PID | Tách mốc hoàn thành demo, đo thực nghiệm, thử có kiểm soát và đưa vào vận hành. | Theo mốc tuần trong PID. Gắn kết quả thực với mã phiên bản và tập kiểm tra. |
| 03 Protocol | Lưu P1 trước khi nhận lời tự khai. Mỗi thay đổi ngữ cảnh sinh một lần tính lại khuyến nghị. | Gỡ dữ kiện thúc ép ở ca 01. Điểm kỹ thuật không thay đổi. |
| 04 Architecture | Đầu vào là clip có quyền sử dụng. Dịch vụ tách hình, giọng và căn chỉnh mốc tương ứng. Tách đường xử lý phiên với đường xuất bản tri thức. | [Kiến trúc](ENG03_04_Architecture_v4.4.html). Hai đường phải dùng được khi phần thu thập nguồn tạm ngừng. |
| 04 Explorer | Thay đặc trưng URL và trang web bằng đặc trưng âm hình. Phân biệt tín hiệu thiếu với giá trị thấp. | [Explorer](ENG03_04_Architecture_Explorer_v4.4.html) có từ điển 46 chỉ số đề xuất. Kiểm tra ca chỉ có hình, chỉ có giọng và từ chối. |
| 05 Workflow | Thể hiện giới hạn trước tải, căn cứ theo đoạn, sửa dữ kiện, ghi nhớ cách xem theo lựa chọn và thông báo thay đổi. | Thử bàn phím, thu hẹp màn hình và lần lượt rà 18 mục HAX. Cần khảo sát người dùng để đánh giá khả năng hiểu. |
| 06 Data & ML | Tách theo người và video nguồn trước khi tạo biến thể. So sánh từng kênh, kết hợp và mất kênh. Không đưa dữ liệu sau P1 vào huấn luyện P1. | Đo riêng nhóm thật, giả hình, giả giọng, giả cả hai. Giữ nhóm nén, đăng lại, lồng tiếng làm đối chứng. |
| 07 XAI | Tách quan sát theo mốc thời gian, đóng góp của mô hình và tự khai. Lưới trên ảnh minh họa chỉ để hướng dẫn cách xem. | Chọn đoạn trên sóng âm, đọc Lời thoại, Kỹ thuật và Thay đổi. Clip nhập tay dùng số dòng. |
| 08 Agent | Chọn câu có thể thay đổi bước xử lý, cho phép chưa rõ. Dữ kiện từ chat phải được xác nhận. | Thử “Họ giục chuyển ngay”, sau đó sửa. So sánh trường hợp xác nhận lồng tiếng với việc chỉ thấy lệch hình và lời. |
| 09 MLOps | Ghim bản mô hình, kiểm tra độ phủ kênh và hỗ trợ quay lui. | Quản trị → Mô hình. Trong HTML chỉ thay mã gói. Trước triển khai phải kiểm tra sai số và độ ổn định theo từng nhóm. |
| 10 AgentOps | Tách quyết định theo luật khỏi việc diễn giải. Ưu tiên hướng dẫn đã duyệt. | Phiên và AgentOps ghi phương thức, lượt, sự cố. Thử chốt lặp và hết thời gian. |
| 11 Testing | Tách kiểm thử luồng, kiểm thử hợp đồng và thực nghiệm. | Kiểm tra ca 01, 02, 03, 10, 14 cùng các trường hợp thiếu kênh. Tệp thử không thay tập test độc lập. |
| Workbench và README | Hai vai trong cùng tab để trình diễn tác động của bản phát hành. Ẩn các chi tiết vận hành trên màn hình người dùng. | Theo bài ba phút trong README. Trở lại hồ sơ cũ trước khi kiểm tra mới. |
| OpenAPI | Bổ sung lịch sử, báo cáo kiểm thử thẻ, rà phản hồi và trường từ điển. | [Hợp đồng API](ENG03_OpenAPI_v4.4.json) mô tả 26 thao tác trên 24 đường dẫn. Cần viết dịch vụ và kiểm thử tích hợp. |

## 2. Đối chiếu FIN-19 và tài liệu Markdown của P-031

Đọc đề xuất FIN-19 về trợ lý kiểm chứng trước chuyển tiền cùng các tài liệu dưới thư mục docs của P-031. Những tài liệu này làm căn cứ thiết kế. Không cần cài dự án FIN-19 để chạy Vệt.

| Tài liệu tham chiếu | Phần áp dụng | Giới hạn và nơi kiểm chứng |
|---|---|---|
| FIN-19 Proposal và architecture.md | Tách phân tích ban đầu, đối thoại, ra quyết định và ghi vết. Duy trì trạng thái một hồ sơ khi đổi màn hình. | ENG03 không điều khiển giao dịch, không nhập số dư hay xác minh danh tính người xuất hiện. Xem 01, 03, 04. |
| agent-decision-gate.md | Sau khi có kết quả ban đầu, chọn hỏi thêm, giải thích hoặc chỉ xử lý văn bản. Dừng hỏi khi hành động cần làm đã rõ. | Ca 03 xin OTP không cần hỏi tiếp. Clip riêng không có P1. Xem 08. |
| agent-v2/Qsel_v2_5_Delivery_2026-12-10.md | Dùng dữ kiện còn thiếu, tránh hỏi lại, cho phép người dùng sửa câu trả lời. | Bản thử dùng thứ tự theo luật, tối đa ba câu tự động. Cần so với danh sách cố định để đo lợi ích. |
| approval/risk-policy-p2-final.md | Mỗi thay đổi hướng dẫn phải có căn cứ. Người xem biết dữ kiện nào thay đổi kết quả. | Không mang trọng số giao dịch sang video. Quy tắc xin mã và chuyển tiền kèm thúc ép được thử độc lập với điểm hình, giọng. |
| knowledge-update.md | Quản lý bản nguồn, quyền, chống trùng, riêng tư, duyệt và xuất bản. Ghim tri thức theo phiên, chặn thẻ thu hồi trên mọi phiên. | Xem 12. Quét S03 hai lần, thử K04 thiếu quyền, phát hành K05 rồi thu hồi. |
| engine-monitoring.md | Theo dõi sức khỏe dịch vụ, cảnh báo lỗi, so bản chạy thử với bản đang phục vụ và quay lui. | Xem 09 và 10. Số hồ sơ có đủ kênh trong tab chỉ phản ánh độ phủ dữ liệu. Cần nhãn kiểm định để đo chất lượng. |

## 3. Lựa chọn giao diện

- [MotionSites](https://motionsites.ai/) gợi ý cách tổ chức thư viện theo hình xem trước. Mỗi tình huống có số, tên, kênh dữ liệu và hình đồ họa riêng. Trang đầu dành chỗ cho bốn ca đối chứng thường dùng.
- [LucianLabs](https://lucianlabs.dev/en/) gợi ý cách tạo phân cấp bằng chữ lớn, nền tối và khoảng trống. Vệt dùng màu cam cho thao tác chính. Thanh kéo chia ảnh gốc và lưới mặt để người xem tự so sánh. Lưới minh họa được ghi nhãn.
- Ảnh tham khảo của đề tài gợi ý bố cục hình và thông tin song song. Hồ sơ của Vệt giữ đoạn đang xem ở cạnh lời giải thích. Tránh hiển thị nhiều phần trăm khi chưa có phép đo hiệu chuẩn.
- Quản trị ưu tiên tốc độ đọc danh sách. Khung bên cho phép đọc nguồn, điều kiện, câu hỏi, phản ví dụ và hành động kế tiếp. Bảy mục điều hướng chia thành biên tập và vận hành. Chỉ thống kê dữ liệu trong tab.

## 4. Thử nghiệm nhận diện cách nói mới

| Thử | Kết quả cần quan sát |
|---|---|
| Chạy ca 14 trên R1 | Nhận ra mục đích khôi phục tài khoản. Cụm “đặt phí giữ lượt” chưa có ánh xạ mới. |
| Duyệt K05 nhưng chưa xuất bản | Không dùng nội dung vừa duyệt trong phiên đang phục vụ. |
| Xuất bản và mở lại cùng hồ sơ | Phiên cũ giữ bản ghim. Khi chọn Kiểm tra mới, phiên mới nhận thêm mã FIRST, đủ điều kiện dùng K05 cùng RECOVER. P1 mẫu hai lần đều 0,62. |
| Nhập “Đừng đặt phí giữ lượt để lấy lại tài khoản.” | Không dùng lời cảnh báo làm yêu cầu trả phí. Đây chỉ là một phép thử phủ định đơn giản. |
| Chỉ nhập “Bạn đặt phí giữ lượt nhé.” | Có thể nhận ra tín hiệu phí. Thiếu mục đích khôi phục nên chưa đủ điều kiện cho K05. |
| Phủ định dữ kiện đã quan sát hoặc thu hồi thẻ | Giữ căn cứ gốc khi có xung đột. Không tiếp tục trích thẻ bị rút. |

Một cụm mới thuộc hành vi đã biết có thể được bổ sung qua từ điển. Một tổ hợp mới của mã đã có cần thẻ và đối chứng mới. Với hành vi chưa biểu diễn được, tạo chủ đề rà soát, thu thập nguồn độc lập rồi bổ sung mã, bộ trích xuất, chính sách và tập thử. Không để Agent tự gán một nhãn chưa kiểm định cho người trong video.

## 5. Nối hệ thống thật theo thứ tự

1. **Backend và quyền**. Xác thực người dùng, tách quyền biên tập và duyệt, giới hạn đọc theo chủ hồ sơ. Ghi phiên, bản ghim và sự kiện có khóa tránh xử lý trùng. Thử hai tài khoản và hai phiên trên cùng video.
2. **Phân tích clip**. Thêm hàng đợi, xử lý media cách ly, trạng thái từng kênh và mốc thật cho lời nói, chữ trong khung hình. Gắn phiên bản mô hình và mã bằng chứng. Không đủ chất lượng thì từ chối chấm kênh đó.
3. **Tri thức**. Bắt đầu bằng nguồn có quyền đã xác minh và nhập tay. Sau đó thêm tác vụ định kỳ theo nguồn, lưu bản sửa, lọc trùng, khử dữ liệu cá nhân, duyệt đối chứng, phát hành nguyên tử và thử thu hồi. Phản hồi chỉ tạo gợi ý điều tra.
4. **Agent và LLMOps**. Tuyến khuyến nghị do chính sách quyết định. Khi đủ điều kiện và người dùng cho phép, chỉ dành tối đa một lượt diễn giải cho một phiên. Hết thời gian thì dùng mẫu. Không gửi toàn bộ video hoặc lịch sử chat cho dịch vụ diễn giải.
5. **Đánh giá**. Cố định P1 và bộ kiểm tra theo thời gian, so từ điển gốc, từ điển cập nhật và từ điển kèm hỏi thêm. Báo cáo tỷ lệ khớp đúng, bỏ sót, cảnh báo nhầm trên lời cảnh báo, số câu hỏi và lượt diễn giải. Đánh giá phát hiện can thiệp bằng tập nhãn âm hình riêng. Chỉ mở rộng sau khi chạy song song, kiểm tra phân quyền và diễn tập quay lui.

## 6. Quy ước mô hình

- Các ký hiệu B1, B2 và B3 tiếp tục chỉ chế độ suy luận. Học sâu M1 và M2 xử lý ảnh và giọng riêng. M3 và M4 so sánh hai phương pháp kết hợp trong B3. M0 chỉ dùng ngoại tuyến.
- [Hướng dẫn thực hành](training/README.md) ghi nguồn checkpoint, các bước cần học và cách đọc kết quả. Tài liệu 06 và 07 mô tả chi tiết thực nghiệm và XAI. Phiên bản này không yêu cầu train riêng bộ phân loại lừa đảo.
- Màn hình Kỹ thuật thể hiện kênh, đoạn và giới hạn của giải thích. Quản trị → Mô hình tách phép tính minh họa, phương án tận dụng, kết quả chạy cục bộ và chuyển gói mẫu. Đổi tri thức hoặc hỏi thêm không thay đổi điểm P1.
- Trường strategy, branches, fusion và xai trong hợp đồng bổ sung thông tin cho ứng dụng thật. Tệp JSON báo cáo fusion ngoại tuyến dùng riêng để kiểm tra số liệu, không ghi đè hồ sơ.

## 7. Từ thiết kế sang bản chạy v4.4

| Câu hỏi khi rà | Nơi kiểm tra | Phạm vi |
|---|---|---|
| Đâu là kết quả do mạng tính? | Kết quả video, mở example/clip.json và ghép probe.mp4 | Có điểm và XAI theo kênh. Không tự thêm nhận định hành vi từ logit. |
| Đâu là dữ kiện bổ sung như FIN-19? | Hội thoại của hồ sơ mẫu hoặc lời nhập trong chế độ riêng | Xác nhận, sửa và gỡ ngữ cảnh. Chưa tự nối lời từ video qua ASR. |
| Mẫu kiểm duyệt như ENG02 có đổi điểm kỹ thuật không? | Duyệt K05, R1 và R2 trên ca 14 | Chỉ thay đổi căn cứ nội dung. Quét nguồn và OneCall là mô phỏng. |
| Đâu là kết quả tự train? | Quản trị → Mô hình → Tự huấn luyện và Kết quả chạy | Nhập hai schema riêng. JSON mẫu là thử phần mềm. Thay bằng kết quả thí nghiệm đã kiểm định khi bảo vệ. |
| Đâu là phụ thuộc còn thiếu? | Tài liệu 03, 06, 09 và 11 | Kiểm quyền, phân tập thật, kiểm định ngoài miền, dịch vụ suy luận, tách quyền và theo dõi sau phát hành. |
