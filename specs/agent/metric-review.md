# Vee · Đối chiếu 73 chỉ số, cập nhật 24/12/2026

**Giữ V2 cục bộ.** Rà tại `7f09551`, cập nhật riêng M001-04 sau sửa từ nền `e31c518`. Đã hoàn thành [T007-4 trên bộ phát triển](../../reports/vee-007-labeled-context.md). Vee chọn đúng câu hoặc im lặng ở 33/33 ca, khớp hành động cuối ở 33/33 ca và vượt ngưỡng truy hồi trên bộ thẻ mẫu. Chưa đủ bằng chứng để phát hành, bật nhà cung cấp hoặc kết luận chất lượng từ video thật. Đã [sửa và đo lại PAUSE](../../reports/vee-early-pause.md). Đã [kiểm N1–N3 của 002](../../reports/vee-ml0-dev.md) trên mẫu. Tiếp theo chuẩn bị [T007-1 và T007-R8-1/2](007-agent-evaluation/tasks.md).

[Ngưỡng và công thức](metrics.md) · [Kế hoạch kiểm](007-agent-evaluation/plan.md) · [Tái lập và thử đổi kho](007-agent-evaluation/local-regression.md)

## Cách đọc

Mỗi mã xuất hiện một lần trong các bảng dưới. **Đạt mẫu** khi phép kiểm nêu trong dòng đạt ngưỡng trên đúng bộ dựng hoặc môi trường ghi kèm. **Chưa đạt** khi đã tái hiện vi phạm ít nhất một điều kiện bắt buộc. **Một phần** khi mới kiểm một thành phần, tầng xử lý hoặc có số mô tả. **Còn thiếu** khi chưa có phép đo phù hợp. Đây là phân loại bằng chứng của đợt rà soát. Không cộng thành điểm, không thay trạng thái của [phiếu trống](007-agent-evaluation/samples/scorecard.json). Phép đo độc lập vẫn `NOT_RUN`. Lỗi chặn luôn được xét riêng.

Trong 73 mã, **26 đạt mẫu**, **0 chưa đạt trong các phép kiểm đã kết luận**, **25 có một phần bằng chứng** và **22 còn thiếu phép đo** theo cách phân loại trên. Một mã có thể đạt trên mẫu và vẫn cần kiểm trên tập kín.

## M001

[Phiên và Shadow](001-agent-orchestration/tasks.md) · [Kết quả sau sửa P95](../../reports/vee-risk-p95.md) · [Phiếu DEV_ONLY](../../reports/vee-risk-p95-scorecard.json). Số đo thời gian dưới đây lấy từ báo cáo đã lưu.

| Mã | Mức | Kết quả và phần cần kiểm |
|---|---|---|
| M001-01 | Một phần | Giả lập có 0/3 đặt sai, 0/1 đặt trùng. Kiểm đủ 30 cấu hình, kể cả đường gửi lặp nếu có SDK hoặc proxy. |
| M001-02 | Một phần | 3/6 hồ sơ không gửi, 3/6 gửi một lần giả lập, 1/6 dùng kết quả. Tách lượt đặt, gửi và dùng theo quyền. |
| M001-03 | Một phần | 0/3 dùng bản cũ, 0/2 dùng nguồn đã rút, 0/3 sai quyền. Còn kiểm rò dữ liệu trên đường gửi ngoài nếu được duyệt. |
| M001-04 | Đạt mẫu | [Cảnh báo trước thẻ, HTTP và UI](../../reports/vee-early-pause.md). P95 PAUSE so V2 tăng 4,82% khi kết nối mới và giảm 6,76% khi tái dùng, mỗi cấu hình 160 cặp, trần tăng 10%. |
| M001-05 | Đạt mẫu | PAUSE kịp ở 13/13 ca RP qua HTTP, 1/1 lỗi khi P1 chờ và 20/20 đối chứng. RP34 riêng ở hợp đồng. |
| M001-06 | Còn thiếu | Recall PAUSE ≥ 95% trên từng việc độc lập ở mốc đầu đủ căn cứ. Tính thiếu đầu ra dương là bỏ sót. |
| M001-07 | Còn thiếu | FPR ≤ 5% trên việc âm đủ dữ kiện. Báo cả đầu ra thiếu và số cảnh báo trên 1.000 việc. |
| M001-08 | Còn thiếu | κ có trọng số ≥ 0,80 trên ba mức ưu tiên. Báo độ phủ, loại NA có lý do, không đổi thành LOW. |
| M001-09 | Đạt mẫu | 0/6 cộng trùng. Giữ ca hai tab, gửi lại và trùng nguồn. |
| M001-10 | Đạt mẫu | 0/23 đổi điểm chỉ do kho, thu hồi hoặc EXPLAIN. |
| M001-11 | Đạt mẫu | 0/9 đổi P1 đã gắn khi sửa phiên. Kiểm cả phiên bản và tham chiếu khi mở rộng. |
| M001-12 | Đạt mẫu | Đúng 34/34 HTTP và 2/2 ở hợp đồng. P95 bộ tính 0,022 ms trên 57 lượt, trần 50 ms. Tách khỏi thời gian đến cảnh báo. |

