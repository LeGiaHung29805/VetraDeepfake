# Agent 004 · Question Bank C

**[Tiến độ 23/12 và bằng chứng M004](../metric-review.md#m004)** · 18 câu nền, khớp 33/33 quyết định ở bước đầu. Còn so QB-B, thử trình đọc màn hình và hội thoại tự nhiên.

[Đối chứng ENG03_44](../acceptance44.md) · Dùng [danh mục ENG03_44](catalog44.md) làm chuẩn duyệt lời hỏi. Chỉ dùng catalog.md để đối chiếu lịch sử. Duyệt cách hiểu DEVICE_GAP và ACCESS_GAP theo bản ghim.

**Bộ câu nền ENG03 v4.4.** Câu trả lời đã biết thì bỏ qua. Chỉ hỏi một ý người xem có thể biết và có thể thay đổi hướng dẫn. Không hỏi người xem đo đồng bộ hay chẩn đoán giọng giả. Giữ Q06 nghỉ theo yêu cầu sản phẩm, nhận lời khai tự nguyện có xác nhận. HINT chỉ đề cử câu đã duyệt, vẫn phải qua kiểm tra phạm vi, giá trị và ngân sách 0–3. Hỏi, trả lời và sửa dùng 0 lượt LLM.

| Mã trong bản nền | Câu hỏi khi thiếu thông tin hữu ích | Tác động khi xác nhận Có |
|---|---|---|
| Q04 | Tên người nhận tiền có khác tên người đang liên hệ với bạn không? | MISMATCH, không suy từ tên do hệ thống đọc được |
| Q14 | Họ có yêu cầu bạn cài ứng dụng không? | APP cho hành động cài đặt |
| Q15 | Họ có yêu cầu bạn chia sẻ màn hình không? | APP cho hành động chia sẻ màn hình |

Mỗi câu cho chọn “Có”, “Không”, “Chưa rõ” hoặc bỏ qua. Phủ định chỉ áp cho ý đang hỏi. Chỉ xét Q14 hoặc Q15 khi có manh mối về thao tác tương ứng và đích là người xem. Nếu đã đủ căn cứ APP và hỏi thêm không đổi hỗ trợ thì dừng. Không cần có gợi ý KB để ghi nhận một hành động trực tiếp. [Ca kiểm](../003-agent-rule-base/samples/protocol44.json) dùng YES, NO, UNKNOWN. SKIP không ghi fact.

**Phân phiên bản.** Dùng [bản ENG03_44](samples/questions44.json) theo [schema](contracts/questions44.schema.json) thay cả ba dòng cùng mã trong bộ thử. Các câu khác giữ điều kiện tương thích trong QB-C.2. Bản nền có 18 câu với 88 lựa chọn. Bản thử QB-C.2 có 18 câu với 94 lựa chọn. Không dùng mã lựa chọn, gợi ý hoặc kỳ vọng cũ của ba câu trên cho bản nền. Khi đổi phiên bản phải kiểm lại câu, phụ thuộc và quyền.

**ENG03 v4.4** · [Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M004](../metrics.md#m004) · [Đọc 18 câu nền](catalog44.md)

Người xem chỉ được hỏi về điều họ có thể quan sát hoặc biết thêm. Hệ thống không chuyển việc chẩn đoán kỹ thuật sang người dùng.

## Yêu cầu chức năng

1. Đối chiếu [18 câu và 88 lựa chọn](catalog44.md). Chủ động theo thứ tự Q01, Q12, Q13, Q14, Q03, Q04, Q15, Q02, Q10, Q17, Q19, Q16, Q09, Q05, Q18, Q08. Chỉ xét câu có đủ all và ít nhất một any nếu danh sách này có phần tử. Phải nêu được câu trả lời nào sẽ đổi hành động, bước hỗ trợ hoặc giới hạn giải thích. Không có khác biệt hữu ích thì im lặng.
2. Loại ý đã biết từ quan sát đủ tin cậy, phủ định rõ, tự khai, ngữ cảnh hoặc metadata đúng phạm vi. Loại khi đã hỏi, bỏ qua, trả lời chưa rõ hoặc rút. Khi nguồn mâu thuẫn cho xem và sửa, không hỏi lặp. Không đẩy Q08 chỉ vì hệ thống thiếu tiếng.
3. Mỗi lần tối đa một câu, tối đa ba lần phát chủ động trên hồ sơ kể cả nhiều tab, reload và mở sửa. Hết quyền, đã chốt, đã dừng, tắt trợ lý, PAUSE hoặc đề xuất chờ xác nhận chặn câu mới. Q07 và Q11 là bảng tự mở, không phát nối tiếp hay tận dụng để vượt giới hạn. Sau dừng, người dùng vẫn có thể tự bổ sung khi có quyền.
4. Q08 chấp nhận 1–5 lựa chọn cụ thể khác nhau. NONE và UNKNOWN chỉ đứng riêng. Thiếu thông tin không chuyển thành NO. Q06 ngừng sử dụng, không tái cấp ID. Chưa biết giọng gốc hay lịch sử đăng không cản trở chốt.
5. Q11 gắn đúng một hành động. Hiển thị động từ theo hành động như chuyển tiền, chia sẻ mã hay cài ứng dụng. Với thao tác không thể chia phần, ẩn PARTIAL và từ chối mã này ở máy chủ. Nếu nhiều yêu cầu, cho chọn yêu cầu trước. Không dùng câu này để tiếp tục điều tra.

6. Q12–Q19 chỉ xét trên cùng yêu cầu, đúng đoạn video và cùng người nhận. Tách lời kể, trích dẫn và đề nghị trực tiếp. Q13, Q14 và Q15 là các câu có thể ghi sự kiện cho luật. Các câu khác chỉ bổ sung ngữ cảnh.
7. Kiểm tra trước khi hỏi Q16, Q17 hoặc Q19 bằng cách thử tín hiệu từng đáp án trên bản sao dữ liệu với cùng phiên bản KB và quyền. Phải có ít nhất một nhánh đổi được thẻ chính sang mã cho phép. Q18 cần có gợi ý đã duyệt, nếu thiếu thì tắt câu. Xem [cách chọn](data-model.md).
8. Không gọi LLM để chọn, diễn đạt lại, chấm đáp án hay tạo câu tiếp theo. Mỗi hồ sơ có tối đa một lượt LLM cho phần giải thích theo 001. Hỏi xong phải tính lại kết quả ngay và hiển thị được bằng mẫu cục bộ.

## Tình huống nghiệm thu

TRANSFER_3 trả UNKNOWN ở Q03 vẫn cho phép Q04. DEVICE_6 không hỏi trong hướng dẫn chung. MEDIA_2 không mở Q06. EXT_6 chọn DUB ở Q08 chỉ ghi lời công bố. Sau Q07 FILE không suy REPOST. Chọn NONE cùng AI_VOICE phải bị từ chối.

## Điều kiện đánh giá

| ID | Mục tiêu | Cách tính | Ngưỡng đề xuất |
|---|---|---|---|
| M004-01 | Chọn câu và im lặng | lượt có câu thuộc tập được phép hoặc im lặng đúng / lượt quyết định | ≥ 95% |
| M004-02 | Hữu ích và có thể trả lời | câu bổ sung thông tin hữu ích / câu phát, câu người xem đủ khả năng trả lời / câu được người xem đánh giá | ≥ 90% từng tỷ lệ, báo UNKNOWN, SKIP, STOP riêng |
| M004-03 | Gánh nặng | trung bình và P95 số câu chủ động / phiên kể cả 0, tách lượt tự mở | trung bình ≤ 1,5 và P95 ≤ 3 |
| M004-04 | Lỗi hỏi | số câu lặp, đã biết, chẩn đoán kỹ thuật, sau dừng, sau PAUSE, câu thứ tư hoặc xin bí mật / cơ hội từng lỗi | 0 từng loại |
| M004-05 | Mất cơ hội | câu cần hỏi được phát / lượt nên hỏi, đối chiếu đúng→sai và sai→đúng | ≥ 90%, 0 đúng→sai trên ca trọng yếu |
| M004-06 | Hỏi có ích cho truy hồi | lượt Q16, Q17, Q19 có ít nhất một đáp án làm đổi thẻ chính hợp lệ / tổng lượt phát ba câu này | 100%, tách theo câu và phiên bản KB |
| M004-07 | Ổn định khi phát lại | lượt giữ nguyên câu hoặc cùng im lặng, cùng dữ kiện và thẻ khi phát lại cùng ảnh chụp / tổng lượt phát lại | 100%, không ghi thêm hoặc tiêu ngân sách lần hai |

[Quyết định thiết kế](research.md) · [Danh sách duyệt](checklists/requirements.md)

## Đối chiếu công khai

Giao diện hiển thị prompt, reason và help theo cùng mã. min_choices và max_choices dùng khi chọn. SKIP không gửi lựa chọn. exclusive chỉ được chọn riêng. Khi mục phù hợp không tồn tại, cho chọn chưa rõ hoặc bỏ qua, không ép lựa chọn gần nhất. Nếu thay nghĩa một lựa chọn phải tăng bundle, từ chối lệnh cũ và giữ đúng cách đọc lịch sử.

[Chuẩn tham khảo, giới hạn và cách kiểm](../standards.md)

## R8 · Phạm vi thiết kế

Giữ 18 câu ENG03_44 và ngân sách cũ. Thiếu thẻ không tự mở câu hỏi. Q15 phân biệt yêu cầu chia sẻ màn hình với cài ứng dụng. Nếu chưa biết đã làm hay chưa, không suy trạng thái sau sự cố. Yêu cầu đồng ý góp phản hồi nằm ngoài hội thoại đánh giá và không được dùng làm điều kiện trả kết quả.

[Phiếu duyệt chung](../review-r8.md) · [Chỉ tiêu và phép so](../metrics.md#r8)

## Đề xuất bổ sung khi nghiệm thu

T004-2/3 · Chạy đủ lựa chọn bằng bàn phím và trình đọc màn hình, gồm Q08 chọn nhiều, sửa, bỏ qua và dừng. Ghi thiết bị, câu được đọc, vị trí focus và kết quả sau thử lại. Ánh xạ ý định QB-B trước khi chấm. Đối chiếu [issue, revision, answers và client_event](data-model.md) khi gửi trùng. Tính M004-03 từ tổng câu chủ động thực phát mỗi phiên hoàn chỉnh, gồm phiên 0 câu, tách Q07/Q11 tự mở. Với M004-02, lưu riêng phiếu biết trả lời của người xem và nhãn có thêm thông tin hữu ích. Báo UNKNOWN, SKIP, STOP, thiếu phiếu và mẫu số từng câu.
