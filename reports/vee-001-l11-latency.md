# Vee V2 · Kiểm nghiệm L11 từ upload đến chốt

**30/12/2026 trên localhost** · **AA–AC chưa đạt điều kiện thăm dò**. P95 2,223 giây, Precision từ chối 92,86%, Recall 96,30%. 51/54 hồ sơ trả đúng nguồn hoặc từ chối đúng. 0 lượt dự phòng. Kết quả chỉ áp dụng cho bài chia sẻ màn hình tổng hợp. Sáu đợt hoàn tất được chấm riêng. Sau X–Z còn có hai đợt gián đoạn trước AA–AC, ghi rõ bên dưới.

[54 hồ sơ A–C](vee-001-l11-latency.csv) · [54 hồ sơ D–F](vee-001-l11-confirm.csv) · [54 hồ sơ G–I](vee-001-l11-validation.csv) · [54 hồ sơ U–W](vee-001-l11-locations.csv) · [54 hồ sơ X–Z](vee-001-l11-compact.csv) · [54 hồ sơ AA–AC](vee-001-l11-verified.csv) · [Bộ đối chiếu chỉ đọc](../scripts/vee_l11_audit.py) · [RG06–RG08](../specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md)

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

- **So với [lô L](vee-001-rag-pipeline.md)**, P95 đợt AA–AC giảm 46,0%. Lô L có 18 ca, gồm sáu câu cần từ chối. Sáu đợt hoàn tất có 54 ca mỗi đợt, gồm 27 ca cần từ chối. Đây là so sánh mô tả trên các tập khác nhau. Thứ hạng P95 lấy theo `ceil(0,95 × n)`, tức hồ sơ thứ 18 khi n = 18 và thứ 52 khi n = 54. Tính lại trên thời gian từng hồ sơ, gồm cả hồ sơ đầu của từng nhóm.
- Lớp dương là câu **cần từ chối**. Precision là số lượt từ chối đúng trên số lượt từ chối. Recall là số lượt từ chối đúng trên số câu phải từ chối. Khớp hoàn toàn đòi hỏi đúng tập nguồn hoặc từ chối đúng. Dự phòng, mất phản hồi, lỗi hay thiếu biên nhận không được tính là đúng. Ca trả nguồn sai chặn kết luận đạt.
Khoảng 95% lấy mẫu lại theo chín cụm giao diện, 10.000 lần mỗi đợt. Khoảng có hai đầu cùng 100% chỉ cho thấy trên mẫu hiện tại chưa quan sát sai số. Mỗi đợt có 27 câu cần từ chối nên chưa đủ chứng minh ngưỡng trên người dùng thật.

- A–C có P95 2.143,340–2.562,467 ms · Precision 71,05–100,00% · Recall 100,00–100,00%.
- D–F có P95 2.060,519–2.940,651 ms · Precision 75,00–100,00% · Recall 100,00–100,00%.
- G–I có P95 2.270,732–3.502,656 ms · Precision 81,82–100,00% · Recall 88,89–100,00%.
- U–W có P95 2.700,895–4.105,337 ms · Precision 90,00–100,00% · Recall 100,00–100,00%.
- X–Z có P95 2.800,052–3.299,801 ms · Precision 84,38–100,00% · Recall 100,00–100,00%.
- AA–AC có P95 2.120,393–2.411,307 ms · Precision 83,33–100,00% · Recall 88,89–100,00%.

## Hai đợt gián đoạn, được giữ nguyên

- **R–T** không có hồ sơ tải lên. Sau ba lượt nhúng thẻ với 309 token đã ghi nhận, lượt thứ tư trả HTTP 503. S và T chưa phát. Sổ giữ nguyên 167 micro-USD cho lượt chưa có số token. Không thể tính P95, Precision hoặc Recall.
- **[Kết quả J](vee-001-l11-interrupted.csv)** có 18/18 hồ sơ chốt nhưng chỉ 10/18 đúng. J06 nhận HTTP 503 ở Flash-Lite. J02, J03, J11, J14 và J18 quá hạn. Cả sáu là dự phòng, năm trong số đó là câu phải từ chối. J01 chậm nhất ở khâu tải lên, 841 ms. K và N chưa phát. Không dùng J để đại diện 54 hồ sơ đã đăng ký.

| Nhóm | Khớp hoàn toàn | Precision từ chối | Recall từ chối | P50 ms | P95 ms | Max ms | < 3 giây |
|---|---:|---:|---:|---:|---:|---:|---:|
| J · đợt dừng | 10/18 | 4/6 · 66,67% | 4/9 · 44,44% | 2.319,818 | 3.547,950 | 3.547,950 | 12/18 |

