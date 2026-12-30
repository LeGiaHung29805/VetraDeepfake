# Vee V1 · Tìm đúng hướng dẫn và biết khi nào cần dừng

**Đo ngày 27/12/2026.** [Mở bản thử tại máy](http://127.0.0.1:8791/) · [100 câu ngắn qua HTTP](vee-v1-short.csv) · [94 câu so hai kho](vee-v1-coverage.csv) · [450 câu so các bộ tìm](vee-v1-retrieval.csv) · [29 ca có quyết định gọi](vee-v1-generation.csv) · [51 nguồn gốc và 11 tài liệu đọc thêm](vee-v1-sources.csv)

**Chọn tra cứu tại máy cho bản hướng dẫn V1.** Bản 1.2 tìm đúng 69 trên 70 câu có đáp án và từ chối đúng 22 trên 24 câu ngoài phạm vi. Một câu trả sai hướng dẫn và hai câu lẽ ra phải từ chối. Trên 8 ca có nhúng trực tiếp, gọi thêm mô hình không tăng số câu trả đúng. Người đọc có thể mở thư viện khi mô tả chưa đủ rõ.

Đây là tài liệu giáo dục tiếng Việt, chạy riêng trên máy. Không gắn với hồ sơ, không nhận tệp, không bật Gemini cho văn bản tự do. P1, 003, PAUSE, Shadow, quyền và số lượt EXPLAIN của Vee giữ nguyên. V1 trong đánh giá sản phẩm vẫn dùng khuyến nghị theo mẫu. Các kiểm tra dưới đây dùng câu do AI soạn và gắn nhãn, không thay cho đánh giá độc lập hay tỷ lệ phủ lưu lượng thực.

## Câu hỏi thường gặp có được trả lời không?

[Kho 1.0](../scripts/vee_v1/guide.json) có 53 mục. [Bản 1.1](../scripts/vee_v1/supplement.json) thêm 7 mục về tài khoản, gửi video và quyền riêng tư. [Bản 1.2](../scripts/vee_v1/situations.json) thêm 10 mục chỉ tra cứu cục bộ. Mỗi mục có tiêu đề, hai bước, nguồn, vị trí cần đọc và điều kiện kiểm quyền. Danh mục hiện có 12 nhóm.

Trên cùng [94 câu mới](../scripts/vee_v1/coverage.json), mỗi mục có một câu dương. 38 câu dựa trên chủ đề K01–K40 còn hiệu lực của danh mục thử. 32 câu còn lại bao phủ các mục bổ sung. 24 câu cần từ chối. K04 và K05 vẫn bị khóa. Mã K chỉ dùng phân nhóm khi chấm tại máy. Không đưa câu trả lời, hồ sơ hay văn bản của TEST_R8 vào nhà cung cấp.

| Phiên bản | Đúng trên 38 chủ đề | Đúng trên 32 mục khác | Sai mục | Bỏ sót | Trả khi nên từ chối | Precision | Recall | P95 tại máy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.1 | 29 | 29 | 7 | 5 | 3/24 | 85,29% | 82,86% | 3,07 ms |
| 1.2 | 37 | 32 | 1 | 0 | 2/24 | **95,83%** | **98,57%** | 3,14 ms |

Phép so này đo tác động tổng hợp của nội dung mới và bộ lọc tình huống. Bản 1.1 chưa có mười mã mới nên tối đa đúng 60/70 với nhãn chính xác theo mã. Đối chứng riêng thuật toán nằm ở phần tiếp theo. P95 gồm tìm, kiểm quyền và dựng câu trả lời trong tiến trình, chưa gồm HTTP hoặc thời gian đọc trên màn hình.

**Điểm khóa của bảng là commit `63649d6`.** [Dữ liệu đo](vee-v1-coverage.json) giữ nguyên ba lỗi. `q_a7c2db6e29dc` hiểu “chuyển sang Telegram” thành đã trả tiền. `q_3c5ef16664ac` là tuyển dụng nhưng trả hướng dẫn kỹ thuật. `q_85d8f38550ae` xin mật khẩu của người khác nhưng nhận khuyến nghị OTP, không lộ mật khẩu. Bản sau khi đo ràng buộc động từ chuyển tiền với trạng thái hoàn tất, loại tuyển dụng thông thường và phân biệt xin bí mật của người khác với báo đã lộ thông tin. [Ca kiểm mới](../scripts/vee_v1/test_followup.py) kiểm các ranh giới đó. Bản sửa được kiểm trên tập câu ngắn riêng bên dưới. Không sửa điểm cũ sau khi đã biết nhãn.

### Kiểm tra câu hỏi ngắn qua HTTP

Trong 544 câu trước, trung vị dài 13 từ, 54 câu có tối đa 8 từ. Tại `ec59bb5`, khóa thêm [100 câu ngắn](../scripts/vee_v1/short.json) có trung vị 6 từ. Giữ đủ 70 chủ đề và 30 câu không có đáp án. Gọi thật `POST /ask` trên loopback, mỗi câu mở kết nối mới. Đo từ trước khi tạo kết nối đến khi đọc JSON, gồm kiểm nguồn. Không dùng mạng ngoài, trình duyệt hoặc Gemini.

| Câu có đáp án | Ngoài phạm vi | Precision | Recall | P50 / P95 HTTP |
|---|---|---:|---:|---:|
| 68 đúng, 2 từ chối, 0 sai mục | 28 từ chối đúng, 2 trả nhầm | 68/70 · 97,14% | 68/70 · 97,14% | 3,58 / 22,72 ms |

[Hai câu bỏ sót và hai câu trả nhầm](vee-v1-short.csv) lần lượt liên quan che mặt (`q_bf2e10335f2f`), giới hạn tải (`q_e66e634238fd`), số tiền tối đa mỗi lần chuyển (`q_08975c37d2c0`) và điều khiển tiếng cuộc họp (`q_5b9b744a9fa6`). [Sửa sau đo](../scripts/vee_v1/test_brief.py) tách điều kiện theo ngữ cảnh, không tính các kiểm tra này vào tỷ lệ trên. [Bản ghi và hash](vee-v1-short.json) giữ số liệu trước sửa.

Các tỷ lệ vượt mốc số học nhưng độ bất định còn lớn. Ví dụ, nếu tạm coi từng câu độc lập, khoảng Wilson 95% cho 68/70 là 90,17–99,21%. Các câu cùng nguồn, cùng người soạn nên khoảng này chỉ minh họa ảnh hưởng cỡ mẫu, không suy ra khoảng tin cậy cho người dùng thực.

## Thuật toán và mẫu số

Mỗi câu dương có một mã đúng. Precision bằng số câu trả đúng chia tất cả lần có trả, kể cả trả sai mục hoặc trả ngoài phạm vi. Recall bằng số câu trả đúng chia số câu có đáp án. Top 1 và top 3 chấm thứ hạng trước ngưỡng, sau lọc bên trong thuật toán nếu có. P95 dùng hạng làm tròn lên. M005-01 dùng mốc 95% và 90% để sàng lọc. Các tập có cùng chủ đề và nguồn, không cộng dồn số ca thành một thử nghiệm độc lập.

### Kho 1.0

[272 câu](../scripts/vee_v1/queries.json) chia 136 câu phát triển và 136 câu thử khác cách diễn đạt. Mỗi bên gồm 106 câu dương và 30 câu âm. Phần thử có 53 câu dương viết lại và 53 câu dương không dấu. Hiệu chỉnh trên phần phát triển rồi khóa ngưỡng, không chọn lại phương án thắng bằng phần thử. Trên phần phát triển, bản tại máy và Hybrid đều đúng 106/106 và không trả ngoài phạm vi. Quy tắc hòa ưu tiên bản tại máy. Bảng dưới cho thấy lựa chọn này chưa khái quát tốt.

| Phương pháp | Top 1 / Top 3 trên 106 | Đúng / đã trả | Trả sai ngoài 30 | Precision | Recall | P95 xếp hạng |
|---|---:|---:|---:|---:|---:|---:|
| BM25 | 50 / 68 | 50/125 | 26 | 40,00% | 47,17% | 0,11 ms |
| Dense theo tình huống | 102 / 104 | 102/136 | 30 | 75,00% | 96,23% | 0,72 ms |
| Hybrid RRF | 74 / 93 | 74/136 | 30 | 54,41% | 69,81% | 0,81 ms |
| Dense từng câu, gộp về mục | 96 / 105 | 96/136 | 30 | 70,59% | 90,57% | 1,54 ms |
| Tại máy có ngưỡng | 97 / 103 | 95/102 | 1 | 93,14% | 89,62% | 1,28 ms |
| Hybrid có trọng số | 104 / 105 | 103/104 | 0 | 99,04% | 97,17% | 1,67 ms |
| Hybrid có câu mẫu phát triển | 104 / 105 | 104/105 | 0 | 99,05% | 98,11% | 3,38 ms |

- BM25 giữ dấu, `k1=1,2` và `b=0,75`. Dense dùng cosine. RRF cộng nghịch đảo hạng của 10 ứng viên mỗi nhánh với `k=60`. Ba cách thô và Dense từng câu không có cổng từ chối nên dùng thứ hạng để so chất lượng tìm kiếm. Không quy chênh lệch precision sau lọc cho riêng embedding.
- Bản tại máy bỏ dấu, xét cặp từ, bộ ba ký tự, cách gọi khác và trạng thái hành động. Hybrid phối 65% Dense với 35% điểm tại máy. Nhánh câu mẫu pha thêm tương đồng với ví dụ phát triển và trừ điểm khi gần ví dụ âm. Bỏ chính câu đang chấm khi dùng tập phát triển. [Thuật toán](../scripts/vee_v1/pipeline.py) và [ngưỡng, MRR, nDCG, số lỗi theo nhóm](vee-v1-metrics.json).
- Hybrid chặn 23 câu âm nhờ giới hạn phạm vi và 7 nhờ ngưỡng. `q_46990e1c145e` trả điểm cao cho câu điểm thấp. `q_1b6af8ce7b85` tìm đúng ý đã chuyển tiền nhưng thiếu điểm tin cậy. `q_79d185fca3de` nhầm câu hỏi ý nghĩa P1 với trích dẫn. Đây là lý do cần kiểm chiều điểm, viết tắt và mục đích câu hỏi, thay vì chỉ tăng kích thước vector.
- P95 trong bảng chỉ gồm tính điểm từ chỉ mục đã có, không tính mạng, dựng chỉ mục, sắp thứ tự cuối và dựng câu trả lời. Phép đo trên một máy, một lần mỗi câu.

### Embedding và cách chia đoạn

Dùng [Gemini Embedding 2](https://ai.google.dev/gemini-api/docs/embeddings) 768 chiều, tiền tố truy vấn tìm kiếm và tiêu đề riêng cho tài liệu. Kiểm đủ 768 số hữu hạn, chuẩn khác không rồi chuẩn hóa L2. Cả ba cách dưới dùng cùng vector câu hỏi, 106 nhãn dương, không gửi liên kết hay dữ liệu riêng. Không có phép so 1.536 hoặc 3.072 chiều để kết luận 768 là tối ưu.

| Đơn vị | Số đoạn | Trung vị ký tự | Token nhập để lập chỉ mục | Hạng 1 chứa đúng mục | Hạng 1 đủ hai bước | Top 3 đủ hai bước |
|---|---:|---:|---:|---:|---:|---:|
| Toàn chủ đề | 11 | 1.091 | 3.094 | 95 | 95 | 105 |
| Từng tình huống | 53 | 229 | 3.138 | **102** | **102** | 104 |
| Từng câu | 106 | 139,5 | 3.854 | 96 | 0 | 91 |

Một chủ đề có thể chứa nhiều mục. Chọn một chủ đề mỗi câu đưa ra 520 mục cho 106 câu hỏi. Chọn một tình huống chỉ đưa ra 106 mục. Khi cắt từng câu, top 3 đoạn có thể chứa hai câu cùng mục nên khác top 3 sau khi gộp theo mã cha. Chọn **một tình huống gồm tiêu đề và hai bước**, giữ nguồn tại máy. Chỉ chia nhỏ thêm nếu có kết quả tốt hơn về số mục đúng, đủ ý và mức nhầm thời điểm. Dense đứng riêng vẫn chọn nguồn cho 30/30 câu ngoài phạm vi.

### Kiểm trên cùng kho 1.1

[88 câu](../scripts/vee_v1/transfer.json) thêm 68 dương và 20 âm. [90 câu tiếp theo](../scripts/vee_v1/audit.json) thêm 68 dương và 22 âm. Khóa từng tập và mã trước khi chấm. Lỗi ở tập trước được phép làm dữ kiện phát triển cho tập sau. Tất cả vẫn do cùng bên biên soạn.

| Tập | Bộ tìm | Đúng / 68 | Sai mục | Sai ngoài phạm vi | Precision | Recall |
|---|---|---:|---:|---:|---:|---:|
| 88 | Tại máy ban đầu | 64 | 2 | 9 | 85,33% | 94,12% |
| 88 | Tại máy thêm nghĩa và thời điểm | 67 | 0 | 7 | 90,54% | 98,53% |
| 88 | Hybrid ban đầu | 65 | 2 | 4 | 91,55% | 95,59% |
| 88 | Hybrid thêm nghĩa và thời điểm | 66 | 1 | 2 | 95,65% | 97,06% |
| 90 | Tại máy trước khi kiểm mục đích | 62 | 2 | 6 | 88,57% | 91,18% |
| 90 | Hybrid trước khi kiểm mục đích | 62 | 2 | 3 | 92,54% | 91,18% |
| 90 | Tại máy kiểm mục đích | 67 | 0 | 2 | **97,10%** | **98,53%** |
| 90 | Hybrid kiểm mục đích | 67 | 0 | 2 | **97,10%** | **98,53%** |

Tách “ba phút” khỏi quan hệ gia đình và “làm thế nào” khỏi yêu cầu làm thẻ. Với nhóm dễ nhầm, cần cả đối tượng và hành động phù hợp trước khi nhận hạng đầu. Không chuyển sang mục thứ hai khi hạng đầu mất quyền. Trên tập 90, cả hai nhánh còn nhầm mục đích dựng phim, dịch phụ đề và từ chối câu hỏi đồng thời về giây và MiB. Bản 1.2 xử lý riêng các đơn vị và việc sáng tạo nội dung. [Kiểm ranh giới](../scripts/vee_v1/test_scope.py).

## Mô hình có giúp thêm không?

[Thử nghiệm cũ](vee-gemini.md) có đúng một nguồn hợp lệ mỗi VERIFY. Trong 48 lần gọi, 36 câu qua kiểm nguyên văn. Riêng hai câu K07 có 3 lỗi 503 và 3 lượt không qua kiểm. Lần này dùng câu và nguồn mới, mỗi lượt sinh nhận ba đoạn đã đảo thứ tự. Không phải phép thử nhân quả trên cùng K07.

[Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/structured-output) chỉ trả một số, 0 là từ chối. Máy chủ kiểm định dạng, phạm vi, trùng lựa chọn với truy hồi, hạn nguồn và thời gian. Chỉ hiển thị hai bước gốc khi mọi điều kiện đều đúng. Không chấp nhận lời tự sinh. Một mã đúng chưa chứng minh nguồn hỗ trợ mọi mệnh đề hoặc người đọc hiểu đúng.

| Phép thử | Đủ điều kiện gọi | Truy hồi đúng khi gọi | Mã đúng kịp hạn | 503 | Muộn | Từ chối của LLM | P50 / P95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [1.0, bước chọn](vee-v1-selection.json) | 16/21 | 16/16 | 14/16 | 1 | 1 | 0 | 1,95 / 3,18 giây |
| [1.1, từ nhúng đến chọn](vee-v1-live.json) | 8/8 | 8/8 | 5/8 | 2 | 0 | 1 | 1,73 / 2,28 giây |

Trong 21 ca, 4 ngoài phạm vi và 1 câu có đáp án nhưng thiếu tin cậy không đi tới LLM. Hai câu mới về nguồn cài đặt được chọn đúng trong 1,95 và 1,46 giây. Câu đã cài ứng dụng đúng mã nhưng mất 3,18 giây nên bị loại. Trong 8 ca nhúng trực tiếp, hướng dẫn tại máy đúng cả 8 với P95 7,95 ms. P95 nhúng từng câu 834 ms. Không kết luận về tốc độ người dùng từ hai mẫu có phạm vi khác nhau. Cả hai P95 đều là giá trị lớn nhất trong mẫu. Mốc 3 giây là hạn nhận kết quả, không phải cam kết hủy được yêu cầu đang truyền.

### Token và chi phí đã biết

Tạo 627 vector qua 25 lô thành công, gồm 177 đoạn và 450 câu hỏi. 94 câu so hai kho và 100 câu ngắn chỉ dùng tại máy. Theo [đơn giá chuẩn của Google](https://ai.google.dev/gemini-api/docs/pricing) ghim trong [adapter](../backend/app/vee/gemini.py), tính theo USD trên một triệu token.

| Phần | Token vào | Token ra tính phí | Ước tính USD |
|---|---:|---:|---:|
| Nhúng câu và tài liệu | 20.519 | 0 | 0,0041038 |
| Chọn ở kho 1.0 | 3.908 | 130 | 0,0014974 |
| Chọn ở kho 1.1 | 1.588 | 60 | 0,0006264 |
| **Cộng phần đã đo** | **26.015** | **190** | **0,0062276** |

Công thức là (20.519 × 0,20 + 5.496 × 0,30 + 190 × 2,50) / 1.000.000. Chưa biết phí của một yêu cầu nhúng bị 429 và ba lượt sinh lỗi 503. Không suy ra hóa đơn thực tế. Không gộp token và chi phí của ba lượt `edu01–03`.

## Đối chiếu trace và quyền

Đọc lại [24 ca đã lưu](../specs/agent/001-agent-orchestration/review-24.md). Có 8 ca HTTP đi tới `NO_CARD`, một số cố ý thiếu thẻ. Không dùng tỷ lệ đó để ước lượng thiếu kho thực tế. Các tên dưới là đối chiếu thủ công cho thư viện giáo dục, không tạo MATCH mới trong hồ sơ.

| Trace | Dữ kiện cần giữ | Hướng dẫn và giới hạn |
|---|---|---|
| C1 | Q10 SAME | `samechat`. Trả lời trong đúng đoạn chat chưa chứng minh có xác minh độc lập. |
| C2, C3 | Thỏa thuận thay đổi hoặc QR nhận từ xa | `invoice` khi hóa đơn đổi, `remoteqr` với mã gửi riêng. Không mặc định giao dịch đã hoàn tất. |
| D1, D2 | Hỗ trợ đề nghị cài ứng dụng hoặc xem màn hình | `support`, `install`, `screen`. Chỉ dùng `device`, `installed` hoặc `shared` khi hành động đã xảy ra và đúng thiết bị. |
| D3, D4 | Đặt cọc lấy lại tài khoản hoặc yêu cầu thanh toán chuyển tiếp | `recover` khi là email hoặc mạng xã hội, `gmail` chỉ cho Google, `forward` với lời chuyển tiếp. |
| F4 | Không liên lạc được | `unreachable` khi người thân nhờ tiền. Không suy ra người kia đã phủ nhận. |
| C4 | Thiếu điều kiện Q16 sau khi bỏ K17/K22 | Vẫn chỉ có ca hợp đồng. Phần này chưa giải quyết đường HTTP và giao diện hồ sơ. |

Kho gồm **45 nguồn ngoài và 6 liên kết Vetra**. Chỉ dùng diễn giải tự soạn, có mã nguồn và chỉ vị trí đối chiếu. Ví dụ về [gọi lại qua số đã biết](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes), [khôi phục tài khoản](https://consumer.ftc.gov/articles/how-recover-your-hacked-email-or-social-media-account), [xử lý lộ thông tin](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) và [lệch âm thanh](https://support.google.com/youtube/answer/58134?hl=vi). AI đã rà soát để dùng tại máy đến trước 27/03/2027 UTC. Chưa xác nhận quyền phát hành công khai, sự đồng thuận chuyên gia hoặc hiệu lực ngoài bản thử. Không thay đổi chữ ký, cờ quyền và sổ thu hồi TEST_R8.

### Kiểm khả năng mở liên kết

Kiểm từ máy thử ngày 27/12. Có 30 trong 51 đường dẫn gốc mở được trong Chromium. 21 địa chỉ chưa xác nhận được trong môi trường này do trang từ chối, quá thời gian, lỗi kết nối hoặc phản hồi khác. Trạng thái này độc lập với kiểm nội dung. Đã bổ sung [11 tài liệu chỉ để đọc thêm](../scripts/vee_v1/references.json) và kiểm riêng chúng bằng trình duyệt. Cả 70 mục có ít nhất một liên kết mở được trong lần kiểm này. Trang ưu tiên đường dẫn truy cập được và đánh dấu các địa chỉ có thể khó mở. Không dùng nguồn đọc thêm để thay thế một nguồn bắt buộc bị rút hoặc cấp quyền gửi nội dung ra ngoài.

Ví dụ [Công an tỉnh Phú Thọ về chia sẻ màn hình](https://congan.phutho.gov.vn/article/KHONG-CHIA-SE-MAN-HINH-CHO-NGUOI-LA-THU-DOAN-GIA-36304-34), [Công an tỉnh An Giang về tài khoản bị chiếm](https://congan.angiang.gov.vn/cong-an-tinh-an-giang-thong-bao-phuong-thuc-thu-doan-hack-tai-khoan-mang-xa-hoi-va-huong-dan-cach-lay-lai-tai-khoan) và [Ủy ban Cạnh tranh Quốc gia về OTP](https://vcc.gov.vn/default.aspx?category_id=9343771e-96be-48b5-a35d-b8ea9bc1aa93&do=detail&id=04a6bd22-786c-4d56-983c-923cce86ec7c&page=news). Bảng nguồn có cột `kind` và `local_access`. `BROWSER_GET_200` là ảnh chụp trạng thái khi kiểm, không cam kết đường dẫn luôn hoạt động.

## Tái lập không gọi lại nhà cung cấp

Từ thư mục dự án, dùng Python 3.12. Ba lệnh đầu kiểm số liệu đã lưu từ CSV và JSON. Lệnh cuối mở trang thử nếu cổng chưa được dùng.

```powershell
python -B -m scripts.vee_v1.report verify
python -B -m scripts.vee_v1.coverage verify
python -B -m scripts.vee_v1.short verify
python -B -m scripts.vee_v1.serve --port 8791
```

Trang đọc các bản ghi cũ, không thực thi lại các câu mẫu. Không cần khóa. Để ngừng dùng một nguồn trong bản thử, thêm mã vào `VETRA_V1_DENY` trước khi mở, hoặc đặt tệp tên đúng mã như `STORE` trong `artifacts/vee-v1/withdrawn/`. Chặn ở lần đọc kế tiếp, kể cả bản ghi có một trong ba ứng viên phụ thuộc nguồn. Không tự xóa nội dung đã hiện trên trình duyệt trước lúc thu hồi.

Muốn tái lập xếp hạng ở môi trường nghiên cứu cần bộ vector khớp hash của phiên. Vector và dấu giữ chỗ chỉ ở `artifacts/vee-v1`. [Mã lập chỉ mục](../scripts/vee_v1/embedding.py), [hiệu chỉnh và khóa](../scripts/vee_v1/evaluate.py), [thử 88 câu](../scripts/vee_v1/transfer.py), [thử 90 câu](../scripts/vee_v1/audit.py) và [thử 94 câu](../scripts/vee_v1/coverage.py) giữ riêng. Để khớp mã khi đo, dùng `63649d6` cho các tập đến 94 câu, `ec59bb5` cho [100 câu ngắn](../scripts/vee_v1/short.py) và tên lượt mới trong môi trường tách biệt. Chấm phần phát triển trước, lấy digest in ra làm tham số cho phần thử cùng tên. Với đúng cache gốc, digest là `c6013b43eb5677b16b356e737a196628894e45256b95be53e2622ff2a65babc8`. Các lệnh tạo vector, sinh và nhúng trực tiếp có thể tính phí. Không cần thực hiện khi xem báo cáo. [Quy tắc đánh giá tiếp](../specs/agent/007-agent-evaluation/spec.md#đánh-giá-hướng-dẫn-v1).
