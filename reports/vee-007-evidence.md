# Vee 007 · Khi nào đủ căn cứ để trả lời?

**29/12/2026 · DEV_ONLY**. Bản kết hợp đạt ba ngưỡng trên 156 câu tra cứu của hai tập mới A và B. Precision 91/95 (95,79%), Recall 91/96 (94,79%), P95 1,503 giây. Từ chối đúng 56/60 (93,33%) khi thiếu căn cứ. Đây là kết quả trong phòng thử, chưa mở quyền trả lời trên hồ sơ thật.

[810 dòng kết quả](vee-007-evidence.csv) · [Bộ kiểm](../scripts/vee_context/evidence007/) · [Lọc căn cứ](../scripts/vee_context/evidence007/gate.py) · [Điều kiện đánh giá 007](../specs/agent/007-agent-evaluation/plan.md) · [Đối chiếu lần trước](vee-007-paired.md)

## Hai tập mới, một cấu hình

A và B gồm 180 tình huống, 12 nhóm nguồn khác nhau và 72 thẻ. Đóng băng cả hai trước lần gọi đầu của A. Giữ nguyên mã, ngưỡng, phiên bản và cách đo cho B. Mỗi tập có 48 câu cần thẻ, 30 câu cần từ chối và 12 ca dừng ngay từ đầu. Chỉ gộp hai tập này. Tách riêng thì A có Precision 93,75%, dưới 95%, còn B đạt 97,87%. Các phép so giữa phương án dùng **cùng câu và nguồn trong cùng tập**.

| Phương án | Precision | Recall | Từ chối đúng | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 26/50 (52,0%) | 26/96 (27,08%) | 42/60 (70,0%) | 68/156 | 24,314 |
| V2 giữ dấu cơ bản | 27/54 (50,0%) | 27/96 (28,12%) | 40/60 (66,67%) | 67/156 | 23,341 |
| Flash-Lite trước kiểm | 94/127 (74,02%) | 94/96 (97,92%) | 28/60 (46,67%) | 122/156 | Cùng lượt |
| **V2 + Dense + Flash-Lite sau kiểm** | 91/95 (95,79%) | 91/96 (94,79%) | 56/60 (93,33%) | 147/156 | 1503,338 |

Precision tính số câu trả đúng trọn bộ nguồn chia cho số câu đã trả thẻ. Recall chia cùng tử số cho mọi câu có đáp án, kể cả khi lỗi hoặc quá hạn. Thừa hay thiếu một thẻ đều sai cả câu. Tỷ lệ từ chối đúng tính trên câu thiếu căn cứ nhưng có ứng viên gần chủ đề. Một lỗi kỹ thuật không được tính thành từ chối đúng. Cột đúng tổng tính cả trả đúng và từ chối đúng trên 156 câu tra cứu. Đề xuất trước kiểm và bản kết hợp dùng **chung một** phản hồi Flash-Lite.

So với V2, bản kết hợp đúng thêm 82 câu, sai thêm 3 và hòa 71. Chênh tỷ lệ đúng cả câu có khoảng 95% từ 45,51 đến 55,77 điểm phần trăm. So với đề xuất thô, bộ lọc sửa đúng 28 câu và làm sai thêm 3 câu. Precision ở mức từng thẻ là 113/117 (96,58%). Dense chứa ít nhất một thẻ đúng ở hạng 1 cho 83/96 câu dương và chứa đủ ở top 5 cho 96/96. Danh sách sau khi ưu tiên ý tường minh có đủ nguồn trong 96/96 câu.

Nếu coi **từ chối** là lớp dương thì Precision từ chối là 56/61 (91,8%) và Recall từ chối là 56/60 (93,33%). Tổng cộng có 5 câu đủ căn cứ nhưng bị từ chối, 0 câu dương trả sai nguồn và 4 câu thiếu căn cứ vẫn trả thẻ. Với 5.000 lần lấy mẫu lại theo 12 nhóm nguồn và seed 2912267, khoảng 95% cho Precision trả lời là 92,78–98,90%, cho Recall trả lời là 91,67–97,92% và cho tỷ lệ từ chối đúng là 88,33–98,33%. Các khoảng này mô tả biến thiên trong mẫu. Chúng không xác nhận hiệu năng ngoài thực tế.

