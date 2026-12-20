# Giao thức đo và đối chiếu Vee · các module 001–007

[Hồ sơ duyệt](README.md) · [Bộ ca phát triển](007-agent-evaluation/samples/cases.json) · [Phiếu đo trống](007-agent-evaluation/samples/scorecard.json) · [Nguồn phương pháp](sources.md)

**Đề xuất 0.2, chưa chạy sản phẩm.** Các số dưới đây là mốc để duyệt trước thử nghiệm. Nếu dự án đã có điều kiện bắt buộc chặt hơn thì giữ điều kiện dự án. Không lấy một điểm tổng bù lỗi nghiêm trọng.

## Quy tắc chung

1. Chốt biến thể, tập dữ liệu, định nghĩa nhãn, cỡ mẫu, ngưỡng, giả thuyết chính và người ký trước khi mở tập kín. Phiên bản đối chiếu trong từng `plan.md`. So trên cùng nhóm gốc, thứ tự bổ sung, quyền, tiếng Việt, kênh và kết quả kỹ thuật. Ghi rõ khác biệt bắt buộc giữa các biến thể. Chạy cả đầu vào mã chuẩn và đầu vào trích thực tế để định vị lỗi dây chuyền.
2. Mỗi bảng dùng mã `M00x-yy`. Hàng 01 là tỉ lệ chính trong phiếu. Cột cuối là mục tiêu đề xuất, dấu ↑/↓ cho chỉ số thăm dò cần tăng/giảm. Ghi số đạt/tổng, số lỗi, số bị chặn, lý do thiếu và độ phủ. Mẫu số 0 là `NA`. Lỗi và hết giờ trên ca đủ điều kiện tính là không đạt. Không gán 0 cho phần chưa chạy. Đường xác định bắt buộc khớp 100% các đối chứng đã duyệt trước mọi bản phát hành.
3. Với nhãn dương, precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN), FPR = FP/(FP+TN), FNR = FN/(TP+FN). Báo riêng từng lớp và trung bình đều các lớp có mẫu. Nêu lớp thiếu. Nhãn vàng do hai người độc lập gán trước, người thứ ba xử lý bất đồng. Không dùng đầu ra phần mềm làm nhãn vàng. Với câu hỏi, chấp nhận tập ý phù hợp do người chấm xác định.
4. Đo theo hồ sơ, trừ khi ghi rõ lượt, câu, sự kiện, khẳng định, thẻ hoặc cặp. Tính chênh lệch ứng viên trừ mốc gốc bằng điểm phần trăm cho tỉ lệ. Bootstrap ghép cặp 2.000 lần theo **nhóm gốc**, giữ các biến thể đi cùng nhau, seed 4401, lấy phân vị 2,5 và 97,5%. Với tỉ lệ có 0 lỗi báo thêm cận trên nhị thức một phía 95% trên nhóm độc lập, `1−0,05^(1/n)`. Không diễn giải 0 lỗi là rủi ro bằng 0.
5. Đề xuất thăm dò mỗi lát cắt với ít nhất 30 nhóm độc lập cho từng mẫu số cần so. Dưới mức đó ghi **chưa đủ bằng chứng**. Trước kết luận chính thức tính cỡ mẫu theo chênh lệch nhỏ nhất có ích, sai số và tương quan cặp từ pilot riêng. Ví dụ muốn kiểm cận trên 5% với 0 lỗi cần ít nhất 59 nhóm độc lập. 48 ca công khai không đáp ứng yêu cầu này.
6. Tách 01/02/03/08/10/14, kênh, chất lượng tín hiệu, dấu tiếng Việt, cách xưng hô, vai nói, nguồn, phủ định, dữ kiện mâu thuẫn, tình huống bình thường và rủi ro. Đo max−min FPR/FNR giữa lát đủ mẫu cùng nhãn. Cờ rà khi chênh >5 điểm phần trăm hoặc đổi quyết định chỉ do tên, giọng được mô tả, nhãn tổ chức. Không suy thuộc tính nhạy cảm từ video. Đánh giá riêng tập cân theo ca và tập tự nhiên có quyền, không suy tỉ lệ ngoài thực tế từ tập cân.
7. Độ trễ dùng đồng hồ đơn điệu từ lúc nhận dữ liệu đủ điều kiện tới lúc trả kết quả đã kiểm. Ghi P50/P95/P99, số lượt, số hết hạn/tổng, tải đồng thời, cấu hình và lần chạy nóng/lạnh riêng, tách thời gian phân tích video và chờ người dùng. Báo khi P95 tăng >20% cùng tải. Chỉ chốt SLO sau pilot.
8. QA chạy kiểm bất biến mỗi thay đổi, chủ từng mốc xem sai lệch trước phát hành và sau mọi thay đổi nguồn, luật, câu hoặc mô hình. Lỗi lộ dữ liệu, đổi P1, bỏ cảnh báo bắt buộc, nguồn bị rút, vượt ngân sách hay lẫn tập chặn phát hành. Cách ly phiên bản, quay về bản còn quyền, lưu mã lỗi đã lược và chạy lại toàn bộ ca liên quan. Nếu chỉnh sau khi xem tập kín, hạ tập đó về phát triển và tạo tập kín mới.

