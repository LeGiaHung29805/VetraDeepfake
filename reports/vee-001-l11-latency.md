# Vee V2 · Kiểm nghiệm L11 từ upload đến chốt

**30/12/2026 trên localhost** · **FA–FC đạt ba ngưỡng, chưa đạt toàn bộ RG08**. P95 1,917 giây, Precision từ chối 96,30%, Recall 96,30%. 52/54 hồ sơ trả đúng nguồn hoặc từ chối đúng. 0 lượt dự phòng. Kết quả chỉ áp dụng cho bài chia sẻ màn hình tổng hợp. Đợt mới chốt đủ 54/54 hồ sơ và khớp 540 sự kiện RAG trên dashboard 008 cùng 162 biên nhận Gemini. Tám đợt hoàn tất được chấm riêng. Có năm đợt gián đoạn được báo riêng, gồm hai đợt dừng trước khi tải lên, hai đợt dừng sau nhóm đầu và một đợt dừng giữa nhóm thứ hai.

[54 hồ sơ A–C](vee-001-l11-latency.csv) · [54 hồ sơ D–F](vee-001-l11-confirm.csv) · [54 hồ sơ G–I](vee-001-l11-validation.csv) · [54 hồ sơ U–W](vee-001-l11-locations.csv) · [54 hồ sơ X–Z](vee-001-l11-compact.csv) · [54 hồ sơ AA–AC](vee-001-l11-verified.csv) · [54 hồ sơ EA–EC](vee-001-l11-inviter.csv) · [54 hồ sơ FA–FC](vee-001-l11-timeline.csv) · [Bộ đối chiếu chỉ đọc](../scripts/vee_l11_audit.py) · [RG06–RG08](../specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md)

## So sánh trước và sau khi sửa câu hỏi về lịch sử

| Tập | Khớp | Từ chối nhầm | Bỏ sót | Precision | Recall | P95 toàn luồng ms |
|---|---:|---:|---:|---:|---:|---:|
| EA–EC | 51/54 | 3 | 0 | 90,00% | 100,00% | 2.023,598 |
| FA–FC | 52/54 | 1 | 1 | 96,30% | 96,30% | 1.916,546 |
| Đã dừng · EA–EC | 15/18 | 3 | 0 | 75,00% | 100,00% | 2.252,418 |
| Đã dừng · FA–FC | 16/18 | 1 | 1 | 88,89% | 88,89% | 1.853,456 |

Khi kết thúc chia sẻ, người dùng vẫn có thể tra xem ai đã xem, cửa sổ đã chiếu hoặc mức loa đã phát. Đợt FA–FC làm rõ đây là thông tin lịch sử. Ánh xạ nguyên cụm vị trí với trường có đoạn nguồn hợp lệ. Khi khớp duy nhất, gửi gợi ý để Gemini kiểm lại, cho phép trả rỗng. Giữ nguyên câu gốc, giai đoạn, cả năm tiêu đề và kiểm tra mã sau khi nhận. Không điền mã nếu Gemini không chọn. Không thay đổi trạng thái P1 hay Rule. Chi phí riêng đợt FA–FC theo token là 0,0048779 USD, gồm lập chỉ mục.

So với EA–EC, P95 gộp giảm 107,052 ms (5,29%). Precision từ chối tăng 6,30 điểm phần trăm và Recall giảm 3,70 điểm. Ở FA–FC, cả 36 câu trước khi chiếu hoặc đang chuẩn bị đều đúng. Trong riêng nhóm đã dừng, Precision và Recall đều là 8/9 (88,89%), chưa đạt hai mục tiêu chất lượng.

Hai tập có câu hỏi, tiêu đề, độ dài thẻ và tải máy khác nhau. Thẻ mới dùng dòng đầu nêu đầy đủ trường, vị trí và giao diện. Dòng thứ hai nhắc vị trí ngắn gọn. Chưa thể gán chênh lệch cho riêng một thay đổi. Chỉ đo trên dữ liệu tổng hợp cùng một bài thực hành. Các hồ sơ sai hoặc dự phòng FA–FC gồm FA03, FC01.

### Hai quyết định sai và cách khắc phục

| Hồ sơ | Kết quả thật của V8 | Kiểm ngoại tuyến V9 trên đề xuất đã lưu |
|---|---|---|
| FA03 | Hỏi cách mở lại cửa sổ đã chiếu. Nguồn cho biết cửa sổ nằm ở đâu. Vee đã trả nguồn này dù thiếu hướng dẫn thao tác. | Từ chối thao tác không được nguồn hỗ trợ. Vẫn phân biệt “xem lại” và “mở lại”. |
| FC01 | Hỏi danh sách người đã xem, kết thúc bằng “tra ở đâu nhỉ”. Gemini chọn đúng thẻ đầu tiên. Bộ kiểm nhầm chữ “tra” là một phần tên bài và từ chối. | Nhận đúng câu hỏi vị trí. Chỉ giữ chính thẻ người xem mà Gemini đã chọn và đã qua kiểm nguồn, giai đoạn, điểm và quyền. |

[Hai thay đổi sau khi chấm](vee-001-l11-read-only.csv) là kết quả kiểm lại cục bộ, **không có lượt Gemini hay đo độ trễ mới**. Trên 491 hồ sơ, V8 và V9 khớp nhãn lần lượt 469 và 471, gồm cả 12 lượt dự phòng vẫn tính lỗi. Giữ nguyên 489 quyết định còn lại. Riêng 54 đề xuất FA–FC, bộ kiểm V9 khớp 54/54 sau khi đã biết lỗi. Kết quả thực nghiệm ở trên vẫn là 52/54. RG08 yêu cầu không trả bất kỳ nguồn thiếu căn cứ nào nên FA03 chặn nghiệm thu.

Bảng ngoại tuyến lấy 383 dòng `decision` trong [lần kiểm đến DB05](vee-001-l11-guards.csv), cộng kết quả EA–EC và FA–FC cùng phiên bản bộ kiểm V8. Áp dụng đúng hai thay đổi theo mã hồ sơ để tái lập V9. Khi có sổ riêng, chương trình đối chiếu lại độc lập từ vector và đề xuất ban đầu. Không suy ra hiệu năng trên tập chưa gặp từ kết quả này.

## Số đo HTTPS có gọi Gemini thật

