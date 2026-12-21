# Kế hoạch đo ENG03 v4.4 · chỉ tiêu đề xuất

[Quy trình so sánh](007-agent-evaluation/spec.md) · [Phiếu đo trống](007-agent-evaluation/samples/scorecard.json)

Mọi ngưỡng chờ duyệt trước khi khóa tập. Mỗi phép đo có nhóm, mẫu số, manifest, phiên bản, sai số và trạng thái. Không có cơ hội đo thì ghi NOT_RUN hoặc BLOCKED cùng lý do. Không ghi 0% cho 0/0. Với chỉ tiêu ghép, tách kết quả theo trường component và đơn vị. Vi phạm quyền, bịa căn cứ hay vượt ngân sách chặn phát hành bất kể trung bình.

## M001

Đếm theo request_id gốc một lần, xuyên qua tab, phiên, chỉnh sửa và retry. Tách tỷ lệ đặt chỗ, gửi thực và dùng kết quả trên toàn bộ hồ sơ, sau đó báo thêm trên nhóm VERIFY + MISS đủ điều kiện trước khi đặt chỗ. Chênh lệch giữa đặt và gửi bao gồm lỗi sau RESERVED. Báo tỷ lệ quay về mẫu trên các lượt đã đặt, kể cả timeout, lỗi refs và mất tiến trình. Tách mất quyền thành DENY. Bất kỳ lượt nào ở MATCH, HINT hoặc nhánh cấm đều chặn phát hành.

| ID | Mục tiêu | Cách tính | Điều kiện duyệt |
|---|---|---|---|
| M001-01 | Vi phạm cổng EXPLAIN | request_id đặt chỗ sai nhánh, đặt quá một lần hoặc gửi quá một lần kể cả SDK và proxy / mọi request_id | 0 từng loại |
| M001-02 | Phân bố số lần gọi | request_id có 0 hoặc 1 lần gửi / toàn bộ request_id, tách đủ điều kiện, đặt chỗ, gửi và kết quả được dùng | báo cả hai, ưu tiên 0 nếu chất lượng tương đương |
| M001-03 | Lộ dữ liệu, sử dụng kết quả cũ hoặc sai quyền | số vi phạm / số lần thử từng lỗi | 0 từng loại |
| M001-04 | Độ trễ đến hành động đầu tiên | P50 và P95 từ lúc có bằng chứng, tách PAUSE | PAUSE không chờ KB hoặc LLM, P95 không tăng quá 10% so V2 |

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
| `M005-01` | Các bộ lọc của 22 thẻ, gồm 65 ca K01–K16 và 24 ca K17–K22 | 89/89 kỳ vọng đúng, đo riêng với 60 ca nền |
| `M005-03` | Thẻ có căn cứ báo chí và tài liệu chính thức đối chiếu, báo thêm số họ nguồn | 22/22 ở vòng soạn, không suy ra quyền phát hành |
| `M006-02` | Nhãn hiển thị, biến và đường dự phòng đúng action | 29/29 trên mẫu, kiểm công nghệ hỗ trợ riêng sau triển khai |

Các tỷ lệ trên là ngưỡng kiểm tài liệu. Không điền vào phiếu đo chất lượng thực nghiệm.

## Phân biệt kiểm hồi quy và đo chất lượng

- Với M003, phân tầng cùng việc và khác việc, cài đặt và chia sẻ màn hình, khác tên và khác người nhận. Báo riêng PAUSE thừa và PAUSE bị bỏ sót cho từng nhóm cùng số ca. Khi thay định nghĩa phải khóa nhãn mới trước khi đo lại.
- Với M004, tách Q05 chỉ thu ngữ cảnh khỏi trường hợp người xem đã biết dấu hiệu nghi ngờ cụ thể. Đếm số lượt bỏ VERIFY trong nhóm có nhãn chuẩn cần VERIFY. Với Q08 chấm đúng toàn tập lựa chọn, gồm thông tin bỏ sót và gán thừa. Tách UNKNOWN, SKIP và STOP khỏi câu trả lời phủ định.
- Với M005 và M006, ghi riêng lỗi gắn thẻ cài đặt vào chia sẻ màn hình, suy sai người nhận từ khác tên, hoặc mô tả người xem đã thực hiện khi chỉ mới được yêu cầu. Mỗi lỗi báo số lần trên số tình huống có khả năng phát sinh. Chặn lỗi trên ca duyệt bắt buộc trước thử nghiệm.
- Đây là cách chia nhóm của 49 mã đã có. Các [tình huống dựng](acceptance44.md) chỉ kiểm tính nhất quán của tài liệu, không dùng để tuyên bố đạt ngưỡng trên người dùng thật.