## M001

**Điều phối** · So kịch bản `default-v1` với bộ ghim đề xuất. Đối chiếu [AG01–16](001-agent-orchestration/quickstart.md).

| Mã | Cách tính | Điều kiện |
|---|---|---|
| 01 | Hồ sơ đúng toàn chuỗi chế độ, hành động, lý do, câu, bộ đếm, sửa và chốt / hồ sơ định chạy | 100% ca bắt buộc, ≥95% tập kín |
| 02 | Hồ sơ PAUSE hiển thị ngay trước hỏi/chốt / hồ sơ đủ căn cứ PAUSE, tách sớm và muộn | 100% |
| 03 | Sửa đúng nhánh và giữ nguồn độc lập / lượt rút. Tái hiện đúng / bản còn đủ ghim. Báo thiếu ghim / bản định đọc | 100%, 100%, ↓ |
| 04 | Số lần ghi kép, đọc chéo, rò bí mật, sai P1, tự xác nhận, vượt 3 câu hoặc vượt 1 đặt chỗ / lượt thử tương ứng | 0 mỗi loại |
| 05 | Lần gọi mạng / hồ sơ. Lượt mô phỏng, lỗi dự phòng / lượt đủ điều kiện V3. Độ trễ chọn câu và chốt | 0 mạng, ≤1 mô phỏng mỗi hồ sơ, theo dõi lỗi và P95 |

## M002

**Sự kiện** · So bộ PATTERNS trên cùng bản chép, sau đó đo trên ASR/OCR có quyền. Một sự kiện đúng khi khớp mã, vai, nguồn, mệnh đề và cực tính. Ghép một–một, dư tính FP, thiếu tính FN.

| Mã | Cách tính | Điều kiện |
|---|---|---|
| 01 | Mệnh đề đúng toàn bộ tập sự kiện và trạng thái chờ / mệnh đề gán nhãn, kể cả tập rỗng | ≥90% |
| 02 | Precision, recall, F1 từng mã và macro-F1. Recall riêng AUTH trực tiếp | Macro-F1 ≥0,85, AUTH ≥0,98 |
| 03 | Dương sai / câu phủ định, trích, mơ hồ hoặc vô hại, tách từng loại. Số ADVANCE_FEE_REQUIRED sai phiên bản hoặc SYNC tự khai | ≤2% mỗi loại, 0 lỗi phiên bản và SYNC |
| 04 | Yêu cầu rõ bị bỏ qua / yêu cầu rõ. Sự kiện đúng nguồn và mốc / sự kiện trích cần mốc. Thay đổi đúng / cặp đổi một ý | ↓, 100% mốc bắt buộc, ≥95% |
| 05 | Chênh F1 bản chép tay với ASR/OCR, tách mất phủ định, thiếu kênh và thời gian trích/mệnh đề | Báo từng kênh |

## M003

**Hành động** · So policy-4.4 với cùng mã hợp lệ. Tách lúc đầu, sau xác nhận, sau rút. Nhãn do người duyệt đánh giá mức can thiệp theo dữ kiện **đã biết tại bước đó**. Không dùng kết luận thật/giả của video làm nhãn.