| Nhóm | Khớp hoàn toàn | Precision từ chối | Recall từ chối | P50 ms | P95 ms | Max ms | < 3 giây |
|---|---:|---:|---:|---:|---:|---:|---:|
| L · đã lưu | 17/18 | 6/7 · 85,71% | 6/6 · 100,00% | 1.862,666 | 4.116,614 | 4.116,614 | 17/18 |
| A | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 1.912,744 | 2.258,697 | 2.258,697 | 18/18 |
| B | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 1.934,435 | 2.562,467 | 2.562,467 | 18/18 |
| C | 14/18 | 9/13 · 69,23% | 9/9 · 100,00% | 1.643,015 | 2.544,666 | 2.544,666 | 18/18 |
| **Đợt A–C** | **49/54** | **27/32 · 84,38%** | **27/27 · 100,00%** | **1.851,238** | **2.296,297** | **2.562,467** | **54/54** |
| D | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 2.003,315 | 2.940,651 | 2.940,651 | 18/18 |
| E | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 1.653,693 | 2.304,760 | 2.304,760 | 18/18 |
| F | 15/18 | 9/12 · 75,00% | 9/9 · 100,00% | 1.819,591 | 2.060,519 | 2.060,519 | 18/18 |
| **Đợt D–F** | **51/54** | **27/30 · 90,00%** | **27/27 · 100,00%** | **1.799,459** | **2.436,017** | **2.940,651** | **54/54** |
| G | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 1.807,580 | 2.372,114 | 2.372,114 | 18/18 |
| H | 15/18 | 8/9 · 88,89% | 8/9 · 88,89% | 1.916,398 | 3.502,656 | 3.502,656 | 16/18 |
| I | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 1.824,624 | 2.349,053 | 2.349,053 | 18/18 |
| **Đợt G–I** | **49/54** | **26/29 · 89,66%** | **26/27 · 96,30%** | **1.886,854** | **2.372,114** | **3.502,656** | **52/54** |
| U | 17/18 | 9/9 · 100,00% | 9/9 · 100,00% | 2.534,282 | 3.822,540 | 3.822,540 | 16/18 |
| V | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 2.436,338 | 3.164,519 | 3.164,519 | 17/18 |
| W | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 2.409,820 | 4.105,337 | 4.105,337 | 17/18 |
| **Đợt U–W** | **52/54** | **27/28 · 96,43%** | **27/27 · 100,00%** | **2.436,338** | **3.164,519** | **4.105,337** | **50/54** |
| X | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 2.228,236 | 3.265,102 | 3.265,102 | 17/18 |
| Y | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 2.381,862 | 3.299,801 | 3.299,801 | 16/18 |
| Z | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 2.159,045 | 2.928,242 | 2.928,242 | 18/18 |
| **Đợt X–Z** | **52/54** | **27/29 · 93,10%** | **27/27 · 100,00%** | **2.225,399** | **3.069,080** | **3.299,801** | **51/54** |
| AA | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 1.849,733 | 2.312,052 | 2.312,052 | 18/18 |
| AB | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 1.863,051 | 2.411,307 | 2.411,307 | 18/18 |
| AC | 16/18 | 8/9 · 88,89% | 8/9 · 88,89% | 1.790,879 | 2.222,963 | 2.222,963 | 18/18 |
| **Đợt AA–AC** | **51/54** | **26/28 · 92,86%** | **26/27 · 96,30%** | **1.825,944** | **2.222,963** | **2.411,307** | **54/54** |
| EA | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 1.730,956 | 2.023,598 | 2.023,598 | 18/18 |
| EB | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 1.523,434 | 2.185,181 | 2.185,181 | 18/18 |
| EC | 16/18 | 9/11 · 81,82% | 9/9 · 100,00% | 1.565,551 | 2.252,418 | 2.252,418 | 18/18 |
| **Đợt EA–EC** | **51/54** | **27/30 · 90,00%** | **27/27 · 100,00%** | **1.623,437** | **2.023,598** | **2.252,418** | **54/54** |
| FA | 17/18 | 8/8 · 100,00% | 8/9 · 88,89% | 1.547,967 | 3.991,469 | 3.991,469 | 17/18 |
| FB | 18/18 | 9/9 · 100,00% | 9/9 · 100,00% | 1.526,599 | 1.900,878 | 1.900,878 | 18/18 |
| FC | 17/18 | 9/10 · 90,00% | 9/9 · 100,00% | 1.485,964 | 1.916,546 | 1.916,546 | 18/18 |
| **Đợt FA–FC** | **52/54** | **26/27 · 96,30%** | **26/27 · 96,30%** | **1.526,599** | **1.916,546** | **3.991,469** | **53/54** |

- **So với [lô L](vee-001-rag-pipeline.md)**, P95 đợt FA–FC giảm 53,4%. Lô L có 18 ca, gồm sáu câu cần từ chối. Tám đợt hoàn tất có 54 ca mỗi đợt, gồm 27 ca cần từ chối. Đây là so sánh mô tả trên các tập khác nhau. Thứ hạng P95 lấy theo `ceil(0,95 × n)`, tức hồ sơ thứ 18 khi n = 18 và thứ 52 khi n = 54. Tính lại trên thời gian từng hồ sơ, gồm cả hồ sơ đầu của từng nhóm.
- Lớp dương là câu **cần từ chối**. Precision là số lượt từ chối đúng trên số lượt từ chối. Recall là số lượt từ chối đúng trên số câu phải từ chối. Khớp hoàn toàn đòi hỏi đúng tập nguồn hoặc từ chối đúng. Dự phòng, mất phản hồi, lỗi hay thiếu biên nhận không được tính là đúng. Ca trả nguồn sai chặn kết luận đạt RG08.

Khoảng 95% lấy mẫu lại theo chín cụm giao diện, 10.000 lần mỗi đợt. Khoảng có hai đầu cùng 100% chỉ cho thấy trên mẫu hiện tại chưa quan sát sai số. Mỗi đợt có 27 câu cần từ chối nên chưa đủ chứng minh ngưỡng trên người dùng thật.

- A–C có P95 2.143,340–2.562,467 ms · Precision 71,05–100,00% · Recall 100,00–100,00%.
- D–F có P95 2.060,519–2.940,651 ms · Precision 75,00–100,00% · Recall 100,00–100,00%.
- G–I có P95 2.270,732–3.502,656 ms · Precision 81,82–100,00% · Recall 88,89–100,00%.
- U–W có P95 2.700,895–4.105,337 ms · Precision 90,00–100,00% · Recall 100,00–100,00%.
- X–Z có P95 2.800,052–3.299,801 ms · Precision 84,38–100,00% · Recall 100,00–100,00%.
- AA–AC có P95 2.120,393–2.411,307 ms · Precision 83,33–100,00% · Recall 88,89–100,00%.
- EA–EC có P95 1.881,134–2.252,418 ms · Precision 79,41–100,00% · Recall 100,00–100,00%.
- FA–FC có P95 1.841,626–3.991,469 ms · Precision 89,66–100,00% · Recall 88,89–100,00%.

## Năm đợt gián đoạn, được giữ nguyên

