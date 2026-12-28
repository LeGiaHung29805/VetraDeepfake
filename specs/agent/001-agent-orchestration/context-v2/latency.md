# Vee · Độ trễ và độ tin cậy của câu trả lời

**29/12/2026 · Phạm vi thử tại máy, DEV_ONLY.** Tiếp nối [OR-T4](../tasks.md), [G4](contracts/rag-gemini.md) và [M11](../../008-vee-monitoring/quickstart.md). Yêu cầu mới cho phép dùng credit riêng cho đợt này. Giữ nguyên hạn mức, trạng thái và điều kiện của các đợt cũ. Không mở tính năng sinh trong hồ sơ, không gửi lượt cũ hoặc dùng mô hình để thay luật.

## Mốc đối chiếu

[Lauren Tan tại AI Engineer CODE](https://ai.engineer/code/2026/talks/lauren-tan) được giới thiệu là Principal Engineer. Bà trình bày cách nâng độ tin cậy của agent lập trình bằng thiết kế API, kiểm tra tự động và xác minh khi chạy. [gstack](https://github.com/garrytan/gstack) của [Garry Tan, CEO của Y Combinator](https://www.ycombinator.com/people), đưa việc kiểm sản phẩm và lưu kết quả vào quy trình review. Áp dụng có chọn lọc cho Vee, một hệ thống hướng dẫn có luồng xác định. Đánh giá kết quả cuối và độ ổn định nhiều lần theo [hướng dẫn đánh giá agent của Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents). Đây là tiêu chí nội bộ.

| Rủi ro | Đã có | Phần cần chứng minh |
|---|---|---|
| Quyết định sai do mô hình | P1 độc lập, Rule, PAUSE trước tra kho, xác nhận tay, M2 | Thử sai nguồn, hết hạn và đổi dữ kiện trong lúc chờ. Không hiển thị câu muộn, không cho gọi bù. |
| Hợp đồng đúng nhưng câu trả lời thiếu ý | Kiểm nghĩa, mã nguồn, quyền và thời điểm | Đo cả câu một nguồn và hai nguồn. So căn cứ cần với câu thực trả, chặn câu đúng định dạng mà sai việc. |
| Số trung bình che lỗi đuôi | Trace từng hồ sơ và kiểm hồi quy | Tách mạng, kiểm câu, tổng đến khi sẵn sàng trả, tỷ lệ lỗi và P95 từng vòng. Giữ lần vượt. |
| Người dùng chưa được kiểm chứng | Ca thử phần mềm, 24 tình huống ở ba tầng, CI | Chưa đủ C4 qua HTTP/UI, 007 hai người chấm kín, thẩm định nguồn và tính hữu ích. Đây là điều kiện trước thí điểm. |

## LT1 · PAUSE

Mở phiên vẫn khóa hàng theo chủ và tổ chức, kiểm cổng phục hồi, giao thức cũ, schema, idempotency và hạn hồ sơ. Gộp kiểm tra độc lập sau khi đã có khóa. Dùng lại căn cứ OTP đã chiếu trong đúng lần mở dưới khóa. Không lưu bản chiếu vào dữ kiện tự khai. Lần đọc hoặc lệnh sau phải kiểm lại. Không đợi thẻ, lưu trace hay tính Shadow trước khi trả PAUSE. Không giữ cache quyền, bật hoặc tắt ghi nhận phải cho cùng kết quả.

Giữ cả bốn phép 00, 01, 10, 11. 10/11 là hai đích chính, bật/tắt ghi nhận trên cùng Shadow với kết nối mới hoặc pool. 00/01 giữ ghi nhận để đối chiếu Shadow. Ba vòng tuần tự đảo thứ tự, 5 cặp làm nóng rồi 160 cặp đo, so hạng 152 mỗi nhánh. Từng lần tăng tối đa 10%. Để đối chiếu với 18 phép trước, chạy thêm ba vòng chỉ gồm 11/10, 10/11, 11/10 trên cùng mã sau ba vòng đủ bốn cấu hình. Không loại kết quả của vòng chính. Đối chiếu tại chính phản hồi ở hạng P95 và trung vị chênh theo cặp. Phép có gắn bộ đếm riêng không tính vào cổng. Khi trượt lưu nguyên kết quả, tách lỗi kết nối, SQL và phần còn lại. Không đổi pool của nhánh so, thời điểm kết thúc hoặc giới hạn.

### LT1b · Đăng ký ghi sau khi trả PAUSE

Bản A trượt ở vòng bổ sung thứ hai của 11. Giữ đủ 18 phép A. Bản B bỏ tạo mã lô và đăng ký tác vụ ghi nhận khỏi đường trả PAUSE đầu tiên. Đo tại đúng mốc cũ. Chỉ phát PAUSE_SENT khi gửi thành công phần thân cuối của phản hồi 2xx. Khi mất kết nối, lỗi kiểm đầu ra hoặc lỗi cấp mã, không thay đổi quyết định, không ghi nhận nhầm. Kiểm thứ tự luật, PAUSE_SENT, Shadow và số lần ghi. Giữ cơ chế ghi nền sẵn có. Tái kiểm ba vòng chính, ba vòng bổ sung như A, đo riêng chi phí thu thập trên pool. Không thay điều kiện đạt nếu bản B còn trượt.

## LT2 · Sinh thật và từ chối an toàn

- Đầu vào mới có kiểm soát trên kho bài tập hư cấu. Chỉ dùng nguồn có quyền `generate`. Khóa đợt, phiên bản, hash nội dung từng yêu cầu, hạn, model và trần. Một yêu cầu tối đa một lần phát. Ghi nhận trước khi phát, dừng khi lỗi quyền, giá, phiên bản hoặc hết hạn mức. Không gửi khóa, tên người, hồ sơ, ảnh, ghi âm, câu nháp, nhãn hoặc nội dung 005. Không mở lại các sổ cũ. CI chỉ kiểm cục bộ.
- Ngân sách đợt mới tối đa 0,50 USD ước tính, tối đa 120 lần sinh đơn lẻ, một nhà cung cấp, không retry, không gọi song song. Kiểm metadata trước khi gửi. Dùng mức tiêu chuẩn [Flash-Lite 3.5](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite#pricing) và [Flash 3.6](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash#pricing) tới hết 31/12/2026 UTC. Tách giá quy đổi, chi phí thiếu và hóa đơn.
- Dùng `generateContent`. Đối chứng G4a trả nguyên câu tiếng Việt kèm mã. Thử schema gọn, giới hạn đầu ra và dùng lại TLS. Thử chọn mã rồi dựng câu tại máy nếu cần, giữ số riêng. Đo câu hoàn chỉnh qua kiểm nguồn. Không tính token đầu, mẫu cục bộ, phản hồi giả, lỗi hay câu đến muộn là đạt. Không đánh đồng chất lượng sinh với chất lượng truy hồi. Nguồn của phép thử được chọn trước.
- Đo thời gian từ nhận gói đã có nguồn đến xong kiểm nội dung trên máy chủ, gồm cả mạng, mỗi lượt bắt đầu bằng đồng hồ đơn điệu. Kết quả hợp lệ phải có đúng câu, đúng refs, đúng tập nguồn, còn quyền, cùng trạng thái và dưới 3.000 ms. Khi không đủ điều kiện giữ V2, kiểm lại ở biên trả. Tách lỗi nhà cung cấp, timeout, dữ liệu sai, sai căn cứ và thay đổi quyền. So tổng số hợp lệ kịp / số đã phát, P50/P95 theo hạng làm tròn lên, số token và giá. Thiếu phản hồi là mẫu bị kiểm duyệt về thời gian, không gán là đáp án kịp.
- Dùng lượt thăm dò riêng để chọn cách chạy. Khóa ít nhất ba vòng mới trước khi chấm xác nhận. Mục tiêu từng vòng P95 hoàn tất dưới 3 giây, ít nhất 95% đúng kịp và không lộ câu bị loại. Báo riêng tỷ lệ nhóm cùng chủ đề qua tất cả các vòng. Dừng phép thử khi không đảm bảo điều kiện. Phần thử này chưa đo từ upload đến hiển thị trên thiết bị thật.

### LT2b · Thiếu thẻ và đủ căn cứ

Sau khi chốt G4a, kiểm riêng G4b với Flash-Lite và cùng hạn, theo [FLEX_V1](../../006-agent-response-templates/generation-contract.md). Trước khi gửi phải có đúng 84 biên nhận vừa khóa, 24 tổ hợp mới không trùng bốn tổ hợp G4b trước đây, không vượt trần tổng của LT2. Dùng ba nhóm tám ca tổng hợp, mỗi ca có 2–3 ý bắt buộc, một quan sát và ít nhất một xác nhận. Xem đây là dữ kiện sau MISS, không chấm tra kho, kích hoạt hay độ đúng của Rule. Tách ba lần thử, công bố cả lỗi. Ở n = 8 P95 là giá trị lớn nhất và cần đủ 8/8 mỗi lần để đạt.

Chỉ gửi cách diễn đạt tiếng Việt tự soạn theo ngữ pháp đóng và bí danh từng ý. Đối chiếu nguồn theo từng câu, dấu câu, chủ thể, khả năng dùng từng dữ kiện, yêu cầu giữ nguyên mọi ý và giới hạn 8.192 byte. Bắt buộc quay về V2 khi có PAUSE, thẻ đã có, quyền hoặc dữ kiện đổi. Không thay adapter cục bộ trong hồ sơ.

## LT3 · Bằng chứng

Phải có kiểm thử tự động cho từ chối, lấy sai ý hoặc nguồn, trùng lượt, quyền và hạn. Lưu mã lỗi, số đo, mã dự đoán và hash, không ghi nội dung trả về thô. Báo riêng lượt thăm dò, vòng xác nhận, M11 và CI. Trả về V2 cục bộ nếu thiếu kiểm chứng. Không đổi P1, Rule, quyền phát hành, EXPLAIN thật hoặc hành vi phiên cũ.

## Điều kiện còn thiếu trước khi dùng với người xem

| Ưu tiên | Tình huống và cách kiểm | Điều kiện để chuyển mốc |
|---|---|---|
| P0 · Đường trả | [C4](../review-24.md) cần Q16 còn khả năng thay đổi thẻ. Dựng điều kiện hợp lệ bằng bản kho đã duyệt. Thử cả mất căn cứ, PAUSE trong lúc đợi, rút quyền và trả muộn. | Trace từ upload tới chốt, giao diện và lần đọc lại khớp nhau. Mỗi lần giữ chỗ phát tối đa một yêu cầu, không giữ câu bị loại. Khi thiếu điều kiện, báo BLOCKED, không mở Q16 bằng cờ thử. |
| P0 · Chất lượng | Theo [007](../../007-agent-evaluation/independent.md) khóa tập kín theo họ tình huống và nguồn. Cách ly tác giả, hai người chấm riêng và phân xử. Hoán vị thứ tự V2 và Gemini khi chấm. Đưa mọi lượt về V2 vào mẫu số. | Đạt các ngưỡng đã duyệt của 007 và D09. Đo ích lợi, đủ ý, đúng người, đúng thời điểm và trích dẫn. Lưu riêng lỗi nghiêm trọng, không suy rộng từ DEV_ONLY, không đưa mẫu LT2 vào tập kín. |
| P0 · Quyền và phiên bản | Kiểm quyền gửi, hiển thị, thời hạn và bản kho trước khi chọn nguồn, trước phát và trước giao. Trộn thẻ có câu gần đúng nhưng khác giai đoạn. Thử không có đáp án và câu nối tiếp sau sửa hoặc rút. | Không lọt thẻ cấm, không dùng dữ kiện đã rút. Phân biệt thiếu dữ kiện, MISS, REVOKED và lỗi. Ghi riêng độ phủ truy hồi và lỗi sinh. Chỉ giữ bước truy hồi nào cải thiện trên cùng tập khó. |
| P1 · Độ trễ toàn luồng | Đo cùng mã lượt từ quyết định hỏi đến nhận và hiển thị, tách đợi, truy hồi, mạng, kiểm câu và kết xuất. Đo cả mạng chậm, kết nối nguội, trạng thái thay đổi giữa chừng, thiết bị nhỏ và hỗ trợ đọc. | Đối chiếu ngưỡng của 001/006, giới hạn tuyệt đối theo từng lượt, báo P95 từng vòng. Khi không kịp, giao bản cục bộ và bảo toàn PAUSE cùng quyền xác nhận. Không dùng thời gian của fallback làm thời gian sinh. |
| P1 · Độc lập | Người khác kiểm diff, thay đổi bộ kiểm, SHA và bằng chứng D10. Kiểm lại 008 ở cửa sổ tải riêng khi thay pooling, giao thức hoặc cách ghi trace. | Tách CI, chất lượng hội thoại, hiệu năng và duyệt phát hành. Không mở mặc định nhà cung cấp, sửa luật hoặc tách Supervisor trong đợt này. |