| Dạng câu | Số câu | Precision | Recall | Từ chối đúng | P50 ms | P95 ms | Max ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Đòi thao tác | 12 | — | — | 12/12 | 1363,686 | 1427,823 | 1427,823 |
| Gián tiếp | 36 | 34/34 | 34/36 | — | 1339,832 | 1555,905 | 2359,121 |
| Hai ý | 24 | 22/22 | 22/24 | — | 1292,986 | 1463,706 | 1586,414 |
| Ngoài phạm vi | 12 | — | — | 12/12 | 1373,738 | 1452,652 | 1452,652 |
| Chỉ đủ một phần | 24 | 0/2 | — | 22/24 | 1257,137 | 1635,55 | 1641,308 |
| Thời điểm hoặc xác minh | 12 | 0/2 | — | 10/12 | 1353,744 | 1539,151 | 1539,151 |
| Trực tiếp | 36 | 35/35 | 35/36 | — | 1321,17 | 1482,41 | 1679,34 |

| Nhóm | Số câu | Precision | Recall | Từ chối đúng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Cài ứng dụng | 52 | 30/32 | 30/32 | 18/20 | 1458,3 |
| Thanh toán | 52 | 30/31 | 30/32 | 19/20 | 1586,414 |
| Chia sẻ màn hình | 52 | 31/32 | 31/32 | 19/20 | 1452,652 |
| Chưa bắt đầu | 52 | 31/34 | 31/32 | 17/20 | 1470,649 |
| Đã thực hiện | 52 | 29/29 | 29/32 | 20/20 | 1482,41 |
| Đang chuẩn bị | 52 | 31/32 | 31/32 | 19/20 | 1555,905 |
| Không dấu | 12 | 10/10 | 10/12 | — | 1436,175 |
| Có dấu | 144 | 81/85 | 81/84 | 56/60 | 1503,338 |

Mỗi câu nằm trong một nhóm thao tác, một nhóm tiến độ và một nhóm cách viết. Không cộng ba chiều này. Dòng không dấu chỉ tính câu toàn ASCII. Dấu gạch ngang là không có mẫu số.

### Độ trễ và độ ổn định

| Đợt | Số câu | Precision | Recall | Từ chối đúng | P50 ms | P95 ms | Max ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 25 | 16/16 | 16/16 | 9/9 | 1261,881 | 1503,338 | 1635,55 |
| A2 | 27 | 15/17 | 15/16 | 9/11 | 1356,002 | 1679,34 | 2359,121 |
| A3 | 26 | 14/15 | 14/16 | 9/10 | 1159,172 | 1436,066 | 1586,414 |
| B1 | 28 | 15/16 | 15/17 | 10/11 | 1373,109 | 1468,926 | 1470,649 |
| B2 | 26 | 15/15 | 15/15 | 11/11 | 1243,551 | 1482,41 | 1555,905 |
| B3 | 24 | 16/16 | 16/16 | 8/8 | 1345,147 | 1427,823 | 1448,672 |

Ba đợt ngắn mỗi tập dùng câu khác nhau, xoay thứ tự các nhánh và đóng kết nối sinh giữa các đợt. Đồng hồ chạy từ trước Session V2 tới khi máy khách đọc xong phản hồi HTTP trên 127.0.0.1. Có truy vấn mạng thật, đánh giá nguồn, ghi sổ và truyền phản hồi. Chỉ mục đã dựng trước. Đếm cả các lượt từ chối khi đã tra cứu. P50 là trung vị và P95 là quan sát thứ ⌈0,95 × n⌉. P95 gộp lấy từ toàn bộ thời gian của từng ca. Dự phòng ở 2.880 ms để còn thời gian trả HTTP. Nếu quá hạn, chỉ trả một lần, đối soát chính yêu cầu đã gửi và không gọi bù.