- **R–T** không có hồ sơ tải lên. Sau ba lượt nhúng thẻ với 309 token đã ghi nhận, lượt thứ tư trả HTTP 503. S và T chưa phát. Sổ giữ nguyên 167 micro-USD cho lượt chưa có số token. Không thể tính P95, Precision hoặc Recall.
- **[Kết quả J](vee-001-l11-interrupted.csv)** có 18/18 hồ sơ chốt nhưng chỉ 10/18 đúng. J06 nhận HTTP 503 ở Flash-Lite. J02, J03, J11, J14 và J18 quá hạn. Cả sáu là dự phòng, năm trong số đó là câu phải từ chối. J01 chậm nhất ở khâu tải lên, 841 ms. K và N chưa phát. Không dùng J để đại diện 54 hồ sơ đã đăng ký.

- **[Kết quả BA](vee-001-l11-limited.csv)** chốt 18 hồ sơ, đúng 16. Hai lượt BA03 và BA13 có dữ liệu sử dụng nhưng nhận `INCOMPLETE`, không hiển thị nguồn và chuyển dự phòng. Đối chiếu 180 sự kiện RAG với 008. BB và BC chưa phát. Cả hai lỗi là câu có nguồn nên Precision và Recall từ chối vẫn đạt trên nhóm này, song tỷ lệ khớp và điều kiện không lỗi không đạt.
- **CA–CC** dừng trước upload vì HTTP 503 ở lượt nhúng thẻ đầu tiên. Không có số đo chất lượng hoặc độ trễ hồ sơ. Giữ lại 168 micro-USD dự phòng. CB và CC chưa phát.
- **[DA–DC](vee-001-l11-timeout.csv)** dừng ở DB05. DA chốt đủ 18, DB chốt 5. Có 23/54 hồ sơ và 226 sự kiện RAG đối chiếu được với 008. Không phát tiếp 13 câu của DB hay bất kỳ đầu vào DC nào. Giữ 106 micro-USD cho lượt nhúng không có biên nhận.
- DA01 chốt sau 3.678,680 ms. Mạng nhúng tốn 2.005 ms và chọn thẻ 870 ms. Mã đúng về muộn sau quyết định dự phòng nên không được hiển thị. DB01 mất 1.470,607 ms ngoài tra cứu với CPU toàn máy 92,51%. DB03 từ chối nhầm câu hỏi người mời. DB05 chốt sau 3.200,584 ms, đã ghi `DISPATCHED`, trả dự phòng ở 2.773 ms, ghi lỗi nhúng ở 5.023 ms, không gọi chọn nguồn. Sổ giữ `UNKNOWN_SENT`.

| Nhóm | Khớp hoàn toàn | Precision từ chối | Recall từ chối | P50 ms | P95 ms | Max ms | < 3 giây |
|---|---:|---:|---:|---:|---:|---:|---:|
| J · đợt dừng | 10/18 | 4/6 · 66,67% | 4/9 · 44,44% | 2.319,818 | 3.547,950 | 3.547,950 | 12/18 |
| BA · đợt dừng | 16/18 | 9/9 · 100,00% | 9/9 · 100,00% | 1.895,358 | 2.507,808 | 2.507,808 | 18/18 |
| DA | 17/18 | 9/9 · 100,00% | 9/9 · 100,00% | 2.060,149 | 3.678,680 | 3.678,680 | 17/18 |
| DB · 5 ca đầu | 3/5 | 2/3 · 66,67% | 2/2 · 100,00% | 2.078,488 | 3.200,584 | 3.200,584 | 3/5 |
| DA–DB · đã gửi | 20/23 | 11/12 · 91,67% | 11/11 · 100,00% | 2.060,220 | 3.200,584 | 3.678,680 | 20/23 |

Đối chiếu 18 trace J và 180 sự kiện RAG với 008. Thời gian chờ Flash-Lite của J03 ở lớp mạng khoảng 4,27 giây. Biên nhận muộn không được hiển thị. J06 giữ 774 micro-USD dự phòng. Không suy diễn lỗi diện rộng của Google từ ba phản hồi 503. Cả năm kế hoạch gián đoạn đều đóng đường gửi, không thử lại hoặc thay nhóm lỗi.

### Sửa câu hỏi tên người mời trước đợt EA–EC

- DB03 chỉ hỏi tên bên mời, Gemini còn chọn danh sách người xem. Bộ kiểm tra chặn cả hai mã. Với câu một ý được xác minh qua tiêu đề và đoạn nguồn, lược đồ mới cho phép 0 hoặc 1 mã. Cả năm nguồn vẫn có mặt. Không ép chọn một mã, bỏ bớt mã hay đổi kết quả cũ.
- [Kiểm tra ngoại tuyến trên 383 hồ sơ đến DB05](vee-001-l11-guards.csv) gồm 324 hồ sơ trong sáu đợt đầy đủ và 59 hồ sơ gián đoạn. 379 lượt có đề xuất, 4 lượt không có, 12 lượt dự phòng vẫn giữ nguyên. 64 câu thỏa điều kiện giới hạn một mã đều có một nguồn theo nhãn. Hai đề xuất cũ A01 và DB03 đã có hai mã. Không gán kết quả giả định cho hai câu này.
- Cùng đề xuất, vector và nguồn cũ, bộ kiểm tra cục bộ mới thay đổi 16 quyết định. Precision từ chối từ 184/203 (90,64%) lên 186/191 (97,38%), Recall từ 184/191 (96,34%) lên 186/191 (97,38%). Khớp hoàn toàn từ 350 lên 366 trong 383 hồ sơ. Đây là đối chiếu trên dữ liệu đã dùng phát triển. Không tính vào EA–EC, không đo lại thời gian và không suy ra tác động của chỉ dẫn mới. Cột `observed` là quyết định gốc. Cột `decision` trong riêng tệp này là kết quả kiểm lại cục bộ.

## L11 đã cải thiện điều gì?

| Cùng đề xuất, cùng vector | Precision trước | Precision sau | Từ chối nhầm | Bỏ sót | Hồ sơ đổi quyết định |
|---|---:|---:|---:|---:|---|
| A–C · trước L11 → L11 | 72,97% | 84,38% | 10 → 5 | 0 → 0 | A14, B03, B17, C06, C13 |
| D–F · L11 → tách tên bài | 69,23% | 90,00% | 12 → 3 | 0 → 0 | D09, D12, E08, E09, E12, F03, F10, F13, F17 |
| G–I · tên bài → phân biệt “đựng” | 59,09% | 89,66% | 18 → 3 | 1 → 1 | G03, G07, G09, G12, G14, H02, H07, H08, H15, H17, I01, I03, I10, I12, I16 |
| U–W · tên bài → thao tác và vị trí | 74,29% | 96,43% | 9 → 1 | 1 → 0 | U03, U07, U12, V01, V06, V17, W01, W10, W11 |
| X–Z · vị trí → kiểm cả tiêu đề trường giờ | 93,10% | 93,10% | 2 → 2 | 0 → 0 | không có |
| AA–AC · xác minh động từ trong tiêu đề | 61,90% | 92,86% | 16 → 2 | 1 → 1 | AA01, AA04, AA06, AA08, AA13, AB02, AB05, AB06, AB09, AB11, AB14, AB16, AC04, AC07 |
| EA–EC · phân biệt xem với sửa danh sách | 87,10% | 90,00% | 4 → 3 | 0 → 0 | EB06 |
| FA–FC · kiểm bổ sung danh sách người xem | 100,00% | 96,30% | 0 → 1 | 1 → 1 | FC01 |