Đối chiếu 18 trace J và 180 sự kiện RAG với 008. Thời gian chờ Flash-Lite của J03 ở lớp mạng khoảng 4,27 giây. Biên nhận muộn không được hiển thị. J06 giữ 774 micro-USD dự phòng. Không suy diễn lỗi diện rộng của Google từ hai phản hồi 503. Cả hai kế hoạch gián đoạn đều đóng đường gửi, không thử lại hoặc thay nhóm lỗi.

## L11 đã cải thiện điều gì?

| Cùng đề xuất, cùng vector | Precision trước | Precision sau | Từ chối nhầm | Bỏ sót | Hồ sơ đổi quyết định |
|---|---:|---:|---:|---:|---|
| A–C · trước L11 → L11 | 72,97% | 84,38% | 10 → 5 | 0 → 0 | A14, B03, B17, C06, C13 |
| D–F · L11 → tách tên bài | 69,23% | 90,00% | 12 → 3 | 0 → 0 | D09, D12, E08, E09, E12, F03, F10, F13, F17 |
| G–I · tên bài → phân biệt “đựng” | 59,09% | 89,66% | 18 → 3 | 1 → 1 | G03, G07, G09, G12, G14, H02, H07, H08, H15, H17, I01, I03, I10, I12, I16 |
| U–W · tên bài → thao tác và vị trí | 74,29% | 96,43% | 9 → 1 | 1 → 0 | U03, U07, U12, V01, V06, V17, W01, W10, W11 |
| X–Z · vị trí → kiểm cả tiêu đề trường giờ | 93,10% | 93,10% | 2 → 2 | 0 → 0 | không có |
| AA–AC · xác minh động từ trong tiêu đề | 61,90% | 92,86% | 16 → 2 | 1 → 1 | AA01, AA04, AA06, AA08, AA13, AB02, AB05, AB06, AB09, AB11, AB14, AB16, AC04, AC07 |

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

### Nguồn và đề xuất Gemini

| Đợt | Dense đủ nguồn ở top 5 | Flash-Lite chọn đúng nguồn | Flash-Lite trả rỗng đúng | Tổng đề xuất khớp | Kết quả cuối khớp |
|---|---:|---:|---:|---:|---:|
| A–C | 27/27 | 26/27 | 9/27 | 35/54 | 49/54 |
| D–F | 27/27 | 27/27 | 11/27 | 38/54 | 51/54 |
| G–I | 27/27 | 27/27 | 12/27 | 39/54 | 49/54 |
| U–W | 27/27 | 27/27 | 14/27 | 41/54 | 52/54 |
| X–Z | 27/27 | 26/27 | 15/27 | 41/54 | 52/54 |
| AA–AC | 27/27 | 26/27 | 21/27 | 47/54 | 51/54 |

Flash-Lite chỉ chọn mã, Vee kiểm căn cứ và hiển thị nguyên đoạn được phép. Số đề xuất gồm cả những mã về muộn, không dùng cho người xem. Không suy rộng sang sinh tự do.

## Thời gian từng bước

| Phép đo | U–W P50 ms | U–W P95 ms | X–Z P50 ms | X–Z P95 ms | AA–AC P50 ms | AA–AC P95 ms |
|---|---:|---:|---:|---:|---:|---:|
| Chính sách lưu trữ và upload | 312,594 | 679,108 | 203,434 | 392,860 | 130,454 | 333,246 |
| Mở phiên Vee | 45,899 | 72,085 | 29,013 | 51,192 | 19,629 | 33,484 |
| Worker gồm giải mã | 332,240 | 782,870 | 188,015 | 563,452 | 139,398 | 201,596 |
| Gắn kết quả và xác nhận Q15, Q11 | 175,673 | 208,011 | 103,676 | 188,994 | 73,590 | 94,994 |
| Tra cứu trọn lượt từ phía khách | 1.482,894 | 1.886,262 | 1.592,661 | 2.012,610 | 1.424,580 | 1.782,717 |
| Kiểm lại phiên và chốt | 64,219 | 83,660 | 38,987 | 74,415 | 29,606 | 33,745 |
| Khoảng còn lại gồm ghi biên nhận HTTP | 9,328 | 12,341 | 6,018 | 10,073 | 4,521 | 6,107 |
| Trong tra cứu · mạng nhúng câu | 425,013 | 649,775 | 482,664 | 868,718 | 439,341 | 827,625 |
| Trong tra cứu · mạng chọn nguồn | 636,005 | 931,974 | 840,018 | 1.002,815 | 846,199 | 1.021,991 |
| Trong tra cứu · bộ đo 008 phía máy chủ | 1.460,000 | 1.871,000 | 1.576,000 | 1.993,000 | 1.415,000 | 1.772,000 |
| Từ trước upload đến sau chốt | 2.436,338 | 3.164,519 | 2.225,399 | 3.069,080 | 1.825,944 | 2.222,963 |