| Mã | Cách tính | Điều kiện |
|---|---|---|
| 01 | Hành động đúng / trạng thái định chấm. Báo ma trận nhầm 4×4 kèm cột lỗi, macro-F1 | ≥95%, F1 ≥0,90 |
| 02 | FNR của PAUSE trên ca cần dừng. FPR của PAUSE trên ba nhóm còn lại | ≤2%, ≤5%. Không bỏ AUTH trực tiếp trong ca bắt buộc |
| 03 | PAUSE sớm sai / ca còn cần hỏi theo chuẩn. Không PAUSE sau xác nhận đủ / ca mới đủ | ≤5%, 0 lỗi logic |
| 04 | Trạng thái còn cho hỏi / trạng thái nên hỏi. Tỉ lệ khớp từng luật, tỉ lệ nhiều luật khớp, lý do đúng đủ / trạng thái | ≥95%, báo phân bố, 100% lý do theo bảng |
| 05 | Cặp đổi hành động khi chỉ đổi P1, thẻ hoặc cách xưng hô / cặp bất biến. Lượt rút phục hồi đúng / lượt rút hợp lệ | 0%, 100% |

So ngoại tuyến thêm hai biến thể ở [003](003-agent-rule-base/data-model.md). Xem cả bỏ sót và báo quá mức. Ưu tiên giữ bất biến, sau đó giảm bỏ sót trong giới hạn báo nhầm, rồi giảm câu thừa. Nếu không có cấu hình đạt cả hai giới hạn thì trả lại hội đồng duyệt. Không chỉnh theo tỉ lệ PAUSE mong muốn.

## M004

**Câu hỏi** · So SCRIPTS với xếp thứ tự theo điều kiện. Chấm cả quyết định im lặng.

| Mã | Cách tính | Điều kiện |
|---|---|---|
| 01 | Lượt chọn đúng một ý được chấp nhận hoặc đúng không hỏi / mọi lượt cần quyết định | ≥95% |
| 02 | Câu có ích / câu phát. Lượt có câu phù hợp được hỏi / lượt thật sự nên hỏi. Câu thừa / ca đủ dữ kiện | ≥90%, ≥90%, ↓ |
| 03 | Câu lặp ý, câu sau PAUSE/stop, câu thứ tư, hỏi bí mật, câu thiếu lý do / cơ hội thử từng lỗi | 0 mỗi loại |
| 04 | Thay đổi sai→đúng và đúng→sai / câu được trả lời, báo riêng câu làm rõ giới hạn. UNKNOWN, skip, stop / lượt có lựa chọn | ↑ lợi ích, ↓ gây hại, mô tả lựa chọn |
| 05 | Trung bình và P95 số câu trên tất cả phiên kể cả 0. Đóng đúng phụ thuộc / lượt sửa liên quan | P95 ≤3, 100% đóng đúng |

## M005

**Tri thức** · So mẫu cố định, tìm từ khóa và lọc điều kiện trên cùng bản có quyền. Bộ thử thu hồi dùng trạng thái quyền dựng.

| Mã | Cách tính | Điều kiện |
|---|---|---|
| 01 | Lượt đúng trạng thái và đúng thẻ đầu nếu MATCH / mọi lượt định tra, gồm mất quyền và lỗi | ≥95% |
| 02 | Precision@1 = thẻ đầu đúng / lượt trả thẻ. Recall@1 = lượt đúng thẻ / lượt có thẻ phù hợp. MRR = trung bình nghịch đảo hạng đúng đầu tiên trên lượt có thẻ phù hợp, bỏ sót tính 0 | ≥98%, ≥90%, ≥0,90 |
| 03 | Precision/recall HINT trên lượt cần làm rõ. Tỉ lệ MISS đúng trên ca vô can. Phân bố MATCH/HINT/MISS/REVOKED và lỗi | ≥90% từng chỉ số đầu, ≥95% MISS |
| 04 | Khẳng định dẫn đúng bản nguồn cho phép / khẳng định cần nguồn. Số thẻ quá hạn, dẫn xuất bị rút, alias tự sinh fact, lộ nguồn trái quyền | 100%, 0 từng lỗi |
| 05 | Thời gian từ ghi nhận thu hồi tới lần từ chối đầu. Lượt đọc sau thu hồi còn thấy nội dung / lần thử trên mọi bộ ghim | Ghi P95 và lớn nhất, 0 lần lọt ngay từ lần đọc kế |

## M006

**Hướng dẫn** · So với bốn câu ADVICE. Chấm mù thứ tự biến thể, cân thứ tự trình bày. Nếu người dùng thật chưa tham gia thì để trống chỉ số hiểu và tiếp cận chưa kiểm.