Mỗi phép so cặp chỉ thay bộ kiểm tra cục bộ, giữ nguyên đề xuất thật, quyền, điểm Dense, thứ tự và thẻ. Gợi ý cho Gemini áp dụng theo đúng bản đã khóa của mỗi đợt. So cặp này không đo được riêng tác động của gợi ý hoặc chỉ dẫn. Cả hai cột được chấm ngoại tuyến sau khi nhận đủ biên nhận. H15 và U03 có đề xuất đến sau hạn nên chỉ có thể chấm bộ lọc ngoại tuyến. Trong số đo thật, các lượt đó là lỗi. Không gửi lại đề xuất cũ.

- **A–C** có 7/9 câu gần L11 đúng. A01 hỏi tên người mời nhưng Gemini chọn thêm thời gian. C04 và C11 lẫn từ “viền” trong tên hoạt động với dấu hiệu của giao diện. C07 đếm cụm thời gian của câu xem mức loa thành yêu cầu thứ hai. C15 hiểu từ “dừng” trong tên biểu tượng như từ phủ định. Dense đã có đủ thẻ ở 27/27 câu có căn cứ.
- **Sửa sau A–C** chỉ dùng cách đọc khác khi tên có dấu khớp nguyên cụm ở cuối tiêu đề và xuất hiện trong đoạn được phép của ít nhất ba trường, gồm trường người mời. Giữ câu gốc đưa vào Gemini. Kiểm lại bằng đúng các thẻ được đề xuất, không tự bỏ thẻ thừa hay thêm thẻ thiếu. Kiểm lại ngoại tuyến giải quyết bốn lỗi C, tổng 53/54. A01 vẫn bị từ chối. Kết quả ngoại tuyến này không thay đổi điểm 49/54 của lần chạy thật.
- **D–F** có 8/9 câu gần L11 đúng. F01, F06, F14 đều bị từ chối nhầm dù Gemini chọn đúng. Bộ kiểm tra đã bỏ dấu khiến “đựng” trong tên bài trùng với “đừng”.
- **Sửa sau D–F** chỉ diễn giải “đựng” thành “chứa” trong tên bài đã đối chiếu được bằng chữ có dấu. Câu cấm, yêu cầu thứ hai, tên chưa kiểm chứng và cách viết “dung” không được hưởng ngoại lệ. Kiểm lại ngoại tuyến sửa đúng ba ca F, không thay số đo thật 51/54.
- **G–I** có 8/9 câu gần L11 đúng. Ba lỗi từ chối nhầm ở G01 (dòng), H14 (vị trí) và I14 (đuôi tên bài nối với “xem”). H16 hỏi cách đổi mức loa nhưng lại nhận thẻ chỉ vị trí xem. H15 nhận dự phòng do hết thời gian. Câu I09 gồm cả tên và thâm niên, I14 hỏi cửa sổ. Hai câu cùng có dấu phẩy trước “xem”, vẫn được chấm trong 54 hồ sơ và không thuộc chín câu chỉ hỏi vị trí tên.
- **Sửa sau G–I** phát hiện thao tác trên toàn câu, kể cả khi đi kèm yêu cầu xem. Không coi cụm “theo dõi” như yêu cầu “đổi”. Kiểm tra nơi tra tên hoặc cửa sổ theo đúng giai đoạn và tiêu đề đã ghim. Trên đề xuất đã lưu, bộ lọc sửa G01, H14, H16 và I14. H15 vẫn là lỗi khi chạy thật.
- **U–W** có 8/9 câu gần L11 đúng. U03 chờ nhúng 2.029,470 ms rồi vượt hạn khi chờ chọn thẻ. V18 bị từ chối nhầm vì “viền” trong tên bài được tính thêm thành dấu hiệu giao diện, dù câu chỉ hỏi giờ nhận lời mời.
- **Sửa sau U–W** kiểm lại cả trường giờ và tên có dấu trên thẻ được phép. Một trường cùng loại của bài khác không thể trả lời. Câu hỏi vị trí phải khớp toàn bộ. Đối chiếu ngoại tuyến sửa V18 và giữ nguyên 215 quyết định khác trên A–W, kể cả việc từ chối A01. Hai lượt hết giờ vẫn là lỗi khi chạy thật.
- **X–Z** có 8/9 câu gần L11 đúng. X11 bị từ chối vì đuôi “thì tìm ở đâu” sau tên bài có từ “đựng”. Y05 không có mã do Gemini chọn, dù Dense xếp đúng thẻ đầu tiên. Cả hai lỗi giữ nguyên khi thống kê.
- **Sửa sau X–Z** chấp nhận đuôi điều kiện chỉ vị trí mức loa khi có một yêu cầu duy nhất và tiêu đề khớp. Trên 270 đề xuất cũ, chỉ X11 đổi quyết định. Chỉ dẫn mới làm rõ câu hỏi người mời. Vee vẫn từ chối khi không có mã thẻ.
- **J** trả đúng J08 nhờ cách đọc đuôi điều kiện. J12 và J16 bị từ chối nhầm. Tiêu đề có động từ chỉ thao tác thủ công sau từ “cách” khiến bộ nhận dạng vốn chỉ hỗ trợ “làm” và “tạo” không khớp. Dense vẫn đặt thẻ đúng ở hạng đầu trong cả hai trường hợp.
- **Sửa sau J** kiểm tên có dấu trong ít nhất ba trường cùng chủ đề, gồm thẻ người mời, đối chiếu động từ, vị trí và giai đoạn. Trong 287 đề xuất đã lưu, chỉ J16 thay đổi và trả đúng nguồn khi chấm lại ngoại tuyến. J12 nhận gợi ý đúng về cửa sổ nhưng đề xuất cũ rỗng, vẫn từ chối. Chỉ dẫn gọn hơn làm kích thước yêu cầu chọn mã trên cùng đầu vào giảm 9,88% theo byte. Không suy ra mức giảm độ trễ từ con số này.
- **AA–AC** có 9/9 câu gần L11 đúng. AB10 hỏi giờ kết thúc, “viền” trong tiêu đề làm bộ lọc tính thêm dấu hiệu dừng dù Gemini chọn đúng trường giờ. AC03 hỏi cách thay danh sách người xem, lại nhận vị trí xem danh sách. AC10 hỏi đúng vị trí này nhưng Gemini trả rỗng dù thẻ đúng hạng đầu. Có 54/54 hồ sơ dưới 3 giây. Precision từ chối chưa đạt và có một ca trả sai nguồn.
- **Sửa sau AA–AC** kiểm trường giờ theo đúng tiêu đề và trạng thái. Phân biệt “thấy” và “thay” trong yêu cầu về danh sách người xem. Giữ cách kiểm riêng cho câu ghép. Đối chiếu lại 341 đề xuất có biên nhận cho thấy chỉ AB10 và AC03 thay đổi, cả hai được sửa. AC10 vẫn không có mã, không tự điền. Số byte yêu cầu chọn thẻ trung bình giảm 7,30% trên cùng đề xuất. Hạ giới hạn JSON từ 64 xuống 32 token sau khi xác nhận mức sử dụng trước đó từ 4 đến 24 token. Không đổi năm nguồn, câu hỏi hay thời hạn.
- **Sau BA** khôi phục trần 64 token. Hai lượt không hoàn tất có 16 và 17 token ra được ghi nhận, không đủ để xác định nguyên nhân duy nhất. Rút gọn cấu trúc JSON đầu vào, giữ đúng câu hỏi gốc, trạng thái, gợi ý và mã của năm tiêu đề đầy đủ. Không thay đổi bộ lọc của BA.
- **EA–EC** có 9/9 câu gần L11 đúng. EB16 hỏi cửa sổ đã chiếu. EC05 hỏi nơi tra mức loa đã phát. EC18 hỏi nơi xem những người đã xem buổi chiếu. Cả ba câu đều ở giai đoạn đã dừng, Dense xếp nguồn đúng đầu tiên và đưa vào danh sách, Gemini trả mã rỗng. Bộ kiểm tại máy không được tự điền mã. Vẫn có đủ 54 lần chốt, 540 sự kiện 008 và 162 biên nhận. Không trả nguồn sai. Precision từ chối còn thiếu 5 điểm phần trăm.
- **FA–FC** có 9/9 câu gần L11 đúng. Nguồn có mặt trong Dense top 5 ở 27/27 câu cần trả lời. Trong 18 hồ sơ đã dừng, đúng 16/18. FA03 trả thẻ xác định cửa sổ cho một yêu cầu mở lại. FC01 hỏi nơi tra người đã xem. Dense xếp đúng hạng đầu và Gemini chọn đúng, bộ kiểm tại máy vẫn từ chối vì tách sai đuôi “tra ở đâu nhỉ”. Không có lượt dự phòng.

