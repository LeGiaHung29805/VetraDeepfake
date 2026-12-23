# Agent 003 · Luật hành động và dừng hỏi

**[Tiến độ 23/12 và bằng chứng M003](../metric-review.md#m003)** · 14 luật khớp 100 ca đối chứng dựng. Cần chấm riêng cảnh báo thừa và thời điểm phải dừng.

[Đối chứng ENG03_44](../acceptance44.md) · Kiểm SPLIT, SAME, SPLIT_SELF và CONFLICT. Phủ định thao tác cài đặt không phủ định việc chia sẻ màn hình. Duyệt quy tắc chọn lời dẫn khi nhiều việc bằng mức ưu tiên.

**ENG03 · Policy chạy trước truy hồi.** Không dùng điểm P1, số lượng thẻ, kết quả MATCH/MISS hay LLM để quyết định hành động. Chỉ VERIFY được chuyển sang bước kiểm điều kiện EXPLAIN của 001. Khi PAUSE, trả cảnh báo ngay và dừng hỏi. [10 ca biên](samples/protocol44.json) dùng định nghĩa 03.

**ENG03 v4.4** · [Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M003](../metrics.md#m003)

Người xem nhận cảnh báo đúng yêu cầu đang xét. Cùng một bộ căn cứ phải cho cùng hành động dù đổi thẻ hay cách diễn đạt.

## Yêu cầu chức năng

1. Trong từng yêu cầu, lập D từ DIRECT hợp lệ, N từ NEGATED, Y từ YES xác nhận, F từ NO. Loại SYNC ra khỏi policy. CONFLICT nếu D giao F, N giao Y hoặc D giao N khác rỗng. Không xóa lời trực tiếp khi người xem phủ nhận. Tập dương là D hợp Y.
2. NO_CONTENT khi D, N, Y, F sau khi bỏ DUBBED đều trống và không có câu trích dùng được. UNKNOWN, nguồn liên hệ mới hay phép đo SYNC đơn độc không đủ. Một câu trích có thể có nội dung nhưng không trở thành yêu cầu.
3. Xét R01–R14 theo rank, mọi điều kiện trong all phải đúng. Ghi hàng đầu tiên và các hàng cùng thỏa để kiểm toán. Nhiều yêu cầu thì lấy PAUSE trước VERIFY, sau đó INSUFFICIENT trước NO_MATCH cho tóm tắt, giữ lý do riêng từng yêu cầu. Không ghép PAY ở giao dịch A với PRESS ở giao dịch B.
4. PAUSE đóng mọi câu chủ động kể cả khi còn ngân sách. Q11 hoặc Q07 chỉ theo thao tác người dùng. Kết quả NO_MATCH không xác nhận video thật hoặc giao dịch an toàn. Lỗi đọc luật thì báo chưa thể kết luận, giữ cảnh báo hợp lệ còn quyền, không mặc định NO_MATCH.
5. Q09–Q11 chỉ điều chỉnh giải thích. CHECK_DENIED cần làm rõ bất đồng bằng hướng dẫn, không tự tạo CONFLICT hay hạ PAUSE. Nếu cần thay đổi chính sách, phải thử nghiệm và duyệt phiên bản mới.

## Tình huống nghiệm thu

Giữ PAY, đổi Q04 của ENG03 từ UNKNOWN sang YES. Kỳ vọng R06 chuyển R03. Rút Q04 trở về R06. Nếu còn PRESS trực tiếp thì R02 vẫn ưu tiên. Kiểm riêng nguồn PAY khác giao dịch.

## Điều kiện đánh giá

| ID | Mục tiêu | Cách tính | Ngưỡng đề xuất |
|---|---|---|---|
| M003-01 | Đúng hành động | macro F1 bốn hành động, ma trận nhầm lẫn và recall PAUSE | F1 ≥ 0,90 và không bỏ sót ca trọng yếu |
| M003-02 | Cảnh báo nhầm | PAUSE sai / ca không cần PAUSE, tách khác tên hợp lệ | không tăng so đối chứng cùng nhãn mới |
| M003-03 | Tính bất biến | số lần P1 hoặc hành động đổi chỉ do thẻ, lời văn, điểm ở cùng sự kiện / cặp đối chứng | 0 lệch P1 do hội thoại, 0 lệch hành động do điểm hoặc lời văn |
| M003-04 | Xung đột | cặp nguồn bất đồng còn được bảo toàn / cặp bất đồng | 100% |

[Quyết định thiết kế](research.md) · [Danh sách duyệt](checklists/requirements.md)

## Đối chiếu công khai

Áp dụng [chính sách FIRST](samples/policy.json) cho từng yêu cầu riêng. Xếp theo rank tăng dần, chọn luật đầu tiên và lưu toàn bộ luật khớp theo thứ tự. Chặn bản có rank trùng, mặc định sai vị trí, hàng không thể thắng hoặc trùng điều kiện. Kiểm bộ tổ hợp của bảy cờ dương và CONFLICT, cộng một trường hợp NO_CONTENT. Kiểm tổ hợp ở đây chưa đánh giá năng lực trích dữ kiện từ video.

[Chuẩn tham khảo, giới hạn và cách kiểm](../standards.md)

## Ranh giới của câu trả lời mới

Q13 xác nhận PAY, Q14 hoặc Q15 xác nhận APP khi lời yêu cầu hướng đến chính người xem trong cùng sự việc. Nếu có PRESS cùng phạm vi, xét R02 hoặc R04. UNKNOWN không là NO. Q12 và Q16–Q19 không thêm đầu vào rủi ro cho 14 luật. Khi sửa Q12, phải kiểm lại phạm vi trước khi dùng tiếp lời khai phụ thuộc và không xóa bằng chứng độc lập.

## R8 · Phạm vi thiết kế

Đối chiếu 14 luật hiện có với [20 họ dễ cảnh báo nhầm](../007-agent-evaluation/benign.md). Kiểm riêng VERIFY hợp lý, PAUSE thừa, thiếu PAUSE và tính ổn định theo cách nói bằng M003-05 đến M003-08. Chỉ dùng tín hiệu cùng việc. Tên họ tình huống và nhãn dựng không tham gia tính luật.

[Phiếu duyệt chung](../review-r8.md) · [Chỉ tiêu và phép so](../metrics.md#r8)

## Đề xuất bổ sung khi nghiệm thu

T003-4 · Giữ kết quả hồi quy. Khi chấm độc lập, tách từng [action_ref](data-model.md), đối chiếu trước và sau trả lời. Với NAME và NAME_EXTRA, chấm riêng việc làm đúng R03, nhu cầu PAUSE thực tế và căn cứ cho K08. Một yêu cầu khác tên chưa đủ để kết luận khác bên nhận. Đếm sai theo từng thao tác và từng họ, giữ cả ca không có đầu ra trong bảng bao phủ. Không suy cảnh báo kịp thời chỉ từ hành động cuối.