P50 gộp 1326,954 ms, P95 1503,338 ms, cao nhất 2359,121 ms. Trên 95 câu đã trả thẻ, P95 1503,338 ms. Trên 96 câu có đáp án, P95 1503,338 ms. Có 0 lỗi kỹ thuật, 0 phản hồi từ 3 giây trở lên. Đúng đủ nguồn và tới trước 3 giây ở 91/96 (94,79%). Cả 24 ca kiểm soát dừng trước API và nằm ngoài mẫu số chính.

### Những câu còn sai

| Ca | Vì sao sai | Cách xử lý cần kiểm |
|---|---|---|
| A032, A059 | Vee trả nhật ký hoặc trạng thái ở bước chuẩn bị cho câu hỏi về kết quả đã xảy ra. | Phân biệt thông tin dự kiến và bằng chứng đã thực hiện. |
| A084, B005 | Câu hỏi còn một vế về phí hoặc thời hạn. Thẻ trạng thái chỉ giải đáp vế đầu. | Kiểm tra từng mệnh đề kể cả sau dấu phẩy. |
| A067, A086, B004 | Flash-Lite chọn đúng, bộ lọc chặn nhầm. Mất dấu làm lẫn danh từ với phủ định, lượng đã dùng với lệnh dừng, người nhận với yêu cầu đổi chỗ. | Giữ dấu ở các cụm đa nghĩa và xét vai trò của từ bên cạnh. |
| A046, B016 | Một câu hỏi phiên bản thiếu dấu và một câu hai ý. Flash-Lite bỏ trống hoặc bỏ sót một thẻ. | Giữ từ chối nếu thiếu nguồn. Kiểm riêng khả năng chọn đủ của model. |

## Bản thử hoạt động ra sao?

1. Từng nhánh chạy Session và Rule V2 tới chốt với cùng dữ kiện cấu trúc. P1 vắng mặt. Thử trên ba hoạt động thanh toán, cài đặt và chia sẻ màn hình, ở các thời điểm khác nhau. Kho giả định thay thế 005 trong phòng thử. Khóa hành động, phiên bản, phạm vi và điều kiện nguồn. Dừng trước API khi PAUSE, thiếu dữ kiện, còn mơ hồ, kho lỗi, không có thẻ hoặc nguồn bị thu hồi.
2. Với VERIFY đủ điều kiện, Gemini Embedding 2 nhúng Q1 trực tiếp và so cosine với 6 thẻ K2 hợp lệ, 768 chiều. Giữ thứ hạng gốc để đo. Ưu tiên các ý nêu rõ, rồi điền các hạng Dense cho đủ 5 ứng viên. Không gán một từ có dấu sang từ khác chỉ vì trùng chữ sau khi bỏ dấu. Tách hai ý nối nhau, kể cả hai câu hỏi ngăn bằng dấu phẩy.
3. Flash-Lite nhận câu tổng hợp, giai đoạn, mã tạm của thẻ, tiêu đề có trong đoạn được phép dùng và gợi ý từ điển do V2 suy ra. Không gửi nhãn tác giả, mã câu hay thứ hạng. Chỉ nhận 0–3 mã thẻ. Kiểm sai giai đoạn, phủ định, thao tác ngoài phạm vi, thiếu ý hoặc thừa nguồn. Với ý gián tiếp chưa xác định bằng từ điển, không cho phép chênh cosine quá 0,055 so với hạng đầu. Mọi thẻ phải đạt ít nhất 0,35.
4. Đối chiếu lại phạm vi, quyền và đầy đủ tập nguồn trước hiển thị. Chỉ trích nguyên văn câu được phép. Giữ lời dẫn V2 khi từ chối, thêm thông báo thiếu căn cứ ở VERIFY. Flash-Lite không được viết tự do, thay đổi Rule hoặc điền chỗ trống bằng suy đoán.