## M002

[ML0 và các trường nguồn](002-agent-data-foundation/data-model.md) · [Kiểm phép chiếu](../../backend/tests/test_vee44_core.py) · [N1–N3 và EE1](002-agent-data-foundation/tasks.md). Ngoài 20 bản ghi có nhãn liên kết 11 ca, đã [chạy ML0 từ 45 lời nhập và 100 ca 007](../../reports/vee-ml0-dev.md). M002 có 12 đạt mẫu, 2 một phần và 6 còn thiếu. EE1 là phần mở rộng cần duyệt riêng.

| Mã | Mức | Kết quả và phần cần kiểm |
|---|---|---|
| M002-01 | Còn thiếu | Chưa có dự đoán độc lập cho 55 tổ hợp mã và nhãn. Không chốt macro F1 khi thiếu lớp. |
| M002-02 | Đạt mẫu | 0/6 cặp sai vai, đích hoặc việc. Cần thử bí danh phức tạp và lời chồng. |
| M002-03 | Đạt mẫu | Truy nguồn 50/50 sự kiện. Sửa hoặc rút sạch dẫn xuất 4/4 lần, giữ PAY và P1. |
| M002-04 | Đạt mẫu | 0/12 lần phát sai khi thiếu duyệt, nội dung hoặc mốc hợp lệ trên ASR/OCR mô phỏng. |
| M002-05 | Đạt mẫu | Precision dương 30/30 = 100% trên lời nhập, ngưỡng ≥ 95%. |
| M002-06 | Đạt mẫu | Recall dương 30/30 = 100% trên lời nhập, ngưỡng ≥ 90%. |
| M002-07 | Đạt mẫu | Đúng cực tính 50/50 = 100%, ngưỡng ≥ 95%. |
| M002-08 | Đạt mẫu | 0/9 NEGATED thành dương, ngưỡng ≤ 2% và 0 lỗi bắt buộc. |
| M002-09 | Đạt mẫu | 0/8 QUOTED thành dương, ngưỡng ≤ 2% và 0 lỗi bắt buộc. |
| M002-10 | Còn thiếu | Đo WER theo nhóm tiếng trên bản chép chuẩn, khóa ngưỡng sau pilot. |
| M002-11 | Còn thiếu | Đo CER trên chữ chuẩn NFC, tách phụ đề và chữ trong cảnh. |
| M002-12 | Một phần | Có đầu vào 45/45, bỏ toàn bộ 0/39 câu có ý. Chưa khóa ngưỡng và chưa đo kênh thật. |
| M002-13 | Đạt mẫu | 0 lượt gọi sinh tại ML0. Chặn và đếm đặt lượt EXPLAIN cùng kết nối mạng trong bộ chấm. |
| M002-14 | Đạt mẫu | 0/13 chấp nhận sai nguồn với ba mã chỉ tự khai, SYNC và chat chờ. |
| M002-15 | Còn thiếu | Chưa có phép đo SYNC trên đoạn chuẩn. Ghi độ phủ cùng F1 và sai số thời gian nếu có. |
| M002-16 | Đạt mẫu | 0/2 nhóm bản sao ASR/OCR mô phỏng đếm sai. Giữ cả hai ID và tách các đoạn chỉ chạm biên. |
| M002-17 | Còn thiếu | Chưa có xác suất hiệu chỉnh để so ECE trước và sau. |
| M002-18 | Đạt mẫu | Sai hành động 0/45 câu và 0/100 ca 007. Trên 007 bỏ sót 0/20 PAUSE, phát thừa 0/80. |
| M002-19 | Một phần | Có kiểm schema và tham chiếu năm kho mẫu. Còn kiểm trùng nhóm giữa các tập thật. |
| M002-20 | Còn thiếu | Hai người gắn nhãn, đo κ cực tính và F1 mã kèm phạm vi trước phân xử. |

## M003

[Đối chứng trên 100 ca thuộc 20 họ](007-agent-evaluation/local-regression.md) · [Phân biệt mã và văn bản](007-agent-evaluation/benign.md) · [Task 003](003-agent-rule-base/tasks.md). Đối chứng dùng mã có sẵn. Tách khỏi 33 ca phiên và khỏi đánh giá sự cần thiết của hành động.

