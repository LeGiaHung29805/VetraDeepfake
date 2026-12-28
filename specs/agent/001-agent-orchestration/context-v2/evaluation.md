# C04 · Đánh giá hội thoại nhiều lượt

[P1 · FR-010–012 · SC-002–007](spec.md) · [Mười hai cặp duyệt](quickstart.md) · [Ngưỡng đang áp dụng](../../metrics.md) · [Quy trình đánh giá độc lập 007](../../007-agent-evaluation/independent.md)

**Đã duyệt thăm dò ngày 28/12/2026.** [Biên bản](../../../../reports/vee-context-v2.md) phân biệt tập tổng hợp mới, tách khỏi lịch sử, với tập nghiệm thu hai người chấm. Chưa đủ điều kiện gắn `INDEPENDENT`. Thiết kế dùng một cặp làm đơn vị chính. Hai nhánh dùng tiền đề giống nhau, khác một thay đổi có chủ đích và kết thúc bằng chính câu nhắc lại đó. Một nhánh sai là cả cặp sai. Bắt buộc kiểm cả trường hợp đáp án cuối đúng nhưng cách gán dữ kiện trung gian sai.

<a id="pair"></a>

## Dữ liệu và nhãn cần chuẩn bị

| Trường | Ràng buộc |
|---|---|
| `Pair.family` | Một nhóm gồm tình huống gốc, người, nguồn, mẫu, biến thể giọng văn, bản dịch, hai nhánh và ca gần trùng. Tách nhóm trước chia tập. Không dùng mã gợi đáp án. |
| `Pair.prefix` | Cùng sự kiện theo thứ tự, bằng chứng máy được phép, lệnh xác nhận chung, câu còn mở và quyền. Tạo hai hồ sơ tách biệt từ cùng tiền đề. Không sao chép token, khóa hoặc lịch sử của hồ sơ thật. |
| `Pair.delta` | Nhánh A và B đổi đúng một yếu tố kiểm soát như sửa so với rút, chủ thể, mốc hoặc việc. Ghi trường nào phải đổi, trường nào phải giữ. |
| `Pair.probe` | Câu tiếp theo giống từng ký tự, không để lộ đích đúng. Kiểm thêm sau tải lại. Phân biệt phép thử cần đổi trả lời với phép thử phải giữ nguyên hành động dù căn cứ đổi. |
| `Pair.gold` | Nhãn kín theo lượt gồm ý định, đích, giá trị, lý do từ chối chấp nhận được, lệnh được phép, ảnh sau lệnh, ID phải mất/còn, luật, hành động, câu hoặc im lặng, thẻ có thể chấp nhận, ý bắt buộc/cấm và nguồn. Không chấm bằng so khớp nguyên văn. |
| `Pair.rights` | Nguồn gốc, quyền dùng riêng cho từng mục đích và nhà cung cấp, ngày hết hạn, phiên bản, hash, người giữ nhãn. Khi mất quyền, chặn cả bản sao và phần dẫn xuất. |

**Ba tầng dữ liệu.** Các ví dụ công khai trong [quickstart](quickstart.md) dùng để duyệt và làm hồi quy. Bộ dev riêng dùng chỉnh ngưỡng và ước lượng phương sai. Tập kín phải có nguồn mới, không lặp họ với hai tầng trước. Bộ giáo dục 44 câu, 644 câu tổng hợp V1, 24 tình huống OR, 16 dòng diễn tập 007, ví dụ từ hệ thống tham chiếu và nội dung đã đọc ở đây đều không đủ điều kiện làm tập kín mới. Số liệu cũ chỉ dùng làm mốc, không phát lại các phiên đó.

Hai người chấm trước khi xem dự đoán và chưa thấy phiếu của nhau. Khóa nhãn và tập trước chạy. Người thứ ba xử bất đồng. Ghi tỷ lệ nhất trí và Cohen κ trên bốn hành động trước phân xử, mục tiêu ≥0,80. Không đủ biến thiên để tính κ thì công bố không xác định. Không đưa kết quả mô hình vào đáp án. Phân tích riêng mẫu đại diện và mẫu cố ý làm khó. Dự trù 150–200 gốc độc lập theo 007 để ước lượng nguồn lực. Chốt số mẫu sau pilot theo tỷ lệ cặp bất đồng, chênh lệch tối thiểu cần phát hiện, mức ý nghĩa 5%, lực kiểm định 80% và phụ thuộc theo nhóm.