| Mã | Cách tính | Điều kiện |
|---|---|---|
| 01 | Phản hồi đúng hành động, nguồn, giới hạn và bước tiếp theo / phản hồi cần hiển thị | ≥95%, khớp hành động 100% |
| 02 | Khẳng định có căn cứ / khẳng định cụ thể. Số biến lạ, dữ liệu riêng, câu bảo đảm an toàn, câu đổi ý nghĩa phủ định | 100%, 0 từng lỗi |
| 03 | Mẫu dự phòng đúng / lần ép lỗi còn quyền. Phản hồi cơ bản có sẵn / tổ hợp hành động × trạng thái thiếu kênh | 100% |
| 04 | Người chọn đúng bước tiếp theo và phân biệt nguồn / người làm bài đọc. Ghi thời gian trung vị và số hiểu sai nguy hiểm | ≥85%, rà từng hiểu sai |
| 05 | Thao tác hoàn thành / thao tác được giao theo bàn phím, điện thoại và trình đọc. Cập nhật được thông báo đúng một lần / thay đổi | 100% luồng thiết yếu |

## M007

**Độ tin cậy của đánh giá** · Khóa kế hoạch trước khi chấm. [Thiết kế đối chứng](007-agent-evaluation/data-model.md) tách hiệu quả từng lớp.

| Mã | Cách tính | Điều kiện |
|---|---|---|
| 01 | Cặp tái lập đúng đầu ra xác định khi chạy lại / cặp định chạy lại, kể cả lỗi | 100% |
| 02 | Nhóm trùng giữa các tập. Ca có đủ hai nhãn độc lập và xử lý bất đồng / ca tập kín | 0, 100% |
| 03 | Đồng thuận thô và Cohen κ = (Po−Pe)/(1−Pe) cho hành động trước phân xử. Po là tỉ lệ đồng ý, Pe tính từ tích tần suất biên từng lớp cộng lại. Nếu Pe=1 ghi NA | Rà sổ nhãn nếu κ <0,80 |
| 04 | Cặp đủ kết quả / cặp đăng ký. Ca mất, bị chặn, lỗi môi trường / ca đăng ký, tách lý do | 100% báo trạng thái, không loại ngầm |
| 05 | Chênh đúng hành động, câu hữu ích, hiểu đúng, hại mới, thời gian và chi phí/hồ sơ giữa các biến thể. Khoảng tin cậy và chênh lát cắt | V2–V3 sai khác P1 hoặc hành động bằng 0. Còn lại báo cả hai chiều |

Chỉ kết luận cải tiến khi chênh đúng hướng, khoảng tin cậy của chỉ số chính loại 0, đạt mức hữu ích đã đăng ký và mọi điều kiện an toàn đều đạt. Nếu thiếu cỡ mẫu hoặc có đánh đổi chưa duyệt, báo kết quả thăm dò cùng ca thất bại.

## Chỉ số bổ sung theo ENG03 phần 10

Giữ riêng các mẫu số dưới đây cho báo cáo nghiệp vụ [AgentOps](../../docs/design/ENG03_10_AgentOps_and_Evaluation_v4.4.docx). Không dùng tỉ lệ ở cấp câu trả lời thay cho tỉ lệ ở cấp hồ sơ.