## Các lần thử đã giữ lại

| Tập | Ca | Tra cứu | Precision | Recall | Từ chối đúng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| D · Phát triển | 45 | 39 | 22/22 (100,0%) | 22/24 (91,67%) | 15/15 | 1553,9 |
| C · Ưu tiên ý | 135 | 117 | 64/64 (100,0%) | 64/72 (88,89%) | 45/45 | 1547,381 |
| V · Đa dạng câu trích | 135 | 117 | 46/47 (97,87%) | 46/72 (63,89%) | 44/45 | 1497,522 |
| J · So tiêu đề | 135 | 117 | 63/65 (96,92%) | 63/72 (87,5%) | 44/45 | 1596,078 |
| F · Gợi ý 1 | 90 | 78 | 44/45 (97,78%) | 44/48 (91,67%) | 29/30 | 1551,426 |
| H · Gợi ý 2 | 90 | 78 | 42/44 (95,45%) | 42/48 (87,5%) | 28/30 | 1569,319 |
| A · Xác nhận 1 | 90 | 78 | 45/48 (93,75%) | 45/48 (93,75%) | 27/30 | 1635,55 |
| B · Xác nhận 2 | 90 | 78 | 46/47 (97,87%) | 46/48 (95,83%) | 29/30 | 1468,926 |
| **A + B · Cùng cấu hình** | 180 | 156 | 91/95 (95,79%) | 91/96 (94,79%) | 56/60 | 1503,338 |

- **D** thử chọn theo đoạn văn. Một nguồn của câu hai ý ở hạng 6. Bỏ dấu trước khi tách câu làm nảy sinh một ý không có trong câu hỏi.
- **C** ưu tiên ý đã nêu trước khi cắt top 5. Năm đề xuất đúng bị bộ lọc chặn nhầm. Hai ví dụ là nhầm từ chỉ học viên với đường viền, nhầm thông tin về âm lượng với thao tác ghi âm.
- **V** thay đổi cả cách viết đoạn trích, lời nhắc và lược đồ. Dense đủ 72/72 ở top 5 nhưng Flash-Lite bỏ trống 18 câu có đáp án. V104 lọt một câu chỉ đủ nguồn cho một vế. Không quy toàn bộ thay đổi cho riêng một yếu tố.
- **J** đối chiếu tiêu đề đã kiểm với đoạn gốc. Còn hai đề xuất rỗng ở câu có đáp án. J007 mất nguồn nói về người tạo ứng dụng ở hạng 6. J128 trả sai loại sự kiện khi hỏi giờ. Bộ lọc còn nhầm chữ không dấu chỉ lần giao dịch với từ nối.
- **F, H** giữ sáu cách viết đoạn dẫn, bổ sung gợi ý từ vựng, phân biệt yêu cầu tìm vị trí với hỏi sự thật, phiên bản với nhật ký và hai ý với một từ chỉ mức độ. Hai tập này dùng cùng mã `4b47598`. Từ chối 57/60 câu thiếu nguồn nhưng chỉ đủ 86/96 câu có đáp án. Gộp hai tập đạt Recall 89,58%.
- **A, B** sửa cách tách từ nối, ý hỏi, yêu cầu thao tác và phạm vi thời gian, khóa ở mã `54de4cc`. Các tập khác nhau về tình huống nên chênh lệch qua các vòng là mô tả, không tách được tác dụng riêng của từng thay đổi.

## Chi phí và kiểm tra lại

| Bước | Lượt | Token vào | Token ra | P50 mạng ms | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lập chỉ mục | 72 | 7266 | — | 507,571 | 645,379 | 0,0014532 |
| Nhúng câu hỏi | 156 | 6688 | — | 502,165 | 632,509 | 0,0013376 |
| Flash-Lite | 156 | 48005 | 1859 | 790,118 | 912,641 | 0,019049 |

