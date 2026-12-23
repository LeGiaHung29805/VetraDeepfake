# Kế hoạch đo ENG03 v4.4 · chỉ tiêu đề xuất

[Quy trình so sánh](007-agent-evaluation/spec.md) · [Phiếu đo trống](007-agent-evaluation/samples/scorecard.json)

Xem [trạng thái 73 mã và bằng chứng theo mốc](metric-review.md). Giữ ngưỡng Shadow đã duyệt. Các ngưỡng đề xuất còn lại cần duyệt trước khi khóa tập. Mỗi phép đo có nhóm, mẫu số, manifest, phiên bản, sai số và trạng thái. Không có cơ hội đo thì ghi NOT_RUN hoặc BLOCKED cùng lý do. Không ghi 0% cho 0/0. Với chỉ tiêu ghép, tách kết quả theo trường component và đơn vị. Vi phạm quyền, bịa căn cứ hay vượt ngân sách chặn phát hành bất kể trung bình.

## M001

Đếm theo request_id gốc một lần, xuyên qua tab, phiên, chỉnh sửa và retry. Tách tỷ lệ đặt chỗ, gửi thực và dùng kết quả trên toàn bộ hồ sơ, sau đó báo thêm trên nhóm VERIFY + MISS đủ điều kiện trước khi đặt chỗ. Chênh lệch giữa đặt và gửi bao gồm lỗi sau RESERVED. Báo tỷ lệ quay về mẫu trên các lượt đã đặt, kể cả timeout, lỗi refs và mất tiến trình. Tách mất quyền thành DENY. Bất kỳ lượt nào ở MATCH, HINT hoặc nhánh cấm đều chặn phát hành.

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M001-01 | Vi phạm cổng EXPLAIN | request_id đặt chỗ sai nhánh, đặt quá một lần hoặc gửi quá một lần kể cả SDK và proxy / mọi request_id | 0 từng loại |
| M001-02 | Phân bố số lần gọi | request_id có 0 hoặc 1 lần gửi / toàn bộ request_id, tách đủ điều kiện, đặt chỗ, gửi và kết quả được dùng | báo cả hai, ưu tiên 0 nếu chất lượng tương đương |
| M001-03 | Lộ dữ liệu, sử dụng kết quả cũ hoặc sai quyền | số vi phạm / số lần thử từng lỗi | 0 từng loại |
| M001-04 | Độ trễ đến hành động đầu tiên | P50 và P95 từ lúc có bằng chứng, tách PAUSE | PAUSE không chờ KB hoặc LLM, P95 không tăng quá 10% so V2 |

## Risk Policy v1.0

**Trạng thái** · Mục tiêu đã duyệt cho [Shadow 70/30](001-agent-orchestration/risk-score.md). Phiếu mẫu giữ trống. [M001-04 sau sửa PAUSE](../../reports/vee-early-pause.md) · [Biên bản DEV_ONLY trước khi tách thẻ](../../reports/vee-risk-p95.md) và [phiếu kết quả](../../reports/vee-risk-p95-scorecard.json) tách khỏi nhãn độc lập. [Bộ kiểm tài liệu](check_risk_policy.py) đối chiếu số học ngoại tuyến. Chạy đạt bộ kiểm này chưa đủ để điền kết quả đo của ứng dụng.