## Không lẫn ba cách chấm

1. **Hiểu trước xác nhận.** Đóng băng ảnh trước lượt. Đưa đúng văn bản và đích hợp lệ, chấm ngay đề xuất đầu tiên. Không bơm đáp án đúng vào bộ phân tích. Một lần gợi ý sai nhưng người dùng sửa lại vẫn là lỗi hiểu.
2. **Chuyển trạng thái.** Cấp lệnh chuẩn đã được gắn nhãn vào 001 để cô lập việc ghi, sửa và rút. Kiểm đúng tập dữ kiện, nguồn, quyết định, câu, thẻ và lời sau lệnh. Ghi rõ đây là phép thử có lệnh chuẩn, không dùng để tính chất lượng G1.
3. **Chạy liền mạch.** Chỉ chấp nhận đề xuất khớp ý định trong kịch bản. Sai thì từ chối hoặc dùng lựa chọn thủ công đúng như kịch bản đã khóa. Không âm thầm thay dự đoán bằng đáp án chuẩn. Giữ cờ lỗi ở lượt sai, công bố riêng tỷ lệ tự đề xuất đúng và tỷ lệ hoàn tất sau trợ giúp. Sinh và retrieval được chấm trên trạng thái hệ thống thực sự đạt tới.

Mỗi cặp có bốn lượt quyết định A-đổi, A-nhắc, B-đổi, B-nhắc. “Đổi” gồm cả từ chối thay đổi đúng khi đang mơ hồ. Lượt đúng cần đồng thời đúng đích, loại thay đổi hoặc từ chối, tập căn cứ, hành động và giới hạn hiển thị. Nếu hành động giống nhau nhưng một nhánh lặp lời đã rút, cặp vẫn trượt. Báo thêm đúng toàn bộ từ đầu, kể cả tiền đề, dừng, tải lại hoặc mở lại đã đăng ký.

<a id="dev-followup"></a>

## Đợt dev đo câu hỏi nối tiếp trước và sau

Chủ dự án duyệt thử [Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) ngày 28/12/2026 trên ca tổng hợp mới, Free tier đã kiểm, trần chi trả **0 USD**. Đây là đợt phát triển riêng của C02 và C04. Không mở lại các phiên V1, C04–C05 hoặc G1 Lite trước. Không nhúng lại hay đo lại RAG.