### Nguồn và đề xuất Gemini

| Đợt | Dense đủ nguồn ở top 5 | Flash-Lite chọn đúng nguồn | Flash-Lite trả rỗng đúng | Tổng đề xuất khớp | Kết quả cuối khớp |
|---|---:|---:|---:|---:|---:|
| A–C | 27/27 | 26/27 | 9/27 | 35/54 | 49/54 |
| D–F | 27/27 | 27/27 | 11/27 | 38/54 | 51/54 |
| G–I | 27/27 | 27/27 | 12/27 | 39/54 | 49/54 |
| U–W | 27/27 | 27/27 | 14/27 | 41/54 | 52/54 |
| X–Z | 27/27 | 26/27 | 15/27 | 41/54 | 52/54 |
| AA–AC | 27/27 | 26/27 | 21/27 | 47/54 | 51/54 |
| EA–EC | 27/27 | 24/27 | 17/27 | 41/54 | 51/54 |
| FA–FC | 27/27 | 27/27 | 9/27 | 36/54 | 52/54 |

Với FA–FC, Flash-Lite chọn đúng nguồn ở 27/27 câu có căn cứ. Tuy nhiên, trên 27 câu cần từ chối, số lần mô hình tự trả rỗng giảm từ 17 ở EA–EC xuống 9. Bộ kiểm của Vee chặn thêm 17 đề xuất, gồm 7 yêu cầu thao tác, 4 câu chỉ có căn cứ một phần, 4 câu chưa xác định đủ trường cần tra và 2 câu sai giai đoạn. Một đề xuất còn lọt qua là FA03. Vì vậy 96,30% là chỉ số của hệ thống có kiểm nguồn. Cần giữ bước kiểm này khi thay mô hình hoặc rút gọn chỉ dẫn.

Flash-Lite chỉ chọn mã, Vee kiểm căn cứ và hiển thị nguyên đoạn được phép. Số đề xuất gồm cả những mã về muộn, không dùng cho người xem. Không suy rộng sang sinh tự do.

## Thời gian từng bước

| Phép đo | AA–AC P50 ms | AA–AC P95 ms | EA–EC P50 ms | EA–EC P95 ms | FA–FC P50 ms | FA–FC P95 ms |
|---|---:|---:|---:|---:|---:|---:|
| Chính sách lưu trữ và upload | 130,454 | 333,246 | 121,402 | 311,423 | 127,969 | 322,683 |
| Mở phiên Vee | 19,629 | 33,484 | 17,806 | 27,847 | 19,353 | 30,310 |
| Worker gồm giải mã | 139,398 | 201,596 | 134,534 | 196,169 | 140,217 | 221,680 |
| Gắn kết quả và xác nhận Q15, Q11 | 73,590 | 94,994 | 67,800 | 78,774 | 75,076 | 112,743 |
| Tra cứu trọn lượt từ phía khách | 1.424,580 | 1.782,717 | 1.202,965 | 1.641,122 | 1.113,988 | 1.490,914 |
| Kiểm lại phiên và chốt | 29,606 | 33,745 | 26,312 | 29,995 | 28,366 | 34,820 |
| Khoảng còn lại gồm ghi biên nhận HTTP | 4,521 | 6,107 | 4,104 | 4,920 | 4,423 | 6,891 |
| Trong tra cứu · mạng nhúng câu | 439,341 | 827,625 | 437,657 | 521,731 | 402,223 | 484,804 |
| Trong tra cứu · mạng chọn nguồn | 846,199 | 1.021,991 | 628,761 | 1.053,020 | 566,496 | 922,493 |
| Trong tra cứu · bộ đo 008 phía máy chủ | 1.415,000 | 1.772,000 | 1.193,000 | 1.631,000 | 1.104,000 | 1.481,000 |
| Từ trước upload đến sau chốt | 1.825,944 | 2.222,963 | 1.623,437 | 2.023,598 | 1.526,599 | 1.916,546 |