Không cộng các phân vị thành phần. Các số đo mạng nằm trong bước tra cứu trừ phản hồi muộn. AA–AC không có hồ sơ nào từ 3 giây trở lên.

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

Phân tích bổ sung trên sáu đợt, không dùng để chấm đạt. Nhóm CPU ≥ 90% có 54 hồ sơ · P95 3.502,656 ms · P95 ngoài tra cứu 1.738,635 ms. Nhóm còn lại có 270 hồ sơ · P95 2.469,796 ms · P95 ngoài tra cứu 917,376 ms. Phân nhóm sau đo có thể bị ảnh hưởng bởi chính thời gian xử lý hồ sơ.

### Kiểm tra nguyên nhân tại máy

- [72 phép đo cục bộ](vee-001-l11-local.csv) dùng bốn tiến trình mới × sáu lượt cho mỗi cấu hình trên cùng video. Đo tổng trừ thời gian tra cứu của bộ thử. P95 còn lại lần lượt 1.454,813 ms ở mã cũ, 1.417,261 ms khi kiểm MP4, MOV và WebM đồng thời và 818,577 ms khi giới hạn thêm số luồng giải mã. Thời gian trung vị kiểm ba định dạng lúc đầu giảm từ 415,063 xuống 146,897 ms. Giữ khóa kiểm tra, đủ ba định dạng, thư mục riêng và hủy kết quả nếu bất kỳ kiểm tra nào lỗi.
- [64 phép giải mã](vee-001-l11-decode.csv), 16 lượt mỗi cấu hình, thứ tự xáo với seed `301210`. P95 với 1, 2, 3, 4 luồng lần lượt là 328,841, 246,777, 189,975, 209,926 ms. Chọn tối đa ba luồng mỗi worker và giảm theo số CPU cùng số worker. Giữ kiểm lỗi và giải mã đủ tệp. Hai phép thử này **không phải số đo AI**.
- Dùng lại kết nối TLS đã xác minh cho truy vấn nhúng và chọn thẻ trên cùng máy chủ Google. Trong đợt AA–AC có 54/54 lượt nhúng và 54/54 lượt chọn dùng lại kết nối. Không gửi song song, không thử lại và không dùng câu trả lời cũ làm kết quả mới.
- [72 lần kiểm tra bổ sung](vee-001-l11-filters.csv) dùng ba luồng giải mã, 24 lượt mỗi cấu hình, thứ tự ngẫu nhiên với seed `301215`. Giới hạn luồng bộ lọc hoặc giới hạn thêm luồng đầu ra cho P95 293,741 và 273,288 ms, cao hơn 264,651 ms mặc định. Không áp dụng hai tùy chỉnh này.
- Từ U–W sang X–Z, giảm 45,9% token vào Flash-Lite bằng chỉ dẫn riêng cho bảng chia sẻ màn hình. Vẫn gửi đúng câu hỏi, năm thẻ và lược đồ chọn mã. Chênh lệch độ trễ giữa hai đợt còn chịu ảnh hưởng của tải máy, mạng và các câu hỏi khác nhau. P95 X–Z vẫn cao hơn ngưỡng 69,080 ms.
- [72 phép đo metadata](vee-001-l11-metadata.csv) so 36 lượt gọi mới với 36 lượt có thể dùng lại metadata. Sáu đợt, mỗi đợt sáu cặp, ngẫu nhiên seed `30122616`. P95 của bước kiểm tệp giảm từ 126,192 xuống 110,828 ms khi tính cả lần đầu mỗi đợt và từ 126,192 xuống 32,149 ms ở các lượt sau. Mỗi lần kiểm đều băm lại tệp nhận lẫn tệp trong danh sách mẫu, kiểm giới hạn và kiểm công cụ. Chỉ lưu metadata đã kiểm, xóa đầu mỗi nhóm AA–AC. Ba nhóm AA–AC đều ghi một lượt kiểm mới và 17 lượt dùng lại metadata. Giải mã bằng worker được giữ nguyên cho mọi hồ sơ.

## Phạm vi, chống lặp và chi phí