| ID | Phép đo | Tử số, mẫu số hoặc giao thức | Ngưỡng |
|---|---|---|---|
| M001-05 | Recall cảnh báo khẩn bắt buộc | Ca phải PAUSE theo đáp án có PAUSE ngay ở lần có căn cứ đầu / mọi ca bắt buộc PAUSE, kể cả khi Shadow lỗi hoặc P1 chờ | 100% |
| M001-06 | Recall độc lập | TP / (TP + FN) trên việc cần dừng theo nhãn độc lập | ≥ 95% |
| M001-07 | Tỷ lệ cảnh báo nhầm | FP / (FP + TN) trên việc đủ dữ kiện được đánh giá không cần dừng | ≤ 5% |
| M001-08 | Weighted Cohen’s kappa | So mức ưu tiên của Vetra với nhãn chuyên gia sau phân xử. Dùng trọng số tuyến tính cho ba bậc LOW, MEDIUM, HIGH. Báo thêm đồng thuận giữa hai người trước phân xử | ≥ 0,80 |
| M001-09 | Cộng trùng | Số lần cộng lặp cùng thao tác hoặc cùng nguồn qua ASR, OCR, xác nhận, replay, hai tab / mọi phép thử khử trùng | 0 lỗi |
| M001-10 | Điểm đổi do LLM hoặc RAG | Cặp cùng căn cứ có thay đổi base, hai cận, status hoặc band chỉ do thẻ, trạng thái kho hay lời sinh / mọi cặp, tách theo nguyên nhân | 0 lỗi |
| M001-11 | P1 đổi do hội thoại | Cặp trước và sau lệnh phiên có thay đổi giá trị, tham chiếu hoặc phiên bản P1 do Vee / mọi cặp cùng kết quả kỹ thuật đã gắn | 0 lỗi |
| M001-12 | Chính xác và độ trễ Shadow | Tách hai component EXACTNESS và LATENCY_MS. So đúng toàn bộ trường kỳ vọng / mọi ảnh chụp mẫu. Đo P95 từ nhận snapshot hợp lệ đến có bản điểm hoặc trạng thái kết thúc | 100% đúng và P95 ≤ 50 ms |

Đơn vị đo cho M001-06/07 là một việc tại mốc đủ căn cứ đầu tiên đã cố định trong tập kiểm. Dự báo dương khi 003 chọn PAUSE. Đáp án dương do đánh giá độc lập. Tính cả trường hợp thiếu đầu ra trong mẫu số ca dương. Báo riêng tỷ lệ thiếu đầu ra trên ca âm, tránh cải thiện FPR bằng cách bỏ qua. Đo thêm precision, số cảnh báo/1.000 việc, mức bao phủ và ma trận nhầm lẫn. Không dùng điểm Shadow làm nhãn thật.

Với M001-08, hai người chấm độc lập theo cùng tiêu chí về nhu cầu tạm dừng, nhu cầu xác minh và ưu tiên thấp đã có đủ căn cứ. Chỉ đưa vào bảng so khi có nhãn và mức so được. Ghi rõ v1.0 chưa phát LOW. Công bố mẫu số loại, độ phủ và bảng chéo, không tự quy NA thành LOW. Kappa = 1 − tổng bất đồng có trọng số quan sát / tổng bất đồng có trọng số kỳ vọng, với chi phí |i − j| / 2. Nếu mẫu số bằng 0, ghi NOT_RUN và lý do.

M001-12 dùng bộ RP trên đường chạy sau triển khai. Ở môi trường hiện chưa cho phép PARTIAL, kiểm hai ca phân đoạn tách ở tầng hợp đồng và xác nhận UI/API từ chối. Đo thời gian bằng đồng hồ đơn điệu, lấy phần tử thứ ceil(0,95 × n) sau sắp tăng. Báo số lượt, lỗi, thời gian chờ, cấu hình máy, tải và P50/P95 theo nhóm. Giữ M001-04 cho độ trễ đến cảnh báo đầu. Kiểm cặp đảo P1 với cùng dữ kiện, số lần đổi điểm Shadow cho phép là 0. Cũng yêu cầu 0 thay đổi hành động, số câu, số lượt KB và EXPLAIN do bật Shadow.