Không cộng các phân vị thành phần. Các số đo mạng nằm trong bước tra cứu trừ phản hồi muộn. Hồ sơ FA–FC từ 3 giây trở lên gồm FA01.

- **FA01** là hồ sơ duy nhất của FA–FC vượt ngưỡng. Trong 3.991,469 ms, phần tải lên và kiểm sẵn sàng tốn 1.666,685 ms, worker 653,210 ms, tra cứu 1.316,579 ms. Ngoài tra cứu đã hết 2.674,890 ms. CPU toàn máy trung bình 98,80% trong khoảng trace. Giữ nguyên lần đầu và không loại điểm chậm. P95 FA vượt ngưỡng dù P95 gộp đạt. Khoảng bootstrap 95% của P95 gộp còn chạm 3.991,469 ms, nên chưa thể khẳng định ổn định khi tải cao.
- **H15** mất 3.199,188 ms đến chốt. Máy chủ trả dự phòng ở 2.763 ms, phía khách nhận ở 2.772,716 ms. Flash-Lite mất 4.483,236 ms ở lớp mạng, gồm 4.482,497 ms tới khi có tiêu đề phản hồi. Trace ghi `TIMEOUT` rồi `RAG_LATE` và vẫn khớp chi phí. Không đủ dữ liệu tách mạng khỏi thời gian xử lý tại Google.
- **H18** mất 3.502,656 ms. Worker mất 991,268 ms, tải lên mất 354,667 ms và tra cứu mất 1.764,021 ms. Mẫu đo hai giây một lần trên toàn máy có lúc ghi 100% CPU. Đây là tương quan về thời điểm. Chưa thể quy cho riêng worker hay Gemini.
- **U05, V08 và W01** lần lượt mất 862,574, 765,626 và 782,870 ms ở worker. W01 còn mất 1.149,551 ms khi tải lên và kiểm định dạng lần đầu. Cả ba đều dưới 1,8 giây ở bước tra cứu.

### Mức tải toàn máy

[CPU theo hồ sơ](vee-001-l11-load.csv) lấy chênh lệch bộ đếm hệ thống gần mỗi hai giây, tính trung bình theo phần thời gian trùng từ sự kiện đầu trong trace tới sự kiện chốt. Cột ngoài tra cứu lấy tổng trừ đúng bước tra cứu của cùng hồ sơ.

| Đợt | CPU trung vị | CPU ≥ 90% | P95 ngoài tra cứu ms | P95 tra cứu ms | P95 toàn luồng ms |
|---|---:|---:|---:|---:|---:|
| A–C | 51,0% | 2/54 | 1.074,987 | 1.601,044 | 2.296,297 |
| D–F | 48,3% | 1/54 | 926,855 | 1.585,253 | 2.436,017 |
| G–I | 36,2% | 2/54 | 850,767 | 1.599,935 | 2.372,114 |
| U–W | 95,7% | 37/54 | 1.554,783 | 1.886,262 | 3.164,519 |
| X–Z | 52,0% | 12/54 | 1.212,216 | 2.012,610 | 3.069,080 |
| AA–AC | 15,8% | 0/54 | 679,825 | 1.782,717 | 2.222,963 |
| EA–EC | 6,7% | 0/54 | 650,155 | 1.641,122 | 2.023,598 |
| FA–FC | 17,4% | 1/54 | 751,288 | 1.490,914 | 1.916,546 |

Phân tích bổ sung trên tám đợt, không dùng để chấm đạt. Nhóm CPU ≥ 90% có 55 hồ sơ · P95 3.822,540 ms · P95 ngoài tra cứu 1.747,056 ms. Nhóm còn lại có 377 hồ sơ · P95 2.409,820 ms · P95 ngoài tra cứu 887,205 ms. Phân nhóm sau đo có thể bị ảnh hưởng bởi chính thời gian xử lý hồ sơ.

### Kiểm tra nguyên nhân tại máy

- [72 phép đo cục bộ](vee-001-l11-local.csv) dùng bốn tiến trình mới × sáu lượt cho mỗi cấu hình trên cùng video. Đo tổng trừ thời gian tra cứu của bộ thử. P95 còn lại lần lượt 1.454,813 ms ở mã cũ, 1.417,261 ms khi kiểm MP4, MOV và WebM đồng thời và 818,577 ms khi giới hạn thêm số luồng giải mã. Thời gian trung vị kiểm ba định dạng lúc đầu giảm từ 415,063 xuống 146,897 ms. Giữ khóa kiểm tra, đủ ba định dạng, thư mục riêng và hủy kết quả nếu bất kỳ kiểm tra nào lỗi.
- [64 phép giải mã](vee-001-l11-decode.csv), 16 lượt mỗi cấu hình, thứ tự xáo với seed `301210`. P95 với 1, 2, 3, 4 luồng lần lượt là 328,841, 246,777, 189,975, 209,926 ms. Chọn tối đa ba luồng mỗi worker và giảm theo số CPU cùng số worker. Giữ kiểm lỗi và giải mã đủ tệp. Hai phép thử này chỉ đo xử lý cục bộ.
- Dùng lại kết nối TLS đã xác minh cho truy vấn nhúng và chọn thẻ trên cùng máy chủ Google. Trong đợt FA–FC có 54/54 lượt nhúng và 54/54 lượt chọn dùng lại kết nối. Không gửi song song, không thử lại và không dùng câu trả lời cũ làm kết quả mới.
- [72 lần kiểm tra bổ sung](vee-001-l11-filters.csv) dùng ba luồng giải mã, 24 lượt mỗi cấu hình, thứ tự ngẫu nhiên với seed `301215`. Giới hạn luồng bộ lọc hoặc giới hạn thêm luồng đầu ra cho P95 293,741 và 273,288 ms, cao hơn 264,651 ms mặc định. Không áp dụng hai tùy chỉnh này.
- Từ U–W sang X–Z, giảm 45,9% token vào Flash-Lite bằng chỉ dẫn riêng cho bảng chia sẻ màn hình. Vẫn gửi đúng câu hỏi, năm thẻ và lược đồ chọn mã. Chênh lệch độ trễ giữa hai đợt còn chịu ảnh hưởng của tải máy, mạng và các câu hỏi khác nhau. P95 X–Z vẫn cao hơn ngưỡng 69,080 ms.
- [72 phép đo metadata](vee-001-l11-metadata.csv) so 36 lượt gọi mới với 36 lượt có thể dùng lại metadata. Sáu đợt, mỗi đợt sáu cặp, ngẫu nhiên seed `30122616`. P95 của bước kiểm tệp giảm từ 126,192 xuống 110,828 ms khi tính cả lần đầu mỗi đợt và từ 126,192 xuống 32,149 ms ở các lượt sau. Mỗi lần kiểm đều băm lại tệp nhận lẫn tệp trong danh sách mẫu, kiểm giới hạn và kiểm công cụ. Chỉ lưu metadata đã kiểm, xóa đầu mỗi nhóm AA–AC. Ba nhóm AA–AC đều ghi một lượt kiểm mới và 17 lượt dùng lại metadata. EA–EC cũng có 3 lượt kiểm mới và 51 lượt dùng lại metadata. FA–FC có 3 lượt kiểm mới và 51 lượt dùng lại metadata. Giải mã bằng worker được giữ nguyên cho mọi hồ sơ.