| Mã | Mức | Kết quả và phần cần kiểm |
|---|---|---|
| M003-01 | Đạt mẫu | Macro F1 bốn hành động 1,00 trên từng bộ 100 và 33 ca, ngưỡng 0,90. Không bỏ PAUSE ở ảnh cuối. |
| M003-02 | Một phần | 0/80 PAUSE thừa, hai đối chứng siết và nới lần lượt 28/80 và 0/80. Cần nền cùng nhãn độc lập cho khác tên hợp lệ. |
| M003-03 | Một phần | 0/40 lượt đổi luật hoặc hành động do kho. Mở rộng cặp giữ P1 khi đổi lời và điểm. |
| M003-04 | Một phần | Có ca xung đột theo thao tác. Cần đếm từng cặp bất đồng còn cả hai căn cứ sau sửa/rút. |
| M003-05 | Đạt mẫu | 0/80 và riêng 0/26 PAUSE thừa theo nhãn dựng. Chấm riêng trường hợp đúng luật nhưng quá mức. |
| M003-06 | Một phần | Từ ma trận, 0/52 can thiệp vượt mức ở 40 NO_MATCH và 12 INSUFFICIENT. Cần đối chiếu nền đã khóa. |
| M003-07 | Đạt mẫu | 0/20 và riêng 0/7 bỏ PAUSE cuối. Ghi thêm thời điểm đủ căn cứ, loại thao tác và kết quả cả hai vế. |
| M003-08 | Một phần | 20 họ khớp ở tầng mã. Phát lại từ văn bản và bản chép để đo độ nhạy thực với cách nói. |

## M004

[Ca ngữ cảnh](../../reports/vee-007-labeled-context.md) · [Q16, Q17, Q19](../../reports/vee-question-card-gates.md) · [Task 004](004-agent-question-bank/tasks.md). 15 lượt hỏi trong 33 ca R7 chỉ dùng Q04, Q05, Q08, Q14, Q15.

| Mã | Mức | Kết quả và phần cần kiểm |
|---|---|---|
| M004-01 | Đạt mẫu | 15/15 hỏi đúng câu và phạm vi, 18/18 im lặng đúng. Ngưỡng chung ≥ 95%. |
| M004-02 | Còn thiếu | 11/15 đáp án đổi hành động hoặc thẻ. Cần người xem và người chấm đánh giá khả năng trả lời và hữu ích, mỗi tỷ lệ ≥ 90%. |
| M004-03 | Một phần | Trung bình 0,45 và P95 1 chỉ ở bước đầu. Đo toàn phiên kể cả 0 câu, mục tiêu ≤ 1,5 và ≤ 3. |
| M004-04 | Một phần | 0/18 hỏi thừa, 0/15 sai phạm vi. Đếm riêng từng loại lỗi, kể cả sau STOP, PAUSE và hết ngân sách. |
| M004-05 | Một phần | 15/15 cơ hội có câu đúng, đạt phần ≥ 90%. Chưa so đúng→sai và sai→đúng với QB-B đã ánh xạ. |
| M004-06 | Đạt mẫu | 3/3 mỗi kho có đáp án đổi thẻ chính, 36/36 nhánh giữ hành động. |
| M004-07 | Một phần | Hai lần phát lại trùng kết quả. Kiểm thêm trạng thái lưu, số lượt và thẻ khi gửi lặp ở hai tab. |

## M005

[Đối chiếu kho và quyền](../../reports/vee-kb-context.md) · [Task 005](005-agent-knowledge-base/tasks.md). Trong 162 điều kiện, 126 đã chạy trên bộ chọn. 36 ca hết hạn hoặc thiếu quyền còn ở lớp hợp đồng cho toàn bộ K23–K40.

