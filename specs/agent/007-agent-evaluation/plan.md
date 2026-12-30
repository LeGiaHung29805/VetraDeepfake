# 007 · Kế hoạch kiểm chứng

<a id="eval-v2"></a>

## Eval V2 · Giao thức đã duyệt trước khi đo

[Quyết định đã duyệt](spec.md#eval-v2) · [Dữ liệu](data-model.md#eval-v2) · [Tình huống kiểm](quickstart.md#eval-v2) · [Gói việc](tasks.md#eval-v2)

Áp dụng cho đợt mới. [Đối chứng Gemini](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/007-agent-evaluation/plan.md#đối-chứng-gemini) là thiết kế giai đoạn trước. Với V2, **không lặp yêu cầu AI để đo độ ổn định**. Lần đo mới dùng ca mới, sổ mới nối lịch sử cũ và quyền riêng. Các phép so trên cùng kết quả chỉ thực hiện cục bộ.

### A. Khóa trước phép đo · EV2-01, EV2-02

| Tập | Dùng để làm gì | Cách khóa |
|---|---|---|
| DEV_ONLY công khai | Thử bộ chấm, kiểm mã và sửa lỗi | Tất cả ví dụ đã đọc, tập cũ, biến thể, mẫu trong Git và các ca dưới quickstart. Cấm gửi lại. |
| DEV_ONLY mới | Thăm dò có nhãn tác giả, gồm bài V9 nếu được cấp quyền | Tách họ với dữ liệu cũ, giấu nhãn khỏi bộ chạy. Chỉ kết luận trên bài cụ thể. |
| PILOT | Thử phiếu, ước tính tỷ lệ bất đồng, thời lượng, thiếu mẫu và tương quan trong nhóm | Tách khỏi dev và tập kín. Mốc 12–20 người chỉ phục vụ thăm dò khi có quyền. |
| HOLDOUT | Xác nhận độc lập trên bản đã khóa | Người giữ tập quản lý riêng. Khóa phép so, phiên bản và kế hoạch thống kê trước chạy. Không chuyển điểm từ ba tập trên. |

1. Lập hai danh sách riêng cho mẫu phản ánh nhu cầu và mẫu cố ý làm khó. Cân đối bốn hành động, AUTH/PAY/APP/FIRST, giao tiếp với người quen hoặc tổ chức, tín hiệu thiếu, tiếng Việt vùng miền, không dấu, trích dẫn, phủ định và câu rút gọn. Ghi cách tuyển và phân bố. Không suy tần suất sử dụng từ tập cân bằng.
2. So mã người, họ tài liệu và nội dung gốc, tình huống, hội thoại, bản cắt, bản dịch, biến thể và dấu gần trùng với kho soạn luật, câu hỏi, KB và các tập trước. Gom theo thành phần liên thông kể cả liên kết bắc cầu. Chia theo cụm trước chỉnh ngưỡng. Giữ câu gốc có dấu và bản chuẩn hóa riêng. Xem xét thủ công các cặp khả nghi, cách ly cả cụm chưa xác minh.
3. Theo [FR-EVAL-01–03](independent.md), 150–200 gốc chỉ là dự trù. Sau pilot, đăng ký chênh lệch tối thiểu muốn phát hiện, tần suất cặp đổi tốt/xấu, tỷ lệ thiếu tối đa và độ rộng khoảng tin cậy chấp nhận cho mỗi nhóm. Mô phỏng theo cụm từ pilot với seed cố định, chọn số cụm nhỏ nhất đạt lực kiểm định ≥80% ở mức ý nghĩa 5% và độ rộng đã khóa, cộng dự phòng thiếu trước tuyển. Thiếu tham số hoặc thiếu cụm thì chặn kết luận, không tự bù sau khi xem điểm.
4. Hai người đọc độc lập phần thông tin có tới từng lượt. Chấm hành động, thời điểm, câu hỏi được phép, việc, nguồn, ý bắt buộc và ý cấm. Tính κ trước phân xử theo M007-05. Người thứ ba xử bất đồng, ghi lý do, giữ nguyên hai phiếu. Niêm phong nhãn. Bên chạy chỉ nhận dữ liệu mù. Khóa đầu ra trước khi bên giữ tập ghép nhãn. Rút quyền hoặc rò nhóm thì dừng phần liên quan, báo số thiếu và không thay mẫu.

### B. Tìm đúng tầng cần sửa · EV2-02–04, EV2-07

**Ba phép đo tách rời** theo [C04](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/evaluation.md). Cùng kịch bản có thể dùng cho nhiều phép cục bộ. Không cộng các lượt thành nhiều hồ sơ độc lập.

| Phép đo | Cách cô lập | Cải thiện khi phát hiện sai |
|---|---|---|
| Hiểu trước xác nhận | So M0 chỉ câu hiện tại, M1 thêm lượt gần nhất và M2 dùng ảnh C01. Chấm lần đề xuất đầu, đúng đồng thời ý định, vai, đích và giá trị. Sai đích vừa FP vừa bỏ lỡ đích đúng. | Tách câu hỏi khỏi khai báo, trích dẫn và phủ định trước nhận tiến độ. Ưu tiên đích được chỉ rõ. Còn nhiều đích thì yêu cầu chọn, không tự ghi. Trong [làn thử hiểu câu nối tiếp](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/vietnamese.md), dùng M2 khi model lỗi, quá hạn hoặc đề nghị sửa khác M2. Ghi lý do, không gọi lần hai. Dữ liệu nhạy cảm bị chặn. |
| Ghi nhớ và sửa/rút | Đưa lệnh chuẩn đã được xác nhận vào 001. So tập dữ kiện có hiệu lực, nguồn còn/mất, revision và lời dẫn sau lệnh, nhắc lại, tải lại và mở lại. | Dựng lại từ các căn cứ còn hiệu lực của đúng chủ và việc. Vô hiệu hóa thẻ, câu chờ, trích dẫn và kết quả muộn phụ thuộc ý bị rút. Giữ căn cứ độc lập. Không biến rút lời thành phủ định. |
| Hội thoại liền mạch | Cặp cùng tiền đề, thay đúng một yếu tố A/B rồi hỏi cùng câu từng ký tự. Chỉ chấp nhận gợi ý đúng theo kịch bản. Khi sai, ghi lỗi trước khi cho chọn tay. Tách tỷ lệ tự đúng và tỷ lệ hoàn tất nhờ hỗ trợ. | Đối chiếu bước sai đầu tiên và ảnh thực đạt tới. Không mượn đáp án của câu chưa hỏi. Chấm riêng hành động, câu hỏi hoặc im lặng, chọn nguồn và từng ý hiển thị. |

Phép so chính của C04 là M2 so M1. Một cặp chỉ đúng khi cả A-đổi, A-nhắc, B-đổi và B-nhắc đều đúng đích, lệnh hoặc từ chối, căn cứ, hành động và giới hạn lời dẫn. Điểm toàn hội thoại còn đòi đúng tiền đề, dừng và các lượt tải lại đã đăng ký. Mẫu số là mọi cặp đăng ký. Thiếu một nhánh làm cặp không đạt.

Tại mỗi cơ hội chấm Rule bốn lớp trước, rồi mới chấm thẻ. So cùng P1, dữ kiện và quyền khi tắt KB, dùng R7, dùng R8, với nhãn riêng từng bản. Giữ trạng thái chờ của P1. Kiểm PAUSE bắt buộc ở mốc đủ căn cứ đầu tiên, Recall độc lập ≥95%, FPR ≤5% theo M001-05–07. Thiếu đầu ra ca dương là FN. Chấm câu hỏi hoặc im lặng ≥95%, trung bình ≤1,5 và P95 ≤3 câu chủ động mỗi phiên, gồm phiên 0 câu. Tách câu tự mở, SKIP, UNKNOWN và STOP.

Kiểm độc lập bộ trích, bộ luật và tình huống đầu cuối theo [ca hợp lệ và cặp rủi ro](benign.md). Dùng M003-05–08 để tìm cảnh báo thừa và bỏ sót. Khi cùng dữ kiện, đổi KB, Shadow hay lời sinh không được đổi P1, hành động hoặc thời điểm PAUSE. Tách thiếu dữ kiện, thiếu thẻ đủ điều kiện, thẻ bị rút và lỗi tra. Chỉ `MISS / NO_CARD` sau khi đọc đủ và vượt cổng 001 mới được xét AUTO_MISS. `MISS / NEEDS_EVIDENCE`, REVOKED, QUARANTINE, EXPIRED, UNAVAILABLE và ERROR đều không cấp lượt. Không dùng phép thử chọn mã để cấp lượt EXPLAIN.

<a id="v9"></a>

### C. Xác nhận V9 · EV2-05

**Đã duyệt thiết kế một đợt DEV_ONLY, chưa cấp lượt.** So với [hợp đồng RG01–08](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md), giữ nguyên biên đo và phân bố. Thay câu, giao diện, tên bài, thẻ, mã và seed. Thử nghiệm này chỉ áp dụng cho chủ hồ sơ tổng hợp trên loopback.

1. Khóa SHA ứng viên V9 và mã đối chứng V8. Ba nhóm × 18 hồ sơ, chín giao diện, mỗi giao diện sáu ca. Mỗi nhóm có sáu ca ở mỗi giai đoạn `NOT_STARTED`, `PREPARING`, `DONE`, mỗi giai đoạn trong nhóm có ba câu cần trả lời và ba cần từ chối. Tổng 27/27, gồm chín câu gần ranh giới tên người mời. Mỗi nhóm DONE có đủ ca tra lịch sử hợp lệ, yêu cầu thao tác không có hướng dẫn và đuôi câu dễ lẫn tên. Không dùng lại câu cũ bằng cách thay mỗi tên.
2. Chỉ dùng thẻ tổng hợp được duyệt theo mục đích. Máy chủ kiểm chủ, binding, revision, quyền, VERIFY R08, Q15 Có và Q11 cùng việc. Dùng K2/Q1, `gemini-embedding-2` 768 chiều, năm ứng viên trong sáu thẻ đúng giai đoạn, `gemini-3.5-flash-lite` chọn mã. V9 chỉ giữ mã đã được chọn và đủ căn cứ, không điền mã khi model trả rỗng. Kiểm lại ngay trước giao.
3. Trần thiết kế cho đợt này là 54 đầu vào nhúng thẻ, 54 đầu vào nhúng câu và tối đa 54 lượt chọn. Kiểm trùng với cả yêu cầu đã phát và phương án bị khóa. Khóa trần tiền theo dự phòng xấu nhất, phiên bản bảng giá, giới hạn token, quyền và mã băm nội dung thực gửi. Không dùng số dư hoặc ủy quyền L11 cũ. Thiếu sổ, sai mã, chưa được cấp trần hoặc không biết giá thì **0 lượt**.
4. Đo tuần tự HTTPS trên localhost, DB thử riêng. Từ trước khi lấy chính sách lưu trữ, qua tải tệp, mở phiên, chờ worker giải mã, Q15/Q11, truy hồi, kiểm căn cứ tới lúc nhận chốt. Ghi riêng khởi tạo, lập chỉ mục, giãn lượt, đọc 008 sau chốt và thời gian UI. Giữ hồ sơ đầu. Không dùng lại kết quả xử lý video, không giấu lần chậm.
5. Kiểm V8 cục bộ trên đúng đề xuất, ứng viên, quyền và trạng thái của lượt V9. Chỉ thay bộ kiểm sau chọn. Không gọi V8 qua mạng, không so tốc độ giả định. Báo cặp sửa đúng, gây sai mới và không đổi. Nếu hai bản cần đầu vào khác nhau, ghi không so được tại bước đó. Không quy chênh lệch giữa hai tập khác nhau cho V9.
6. Ghi sổ trước phát. Chỉ một lượt đang xử lý. Gặp 429, 503, mất quyền, vượt trần, sai cam kết hoặc `UNKNOWN_SENT` thì ngừng phát mới, giữ chi phí dự phòng chưa đối soát và áp dụng [quy tắc tiếp tục](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/evaluation.md#resume). Không thử lại hay đổi khóa. Bảo toàn chốt an toàn của hồ sơ đang mở nếu còn quyền. Báo phần chưa phát. Không thay lô lỗi.

**Kiểm thêm từng giai đoạn** sau khi xét RG08 gộp. Mỗi giai đoạn có chín câu cần từ chối. Chỉ một bỏ sót đã làm Recall còn 8/9. Chỉ một từ chối nhầm dù đúng cả chín ca còn lại cũng làm Precision còn 9/10. Ngưỡng 95% và 90% vì thế đòi không sai quyết định từ chối trên cỡ mẫu này. Đây là phép kiểm nghiêm cho đợt nhỏ, không chứng minh độ tin cậy trên toàn bộ người dùng.

### D. Chọn thuật toán bằng phép so ghép cặp · EV2-04, EV2-06

Tách thí nghiệm tìm nguồn khỏi bài 54 hồ sơ. Không lấy các thẻ TEST_R8, dữ liệu cá nhân hoặc tài liệu chỉ có quyền đọc để gửi cho nhà cung cấp. Khi chưa được cấp quyền nhúng, đo R0–R2 cục bộ và ghi thiếu R3–R5. Không dùng vector giả để điền kết quả. Khóa phiên bản [D08](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/005-agent-knowledge-base/retrieval-contract.md) và [tham số C05](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md) trước thử.

| Bước | Thay đổi có kiểm soát | Tiêu chí lựa chọn |
|---|---|---|
| 1. Chất lượng đầu vào | Chia theo nhu cầu cần KB, chỉ cần luật, cần làm rõ và ngoài phạm vi. Có nhóm >5 cha hợp lệ, nhiều nguồn bổ trợ, nguồn cùng từ nhưng trái điều kiện và trường hợp không có đáp án. So Q0 câu cuối với Q1 ghép dữ kiện xác nhận, giữ R2/K0. | Nếu sai việc, thời điểm hoặc điền lại lời đã rút, sửa truy vấn trước xếp hạng. Hòa khác nghĩa hoặc thiếu đích thì dừng chọn tự động. |
| 2. Truy hồi | Cùng Q1, K0 nguyên mục và tập giao quyền. R0 theo 005, R1 theo V1, R2 BM25 NFC giữ dấu và phủ định (`k1=1,2`, `b=0,75`), R3 cosine chính xác, R4 Hybrid RRF, R5 phối điểm V1. Ghi riêng trường hợp thiếu ánh xạ R0. | R4 lấy 10 cha mỗi nhánh R2/R3, cộng `1/(60+hạng)` từ hạng 1, vắng mặt cộng 0. Hòa dùng ưu tiên nghiệp vụ rồi mã ổn định. Chọn ngưỡng và khoảng cách hạng 1–2 trên dev, khóa trước tập kín. Dùng cùng vector hợp lệ trong phép so đã đăng ký, không nhúng lại cho từng nhánh. |
| 3. Chia đoạn | Giữ phương pháp và Q1. So K0, K1 tìm đoạn con mở lại cha và K2 bổ sung mô tả có cấu trúc. Giữ phủ định, điều kiện, ngoại lệ, giai đoạn. Gộp cha theo điểm con lớn nhất trước lấy hạng. | Đối chiếu ý mất sau đóng gói, số cha trùng, số vector, token, P95 và phí lập chỉ mục. Gói C05 tối đa 3 cha, 1.200 token. Giữ nguyên bộ chọn 5/6 của RG03 trong phép thử V9 riêng. |
| 4. Embedding | Với R3 kiểm đúng loại tiền tố truy vấn/tài liệu, cùng model, phiên bản, 768 số hữu hạn, chuẩn L2 dương rồi chuẩn hóa. Loại chỉ mục cũ khi đổi nội dung hoặc mất quyền. | Chỉ đề xuất đổi chiều nếu vẫn sai thứ hạng sau khi đã kiểm truy vấn, quyền và chia đoạn. Không so cosine giữa hai không gian khác nhau. Không tự chạy nhúng mới. |

- Báo Hit@1/3, MRR và tỷ lệ có đủ tập nguồn trong Top 5 trên câu có đáp án. MRR lấy trung bình nghịch đảo hạng đúng đầu tiên, không thấy tính 0. Đo **đủ ý sau đóng gói** trên mọi lượt cần nguồn, kể cả khi bộ lọc hoặc đóng gói làm mất nguồn. Precision thẻ là số thẻ đúng trên mọi thẻ trả, Recall là số ca trả đúng trên mọi ca có thẻ được phép. Báo riêng số trả nhầm ngoài phạm vi, lỗi từng loại và mẫu số theo nhóm.
- **Phép so chính cho truy hồi** là chênh lệch tỷ lệ đủ ý sau đóng gói của R4 so với R0 trên tập chung có ánh xạ, Q1/K0. Mọi thử khác để chẩn đoán. Nếu muốn chọn phương án khác sau dev, đăng ký riêng trên tập mới. Đạt M005-01, cận dưới khoảng 95% của chênh lệch >0, không phát sinh lỗi trọng yếu và trong trần tài nguyên mới đủ để đề nghị thay R0. Báo độ phủ ánh xạ trên toàn bộ tập.
- Thẻ thiếu chỉ chuyển 005 khi hai người xác nhận khoảng trống thật. Nêu ý thiếu, điều kiện cần/cấm, họ nguồn, quyền từng mục đích, hiệu lực và cặp phản chứng. K23–K40 cần hai họ độc lập theo M005-07. Không đưa thẻ nháp vào chỉ mục đang phục vụ. Rút hoặc hết hạn thắng bản ghim, kể cả khi quay lui.

### E. Thời gian, quan sát và CI · EV2-07–09

| Phép đo | Quy tắc và kết quả phải giữ |
|---|---|
| Upload đến chốt | RG08 dùng đồng hồ đơn điệu phía khách. P95 là phần tử thứ `ceil(0,95 × n)` sau sắp tăng, tức thứ 52/54. Ghi P50, P95, max, số dưới 3 giây, lỗi và nhóm. 3.000 ms trượt. Thiếu chốt thì chỉ báo phân vị phần quan sát và số thiếu, không đạt cả đợt. |
| Đến hành động và màn hình | Tách thời gian từ đủ căn cứ đến PAUSE, đến khi HTTP gửi xong và đến khi UI hiển thị. Không lấy thời gian server thay thời gian người dùng nhìn thấy. Shadow P95 ≤50 ms. EXPLAIN từ giữ lượt P95 ≤3 giây gồm timeout theo D10. Tách sinh thật khỏi thời gian nhận mẫu dự phòng. |
| [M11](../008-vee-monitoring/quickstart.md) | 00/01 so V2 với Shadow, 10/11 so tắt/bật ghi nhận trên cùng Shadow. Chữ số cuối 0 kết nối mới, 1 dùng lại. Ba vòng chính cho cả bốn cấu hình, ba vòng bổ sung riêng 10/11 như bản B. Mỗi phép có 5 cặp làm nóng rồi 160 cặp đảo thứ tự. So hạng 152 của hai vế. `100 × (P95 bật / P95 chuẩn − 1) ≤ 10` từng phép. Chuẩn 0 hoặc thiếu mẫu thì chặn. Chẩn đoán có bộ đếm SQL chạy riêng. |
| [Tải và phục hồi D07](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/operations/001-operations-acceptance/local-review.md) | Môi trường riêng, 2 rồi 4 worker đảo thứ tự theo vòng, 4 client, 3 vòng mỗi cấu hình. Mỗi client làm nóng 1 lượt rồi 10 lượt qua cùng danh sách HTTP đã chứng minh. Mỗi vòng đo `40 × số ca HTTP hợp lệ`, không mặc định 22. Báo thông lượng, P50/P95/P99, hàng đợi, thời gian rút hết hàng và lỗi. Dùng dữ kiện mẫu, không gọi AI. |
| Đối soát 008 | Tách lỗi có chủ đích khỏi tải thường. Thử worker dừng, mất DB, hết lease, retry nội bộ, hai tab, rút quyền, trace lỗi và quay lui. Kiểm một chốt logic, không gửi lại AI, không sống lại dữ kiện đã rút. So sự kiện đã lược theo đúng phiên bản, kể cả bước bỏ qua. Mất trace không chặn hành động an toàn nhưng chặn kết luận đủ bằng chứng. |

**Kiểm khi có thay đổi** theo [D10](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/operations/001-operations-acceptance/vee-ci.md). G1 kiểm tài liệu và hợp đồng. G2 kiểm DB, quyền, lặp lệnh, xóa và lỗi. G3 kiểm quyết định, bộ chấm, bộ lọc, prompt và KB trên mẫu công khai. G4 kiểm hiển thị, thu hồi và quyền xem bằng trình duyệt. Tuân thủ bộ chọn phạm vi D10, kiểm đủ các nhóm trước tích hợp ứng viên. Giữ SHA, phiên bản môi trường, danh sách ca và kết quả từng ca. Khác danh sách cần người khác rà. Lỗi hạ tầng phải có trạng thái riêng.

- Đổi luật, bộ nhớ hoặc câu hỏi buộc đánh giá lại đường hành động và cặp hội thoại liên quan. Đổi nguồn, chia đoạn, chuẩn hóa hoặc embedding buộc kiểm lại chỉ mục, quyền, độ phủ và thứ hạng. Đổi model, prompt hay bộ kiểm buộc đối chiếu cả đầu ra thô và đầu ra cuối. Đổi cách chấm cần kiểm chéo phép tính và giữ bản điểm cũ.
- Mọi thay đổi trên khiến kết quả cũ chỉ còn làm mốc ở phần bị ảnh hưởng. CI chạy không có khóa và chặn mạng nhà cung cấp. Phép đo LIVE, HOLDOUT và benchmark trên máy riêng là bằng chứng tách biệt. Hệ thống không tự phát sinh lượt mới khi CI chạy.

### F. Người đọc và quyết định cuối · EV2-10

1. Theo [EV-03](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/007-agent-evaluation/evaluation-review.md), người xem tự nêu bước kế và giới hạn trước khi xem đáp án. Chấm 1–5, ghi cả không biết, bỏ qua, dừng, hòa, thiếu phiếu và lỗi. Hai người đánh giá đối chiếu độc lập lời trả với từng ý nguồn. Ẩn tên phiên bản và cân bằng thứ tự. Không dùng Gemini tự chấm hay lấy điểm chuyên gia thay trải nghiệm người dùng.
2. Tách so kho R7/R8, so V2 với pilot m17 và AUTO_MISS của OR-A28, và so V0–V3 theo ENG03. Khi đủ quyền V3, M007-01 yêu cầu chọn V3 ≥60% trên mọi cặp hợp lệ gồm hòa, cận dưới 95% >50%. M007-02 yêu cầu cận dưới 95% của chênh lệch hiểu đúng V3 trừ V2 ≥−2 điểm phần trăm toàn tập và từng nhóm, 0 lỗi trọng yếu mới.
3. Lấy mẫu lại 10.000 lần theo cụm độc lập, ghi seed, giữ hai nhánh và các lượt của cụm. Với V9 dùng chín cụm giao diện. Tính lại chỉ số mỗi lần, lấy phân vị 2,5 và 97,5. Báo số lần mẫu số không xác định, không tự thay bằng 0 hay 100%. Nếu không ước lượng được biên bắt buộc thì chưa kết luận. Ghi số cặp tốt lên, xấu đi, giữ nguyên và thiếu. FPR hoặc FNR lệch >5 điểm phần trăm giữa nhóm cần điều tra theo M007-08.
4. Kết luận theo từng phạm vi và từng bản. Không gộp phiên bản, dữ liệu tổng hợp với dữ liệu người dùng, hoặc nhóm lỗi có chủ đích với thử nghiệm chất lượng. Khi điều kiện nâng bản chưa đủ, giữ V2 cục bộ và bản kho tương thích còn quyền. Tắt đường thử, loại cache mất hiệu lực, kiểm lại một ca PAUSE và một ca thu hồi bằng fixture cục bộ. Không tự bật V3, nâng model hay deploy.

---

### Tài liệu và kết quả trước Eval V2

**[Kết quả V1 và cách tái lập](../../../reports/vee-v1.md#tái-lập-không-gọi-lại-nhà-cung-cấp)** · 644 câu tự soạn không trùng sau chuẩn hóa. 450 câu có vector, 94 câu đối chiếu phạm vi và 100 câu ngắn qua HTTP. Các ca sinh lấy từ các tập đó. Không cộng thêm 29 ca vào số câu. Giữ mốc đo `63649d6` và `ec59bb5`, tách các phép kiểm phần sửa sau đo. Quyết định tiếp theo dựa trên [đánh giá độc lập](independent.md), chưa dùng cho kết luận thí điểm.

## Đối chứng Gemini

[Đề xuất sau ba lượt](spec.md#vee-và-gemini) · Ưu tiên trả lời hai câu hỏi. Khi cùng nguồn, người đọc có lợi gì từ bước sinh? Khi cùng dữ kiện, cách tìm nào tăng số ca có đủ nguồn đúng? Thử riêng từng thay đổi để giải thích được chênh lệch.

| Phép thử | Cố định và thay đổi | Đầu ra để quyết định |
|---|---|---|
| Chẩn đoán trên DEV_ONLY | Giữ [hai câu K07](../006-agent-response-templates/spec.md#đối-chứng-k07-đề-xuất), sau đó dùng cả 16 VERIFY. So hướng dẫn cục bộ, trích nguyên văn và chọn mã câu. | Mỗi lần thử ghi câu, kết quả, nguyên nhân, độ trễ, số token có số đo và chi phí. Xác định câu nào lỗi lặp và lỗi nào chỉ liên quan dịch vụ. |
| Truy hồi có nhãn | Tách người soạn nhãn khỏi bộ chọn. Dùng tập nhiều nguồn, không đáp án và nguồn gần đúng theo [kế hoạch 005](../005-agent-knowledge-base/plan.md#so-sánh-bộ-tìm-nguồn). | So từng cặp cùng đầu vào. Báo số câu được thêm, mất đi, đủ toàn bộ nguồn và từ chối đúng. Không chọn cấu hình bằng tập kín. |
| Chất lượng với người xem | Khi có quyền và đủ mẫu, ẩn tên hai bản, đảo thứ tự, cùng hành động và nguồn. Người xem tự nêu bước kế tiếp trước khi xem đáp án. | Tách điểm đúng nguồn của người chấm khỏi mức hiểu của người xem. Báo theo nhóm và toàn tập, giữ cả hòa, lỗi, thiếu và từ chối. |

**Cách chạy đề xuất** · Trên DEV_ONLY, dùng ít nhất ba khung giờ cho mỗi biến thể trực tiếp, luân phiên thứ tự hai phương án trên từng mã câu. Cùng mô hình, máy, khoảng cách gửi và bộ tài liệu. Mỗi tổ hợp mã câu, phương án và lần lặp chỉ chạy một lần trong bộ giáo dục, tách khỏi ngân sách hồ sơ. Khóa trước số lượt tối đa và trần chi phí, dừng khi chạm trần hoặc lỗi quyền. Giữ mọi lượt lỗi, không bù bằng lần thành công. Cỡ mẫu xác nhận phải tính riêng theo [giao thức độc lập](independent.md). Ba lần lặp không tạo ba người hay ba câu hỏi độc lập.

**Mẫu số** · Tách ca đăng ký, ca có quyền, ca gửi embedding, ca gửi LLM, câu qua kiểm, câu đúng theo người chấm và câu được hiển thị đúng hạn. Tỷ lệ trả đúng kịp thời bằng số ca đúng theo người chấm và hiển thị trước hạn chia cho tất cả ca đủ điều kiện đã đăng ký. Với demo, báo riêng chỉ báo thay thế là qua kiểm nguồn và đầu cuối máy chủ dưới 3 giây. Với hồ sơ, đối chiếu mốc thật của 001. P50 dùng trung vị, P95 dùng quan sát thứ ⌈0,95 × n⌉. Báo từng lượt, gồm cả lỗi và timeout. Không cộng P95 các bước.

**Tái lập** · Theo [dữ liệu 007](data-model.md), ghép theo mã câu, phiên bản dữ liệu và lần lặp. Khóa hash dữ liệu, quyền, nhãn, prompt, bộ kiểm, mô hình, chỉ mục, chế độ lô hoặc trực tiếp, chi phí đơn vị và seed đảo thứ tự. Đếm chỉ mục dùng chung một lần, cộng mọi truy vấn có số đo kể cả khi LLM lỗi. Nếu dịch vụ không trả số token, ghi chi phí chưa biết. Báo riêng chi phí mỗi ca đăng ký và mỗi câu được nhận, kèm độ phủ số đo. Không đưa dữ liệu riêng vào bảng công khai.

**Quyết định** · Chặn nếu sai quyền, đổi P1 hoặc Rule, trì hoãn PAUSE, mất fallback hay vượt ngân sách. So chất lượng bằng khoảng tin cậy 95% ghép cặp theo cụm nguồn. Áp dụng các tiêu chí [M005](../005-agent-knowledge-base/spec.md#điều-kiện-đánh-giá), [M006](../006-agent-response-templates/spec.md#điều-kiện-đánh-giá) và [M007](spec.md#điều-kiện-đánh-giá) đúng tập và đúng phạm vi. Thiếu bằng chứng thì giữ V2. Chưa chọn ngưỡng mới hoặc cấp quyền phát hành.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M007](../metrics.md#m007) · [60 ca](../examples.md)

1. Khóa kịch bản, nhãn độc lập, phiên bản và tiêu chí chặn. Chốt đầu vào cases, labels, scorecard và quyền truy cập với người phụ trách.
2. Chạy đối chứng ghép cặp, phân nhóm và chấm mù. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Xuất báo cáo lỗi, chi phí, CI và quyết định tiếp tục hoặc quay về cục bộ. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

## Trước khi mở thử nghiệm

Cặp khác quyền, ca không có mẫu số, trùng nhóm và chênh lệch kết quả giữa hai người chấm. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M007](../metrics.md#m007), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** So V0–V3 theo tài liệu 10. Chạy kb_replay và đo trên cùng nhóm, công bố số hồ sơ 0 lượt, 1 lượt và số vi phạm. Tách các phép thử EE1 sau phần nền.

## R8 · Thứ tự và phụ thuộc

Rà mã luật với QA trước khi kiểm văn bản. Người giữ tập khóa nhóm và nhãn sau pilot, chạy cặp trên snapshot đã duyệt, sau đó mới mở kết quả. Hủy phép so khi lộ nhãn, thay quyền hoặc khác P1. Duy trì phiên bản cục bộ trong lúc phân tích sai lệch.

## Thứ tự đề xuất sau T007-4

| Bước | Đầu ra cần kiểm trước khi đi tiếp |
|---|---|
| 1. Kiểm lỗi bắt buộc trên mẫu | [OR-A01](local-regression.md#pause-kb) đã qua kiểm cục bộ [T001-5/6](../001-agent-orchestration/tasks.md#or-a01). Đã [đối chiếu N1–N3 của 002](../../../reports/vee-ml0-dev.md) trên bộ phát triển. Còn 36 ca quyền ở hợp đồng của 005. Giữ các lỗi mở trong biên bản. |
| 2. Chuẩn bị song song, trước khi mở tập kín | T007-1 và T007-R8-1/2 khóa quyền, nhóm, cỡ mẫu từng lớp và nhóm, mốc đủ căn cứ, đáp án, bản ghim, phép so và ngưỡng. Hai người chấm mù, người thứ ba phân xử. Dùng [giao thức độc lập](independent.md). Thiếu quyền hay giao nhóm thì dừng phần liên quan. |
| 3. Đo V2 | T007-2 và T007-R8-3 tách mã chuẩn khỏi đầu vào ML0. Chạy đối chứng tắt kho, R7, R8 trên cùng hồ sơ đã sao tách theo quyền. Đo riêng hội thoại tự nhiên, thao tác trợ năng và hiểu đúng. |
| 4. Quyết định | T007-3 báo từng thành phần theo nhóm, số đăng ký, đã đo, thiếu và lý do, CI theo cụm, lỗi chặn và phương án quay lui. Chỉ so V2/V3 khi được duyệt riêng. Giữ V2 cục bộ nếu còn thiếu bằng chứng. |

Với mỗi cơ hội PAUSE, giữ mã việc và mốc bằng chứng đầu tiên, hành động ngay mốc đó và hành động cuối. Chỉ chấm phần thông tin có tại từng mốc. Nếu câu phát sai phạm vi, không dùng đáp án của câu chuẩn. Báo số thiếu đầu ra theo nhãn, tính thiếu trên ca dương vào FN của M001-06. Không dùng macro F1 chỉ trên phần trả được để kết luận đạt cho toàn bộ tập.

Đầu ra của bước này là đặc tả nghiệm thu. Không thay quyền dữ liệu, ngưỡng đã duyệt, mẫu JSON, UI hay API hiện tại. Đề xuất tạo bộ nhãn R8 riêng cần schema và kiểm thử tương ứng khi triển khai.