- [576 phép đo khởi động bộ kiểm định dạng](vee-001-l11-probes.csv), sáu đợt, mỗi đợt 32 bộ ba theo thứ tự xáo trộn. Các seed 30122622–24 dùng luồng nhận đầu ra cho cả tiến trình. Các seed 30122625–27 chỉ đọc JSON của ffprobe. Trên ba đợt sau, phương án tạo ba tệp một lần, kiểm và giải mã riêng (`batch`) nhanh hơn `separate` ở 87/96 cặp, giảm P50 từ 158,805 xuống 137,300 ms và P95 từ 344,393 xuống 290,022 ms. P95 từng đợt từ 549,206 xuống 506,285 ms, 207,474 xuống 189,184 ms và 196,892 xuống 157,342 ms. Gộp luôn giải mã (`quiet`) có P95 340,646 ms. Chọn `batch` cho EA–EC và FA–FC. Đây là thời gian kiểm sẵn sàng trên tệp tự tạo. P95 toàn luồng nằm ở bảng HTTPS.

## Phạm vi, chống lặp và chi phí

Trong tám đợt hoàn tất, mỗi nhóm có lược đồ PostgreSQL `vetra_test` mới, dịch vụ HTTPS loopback, chỉ mục 18 thẻ và 18 hồ sơ. Cùng tệp mẫu `01-voice.mp4`, FFmpeg giải mã thật. Tín hiệu P1 là mẫu. Hỏi Q15 cả khi đang chờ, gắn kết quả worker, xác nhận Q15 và Q11, kiểm R08/VERIFY, chủ hồ sơ chủ động tra cứu và chốt. Đo từ trước lấy chính sách lưu trữ đến sau nhận phản hồi chốt. Không tính khởi tạo dịch vụ, lập chỉ mục dùng chung, giãn lượt, thời gian người dùng suy nghĩ hay xem 008 sau chốt. Không thử tải đồng thời, video khác, mạng thiết bị, ML/DL, ASR/OCR hoặc triển khai.

Riêng tám đợt hoàn tất đã đối chiếu 432 phiên, 432 lần chốt và 4.320 sự kiện RAG với 008. Có 864 lượt gọi khi tra cứu và 432 lượt lập chỉ mục. Có 2 lượt dự phòng. Không lượt giả, không thất lạc biên nhận, không đổi hành động Rule hoặc kết quả kỹ thuật sau tra cứu. Nhãn do người soạn xác định trước, tách khỏi máy chủ tra cứu. Tập mới độc lập về giao diện, câu, thẻ và lượt gửi trong cùng bài kiểm. Chưa có hai người chấm độc lập và phân xử của Agent 007. Không bật mặc định hoặc coi là nghiệm thu phát hành.

| Đợt | Token lập chỉ mục | Token nhúng câu | Flash-Lite vào | Flash-Lite ra | USD gồm chỉ mục |
|---|---:|---:|---:|---:|---:|
| A–C | 6306 | 2402 | 30033 | 696 | 0,0124915 |
| D–F | 6640 | 2448 | 30628 | 655 | 0,0126435 |
| G–I | 6438 | 2464 | 30442 | 754 | 0,0127980 |
| U–W | 5878 | 2334 | 30059 | 698 | 0,0124051 |
| X–Z | 5914 | 2344 | 16261 | 626 | 0,0080949 |
| AA–AC | 5364 | 2259 | 13619 | 561 | 0,0070128 |
| EA–EC | 5228 | 2256 | 7820 | 501 | 0,0050953 |
| FA–FC | 4311 | 2171 | 5130 | 817 | 0,0048779 |

Tám đợt hoàn tất dùng **0,0754190 USD** theo token. Tính thêm năm đợt gián đoạn với 0,0073972 USD có số token, tổng ước tính là **0,0828162 USD**, chưa gồm giá thực tế ba lượt lỗi 503 và một lượt nhúng quá hạn. Sau làm tròn từng lượt và giữ thêm 1.215 micro-USD cho bốn khoản chưa có số token, sổ ghi **0,084651 USD**. FA–FC chi 4.945 micro-USD sau khi làm tròn, không giữ thêm khoản chờ. Còn 35.349 micro-USD theo trần số học. Quyền phát một đợt đã dùng hết. [Sổ theo nhóm](vee-001-l11-index.csv) ghi riêng cả nhóm chưa gửi. Với FA, FB, FC, thời gian từ lượt nhúng thẻ đầu đến biên nhận cuối lần lượt khoảng 43, 44, 43 giây, bao gồm giãn lượt. Sổ thời gian dùng độ phân giải một giây.