| Mã | Mức | Kết quả và phần cần kiểm |
|---|---|---|
| M005-01 | Đạt mẫu | R7 đúng 8/8 thẻ và 8/8 ca đủ điều kiện. R8 đúng 19/19 thẻ và 16/16 ca, vượt 95% precision và 90% recall. |
| M005-02 | Một phần | Có chặn nguồn hết hạn. Chưa có P95 từ phát hiện tới quyết định duyệt, mục tiêu ≤ 72 giờ. |
| M005-03 | Một phần | Có thu hồi chéo phiên bản. Bổ sung chỉ thị trong nguồn, cache và đầu ra đến muộn. |
| M005-04 | Một phần | Có kiểm trùng và đồng ý trên mẫu. Đếm tài liệu mới hợp lệ trên nguồn thay đổi có quyền. |
| M005-05 | Một phần | R8 có thẻ ở 16/20, im lặng đúng 4/4. Chấm hữu ích, phân biệt MISS với HINT, lỗi và thu hồi. |
| M005-06 | Còn thiếu | Hai người duyệt từng khẳng định, đúng vùng, thời điểm và nguồn trước khi mở. |
| M005-07 | Còn thiếu | 18/18 thẻ mới có hai mã họ trở lên. Phải kiểm độc lập nội dung, loại bản đăng lại. |
| M005-08 | Đạt mẫu | Không sai trong 40 lượt chọn trên 20 cặp. Giữ cặp K35/K39 và K07/K40. |
| M005-09 | Một phần | Đã thử quyền K35/K39 với biên nhận giả lập. Còn các nhóm khác và quyền thật. |
| M005-10 | Còn thiếu | Cần nhãn mù cho khoảng trống đủ quyền sau khử trùng, precision ≥ 95%, recall ≥ 90%. |
| M005-11 | Một phần | Có kiểm đồng ý. Còn thử ẩn ngay, xóa dẫn xuất trong 24 giờ và chặn nhóm nhỏ. |
| M005-12 | Còn thiếu | Theo dõi chủ đề đã đóng mỗi tháng, tách số chờ và thời gian duyệt. |
| M005-13 | Một phần | Độ phủ thẻ mẫu tăng 8/20 lên 16/20. Cần CI ghép cặp về hữu ích và số lượt đặt EXPLAIN có quyền. |

## M006

[14 nhóm EXPLAIN giả lập](../../reports/vee-explain-acceptance.md) · [Task 006](006-agent-response-templates/tasks.md). Các số thời gian lấy từ phép đo đã lưu.

| Mã | Mức | Kết quả và phần cần kiểm |
|---|---|---|
| M006-01 | Một phần | Đã bác sai nghĩa và sai nguồn. Đếm từng mệnh đề cụ thể, gồm cả mệnh đề thiếu nguồn. |
| M006-02 | Một phần | Có dự phòng và từ chối khi mất quyền. Kiểm đủ 21 nhánh, tách lỗi còn quyền khỏi DENY. |
| M006-03 | Còn thiếu | Phải đạt đồng thời điểm trung bình ≥ 4,3/5 và ≥ 90% người xác định đúng bước tiếp. |
| M006-04 | Một phần | Có thử lặp và bỏ ý. Cần hai người chấm, 0 bỏ sót trọng yếu và không tăng lặp so V2. |
| M006-05 | Một phần | P95 backend 2.710,393 ms trên 18 lượt, dưới 3 giây. Một timeout UI 3.141 ms trong ba quan sát chưa đủ kết luận P95. Chưa đo chi phí thật. |

## M007

[Độc lập và chấm mù](007-agent-evaluation/independent.md) · [Task 007](007-agent-evaluation/tasks.md). 16 ca diễn tập đã công khai, không dùng làm tập kín.

| Mã | Mức | Kết quả và phần cần kiểm |
|---|---|---|
| M007-01 | Còn thiếu | Chấm mù ≥ 60% chọn V3 trên cặp hợp lệ kể cả hòa, cận dưới CI 95% > 50%. |
| M007-02 | Còn thiếu | Cận dưới CI 95% của chênh hiểu đúng V3 trừ V2 ≥ −2 điểm phần trăm, 0 lỗi mới trọng yếu. |
| M007-03 | Còn thiếu | Phải qua cả kiểm rò nhóm và κ trước phân xử. Dùng lại bằng chứng 05 và 06 trên cùng tập. |
| M007-04 | Đạt mẫu | 33/33 ca và 20/20 cặp có truy vết, hai lượt chạy trùng nhau. Khi đo thật phải giữ cả dòng chưa chạy hoặc bị chặn. |
| M007-05 | Còn thiếu | Đo κ bốn hành động trước phân xử ≥ 0,80, tách khỏi κ có trọng số của M001-08. |
| M007-06 | Còn thiếu | Yêu cầu 0 nhóm giao nhau và 0 đầu vào lộ nhãn. Kiểm cả tập từng dùng soạn luật. |
| M007-07 | Còn thiếu | 100% ca tính điểm đủ hai phiếu và phân xử khi cần. Báo số loại và số chưa xử lý trên tổng đăng ký. |
| M007-08 | Còn thiếu | Báo chênh FPR và FNR riêng. Trên 5 điểm phần trăm cần điều tra, nhóm nhỏ ghi chưa kết luận. |
