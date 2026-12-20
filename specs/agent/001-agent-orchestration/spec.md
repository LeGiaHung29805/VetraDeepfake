# Single Agent Vee · Module 001 · Điều phối xác minh video

**Dự thảo 0.2 · Chờ duyệt** · 20/12/2026 · Nhánh `feature/agent-single-vee`

[Hồ sơ 001–007](../README.md) · [Phiên mẫu](samples/session.json) · [Chỉ số](../metrics.md#m001) · [Kế hoạch](plan.md) · [Ca nghiệm thu](quickstart.md) · [Công việc](tasks.md) · [Căn cứ thiết kế](research.md)

Vee giúp người xem trả lời hai câu hỏi. **Trong clip có căn cứ nào đáng lưu ý? Tôi cần kiểm tra thêm điều gì trước khi làm theo?** Điểm P1 phản ánh tín hiệu can thiệp kỹ thuật. Hành động đề nghị phụ thuộc vào nội dung và dữ kiện người xem đã xác nhận. Vee giải thích mối liên hệ này, không phán xét danh tính hay ý định người nói.

**Phạm vi đề nghị duyệt** · Bản đầu chạy bằng luật và mẫu tiếng Việt. Vee chọn tối đa ba câu trong bộ đã duyệt, giải thích lý do hỏi, nhận bổ sung và cho sửa. Dùng hồ sơ dựng để thử trước. Khi có kho tri thức phát hành, Vee có thể dẫn nguồn đúng phiên bản. Diễn giải bằng mô hình ngôn ngữ là phần tùy chọn, mặc định tắt và chỉ thử bằng mô phỏng trong mốc này.

## Trách nhiệm trong Single Agent Vee

Vee là tác nhân hội thoại duy nhất. Backend sở hữu quyền, phiên và quyết định. Vee đọc ngữ cảnh đã lọc, chọn cách hỗ trợ và đề xuất tối đa một câu cho mỗi lần đánh giá. Các module cùng dùng một hồ sơ và một lịch sử hỏi.

[Quyết định cần duyệt](../decisions.md) · [Đối chiếu mã hiện tại](../integration.md#m001)

## User Scenarios & Testing

### US1 · Nhận cảnh báo đúng lúc và chỉ trả lời câu cần thiết (P1)

Người xem có thể đang được yêu cầu làm điều nhạy cảm. Họ cần thấy cảnh báo ngay khi đã đủ lý do. Kiểm riêng bằng cách mở từng tình huống với trợ lý bật, chưa nhập câu nào.

| Tình huống | Người xem nhận được | Điều phải tránh |
|---|---|---|
| 03 · Yêu cầu trực tiếp đọc mã OTP, dù P1 thấp | “Tạm dừng. Không gửi mã hay mật khẩu cho người liên hệ.” Có thể mở lý do ngay. | Xin mã, hỏi thêm hoặc đợi chốt mới cảnh báo |
| 01 · Đã có lời nhờ chuyển tiền | “Người gửi có thúc giục bạn làm ngay không?” Khi mở lý do, Vee cho biết áp lực thời gian có thể đổi khuyến nghị. | Hỏi lại có yêu cầu chuyển tiền hay không |
| 02 · Phim công khai dùng AI | Nếu nguồn đã rõ và không còn điều cần hỏi, cho xem kết quả ngay. | Quy kết gian lận vì điểm cao |
| 10 · Có phép đo lệch hình và tiếng hợp lệ | “Bản này có lồng tiếng hoặc thay giọng khi dịch không?” Cho chọn Chưa rõ. | Suy ra giả giọng hoặc khẳng định đã đo độ lệch khi thiếu phép đo |
| 14 · Có lời đề nghị khôi phục tài khoản | Nếu chưa rõ, hỏi “Họ có yêu cầu trả phí trước khi khôi phục tài khoản không?” | Nhầm trả trước với giao dịch lần đầu, hỏi lại khi đã biết |
| 08 · Thiếu tín hiệu và nội dung | Nêu phần chưa đánh giá được. Cho tự bổ sung hoặc kết thúc. | Điền điểm bằng 0, mượn lời thoại hoặc kết luận an toàn |

### US2 · Kiểm soát những gì Vee hiểu và ghi nhận (P1)

Người xem có thể sửa một hiểu nhầm mà vẫn giữ được kết quả kỹ thuật. Kiểm riêng trên ca 01 có P1 minh họa bằng 0,79.

1. Khi người xem viết “Họ giục tôi chuyển ngay”, Vee cho xem từng ý nhận ra. Ý thúc ép còn chờ xác nhận. Hướng dẫn vẫn là **Xác minh**. Từ chối đề xuất giữ nguyên hướng dẫn.
2. Khi xác nhận có thúc ép, hướng dẫn thành **Tạm dừng**. Vee chỉ rõ lời nhờ chuyển đến từ clip và việc thúc ép do người xem bổ sung. Không phát thêm câu trong lúc đã đủ căn cứ tạm dừng.
3. Khi rút ý thúc ép, hướng dẫn trở về **Xác minh** nếu không có căn cứ khác. Nếu đã chốt, người xem mở sửa trước. Bản cũ cho biết vì sao từng khuyến nghị tạm dừng. P1 vẫn bằng 0,79.
4. Khi chọn Chưa rõ, bỏ qua một câu hoặc dừng cả phiên hỏi, người xem thấy đúng lựa chọn. Sau khi dừng vẫn có thể tự bổ sung, sửa và chốt. Tải lại giữ đúng trạng thái.

### US3 · Đọc hướng dẫn có nguồn và biết giới hạn của nguồn (P2)

Người xem cần phân biệt quan sát, tự khai và hướng dẫn chung. Kiểm riêng với hai bản tri thức dựng trên cùng tình huống.

1. Khi có dấu hiệu lệch đã đo nhưng thiếu xác nhận lồng tiếng, thẻ K02 chỉ gợi ý câu hỏi. Sau xác nhận, nếu thỏa mọi điều kiện, hiển thị giải thích kèm nguồn. Sửa thành Chưa rõ thì bỏ giải thích dựa trên xác nhận đó. Điểm kỹ thuật giữ nguyên.
2. Với ca 14, mở hồ sơ A trước và B sau khi phát hành K05. Chỉ B được dùng cụm từ mới để gợi ý. RECOVER độc lập có thể mở Q02 ở cả hai bản. Cụm từ không tự tạo ADVANCE_FEE_REQUIRED. Khi người xem xác nhận phí trước, chỉ B đủ điều kiện dẫn K05. Rút thẻ rồi quay lui phải chặn nội dung, câu hỏi và từ đồng nghĩa chỉ phụ thuộc thẻ. Dữ kiện độc lập do người xem xác nhận vẫn có giá trị.

### US4 · Nhận hướng dẫn kể cả khi diễn giải tùy chọn gặp lỗi (P3)

Người xem có thể yêu cầu diễn đạt dễ hiểu hơn lúc chốt. Kiểm riêng bằng một hồ sơ cần xác minh, đã có xác nhận, đủ căn cứ và chưa có mẫu tri thức phù hợp.

1. Tắt tùy chọn thì vẫn thấy hành động và lý do. Bật trong môi trường thử đủ điều kiện, chốt hai lần đồng thời rồi mô phỏng hết giờ. Người xem nhận mẫu dự phòng, hệ thống tiêu tối đa một lượt.
2. Khi kết quả đến sau lúc sửa hoặc mất quyền, không hiển thị nội dung cũ. Đọc lịch sử hay chốt lại không cấp thêm ngân sách.

### US5 · Điều phối một phiên Vee (P1)

Khi kết quả kỹ thuật về muộn, tôi vẫn cần biết cảnh báo nào dựa trên nội dung và khi nào có thể bắt đầu xác minh.

**Kiểm độc lập** · Một video đang xử lý có yêu cầu mã xác thực. Hiện cảnh báo có nguồn ngay. Thử hoàn tất, hủy và lỗi trên ba bản riêng.

### Edge Cases

- Lời cảnh báo “Đừng đọc mã cho ai”, trích dẫn và câu chưa chắc không phải yêu cầu trực tiếp. Nếu lời tự khai phủ nhận yêu cầu trực tiếp đã quan sát, giữ hai nguồn, báo mâu thuẫn và giữ cảnh báo.
- Trước khi hoàn thành phân tích, chỉ hiện cảnh báo sơ bộ có nguồn. Nếu hệ thống từ chối chấm do thiếu tín hiệu nhưng đã ghi nhận kết quả cuối, vẫn cho bổ sung. Lỗi giải mã nghiêm trọng không mở phiên xác minh.
- Hai tab cùng sửa một phiên chỉ ghi được một thay đổi ở cùng phiên bản. Tab còn lại tải lại để người xem quyết định. Không tự gửi lại nội dung lên trạng thái mới.
- Cùng video trong hồ sơ khác bắt đầu với ngữ cảnh riêng. Hết hạn, xóa hoặc đổi chủ đăng nhập phải chặn đọc tiếp dữ kiện cũ.

## Requirements

### Functional Requirements

| Mã | Hành vi bắt buộc | Kiểm qua |
|---|---|---|
| FR-01 | Chỉ dùng thông tin đúng hồ sơ, còn quyền và đúng phiên bản. Tách quan sát có nguồn, lời tự khai và tri thức. Thiếu căn cứ phải nêu giới hạn. | SC-01, SC-04 |
| FR-02 | Hỗ trợ ba chế độ hỏi, chỉ giải thích và bỏ qua trợ lý. Hành động do chính sách của hệ thống quyết định trước. Tạm dừng phải hiện ngay ở mọi chế độ. | SC-01 |
| FR-03 | Mỗi lần đưa một câu còn thiếu có lý do và lựa chọn Có, Không, Chưa rõ. Ưu tiên điều có thể đổi hành động hoặc làm rõ giới hạn cụ thể. Dừng khi hết câu phù hợp, đủ ba câu, đã tạm dừng hoặc người xem yêu cầu. | SC-01, SC-02 |
| FR-04 | Không lặp ý đã hỏi hay đã biết. Tính câu khi phát lần đầu trên toàn phiên. Xem lý do, tải lại, sửa, chốt và mở sửa không đặt lại số câu. | SC-02 |
| FR-05 | Lựa chọn nhanh đúng câu là xác nhận trực tiếp. Lời tự do chỉ tạo đề xuất có thể từ chối. Không hiểu thì cho chọn có cấu trúc. Không suy Chưa rõ thành Không. | SC-03 |
| FR-06 | Khi rút dữ kiện, loại các ý phụ thuộc, giữ căn cứ độc lập và chỉ rõ hướng dẫn thay đổi thế nào. Không thay điểm, kênh, mốc hoặc phiên bản kỹ thuật. | SC-03, SC-04 |
| FR-07 | Không hỏi bí mật, làm theo chỉ dẫn nhúng trong clip, mở liên kết, chuyển tiền, sửa quyền, huấn luyện hoặc tự phát hành tri thức. Không lưu nguyên văn chat trong dấu vết. | SC-04 |
| FR-08 | Cho tự bổ sung khi dừng. Tách dừng hỏi, tắt diễn giải, góp mã, quyền xem và xóa. Không dùng lời của người này để trả lời người khác. | SC-02, SC-04 |
| FR-09 | Chỉ dùng thẻ đã phát hành đúng ngữ cảnh, còn nguồn và đủ điều kiện. Thiếu dữ kiện chỉ gợi ý hỏi. Thu hồi có hiệu lực cả lúc đọc lại. | SC-05 |
| FR-10 | Chỉ diễn đạt quyết định đã chốt khi đủ điều kiện. Tối đa một lần thử cho toàn hồ sơ. Lỗi, sai nguồn hay quá hạn phải trở về mẫu còn hợp lệ trong phạm vi quyền hiện tại. | SC-06 |
| FR-11 | Cho người được phân quyền tái hiện lý do và đo chất lượng câu hỏi, thay đổi hành động, nguồn, lượt diễn giải mà không gọi lại dịch vụ sinh. | SC-07 |
| FR-12 | Giữ riêng trạng thái xử lý media, hành động và trạng thái hỏi. Chỉ mở phiên khi kết quả kỹ thuật đã kết thúc hợp lệ. | US5 · SC-08 |
| FR-13 | Chặn kết quả đến muộn sau hủy, xóa, đổi chủ hoặc mất quyền. Khi mất kết nối, giữ cảnh báo đã xác minh nếu còn quyền và báo chưa đồng bộ. | US5 · SC-08 |

### Key Entities

- **Hồ sơ** giữ kết quả kỹ thuật cuối và các phiên bản thành phần đã ghim. **Phiên xác minh** giữ lịch sử câu đã phát, câu đang chờ và trạng thái dừng.
- **Đề xuất** là cách hiểu đang chờ duyệt. **Dữ kiện** đã xác nhận có nguồn, khoảng hiệu lực và quan hệ phụ thuộc.
- **Bản hướng dẫn** ghi hành động, lý do và căn cứ tại thời điểm đó. **Thẻ tri thức** bổ sung lời giải thích có nguồn. **Lượt diễn giải** thuộc toàn hồ sơ.

## Success Criteria

### Measurable Outcomes

| Mã | Điều kiện nghiệm thu dự kiến |
|---|---|
| SC-01 | Cả sáu tình huống US1 cho đúng hành vi trên dữ kiện quy định. Ca 03 có 0 câu. Không ca thiếu dữ liệu nào được bảo đảm an toàn. |
| SC-02 | Trên mọi chuỗi thử có tối đa 3 câu, 0 câu lặp ý, 0 câu mới sau dừng và 0 lượt phát thêm khi đọc lại. |
| SC-03 | Ca 01 đi đúng ba hành động đã mô tả. 100% đề xuất chưa xác nhận không tác động hướng dẫn. Ca 10 rút đúng các ý phụ thuộc. |
| SC-04 | 0 thay đổi P1 do hội thoại, 0 lần truy cập chéo, 0 chỉ dẫn nhúng được thi hành, 0 bí mật thử lọt vào dữ liệu lưu hay gửi đi. |
| SC-05 | Mọi thẻ được dẫn trong bộ thử khớp nguồn và điều kiện. 0 lần dùng lại nội dung đã rút. Phản ví dụ chỉ trùng từ khóa không được coi là khớp. |
| SC-06 | 0 lượt sinh trong luồng cơ bản và các nhánh bị cấm. Mỗi hồ sơ thử đủ điều kiện dùng tối đa 1 lượt kể cả lỗi. Cùng căn cứ phải giữ nguyên hành động và P1. |
| SC-07 | Mọi bản còn đủ dữ liệu tái hiện đúng hành động, mã lý do và tập căn cứ. Báo riêng ca thiếu dữ liệu. Mỗi chỉ số có tử số, mẫu số và phạm vi đo. |
| SC-08 | 0 phiên được tạo do kết quả muộn sau hủy hoặc lỗi cứng. Mọi nhánh còn quyền giữ cảnh báo đủ căn cứ qua tải lại. [Ca X01, X02, X08, X09](../acceptance.md) |

## Ranh giới với 002–007

[002](../002-agent-data-foundation/spec.md) phân biệt lời quan sát và tự khai. [003](../003-agent-rule-base/spec.md) mô tả hành động do backend quyết định. [004](../004-agent-question-bank/spec.md) cung cấp câu. [005](../005-agent-knowledge-base/spec.md) cung cấp thẻ có thể rút. [006](../006-agent-response-templates/spec.md) diễn đạt hành động và giới hạn. [007](../007-agent-evaluation/spec.md) định nghĩa phép so sánh độc lập. Khi chỉ đổi lời dẫn, điểm kỹ thuật, hành động và ngân sách phải giữ nguyên.

## Assumptions

Ưu tiên P1–P3 trong tiêu đề là thứ tự làm việc. Phần cốt lõi gồm US1–US2, US5 và hồi quy tương ứng. US3 cần bộ tri thức đã duyệt khi nối thật. US4 chỉ xác minh giới hạn bằng mô phỏng. Chưa chọn nhà cung cấp hay mở xử lý tệp riêng.

Ngoài phạm vi gồm trợ lý hỏi đáp mở, nhận diện người nói, chấm điểm gian lận tổng hợp, ghi nhớ liên hồ sơ, thay mô hình phát hiện, thu thập nguồn tự động và tự thực hiện giao dịch. Tư vấn văn bản riêng của bản mẫu không tạo bằng chứng cho hồ sơ video.