Đơn giá theo [bảng giá Google](https://aistudio.google.com/docs/pricing) với 0,20 USD mỗi triệu token nhúng, 0,30 USD mỗi triệu token văn bản đầu vào và 2,50 USD mỗi triệu token đầu ra. Sổ dự phòng làm tròn lên từng lượt. Số tiền ước tính có thể khác hóa đơn. Trần chung 0,12 USD. Gemini Embedding 2, 768 chiều, K2/Q1, Dense top 5 trong sáu thẻ đúng giai đoạn và Gemini 3.5 Flash-Lite `3.5-flash-lite-07-2026`.

| Đợt | Mã nguồn | Seed | Loại yêu cầu cũ / chuỗi so trùng | SHA-256 kế hoạch |
|---|---|---:|---:|---|
| A–C | [494635a](https://github.com/LeGiaHung29805/VetraDeepfake/commit/494635ab180c68b734a9005ba6f839a3095b507d) | 30122611 | 6.010 / 5.139 | `c751e320f905aa05d36210a8a814653511d426b864ab74e64dfcbff412fbb5da` |
| D–F | [29845dd](https://github.com/LeGiaHung29805/VetraDeepfake/commit/29845dd6847b34612c9cd6c4320a874108726823) | 30122612 | 6.172 / 5.193 | `5b662db1552eb818bf56a8a0de40249453a92dbad279ecc19f416b78490c0dae` |
| G–I | [4501858](https://github.com/LeGiaHung29805/VetraDeepfake/commit/4501858a261494194d2c8585d76370dce77c2740) | 30122613 | 6.334 / 5.247 | `1b237ce0dbe10dc2df00b0e3e5a248b1a901d77526d3c235169d498dc7e49d5b` |
| U–W | [c142377](https://github.com/LeGiaHung29805/VetraDeepfake/commit/c14237788f52daac40657ed7e1974393977554f8) | 30122614 | 6.496 / 5.301 | `9e51c12928d1be6d99b11c2944709ae2c6b7abb51844c8f4adf57ecdb39a9515` |
| X–Z | [4742143](https://github.com/LeGiaHung29805/VetraDeepfake/commit/47421430d88c126ef9d3b7fa6968bdb7fee683f3) | 30122615 | 6.658 / 5.355 | `3a92dd28766a13f8517a609ef597d39441b45349469db517e206c1fc7970349d` |
| R–T | [945afc7](https://github.com/LeGiaHung29805/VetraDeepfake/commit/945afc77cb267b6539fd49f821e9710a67948738) | 30122616 | 6.820 / 5.409 | `6d6acc7ccb96985416e67e0b89c3e0b62e823c0af3c63a13c99cda0234166d16` |
| J, K, N | [5b72f99](https://github.com/LeGiaHung29805/VetraDeepfake/commit/5b72f9968522c174e85daafe084bc5d6549177d6) | 30122617 | 6.824 / 5.463 | `b7cf8b5c7a5132481698b1add54f15fdc6a123c412ff1f9b82d67bb8371adf33` |
| AA–AC | [6e16c41](https://github.com/LeGiaHung29805/VetraDeepfake/commit/6e16c41cc984944f2043c4b9a04ad8c2331113f0) | 30122618 | 6.878 / 5.517 | `860ea2b4f13e76d42427a62cc31c157bc433601d0246e9d021f84378a24870fe` |
| BA–BC | [5f0e275](https://github.com/LeGiaHung29805/VetraDeepfake/commit/5f0e275a6adb66a9a287023de33ba857c2333d88) | 30122619 | 7.040 / 5.571 | `cbb6d79e58e196f8394b2e123118d160a6b20ad7ece5b275e63dfc4cbef525b4` |
| CA–CC | [c28498d](https://github.com/LeGiaHung29805/VetraDeepfake/commit/c28498d755a56c920bb36f0736191f2264f86e4a) | 30122620 | 7.094 / 5.625 | `249c8e77bcb3ab150573cce09f1131e7f05923e22479c13e30c707abde2029ce` |
| DA–DC | [619b41d](https://github.com/LeGiaHung29805/VetraDeepfake/commit/619b41d76bbbca50d782ad64d7be14c8c0d18a16) | 30122621 | 7.095 / 5.679 | `ba6da215ffc006093bd36bfeedebfc826b621379246108a40073e688aa9e8410` |
| EA–EC | [d6a561c](https://github.com/LeGiaHung29805/VetraDeepfake/commit/d6a561c90e530f4073b074fc8f019c692bd404a2) | 30122628 | 7.176 / 5.733 | `007ba160193ee5a523baf1c16e21e3fb14f403de1a5cea503ef7afcc0c851b58` |
| FA–FC | [911734e](https://github.com/LeGiaHung29805/VetraDeepfake/commit/911734e0b6c10f19463a94ef12971c721f0adb3a) | 30122629 | 7.338 / 5.787 | `5e738d024465014f24dab8f824c883c6f4feca99ddd7d5cee1d4a1f1025f3f8d` |

Mỗi đợt khóa 432 yêu cầu có thể phát trước khi gọi. Mỗi đợt hoàn tất gửi đúng 162 lượt riêng biệt. R–T gửi 4 lượt, J gửi 54 lượt, BA gửi 54 lượt, CA gửi 1 lượt và DA–DC gửi 81 lượt. D–F loại thêm 270 phương án chưa được chọn của A–C. G–I loại 540 phương án chưa chọn của hai đợt trước. U–W loại 810 phương án của cả ba đợt. X–Z loại 1.080 phương án của bốn đợt trước. R–T loại 1.350 phương án của năm đợt trước. J, K, N loại 1.778 phương án. AA–AC loại 2.156 phương án, gồm 428 của R–T và 378 của J, K, N. BA–BC loại 2.426 phương án. CA–CC loại 2.804, DA–DC loại 3.235 và EA–EC loại 3.586 phương án. FA–FC loại 3.856 phương án của các đợt trước. Các chuỗi so trùng gồm cả ví dụ trong bộ kiểm thử cục bộ, không đồng nghĩa với số câu từng gửi Gemini.

DA–DC có hai lần chuẩn bị chưa phát đầu vào mô hình. Lần đầu trùng tên thư mục bảo lưu của 007 và bị chặn trước khi nhập khóa. Lần sau hết thời gian khi đọc thông tin mô hình. Đã khóa hai bản kê cũ, đối chiếu cả ba danh mục, nhãn và 432 phương án giữ nguyên. Bản chạy chỉ có một sổ gửi cho từng nhóm.

Tính cả năm đợt gián đoạn, đã đối chiếu 491 hồ sơ chốt và 4.906 sự kiện RAG trên 008, gồm cả 12 lần dùng dự phòng. Có 1.490 yêu cầu mô hình được ghi sổ, gồm 509 lượt nhúng thẻ, 491 lượt nhúng câu và 490 lượt chọn mã. Trong 509 lượt lập chỉ mục, có 507 lượt thành công. Sau FA–FC, đối chiếu các bản kê đã khóa và sổ gửi xác nhận tổng cộng 7.500 yêu cầu khác nhau, gồm 6.010 lượt có từ trước L11 và 1.490 lượt trong báo cáo này. Còn 4.126 phương án chưa gửi cũng bị loại khỏi lần lập kế hoạch sau. DB05 thiếu biên nhận và không có lượt chọn mã.

## Tính lại, không phát yêu cầu AI

Từ gốc checkout, dùng Python của backend.

```powershell
python -B -m scripts.vee_l11_audit
python -B -m scripts.vee_l11_audit --receipts
```

Lệnh đầu xác minh SHA-256 của 20 CSV và tính lại các bảng. Lệnh thứ hai cần sổ riêng tại máy và quyền đọc còn hiệu lực, đối chiếu thêm chi phí, phiên, trace, 008, nhãn, vector, gợi ý và nguồn. Bản đối chiếu ngoại tuyến dùng `v8_decision` và `v9_decision`. Trong các CSV từng đợt, cột `before_*` là so sánh ngoại tuyến, `decision` và `delivered_exact` là kết quả thật. Chi phí từng hồ sơ chia `tenths_micro_usd` cho 10.000.000, chưa gồm lập chỉ mục. Không ghi khóa, dữ liệu thô, nhãn riêng hoặc định danh thật vào Git.