Trong sáu đợt hoàn tất, mỗi nhóm có lược đồ PostgreSQL `vetra_test` mới, dịch vụ HTTPS loopback, chỉ mục 18 thẻ và 18 hồ sơ. Cùng tệp mẫu `01-voice.mp4`, FFmpeg giải mã thật. Tín hiệu P1 là mẫu. Hỏi Q15 cả khi đang chờ, gắn kết quả worker, xác nhận Q15 và Q11, kiểm R08/VERIFY, chủ hồ sơ chủ động tra cứu và chốt. Đo từ trước lấy chính sách lưu trữ đến sau nhận phản hồi chốt. Không tính khởi tạo dịch vụ, lập chỉ mục dùng chung, giãn lượt, thời gian người dùng suy nghĩ hay xem 008 sau chốt. Không thử tải đồng thời, video khác, mạng thiết bị, ML/DL, ASR/OCR hoặc triển khai.

Riêng sáu đợt hoàn tất đã đối chiếu 324 phiên, 324 lần chốt và 3.240 sự kiện RAG với 008. Có 648 lượt gọi khi tra cứu và 324 lượt lập chỉ mục. Có 2 lượt dự phòng. Không lượt giả, không thất lạc biên nhận, không đổi hành động Rule hoặc kết quả kỹ thuật sau tra cứu. Nhãn do người soạn xác định trước, tách khỏi máy chủ tra cứu. Tập mới độc lập về giao diện, câu, thẻ và lượt gửi trong cùng bài kiểm. Chưa có hai người chấm độc lập và phân xử của Agent 007. Không bật mặc định hoặc coi là nghiệm thu phát hành.

| Đợt | Token lập chỉ mục | Token nhúng câu | Flash-Lite vào | Flash-Lite ra | USD gồm chỉ mục |
|---|---:|---:|---:|---:|---:|
| A–C | 6306 | 2402 | 30033 | 696 | 0,0124915 |
| D–F | 6640 | 2448 | 30628 | 655 | 0,0126435 |
| G–I | 6438 | 2464 | 30442 | 754 | 0,0127980 |
| U–W | 5878 | 2334 | 30059 | 698 | 0,0124051 |
| X–Z | 5914 | 2344 | 16261 | 626 | 0,0080949 |
| AA–AC | 5364 | 2259 | 13619 | 561 | 0,0070128 |

Sáu đợt hoàn tất dùng **0,0654458 USD** theo token. Tính thêm hai đợt gián đoạn với 0,0026221 USD có số token, tổng ước tính là **0,0680679 USD**, chưa gồm giá thực tế hai lượt lỗi 503. Sau làm tròn từng lượt và giữ thêm 941 micro-USD cho hai lỗi, sổ ghi **0,069437 USD**. [Sổ theo nhóm](vee-001-l11-index.csv) ghi riêng cả nhóm chưa gửi. Với AA, AB, AC, thời gian từ lượt nhúng thẻ đầu đến biên nhận cuối lần lượt khoảng 44, 44, 43 giây, bao gồm giãn lượt. Sổ thời gian dùng độ phân giải một giây.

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

Mỗi đợt khóa 432 yêu cầu có thể phát trước khi gọi. Mỗi đợt hoàn tất gửi đúng 162 lượt riêng biệt. R–T gửi 4 lượt và J, K, N gửi 54 lượt. D–F loại thêm 270 phương án chưa được chọn của A–C. G–I loại 540 phương án chưa chọn của hai đợt trước. U–W loại 810 phương án của cả ba đợt. X–Z loại 1.080 phương án của bốn đợt trước. R–T loại 1.350 phương án của năm đợt trước. J, K, N loại 1.778 phương án. AA–AC loại 2.156 phương án, gồm 428 của R–T và 378 của J, K, N. Các chuỗi so trùng gồm cả ví dụ trong bộ kiểm thử cục bộ, không đồng nghĩa với số câu từng gửi Gemini.

## Tính lại, không phát yêu cầu AI

Từ gốc checkout, dùng Python của backend.

```powershell
python -B -m scripts.vee_l11_audit
python -B -m scripts.vee_l11_audit --receipts
```

Lệnh đầu xác minh SHA-256 của 13 CSV và tính lại các bảng. Lệnh thứ hai cần sổ riêng tại máy, đối chiếu thêm chi phí, phiên, trace, 008, nhãn, vector, gợi ý và nguồn. Cột `before_*` là so sánh ngoại tuyến, `decision` và `delivered_exact` là kết quả thật. Chi phí từng hồ sơ chia `tenths_micro_usd` cho 10.000.000, chưa gồm lập chỉ mục. Không ghi khóa, dữ liệu thô, nhãn riêng hoặc định danh thật vào Git.