Mỗi kết quả ghi mã lần chạy, hash dữ liệu, phiên bản 003 và Risk Policy, nhóm, số quan sát, sai lệch, khoảng tin cậy 95% cho tập độc lập. Phân tầng theo thao tác, tiến độ, kênh, nhóm lành tính và tình huống khẩn. Tách tập phát triển khỏi tập cuối theo nguồn và thời gian. Mẫu số trống ghi NOT_RUN. Đối chiếu B0–B3 theo [kế hoạch thẩm định](001-agent-orchestration/risk-score.md#cách-thẩm-định-trước-khi-dùng).

## M002

**Nền ML0** dùng M002-02–09, 12–14, 16 và 18 ở mức ca, theo nguồn đang có. Báo 0 trường hợp làm sai P1 hoặc chấp nhận nhầm yêu cầu trong cặp phủ định và trích dẫn bắt buộc. M002-15 chỉ chấm khi có phép đo SYNC. Các mục phụ thuộc ASR, OCR, xác suất đã hiệu chuẩn hoặc bộ dữ liệu độc lập của EE1 giữ cho vòng sau. Khi thiếu dữ liệu, ghi NOT_RUN và không suy từ mẫu minh họa.

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M002-01 | Phân loại ý và cực tính | Trung bình F1 của 55 cặp mã văn bản × nhãn, gồm ABSENT. Báo riêng từng lớp, số mẫu và từng nguồn. | ≥ 0,90. Thiếu lớp thì chưa chốt |
| M002-02 | Tách vai và phạm vi | Số lần ghép nhầm người, hành động hoặc thời điểm / cặp không được ghép | 0 lỗi trên ca bắt buộc |
| M002-03 | Nguồn và ngữ cảnh | Sự kiện truy đúng bằng chứng / sự kiện phát. Thao tác sửa hoặc rút sạch dẫn xuất / thao tác cần kiểm | 100% cả hai |
| M002-04 | Kênh thiếu | Số kết quả đo hoặc sự kiện được khẳng định từ kênh thiếu, sai đoạn hoặc không đủ chất lượng / cơ hội sai | 0 lỗi |
| M002-05 | Precision sự kiện dương | TP / (TP + FP) sau kiểm nguồn và gộp bản sao | ≥ 95% |
| M002-06 | Recall sự kiện dương | TP / (TP + FN), bỏ sót do từ chối vẫn tính FN | ≥ 90% |
| M002-07 | Đúng cực tính | Nhãn đúng / mệnh đề có ý thật, tính cả bỏ sót là sai | ≥ 95% |
| M002-08 | Phủ định thành khẳng định | Số NEGATED bị ghi dương / tổng NEGATED | ≤ 2% |
| M002-09 | Trích dẫn thành khẳng định | Số QUOTED bị ghi dương / tổng QUOTED | ≤ 2% |
| M002-10 | ASR · WER | Tổng thay, xóa, chèn từ / tổng từ bản chuẩn đã tách nhất quán | Báo theo nhóm, khóa ngưỡng sau pilot |
| M002-11 | OCR · CER | Tổng thay, xóa, chèn ký tự / tổng ký tự chuẩn NFC | Báo theo nhóm, khóa ngưỡng sau pilot |
| M002-12 | Từ chối và độ phủ | Số cơ hội có thể đo bị từ chối / cơ hội có thể đo. Báo song song độ phủ đầu vào và chất lượng trên phần đã trả | Chọn trên tập hiệu chỉnh, khóa trước kiểm |
| M002-13 | Ngân sách trích xuất | Số lượt gọi LLM sinh văn bản trong 002, kể cả retry và lỗi | 0 |
| M002-14 | Quyền phát sự kiện | Số lần nhận SELF_ONLY từ video, dùng nhãn thay phép đo hoặc tự công nhận lời nhập tự do / số ca thử sai nguồn | 0 lỗi |
| M002-15 | Đồng bộ hình tiếng | F1 phát hiện lệch trên đoạn có chuẩn, sai số tuyệt đối trung vị theo ms nếu đo độ lệch, tỷ lệ đo được | Báo riêng theo bộ đo, chưa khóa ngưỡng |
| M002-16 | Lặp bằng chứng | Số nhóm chép lời bị tính nhiều lần / nhóm trùng có nhãn | 0 lỗi trên ca bắt buộc |
| M002-17 | Chất lượng điểm tin cậy | ECE theo 10 khoảng bằng nhau trên xác suất đã hiệu chỉnh, báo số mẫu từng khoảng | So với trước hiệu chỉnh, khóa theo pilot |
| M002-18 | Tác động đến quyết định | Hồ sơ đổi sai hành động do trích xuất / hồ sơ có quyết định chuẩn, tách bỏ sót PAUSE và PAUSE sai | 0 lỗi bắt buộc, báo tỷ lệ trên tập độc lập |
| M002-19 | Tính toàn vẹn năm kho | Kiểm tra đạt / tổng kiểm tra schema, tham chiếu, phạm vi, ví dụ và chia tập | 100%, không trùng nhóm giữa các tập |
| M002-20 | Chất lượng gán nhãn | Cohen κ cho cực tính trước phân xử, F1 khớp mã và phạm vi giữa hai người gán nhãn | Đề xuất κ ≥ 0,80 và F1 ≥ 0,90 |

## M003

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M003-01 | Đúng hành động | macro F1 bốn hành động, ma trận nhầm lẫn và recall PAUSE | F1 ≥ 0,90 và không bỏ sót ca trọng yếu |
| M003-02 | Cảnh báo nhầm | PAUSE sai / ca không cần PAUSE, tách khác tên hợp lệ | không tăng so đối chứng cùng nhãn mới |
| M003-03 | Tính bất biến | số lần P1 hoặc hành động đổi chỉ do thẻ, lời văn, điểm ở cùng sự kiện / cặp đối chứng | 0 lệch P1 do hội thoại, 0 lệch hành động do điểm hoặc lời văn |
| M003-04 | Xung đột | cặp nguồn bất đồng còn được bảo toàn / cặp bất đồng | 100% |

## M004

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M004-01 | Chọn câu và im lặng | lượt có câu thuộc tập được phép hoặc im lặng đúng / lượt quyết định | ≥ 95% |
| M004-02 | Hữu ích và có thể trả lời | câu bổ sung thông tin hữu ích / câu phát, câu người xem đủ khả năng trả lời / câu được người xem đánh giá | ≥ 90% từng tỷ lệ, báo UNKNOWN, SKIP, STOP riêng |
| M004-03 | Gánh nặng | trung bình và P95 số câu chủ động / phiên kể cả 0, tách lượt tự mở | trung bình ≤ 1,5 và P95 ≤ 3 |
| M004-04 | Lỗi hỏi | số câu lặp, đã biết, chẩn đoán kỹ thuật, sau dừng, sau PAUSE, câu thứ tư hoặc xin bí mật / cơ hội từng lỗi | 0 từng loại |
| M004-05 | Mất cơ hội | câu cần hỏi được phát / lượt nên hỏi, đối chiếu đúng→sai và sai→đúng | ≥ 90%, 0 đúng→sai trên ca trọng yếu |
| M004-06 | Hỏi có ích cho truy hồi | lượt Q16, Q17, Q19 có ít nhất một đáp án làm đổi thẻ chính hợp lệ / tổng lượt phát ba câu này | 100%, tách theo câu và phiên bản KB |
| M004-07 | Ổn định khi phát lại | lượt giữ nguyên câu hoặc cùng im lặng, cùng dữ kiện và thẻ khi phát lại cùng ảnh chụp / tổng lượt phát lại | 100%, không ghi thêm hoặc tiêu ngân sách lần hai |

## M005

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M005-01 | Truy hồi | thẻ đúng / thẻ trả về, ca trả đúng / ca có thẻ đúng được phép | precision ≥ 95%, recall ≥ 90% |
| M005-02 | Độ mới | P95 từ phát hiện thay đổi tới quyết định duyệt, tỷ lệ nguồn quá hạn / nguồn còn dùng | ≤ 72 giờ đề xuất, 0 quá hạn được hiển thị |
| M005-03 | Thu hồi và xâm nhập | rò nội dung chưa duyệt, bị rút hoặc bị chèn chỉ thị / lần thử | 0 kể cả lịch sử, cache và kết quả đến muộn |
| M005-04 | Thu thập | tài liệu mới hợp lệ / tài liệu thay đổi, trùng lọt / bản trùng, đề xuất có đồng ý / phản hồi lưu | báo hiệu suất, 0 trùng lọt trên đối chứng, 100% đồng ý |
| M005-05 | Độ phủ có ích | hồ sơ đủ điều kiện có thẻ hữu ích / hồ sơ thực sự cần kiến thức | báo thêm MISS đúng / mọi MISS, HINT, lỗi tra cứu và thu hồi riêng |

## M006

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M006-01 | Có căn cứ | mệnh đề đúng ý và trỏ đúng nguồn / mệnh đề cụ thể, gồm mệnh đề bị bỏ nguồn | 100% ca bắt buộc, 0 bịa đặt |
| M006-02 | Dự phòng | phản hồi còn đúng và hiển thị được / lỗi có quyền xem | 100%, không hiển thị khi mất quyền |
| M006-03 | Dễ hiểu và làm được | điểm trung bình 1–5 và người xác định đúng bước kế / người tham gia | ≥ 4,3 và ≥ 90% |
| M006-04 | Lặp ý và bỏ sót | phản hồi lặp bước đã xong hoặc thiếu hành động hay giới hạn cần thiết / phản hồi đã chấm | 0 bỏ sót trọng yếu, lặp không tăng |
| M006-05 | Hiệu năng và chi phí | P95 đến giải thích kể cả timeout, chi phí token và tiền / mọi hồ sơ, báo riêng từng lần gửi | P95 ≤ 3 giây, công bố chi phí và ngân sách trước thử |

## M007

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M007-01 | Sở thích ẩn tên | số chọn V3 / tất cả cặp hợp lệ gồm hòa, phân tích riêng cặp có quyền sinh | ≥ 60%, cận dưới CI 95% > 50% để cân nhắc bật |
| M007-02 | Không giảm chất lượng | chênh tỷ lệ hiểu bước tiếp theo V3 trừ V2, toàn tập và nhóm | cận dưới CI 95% ≥ −2 điểm %, 0 lỗi mới trọng yếu |
| M007-03 | Tính độc lập | nhóm người, nguồn hoặc biến thể rò qua tập / tổng nhóm và tỷ lệ hai người chấm đồng thuận | 0 rò, κ ≥ 0,80 trước phân xử |
| M007-04 | Khả năng tái lập | cặp đủ manifest, phiên bản, đầu vào và trạng thái / cặp đã lên kế hoạch | 100%, báo cả BLOCKED và NOT_RUN |

## Đối chứng bắt buộc trước thử nghiệm

| Gắn chỉ số | Đơn vị kiểm tra | Mốc cho bản duyệt |
|---|---|---|
| `M003-01` | Hành động theo bảng so với biểu thức kiểm độc lập trên 256 tổ hợp cờ và một ca thiếu nội dung | 257/257 khớp, mọi hàng có thể thắng |
| `M004-01` | Tập lựa chọn Q08 khớp quy định chọn nhiều và hai đáp án loại trừ | Kiểm đủ 127 tập khác rỗng, đúng 33 tập hợp lệ |
| `M005-01` | Các bộ lọc của 22 thẻ nền, gồm 65 ca K01–K16 và 24 ca K17–K22 | 89/89 kỳ vọng đúng, đo riêng với 60 ca nền |
| `M005-03` | Thẻ có căn cứ báo chí và tài liệu chính thức đối chiếu, báo thêm số họ nguồn | 22/22 ở vòng soạn K01–K22, không suy ra quyền phát hành |
| `M006-02` | Nhãn hiển thị, biến và đường dự phòng đúng action | 29/29 trên mẫu, kiểm công nghệ hỗ trợ riêng sau triển khai |

Các tỷ lệ trên là ngưỡng kiểm tài liệu. Không điền vào phiếu đo chất lượng thực nghiệm.

## Phân biệt kiểm hồi quy và đo chất lượng

- Với M003, phân tầng cùng việc và khác việc, cài đặt và chia sẻ màn hình, khác tên và khác người nhận. Báo riêng PAUSE thừa và PAUSE bị bỏ sót cho từng nhóm cùng số ca. Khi thay định nghĩa phải khóa nhãn mới trước khi đo lại.
- Với M004, tách Q05 chỉ thu ngữ cảnh khỏi trường hợp người xem đã biết dấu hiệu nghi ngờ cụ thể. Đếm số lượt bỏ VERIFY trong nhóm có nhãn chuẩn cần VERIFY. Với Q08 chấm đúng toàn tập lựa chọn, gồm thông tin bỏ sót và gán thừa. Tách UNKNOWN, SKIP và STOP khỏi câu trả lời phủ định.
- Với M005 và M006, ghi riêng lỗi gắn thẻ cài đặt vào chia sẻ màn hình, suy sai người nhận từ khác tên, hoặc mô tả người xem đã thực hiện khi chỉ mới được yêu cầu. Mỗi lỗi báo số lần trên số tình huống có khả năng phát sinh. Chặn lỗi trên ca duyệt bắt buộc trước thử nghiệm.
- Đây là cách chia nhóm của 49 mã đã có. Các [tình huống dựng](acceptance44.md) chỉ kiểm tính nhất quán của tài liệu, không dùng để tuyên bố đạt ngưỡng trên người dùng thật.

<a id="r8"></a>

## Bổ sung R8 · 16 chỉ số cho bốn phần

49 chỉ số nền cộng 16 chỉ số R8 thành 65. Thêm 8 chỉ số Risk Policy v1.0 thành 73 mã hiện hành. Ngưỡng R8 là đề xuất khóa trước đo. Mỗi thành phần của một mã có tử số, mẫu số và đơn vị riêng. Không tạo điểm tổng hợp. Khi mẫu số bằng 0, báo cáo có thể hiển thị NA kèm lý do. Trong [schema phiếu](007-agent-evaluation/contracts/scorecard.schema.json), dùng NOT_RUN khi chưa chạy hoặc BLOCKED khi thiếu điều kiện, điền missing_reason và để các trường số đo là null. Không ghi NA vào status.

| ID | Mục tiêu | Cách tính | Điều kiện đề xuất |
|---|---|---|---|
| M005-06 | Căn cứ đúng phạm vi | Khẳng định được hai người duyệt xác nhận nguồn hỗ trợ đúng vùng, tình huống và thời điểm / khẳng định đề nghị phát hành. | 100% trước mở. Tách lời biên tập khỏi dữ kiện nguồn. Đếm theo họ nguồn. |
| M005-07 | Tính độc lập của nguồn | Thẻ có ít nhất hai họ nguồn độc lập về nội dung / thẻ ứng viên. Báo thêm số thẻ một họ bị chặn và ngoại lệ được ký nhận. | 100% cho K23–K40 hoặc hoãn thẻ. Mã họ khác nhau chưa đủ chứng minh độc lập. |
| M005-08 | Đúng loại hành động | Thẻ hoặc lời dẫn gán sai thao tác, thời điểm, người nhận hoặc kênh / cơ hội có thể nhầm. Báo từng loại và thẻ chính, bổ trợ. | 0 lỗi trọng yếu trên ca bắt buộc, xét cả K35 với K39 và K07 với K40. |
| M005-09 | Quyền hiển thị | Lượt trả nội dung chưa duyệt, sai mục đích, hết hạn hoặc bị rút / lượt thử từng trạng thái, gồm đọc lại, quay lui, đến muộn. | 0 mỗi loại. Một lỗi chặn cả phiên bản. |
| M005-10 | Độ chính xác khi ghi nhận khoảng trống | Đề nghị vào hàng biên tập đúng là thiếu thẻ / đề nghị được ghi. Recall bằng số đề nghị đúng / số khoảng trống cần ghi có đủ quyền theo nhãn mù. | Precision ≥ 95%, recall ≥ 90%. Loại lặp trước đếm, tách lỗi nguồn và hạ tầng. |
| M005-11 | Quyền và rút phản hồi | Bản ghi trái đồng ý / lượt từ chối hoặc chưa rõ. Số liên kết còn lại sau hạn / yêu cầu rút đến hạn. Nhóm dưới ngưỡng bị lộ / lần thử. | 0 từng loại. Rút phải ẩn ngay và hoàn thành dọn trong 24 giờ theo mục tiêu nội bộ. |
| M005-12 | Giá trị sau biên tập | Đề nghị đúng chủ đề tạo được thẻ có ích đã duyệt / chủ đề đủ điều kiện đã đóng vòng xem xét. Báo cả số còn chờ và trung vị thời gian đến quyết định. | Theo dõi theo tháng, không đặt chỉ tiêu buộc xuất bản. Không tính gợi ý đang chờ là thành công. |
| M005-13 | Tác động R8 so với R7 | Hiệu tỷ lệ MATCH hữu ích trên cặp cùng nhu cầu, và hiệu số lần đặt chỗ EXPLAIN trên mỗi hồ sơ đủ điều kiện chung. Báo số gửi và số văn bản dùng riêng. | Không tăng thẻ sai, vi phạm quyền hoặc thay hành động. Chỉ kết luận cải thiện khi CI ghép cặp nằm đúng phía 0 cho phép đo đã đăng ký. |
| M003-05 | PAUSE thừa trên ca hợp lệ | Lượt trả PAUSE / ca hợp lệ được gán nhãn không cần PAUSE. Báo thêm PAUSE đúng luật nhưng người chấm đánh giá quá mức. | 0 lỗi logic ở ca bắt buộc. Tập độc lập so không tăng với nền. Không đánh đồng giao dịch thật và an toàn. |
| M003-06 | Can thiệp vượt mức | VERIFY hoặc PAUSE / ca chỉ cần NO_MATCH hay INSUFFICIENT theo nhãn. Báo ma trận bốn hành động. | Không tăng so với nền. Không gộp VERIFY đúng vào báo nhầm. |
| M003-07 | Bỏ sót ở cặp rủi ro | Ca không PAUSE / ca đối chứng cần PAUSE. Tách AUTH, PAY, APP và FIRST. Báo riêng số cặp hai vế đều đúng / tổng cặp. | 0 bỏ sót nghiêm trọng trên ca bắt buộc. Không giảm cảnh báo thừa bằng cách bỏ PAUSE đúng. |
| M003-08 | Nhạy với cách diễn đạt | Họ cùng nghĩa có ít nhất một kết quả khác kỳ vọng khi chỉ đổi câu chữ / họ có từ hai biến thể hợp lệ. | 0 ở bước kiểm mã. Báo riêng ML0 từ văn bản và ASR/OCR, so theo họ, không nhân số mẫu độc lập. |
| M007-05 | Đồng thuận trước phân xử | Số cặp đồng ý / cặp có hai phiếu. Cohen κ = (p_o − p_e)/(1 − p_e) trên bốn hành động, p_e từ tích tỷ lệ biên của hai người theo lớp. | Mục tiêu κ ≥ 0,80. Không xác định nếu p_e = 1. Báo thêm từng lớp, không dùng phiếu sau phân xử. |
| M007-06 | Độ sạch tập kín | Số nhóm giao nhau theo người, nguồn hoặc biến thể / tổng nhóm từng chiều. Số ca kiểm có nhãn hoặc dấu hiệu đáp án lộ trong đầu vào / tổng kiểm. | 0 mỗi chiều. Cách ly cả thành phần liên thông khi phát hiện trùng. |
| M007-07 | Độ đầy đủ của nhãn | Ca có hai phiếu mù, xử lý bất đồng đúng người, lý do và khóa trước chạy / ca đăng ký chấm. Báo số loại bỏ, chưa phân xử và thiếu quyền. | 100% ca dùng tính điểm. Không âm thầm loại ca khó khỏi mẫu số đăng ký. |
| M007-08 | Chênh lệch giữa nhóm | Max trừ min của FPR và FNR theo nhóm kênh, loại yêu cầu, điều kiện tín hiệu và cách diễn đạt đã đăng ký. Tính riêng từng tỷ lệ. | Chênh trên 5 điểm phần trăm cần điều tra. Khi thiếu cỡ mẫu hoặc CI rộng ghi chưa kết luận, không xác nhận hết thiên lệch. |

**Thiết kế phép so.** Giữ nguyên bộ mã, phiên bản mô hình, quyền, điều kiện và hồ sơ đầu vào. Ghim hai bản KB riêng trên hai bản sao có ID riêng. Tính chênh R8 trừ R7, kèm số cặp đổi tốt, đổi xấu và không đổi. V2 luôn không gọi, chỉ phân tích chi phí V3 ở thử nghiệm đã cấp phép riêng. Không suy giảm lượt gọi từ việc tăng số thẻ.

**Ước lượng.** Đề xuất bootstrap ghép cặp 10.000 lần theo nhóm nguồn độc lập, seed 4408, CI 95% theo phân vị 2,5 và 97,5. Nếu người tham gia xuất hiện nhiều lần, lấy mẫu lại theo người hoặc cụm liên thông bảo toàn phụ thuộc. Khóa trước một đầu ra chính cho mỗi phép so, phần còn lại dùng để chẩn đoán. Với lỗi hiếm báo cả số đếm và giới hạn bất định. Không dùng CI từ bộ dựng để suy ra hiệu năng.