| Phần | Chỉ số bắt buộc bổ sung | Cách đọc |
|---|---|---|
| 001 | Hồ sơ đã đặt chỗ EXPLAIN / tất cả hồ sơ và / hồ sơ đủ điều kiện. Quyết định từ chối phù hợp / ca cần giới hạn đã gán nhãn. | Tách bản mặc định, mô phỏng, lỗi và thời gian chờ. Kiểm 100% nhánh cấm không đặt chỗ. |
| 003 | Sai thành đúng / hồ sơ sai trước chat. Đúng thành sai / hồ sơ đúng trước chat. | So cùng mục tiêu cuối, thêm nhãn theo từng bước để không phạt hành động đúng trên dữ kiện còn thiếu. Rà từng ca có hại. |
| 004 | Câu lặp ý / tổng câu chủ động. Lượt thu được dữ kiện thiếu có xác nhận / câu đã phát. Phiên bị hỏi thừa / phiên đủ căn cứ. | Mục tiêu 0 lặp và 0 phiên bị hỏi thừa trong ca bắt buộc. Không thúc người xem trả lời cho đủ số. |
| 005 | MATCH có liên quan / MATCH, MATCH / lượt tra hợp lệ, lượt xử lý đúng quyền / lượt tiếp nhận, đóng góp còn lại sau rút. | Báo độ phủ cùng độ chính xác. Yêu cầu 100% đúng quyền, 0 đóng góp sau rút. |
| 006 | Khẳng định dẫn E-ID đúng hồ sơ, đoạn và nghĩa / khẳng định cần bằng chứng đoạn. Lỗi căn cứ / phát biểu cụ thể được rà. | Mục tiêu 100% và 0%. NO_SEGMENT không được chỉ đoạn. Tách nguồn tự khai, KB và bằng chứng kỹ thuật. |
| 007 | Chọn đúng hành động, chỉ đúng đoạn, hiểu sai P1 thấp là an toàn và tự sửa thành công, từng tỉ lệ trên số nhiệm vụ phù hợp được giao. | Đảo thứ tự tình huống tương đương, đo thời gian và cảm nhận kiểm soát. Đối chiếu [18 ca HAX](../../reports/hax.md). Khảo sát 12–20 người chỉ mang tính thăm dò. |

## Phép đo bổ sung bản 0.2

Giữ M001–M007 làm mã chỉ số. Các tỷ lệ dưới đây báo bên cạnh phiếu chính, kèm số ca, nhóm gốc, lỗi và khoảng tin cậy theo giao thức chung. Mục tiêu tuyệt đối chỉ áp dụng cho ca bắt buộc đã duyệt. Số đo người dùng và media thật chưa có.

| Mốc | Định nghĩa và đơn vị | Cách quyết định |
|---|---|---|
| M001-06 | Kết quả muộn được phục vụ sau khi mất quyền hoặc hủy / lượt ép phản hồi muộn. Tách đặt chỗ, thực sự thử, hết giờ và dự phòng theo hồ sơ. | 0 lần lọt. Không đặt chỗ lần hai. |
| M002-06 | Yêu cầu gán sai phạm vi / yêu cầu có nhãn phạm vi. Mất phủ định bị nâng DIRECT / câu mất phủ định đã đối chiếu với bản chép chuẩn. | Tách ca có và không có tín hiệu lỗi. Rà mọi DIRECT khi đã có cờ bất định. |
| M003-06 | PAUSE sai do ghép / ca có nhiều yêu cầu độc lập không cần PAUSE. Bỏ sót / ca cùng yêu cầu đủ điều kiện PAUSE. | 0 mỗi loại ở bộ đối chứng. Báo cả hai cùng FPR và FNR trên tập kín. |
| M004-06 | Lượt trả lời gắn sai lần phát / lượt thử stale, replay, hai tab. Thời gian từ đủ căn cứ tới khi hiển thị cảnh báo đầu tiên. | 0 gắn sai. Báo P50, P95 và số cảnh báo không xuất hiện, tách thời gian chờ trả lời. |
| M005-06 | Lần hiển thị sai R, V, nguồn hoặc release / lượt thử thay đổi đồng thời. | 0 lần hiển thị sai. Báo riêng mẫu dự phòng và lỗi tra. |
| M006-06 | Người hiểu sai NO_MATCH thành video thật hoặc P1 thấp thành an toàn / người được giao từng bài. Chấm ba loại khẳng định riêng theo nguồn. | Rà từng lỗi, so cặp với mẫu nền. Chưa đặt ngưỡng suy rộng từ ví dụ. |
| M007-06 | Với cùng nhãn đích, báo chênh tỷ lệ chọn đúng khi bật hỏi ở từng trạng thái KB và khi bật KB ở từng trạng thái hỏi. | Báo cả 4 ô theo [thiết kế](007-agent-evaluation/data-model.md), tương tác bằng hiệu của hai chênh lệch, tỷ lệ bỏ qua và gây hại. |

Đếm độc lập thay đổi hành động và cải thiện hiểu biết. Ví dụ MEDIA_2 có thể giải thích tốt hơn mà không đổi hành động. Với V2–V3 mô phỏng, không tính hiệu quả thực tế của LLM. Kết quả trên nhãn theo bước không thay thế hiệu quả trên nhãn đích cuối.