Riêng A và B đã gửi 384 yêu cầu, 61.959 token vào và 1.859 token ra, ước tính 0,0218398 USD. Cả tám tập dùng 1.728 yêu cầu mới, ước tính 0,0993593 USD. Không có yêu cầu nào thiếu số liệu tính giá. Dùng giá chuẩn cho [Gemini Embedding 2](https://aistudio.google.com/docs/models/gemini-embedding-2#pricing) 0,20 USD mỗi triệu token đầu vào và [Gemini 3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite#pricing) 0,30 USD đầu vào, 2,50 USD đầu ra. Chi phí ước tính theo token ghi nhận, chưa đối soát hóa đơn. Thời gian mạng của các bước không cộng thành P95 toàn luồng.

| Tập | Seed | Đã gửi trước | Văn bản đối chiếu | Lượt mới | USD ước tính | SHA-256 kế hoạch |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| D | 2912267 | 485 | 2541 | 96 | 0,005462 | `c78b9bd8c0212a6f…` |
| C | 2912268 | 581 | 2586 | 288 | 0,0168747 | `026db01bba70a38d…` |
| V | 2912269 | 869 | 2721 | 288 | 0,0180776 | `d34a5c20a32591bd…` |
| J | 2912270 | 1157 | 2856 | 288 | 0,0154242 | `0d540f7b28802439…` |
| F | 2912271 | 1445 | 2991 | 192 | 0,0106277 | `571a2ee6151fa1d4…` |
| H | 2912272 | 1637 | 3081 | 192 | 0,0110533 | `132a66908e26fc30…` |
| A | 2912273 | 1829 | 3171 | 192 | 0,0108713 | `e020b178b70fb2e4…` |
| B | 2912274 | 2021 | 3261 | 192 | 0,0109685 | `2f527902ef7d19ad…` |

Trước từng đợt, khóa câu, thẻ, nhãn tác giả, khoảng cấp quyền, mã, giá, điều kiện chấm, trần chi và mọi biến thể yêu cầu có thể gửi. So câu theo chuẩn hóa và ngưỡng gần trùng ký tự 0,90 với các tập cũ đã đăng ký. Kiểm trùng mã nguồn và dấu vân tay của yêu cầu. Mỗi bước đặt chỗ trước khi gửi. Mỗi câu chỉ có một nhánh thực sự gọi Gemini. Không dùng kết quả giả lập để tính các chỉ số trên. `gemini-embedding-2` ghim `2`, `gemini-3.5-flash-lite` ghim `3.5-flash-lite-07-2026`.

Từ gốc repo với môi trường Python backend, chạy `python -m scripts.vee_context.evidence007`. Thêm `--full` để xem phân nhóm và khoảng thống kê. Hai lệnh tính lại từ CSV đã bỏ văn bản, kiểm SHA-256 theo LF, không cần khóa API. Chỉ máy giữ biên nhận có thể thêm `--receipts` để kiểm thêm lịch sử, vector, kết quả đã trả và token. Không có lệnh gọi lại phiên. Chỉ công bố mã ca, nhóm, số đếm, kết quả, lý do và thời gian. Nguồn, câu hỏi, nhãn riêng và SQLite ở lại máy thử.

**Giới hạn.** Câu và thẻ đều tổng hợp, cùng tác giả đặt nhãn. Tách tập giúp đo trên câu mới, chưa có hai người chấm mù độc lập hoặc người dùng tự nhiên. Có sáu đợt ngắn tuần tự và ít nhóm nguồn. Chưa đo tải đồng thời, thời gian vẽ giao diện, P1 thực, luồng upload, hiểu hội thoại tự do hoặc lợi ích người xem. Đây là kiểm tra chọn đúng nguồn và từ chối, không suy ra tỷ lệ đúng của văn bản sinh tự do. Giữ nguyên hành vi hồ sơ thật, C4 và các điều kiện phát hành M005/M007.