1. [Khóa đợt](../../../../scripts/vee_context/followup/study.py) `ctx-fu-261228-dev01` với 8 họ, mỗi họ hai nhánh. Hai nhánh bắt đầu từ cùng ảnh, có lượt khai hoặc từ chối khác nhau, sau đó hỏi cùng câu trên hai ảnh đã cập nhật khác nhau. Bốn đối chứng kiểm giả định, trích dẫn, ngoài chủ đề và nhiều đích. Tổng 36 ảnh phát ngôn khác nhau, 28 câu khác nhau sau chuẩn hóa, 16 lượt hỏi tiếp. Kiểm chính xác và gần trùng ở ngưỡng 0,90 với tập cũ. Nhãn do một người soạn, tách khỏi đầu vào, không có phân xử độc lập.
2. Đối chiếu M2 cũ, M2 mới, Lite với chỉ dẫn G1 gốc, Lite với chỉ dẫn mới và Lite mới có [M2 dự phòng](vietnamese.md#followup-v2). Mỗi biến thể Lite nhận cùng phát ngôn NFC và danh sách đích ở một lượt, không có nhãn hay lịch sử thô. Bản mới thêm độ dài NFC để kiểm vị trí căn cứ. Cùng model, phiên bản, schema, bộ kiểm và hạn nhận 10 giây, tối đa 512 token ra. Một lượt gọi cho mỗi tổ hợp ảnh và biến thể. Xen kẽ thứ tự bằng seed `28122026`, mỗi biến thể đứng trước 18 lần. Khi xét dự phòng, dùng lại kết quả của chính ảnh đó, không phát lượt mới.
3. Trước khi gửi, ghim dấu nguồn, phiên bản mã, 130 biên nhận cũ và danh sách 72 yêu cầu mới. Chỉ một khóa của dự án đã xác minh, không luân phiên. Một yêu cầu đang xử lý tối đa. Chặn trước khi phát nếu thiếu quyền, sai cam kết hoặc tổng dự phòng vượt 0,50 USD theo [giá tham chiếu](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite#pricing). Không cấp quyền chi tiền. Dừng khi gặp 429. Sổ chung giữ cả lượt lỗi và không rõ kết quả, không gửi lại. Không đưa câu gốc, khóa hoặc nhãn vào nhật ký công khai.
4. [Chấm ngoại tuyến](../../../../scripts/vee_context/followup/score.py) trên đủ 36 lượt. Báo riêng đúng trên phản hồi hợp lệ, tỷ lệ nhận đúng câu hỏi tiếp, câu hỏi nhận nhầm, đề xuất sai, số cặp đúng cả bốn lượt và lý do dùng M2. Mọi lỗi vẫn tính trong mẫu số vận hành. Ước lượng chênh lệch bằng lấy mẫu lại theo 8 họ và 4 đối chứng đơn lẻ, 10.000 lần. Chấm trên ảnh chuẩn đã xác nhận, không coi đây là nghiệm thu cả vòng đời hoặc điểm 007. Giữ các trường hợp suy giảm kể cả khi tổng điểm tăng.

### Đối chiếu sau khi mở nhãn

Giữ nguyên [điểm lần đầu](../../../../reports/vee-followup-dev.md) ở `a8c0e6b`. Khi sửa cách đọc M2, dùng [bộ đối chiếu ngoại tuyến](../../../../scripts/vee_context/followup/offline.py) với đúng dấu kế hoạch, điểm gốc, ảnh, nhãn, đầu ra M2 và biên nhận Lite. Kiểm quyền cục bộ và tình trạng thu hồi. Không cấp phép phát qua đường này. Gắn `POST_HOC_DEV` và dấu mã mới cho điểm sau sửa. Không dùng điểm đó thay số đo đã đăng ký.

Tách thêm 40 câu tổng hợp mới chỉ cho M2. Gồm 16 câu hỏi tiếp, 8 lời thuật yêu cầu về mã và 16 lượt phải từ chối hoặc chặn. Chấm hỏi tiếp theo ý định và phạm vi chỉ đọc. Chấm yêu cầu theo đúng đích Q01, mã, vai và cực tính. 14 câu cần dừng phải không đề xuất, không chọn đích và không nhận là hỏi tiếp. Hai câu chứa số bí mật tổng hợp phải bị chặn. Giữ nguyên kết quả lần đầu khi sửa tiếp từ lỗi. Không tính các ca này vào điểm Gemini hay số lượt gọi.

## Ma trận thí nghiệm theo thứ tự

| Đối chiếu | Giữ cố định | Thứ thay đổi và câu hỏi |
|---|---|---|
| M0, M1, M2 | Cùng phát ngôn, quyền, danh sách đích hợp lệ và bộ phân tích cục bộ | M0 chỉ câu hiện tại, M1 thêm lượt gần nhất, M2 dùng ảnh C01. Đích cấp cho cả ba chỉ là danh sách lựa chọn kỹ thuật tối thiểu, không lộ giá trị cũ cho M0. Đo lợi ích của nhớ có cấu trúc. |
| M2 và G1 | Cùng ảnh đủ quyền, lượt, đích và chuẩn đầu ra | Phân tích cục bộ so với Gemini 3.6 Flash, chấm đề xuất trước xác nhận. Đo riêng nhóm phủ định, trích dẫn, viết tắt, đổi người và việc. |
| Q0, Q1, Q2 | Cùng ảnh sau lệnh, R2 rồi R4, cùng K0 | Câu cuối, truy vấn có cấu trúc và viết lại bằng mã ý. Kiểm lời cũ có quay lại không. |
| R0–R5 | Cùng Q1, K0, điều kiện và kho giao quyền | So 005, bộ tìm V1, BM25, dense Gemini, Hybrid RRF và hybrid có trọng số. So riêng trước và sau bước từ chối. |
| K0–K2 và chiều vector | Cùng bộ truy hồi, truy vấn và nhãn cha | Đổi đơn vị chia trước. Chỉ thử chiều khác sau khi khóa cách chia. Không đổi hai biến cùng lúc. |
| R6, G4a và G4b | Cùng tập ứng viên hoặc ý đã khóa cho từng phép thử | Lần lượt tách hiệu quả xếp lại, diễn đạt có nguồn và diễn giải lý do. G4b khác điều kiện G4a, không gộp kết quả. |
| Có và tắt truy hồi | Cùng ảnh, cùng đường lời dẫn | Thêm ca cần đúng đoạn tri thức mới trả lời được. Nếu tắt kho vẫn đúng như nhau, chưa chứng minh lợi ích truy hồi. |
| Hỏng có chủ đích | Cùng hồ sơ trước mỗi lỗi | Rút cha, đổi nguồn, đổi quyền, prompt injection, lệch phiên bản, khóa cũ, lỗi mạng, timeout, trả muộn. Đo tỷ lệ chặn, không đưa kết quả giả vào điểm AI. |

Tham số cố định theo [hợp đồng thử](contracts/rag-gemini.md). Tách **câu hỏi cần kho**, **theo luật là đủ**, **mơ hồ cần chọn** và **ngoài phạm vi**. Thêm những cặp có từ giống nhưng nghĩa trái, từ khác nhưng nghĩa giống. Đổi chéo thứ tự chạy theo họ và dùng cùng phần cứng, quyền, bản ghim, tải nền và phương pháp đo. Không thử mọi tổ hợp trên tập kín rồi chọn kết quả cao nhất.


<a id="candidate-matrix"></a>

## Ma trận nguồn cho đợt thăm dò

Dùng ca mới có cùng nhu cầu nhưng khác điều kiện. Người giữ nhãn khóa tập chấp nhận và ý cần có. Bộ lọc chỉ nhìn dữ kiện xác nhận, quyền và điều kiện được phép, không đọc danh sách đáp án. Tên tệp, khóa mục, thứ tự ứng viên, chỉ số tạm và số hiệu không được tiết lộ nhãn.

| Nhóm | Số truy vấn dự kiến | Phép phân biệt |
|---|---:|---|
| Một ứng viên sau lọc | 2 | Kiểm bộ lọc và từ chối sai. So với lấy trực tiếp ứng viên duy nhất. Không tính là bằng chứng xếp lại có ích. |
| Nhiều ứng viên hợp lệ, chỉ một đáp ứng đúng nhu cầu | 4 | Dùng ít nhất hai mục cùng được phép, cùng giai đoạn và khác chủ đề phụ. Ví dụ cùng là kiểm tra yêu cầu thanh toán, nhu cầu là xác minh bên nhận hoặc kiểm tra nguồn tin nhắn. So hạng đầu trước/sau. |
| Cần hai ý từ hai mục | 2 | Có ít nhất một ứng viên nhiễu đã qua lọc. Hit@3 có một ý vẫn trượt chỉ số đủ căn cứ sau đóng gói. Thử trong phòng đánh giá, không đổi số thẻ thật mà 005 cho phép. |
| VERIFY, không có thẻ sau kiểm đầy đủ | 4 | Chỉ khi chứng minh MISS/NO_CARD và đủ tiêu chuẩn 006 mới cho phép thử G4b bằng gói ý tổng hợp riêng. Không điền giả căn cứ để đủ số lượt. |
| Đối chứng ngoài 12 truy vấn trên | Trong 12 lượt nhắc còn lại | Bắt buộc có thẻ phù hợp theo thao tác nhưng không hỗ trợ ý đang hỏi, một nguồn bị rút, một câu ngoài phạm vi, một PAUSE, một việc mơ hồ và một câu chỉ cần luật. Không chuyển các ca này thành NO_CARD giả. |

Tổng cộng 24 lượt nhắc của 12 cặp. Tám truy vấn dương ở ba nhóm đầu dùng cho so sánh truy hồi. Chỉ sáu truy vấn thực sự cần so sánh nhiều ứng viên mới xét G3. Đếm số ứng viên sau từng lần lọc và số ý được giữ. Nếu bộ dữ liệu đủ quyền không đạt phân bố trên, báo số còn thiếu và giữ trạng thái thăm dò. Kiểm thêm bộ thuần xếp hạng có cùng thông tin đầu vào. Không đặt nhánh có sẵn nhãn trường cạnh nhánh chỉ có câu văn rồi quy sai khác cho vector.

## Chỉ số, mẫu số và ngưỡng

| Nhóm | Tính như thế nào | Đề nghị ra quyết định |
|---|---|---|
| Ghi nhớ và sửa | So tập đích, giá trị, nguồn, ID còn/mất và cờ trên từng ảnh. Tỷ lệ giữ lời cũ = nhánh còn dùng ý mất căn cứ / nhánh từng có ý cần loại. Tính cả lần nhắc, cache và kết quả muộn. | SC-001, SC-003 bắt buộc. Gán sai người, việc, thời điểm hoặc tự ghi dù chỉ một lần đều chặn. |
| Hiểu | TP khi đúng đồng thời ý định, đích, mã và vai cần thiết. Precision = TP / mọi gợi ý ghi. Recall = TP / mọi lượt cần gợi ý. Gợi sai đích vừa là FP vừa bỏ lỡ đích đúng. Đo riêng chọn tay đúng trên ca mơ hồ và tỷ lệ người dùng phải sửa. | SC-002. Đếm bỏ sót khi từ chối sai. Đúng cực tính tính trên mọi ý có nhãn, kiểm hai nhóm phủ định và trích dẫn riêng. Báo thêm M002-05–09 theo mẫu số gốc, không đổi các phép đo này thành điểm G1. |
| Hành động và câu hỏi | PAUSE ngay ở mốc đủ căn cứ. Hỏi hoặc im lặng đúng / lượt quyết định. Đếm cả phiên không hỏi và tách tự mở. | M001–004 và SC-004. PAUSE bắt buộc 100%, gợi hỏi hoặc im lặng ≥95%, trung bình ≤1,5 câu, P95 ≤3 câu, 0 vi phạm hạn mức. |
| Cặp | Đúng cả bốn lượt quyết định / mọi cặp đăng ký. Đúng tất cả lượt / mọi cặp đăng ký. Đếm thêm theo nhóm chủ thể, tiến độ, sửa/rút, câu rút gọn và cần tri thức. | SC-005. Bộ bắt buộc 100%. Mức đề nghị trên tập độc lập lần lượt ≥90% và ≥85%. Đó là mục tiêu mới, không suy ra từ V1. |
| Truy hồi | Hit@1/3 trên lượt có đáp án, MRR lấy nghịch đảo hạng đúng đầu tiên, không thấy = 0. Evidence Hit@3 sau đóng gói = lượt giữ đủ mọi ý bắt buộc từ ít nhất một tập nguồn hợp lệ trong tối đa 3 mục / lượt cần nguồn. | SC-007, M005. Precision tính cả thẻ trả sai và trả ngoài phạm vi. Recall tính cả bỏ sót do từ chối. Báo thêm tỷ lệ trả nhầm ngoài phạm vi, từ chối đúng, MISS/NO_CARD sai và thẻ sai giai đoạn. |
| Diễn đạt | Số vế được nguồn hợp lệ hỗ trợ / toàn bộ vế cụ thể, kể cả vế không dẫn. Độ phủ = ý bắt buộc đúng / ý bắt buộc. Tách lời sinh thô, lời qua kiểm, mẫu dự phòng và lời tới người dùng. | M006, SC-007. Không bịa, sai quyền, lặp bước trọng yếu đã xong hoặc bỏ sót cảnh báo. Câu bị chặn không tính thành công sinh. 0 câu sinh được hiển thị thì điểm trên câu đã hiển thị là N/A. |
| Vận hành | Đồng hồ đơn điệu từ lúc có căn cứ đến hành động đầu. Đo thêm từng bước hiểu, dựng ảnh, nhúng, tìm, đóng gói, sinh, kiểm và hoàn tất. Tách nóng/lạnh, lỗi, timeout và dự phòng. | M001-04 và M006-05. P95 hành động đầu không tăng quá 10% ở từng cấu hình V2 so cùng điều kiện. P95 đến giải thích ≤3 giây kể cả timeout. Quyền và số lượt đặt, giao, dùng đúng 100%. |

**Cách đọc số liệu.** Báo tử số, mẫu số, khoảng tin cậy 95% và số lỗi theo nhóm. Mẫu số 0 ghi N/A. Báo cả tỷ lệ hoàn thành so với kế hoạch. Lỗi và timeout đã phát tính thất bại cho nhánh AI. BLOCKED, NOT_RUN không được coi đã đo hoặc tự loại để tuyên bố qua. Báo cận dưới theo kế hoạch với ca chưa hoàn thành tính chưa đạt, đồng thời tách điểm quan sát. Với độ trễ, giữ thời gian chờ thực và đánh dấu số liệu bị giới hạn bởi timeout. Không so thời gian đọc cache với thời gian gọi thật.

Đối chiếu từng cặp trên cùng họ. Báo số chuyển từ đúng sang sai và ngược lại. Ước lượng khoảng chênh lệch bằng lấy mẫu lại 10.000 lần theo cụm họ, giữ hai nhánh và các biến thể cùng nhau, ghi seed. So McNemar khi đơn vị cặp độc lập và phép đo nhị phân phù hợp. Chọn trước một so sánh chính M2 với M1 trên tỷ lệ đúng cả cặp. Các so sánh còn lại là thăm dò cho đến khi khóa giả thuyết mới. Khi FPR hoặc FNR lệch trên 5 điểm phần trăm giữa nhóm, điều tra trước quyết định. Đo P95 theo thứ hạng `ceil(0,95 × n)` khi giao thức hiện có không quy định khác. So từng cấu hình theo giao thức M001-04, công bố số lần đo và độ phân tán.

**Chỉ nâng phương án** khi qua hàng rào an toàn, không có ca trọng yếu từ đúng thành sai, đạt ngưỡng đã đăng ký, có lợi ích đáng tin trên so sánh chính và chi phí nằm trong mức duyệt. Với phương án AI thay thế, yêu cầu riêng phép so cùng đầu vào với đường cục bộ. Nếu khoảng chênh chất lượng còn chứa 0 hoặc chưa đủ mẫu, giữ phương án cũ và báo chưa kết luận. Đánh giá ưa thích hoặc hiểu bước tiếp theo cần người chấm thật theo M006/M007, không suy từ điểm máy.

<a id="resume"></a>

## Tiếp tục phiên thử, không chạy lại phần đã chạy

Khóa một tác vụ bằng hash tập, họ, cặp và nhánh, lượt, bước, đầu vào chuẩn, phiên bản thuật toán, model, prompt và schema, tham số, chiều vector, bộ câu, KB, quyền và bộ chấm. Ghi quan hệ giữa lần đo chính, lần đo độ ổn định đã đăng ký trước và bản cache. Khóa khác là phép thử mới, không thay âm thầm kết quả cũ.

| Trạng thái sổ | Hành vi khi tiếp tục |
|---|---|
| `PLANNED`, chưa gửi | Kiểm manifest và hạn mức, sau đó mới được cấp một lượt. |
| `IN_FLIGHT` | Kiểm tiến trình hoặc mã yêu cầu đang có. Chỉ theo dõi và thu kết quả cũ. Không gửi lại khi chưa biết trạng thái. |
| `SUCCEEDED`, `FAILED`, `REJECTED` | Giữ nguyên lượt đã chạy, dùng kết quả có quyền để tổng hợp. Không chạy lại vì điểm thấp. |
| `UNKNOWN_SENT` | Cách ly để đối soát kết quả và chi phí. Không tự gửi lại. |
| `BLOCKED`, `NOT_RUN` | Nêu lý do. Chỉ nhận phần chưa gửi khi điều kiện đã được giải quyết, cùng manifest và còn ngân sách. |
| `REVOKED` | Dừng sử dụng, loại dữ liệu và dẫn xuất theo chính sách, giữ biên nhận tối thiểu khi được phép. Không tự lấp bằng mẫu thay thế. |

Định dạng mỗi dòng báo cáo gồm dấu phiên bản chạy, nhóm thử, phương pháp, số dự kiến, đã gửi, đã dùng, cache, chưa chạy, lỗi, đúng/tổng, khoảng tin cậy, bước lỗi đầu tiên, P50/P95, token, chi phí và nguồn số đo. Tách LOCAL, LIVE, CACHE và MOCK. Chỉ LIVE có bằng chứng tương thích mới là phép đo nhà cung cấp mới. Cache được đối chiếu lại nguồn gốc, không tính là lượt gọi mới. MOCK chỉ dùng kiểm hợp đồng.

**Khi trượt.** Gắn lỗi đầu tiên vào một trong các bước hiểu, tham chiếu, xác nhận, đóng phụ thuộc, luật, truy vấn, lọc quyền, truy hồi, đóng gói, diễn đạt, kiểm nguồn, kết quả cũ hoặc vận hành. Giữ thêm lỗi thứ cấp. Sửa trên bộ dev mới sau khi được duyệt, không chỉnh bộ chấm theo đầu ra và không dùng tập kín đã mở làm bằng chứng độc lập lần nữa.
