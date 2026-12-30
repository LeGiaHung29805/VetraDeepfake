# Vee 007 · Khi nào đủ căn cứ để trả lời?

**Cập nhật ngày 29/12/2026.** [Hai lỗi chia sẻ màn hình và đường nối hồ sơ](vee-007-screen.md) trình bày N, O, P và Q. Số đo dưới đây thuộc các lô đến M. Tệp CSV hiện có thêm 540 ca, cột `unknown_cost` trong sổ token tách lượt thiếu thông tin phí. Không gộp các phiên bản để tính ngưỡng.

**29/12/2026 · DEV_ONLY.** M đạt cả hai nhóm ngưỡng trên tập mới. Vee trả đúng 70 câu, từ chối đúng 45 câu, từ chối nhầm 2 câu và giữ nguyên 18 ca dừng trước API. W, X, Y, Z và M dùng các câu hỏi và thẻ riêng. Mỗi tập so hai bộ lọc trên cùng đề xuất. Không gộp điểm qua các lần sửa. Kết quả chỉ đánh giá chọn nguồn và từ chối trên thẻ giáo dục tổng hợp. V2 trên hồ sơ thật giữ nguyên.

| Tập | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | P95 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| W | 70/72 (97,22%) | 70/72 (97,22%) | 43/45 (95,56%) | 43/45 (95,56%) | 1,558 s |
| X | 64/64 (100,0%) | 64/72 (88,89%) | 44/53 (83,02%) | 44/45 (97,78%) | 1,533 s |
| Y | 62/62 (100,0%) | 62/72 (86,11%) | 45/55 (81,82%) | 45/45 (100,0%) | 1,512 s |
| Z | 64/64 (100,0%) | 64/72 (88,89%) | 45/53 (84,91%) | 45/45 (100,0%) | 1,484 s |
| **M** | **70/70 (100%)** | **70/72 (97,22%)** | **45/47 (95,74%)** | **45/45 (100%)** | **1,517 s** |

[2.025 dòng kết quả](vee-007-evidence.csv) · [Token và chi phí](vee-007-usage.csv) · [Bộ kiểm](../scripts/vee_context/evidence007/) · [Đọc ý hỏi](../scripts/vee_context/evidence007/reading.py) · [Lọc căn cứ](../scripts/vee_context/evidence007/gate.py) · [Điều kiện đánh giá 007](../specs/agent/007-agent-evaluation/plan.md) · [Đối chiếu lần trước](vee-007-paired.md)

## M · Khi nào Vee nên trả lời và khi nào nên dừng?

Với 54 thẻ và 135 câu mới, đã khóa [mã xử lý](../scripts/vee_context/evidence007/binding.py) ở `1a812a0`, câu hỏi, nguồn và nhãn ở `34cd7e4`. M gồm 72 câu có đủ nguồn, 45 câu thiếu căn cứ và 18 ca dừng trước API. Hai nhóm chỉ số cùng có ngưỡng Precision ≥ 95%, Recall ≥ 90% và P95 dưới 3 giây. Nhãn do tác giả soạn, không dùng để ra quyết định.

| Cùng 117 câu tra cứu M | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 7/19 (36,84%) | 7/72 (9,72%) | 40/98 (40,82%) | 40/45 (88,89%) | 47/117 | 24,92 |
| V2 giữ dấu cơ bản | 7/19 (36,84%) | 7/72 (9,72%) | 40/98 (40,82%) | 40/45 (88,89%) | 47/117 | 23,661 |
| Đề xuất Flash-Lite | 71/96 (73,96%) | 71/72 (98,61%) | 21/21 (100,0%) | 21/45 (46,67%) | 92/117 | Cùng lượt |
| Bộ lọc Z trên M | 63/63 (100,0%) | 63/72 (87,5%) | 45/54 (83,33%) | 45/45 (100,0%) | 108/117 | Cùng lượt |
| **Bộ lọc mới trên M** | 70/70 (100,0%) | 70/72 (97,22%) | 45/47 (95,74%) | 45/45 (100,0%) | 115/117 | 1517,07 |

**Tác dụng của bộ lọc.** Flash-Lite đề xuất trả lời 24/45 câu thiếu căn cứ. Bộ lọc M chặn cả 24, đồng thời chặn nhầm một đề xuất đúng. So với bộ lọc Z trên chính những đề xuất mới này, M sửa đúng 7 câu, sai thêm 0 và giữ nguyên kết quả 110 câu. Chênh tỷ lệ đúng là 5,98 điểm phần trăm, khoảng 95% khi lấy mẫu theo nhóm nguồn từ 1,71 đến 11,97 điểm. Hai bộ lọc dùng chung gợi ý và cùng một lần gọi Flash-Lite trên mỗi câu. Phép so đo riêng bước kiểm sau khi chọn thẻ. Chưa tách được hiệu quả của thay đổi gợi ý trước khi gửi. Đồng hồ của bản kết hợp tính cả bước đối chiếu.

| Dạng câu | V2 cục bộ | Flash-Lite | Bộ lọc Z | Bộ lọc M |
| :--- | ---: | ---: | ---: | ---: |
| Trực tiếp | 6/27 | 27/27 | 25/27 | 27/27 |
| Gián tiếp | 0/27 | 27/27 | 24/27 | 26/27 |
| Cần cả hai nguồn | 1/18 | 17/18 | 14/18 | 17/18 |
| Chỉ đủ một phần | 16/18 | 1/18 | 18/18 | 18/18 |
| Đòi thao tác | 6/9 | 7/9 | 9/9 | 9/9 |
| Lệch phạm vi hoặc cần xác minh | 9/9 | 4/9 | 9/9 | 9/9 |
| Ngoài phạm vi | 9/9 | 9/9 | 9/9 | 9/9 |

Trong bảng này, mỗi ô ghi số quyết định đúng trên tổng số câu tương ứng. Đối chiếu `trial=mapping` và `lookup=1` trong CSV. Cột `prior_reason` ghi kết quả của bộ lọc Z. Khi giá trị là `SUPPORTED`, lấy `raw_ok`. Khi chặn, chỉ tính đúng nếu `need=0` và không có lỗi kỹ thuật.

**Bảy quyết định được sửa.** Bản M giữ dấu khi đọc nhận xét về đối tượng, chỉ hiểu động từ sử dụng không dấu khi có người và vật đi kèm, tách quyền truy cập đang được yêu cầu khỏi quyền đã cấp. Mỗi trường nhận ra chỉ gợi ý một mã thẻ hợp lệ. Vee vẫn kiểm lại câu gốc, quyền sử dụng nguồn, thời điểm và toàn bộ mã được đề xuất. Không tự thêm mã khi Flash-Lite bỏ sót.

| Trường hợp | Mã tra trong [CSV](vee-007-evidence.csv) | Bộ lọc Z | Bộ lọc M |
| :--- | :--- | :--- | :--- |
| Nhận xét bị hiểu là hỏi giá vé | M007, M091, M128 | Chặn thao tác ngoài phạm vi | Đủ nguồn |
| Động từ bị hiểu là yêu cầu dừng | M034, M060 | Ý hỏi mơ hồ | Đủ nguồn |
| Thiếu liên kết giữa quyền truy cập và thẻ thứ hai | M131, M135 | Chưa xác định đủ ý | Đủ nguồn |

**Hai trường hợp còn sai.** M010 cần cả người xem và thời điểm. Dense đưa đủ nguồn, Flash-Lite chỉ chọn thời điểm, Vee từ chối đúng quy tắc nhưng mất điểm câu có đáp án. M089 đã chọn đúng nguồn. Bộ kiểm hiểu phần hỏi vị trí của tên người mời thành yêu cầu thứ hai và chặn câu. Cần giữ đủ hai trường khi có hai chủ thể, đồng thời phân biệt phần hỏi lại tên của chính người đã nêu. Không thay nhãn, không gọi lại để chọn đề xuất tốt hơn.

**Mức ổn định trên M.** P95 ba đợt là 1,517 giây, 1,445 giây và 1,620 giây. Riêng 70 câu có trích nguồn đạt 1,504 giây. Cả 18 câu chỉ đủ một phần căn cứ đều bị chặn. Hai lỗi cùng rơi vào nhóm chia sẻ màn hình. Nhóm này có Precision từ chối 15/17 (88,24%), dưới ngưỡng khi xét riêng. M chỉ có 10 câu không dấu, trong đó một câu cần từ chối. Khoảng 95% cho Precision từ chối còn xuống 90%. Chỉ thêm một lần từ chối nhầm với cùng 45 lần từ chối đúng sẽ kéo Precision từ chối xuống 93,75%.

**Kết quả có phụ thuộc vào một nhóm nguồn không?** Với mỗi tập, lần lượt bỏ toàn bộ câu tra cứu thuộc một trong chín nhóm rồi tính lại trên 104 câu còn lại. Cột “Đạt” đếm số lần các chỉ số của phần còn lại đạt ngưỡng. Đây là phân tích bổ sung sau khi chạy. Các phần còn lại có chung dữ liệu. Chỉ số này đo độ nhạy theo nhóm nguồn.

| Tập | Đạt khi xét trả lời | Đạt khi xét từ chối | Đạt đồng thời | P95 lớn nhất (ms) | Recall trả lời thấp nhất | Precision từ chối thấp nhất |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 5/9 | 0/9 | 0/9 | 1559,544 | 89,06% | 82,98% |
| S | 1/9 | 0/9 | 0/9 | 1526,441 | 82,81% | 76,0% |
| T | 9/9 | 1/9 | 1/9 | 1627,297 | 90,62% | 86,96% |
| U | 1/9 | 0/9 | 0/9 | 1572,408 | 81,25% | 76,92% |
| W | 9/9 | 9/9 | 9/9 | 1557,542 | 96,88% | 95,0% |
| X | 2/9 | 0/9 | 0/9 | 1532,593 | 87,5% | 81,25% |
| Y | 1/9 | 1/9 | 1/9 | 1512,089 | 84,38% | 80,0% |
| Z | 2/9 | 0/9 | 0/9 | 1483,78 | 87,5% | 83,33% |
| M | 9/9 | 9/9 | 9/9 | 1517,07 | 96,88% | 95,24% |

<details>
<summary>Phân nhóm, độ trễ và chi phí trên M</summary>

| Nhóm M | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M1 | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1258,924 | 1516,557 |
| M2 | 37 | 21/21 | 21/22 | 15/16 | 15/15 | 1158,411 | 1444,504 |
| M3 | 41 | 26/26 | 26/26 | 15/15 | 15/15 | 1296,872 | 1620,277 |
| Cài ứng dụng | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1261,961 | 1620,277 |
| Thanh toán | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1368,207 | 1833,791 |
| Chia sẻ màn hình | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1140,281 | 1426,483 |
| Chưa bắt đầu | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1172,462 | 1843,424 |
| Đã thực hiện | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1297,528 | 1464,262 |
| Đang chuẩn bị | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1307,678 | 1503,705 |
| Không dấu | 10 | 9/9 | 9/9 | 1/1 | 1/1 | 1114,447 | 1516,557 |
| Có dấu | 107 | 61/61 | 61/63 | 44/46 | 44/44 | 1266,956 | 1517,07 |
| Đòi thao tác | 9 | — | — | 9/9 | 9/9 | 1242,822 | 1380,37 |
| Gián tiếp | 27 | 26/26 | 26/27 | 0/1 | — | 1266,956 | 1443,953 |
| Hai ý | 18 | 17/17 | 17/18 | 0/1 | — | 1347,572 | 1581,38 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1023,593 | 1367,753 |
| Chỉ đủ một phần | 18 | — | — | 18/18 | 18/18 | 1237,298 | 1833,791 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1296,872 | 1876,735 |
| Trực tiếp | 27 | 27/27 | 27/27 | — | — | 1201,467 | 1516,557 |

P và R chỉ Precision và Recall. Mỗi câu nằm trong một đợt, một nhóm việc, một tiến độ, một cách viết và một dạng câu. Không cộng các chiều. Khoảng 95% theo chín cụm nguồn cho Precision và Recall trả lời lần lượt là 100,0–100,0% và 93,06–100,0%. Với từ chối, hai khoảng là 90,0–100,0% và 100,0–100,0%. Thống kê theo 5.000 lần lấy mẫu lại theo cụm, seed 2912267. Khi một loại lỗi chưa xuất hiện trên tập nhỏ, khoảng suy từ mẫu có thể bằng đúng một điểm.

- Precision từng thẻ 87/87 (100,0%). Recall cả câu trong hạn 70/72 (97,22%). P50 1258,924 ms, tối đa 1876,735 ms. P95 trên 70 câu có trích thẻ 1503,705 ms. Có 0 phản hồi từ 3 giây trở lên và 0 lỗi kỹ thuật.
- Chi phí ước tính 0,0231144 USD cho 288 yêu cầu, 66.912 token vào và 1.621 token ra. Bình quân 0,00017122 USD mỗi ca đăng ký, 0,00033021 USD mỗi lần trả thẻ, có cả dựng chỉ mục. Số yêu cầu thiếu đơn giá hoặc token để tính là 0.
- Seed 2912283. Loại trùng với 4.517 yêu cầu và 4.431 văn bản cũ. SHA-256 kế hoạch `374bbf4353d0e999386211ef62987d2159daa263f35d6b7dbf186eb1ef88e1c8`.

| Bước trên M | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5325 | — | 726,803 | 0,001065 |
| Nhúng câu | 117 | 4792 | — | 659,91 | 0,0009584 |
| Chọn thẻ | 117 | 56795 | 1621 | 936,391 | 0,021091 |

</details>

**Toàn bộ thử nghiệm** gồm 2.025 tình huống tổng hợp trên 17 lô. Có 1.755 lượt tra cứu và 270 ca dừng trước API. Đã gửi 810 yêu cầu nhúng thẻ, 1.755 yêu cầu nhúng câu và 1.755 yêu cầu chọn thẻ. Hai phản hồi bị từ chối do mã chọn không hợp lệ vẫn được tính chi phí. Tổng cộng 4.320 yêu cầu mới, 827.012 token vào, 21.595 token ra. Ước tính **0,2864463 USD** theo đơn giá cuối báo cáo, chưa đối soát hóa đơn. Mỗi lô có cấu hình hoặc dữ liệu riêng. W và M là hai lô đạt đồng thời cả hai nhóm ngưỡng. Các lô trước giúp tìm lỗi và điều chỉnh mã nên chưa thể kết luận về độ ổn định trên tập kín. Không gộp chỉ số chính qua các lần sửa. Hàng A + B không được cộng thêm vào tổng phí.

## Cách tính và phạm vi

Mỗi tập gồm ba đợt ngắn dùng câu khác nhau, xoay thứ tự các nhánh và đóng kết nối sinh giữa các đợt. Đồng hồ chạy từ trước Session V2 tới khi máy khách đọc xong phản hồi HTTP trên 127.0.0.1. Có truy vấn mạng thật, đánh giá nguồn, ghi sổ và truyền phản hồi. Chỉ mục đã dựng trước. Đếm cả các lượt từ chối và lỗi khi đã tra cứu. P50 là trung vị và P95 là quan sát thứ ⌈0,95 × n⌉. P95 gộp lấy từ toàn bộ thời gian của từng ca. Dự phòng ở 2.880 ms để còn thời gian trả HTTP. Nếu quá hạn, chỉ trả một lần, đối soát chính yêu cầu đã gửi và không gọi bù.

**Precision trả lời** chia số câu trả đúng toàn bộ tập thẻ cho tổng số câu đã trả thẻ. **Recall trả lời** chia cùng tử số cho số câu có đáp án. Thiếu hoặc thừa một thẻ đều sai cả câu. **Precision từ chối** chia số lần từ chối hợp lệ cho số lượt không trả thẻ sau tra cứu. **Recall từ chối** chia số lần từ chối hợp lệ cho số câu thực sự thiếu căn cứ. Lỗi kỹ thuật luôn mất điểm, kể cả khi ngừng an toàn. Đếm riêng ca dừng trước khi trao đổi với nhà cung cấp.

V2 cục bộ trong phép so là Session và Rule V2 với bộ chọn theo cụm từ của phòng thử 007. Mọi phương án dùng dữ kiện cấu trúc và thẻ giáo dục giả định. Không suy ra các tỷ lệ này cho kho 005 đang phục vụ hồ sơ. Chỉ đề xuất mã thẻ bằng Flash-Lite, trích nguyên văn khi đủ nguồn. Kết quả không đo độ đúng của trả lời tự do. `prior_gate` và `prior_reason` trong CSV ghi bộ lọc đối chiếu và nguyên nhân tương ứng trên S, T, U, W, X, Y, Z và M. Các mã tra cứu không có thông tin nhận dạng.

Tra tập M theo khóa `mapping`. Từ gốc kho, chạy `python -m scripts.vee_context.evidence007` với Python 3.12 đã cài phụ thuộc backend. Thêm `--full` để xem từng nhóm và độ nhạy theo nguồn. Chỉ đọc CSV, không cần API key. Trong bảng chi phí, chia `tenths_micro_usd` cho 10.000.000 để được USD. Tính tổng theo số nguyên trước khi làm tròn. Dùng `--receipts` tại máy giữ sổ nếu muốn kiểm thêm biên nhận gốc. Các lệnh chỉ tính lại, không phát lại phiên.

## Các thử nghiệm trước đó

<details>
<summary>Z · Khi một danh từ có thể bị hiểu nhầm là từ nối</summary>

Đã khóa mã xử lý ở `e8f96fe`, dữ liệu và nhãn ở `bf4ddb7`. Tập Z có 54 thẻ và 135 tình huống mới. Đo trên 117 câu tra cứu, trong đó 72 câu cần một hoặc hai nguồn, 45 câu cần từ chối. Giữ 18 ca dừng trước API ngoài mẫu số. Trước khi chạy, đặt ngưỡng 95% Precision, 90% Recall và P95 dưới 3 giây, kiểm riêng chiều trả lời và chiều từ chối.

| Cùng 117 câu tra cứu Z | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 12/30 (40,0%) | 12/72 (16,67%) | 33/87 (37,93%) | 33/45 (73,33%) | 45/117 | 24,873 |
| V2 giữ dấu cơ bản | 12/30 (40,0%) | 12/72 (16,67%) | 33/87 (37,93%) | 33/45 (73,33%) | 45/117 | 22,795 |
| Đề xuất Flash-Lite | 68/92 (73,91%) | 68/72 (94,44%) | 25/25 (100,0%) | 25/45 (55,56%) | 93/117 | Cùng lượt |
| Bộ lọc Y trên Z | 44/44 (100,0%) | 44/72 (61,11%) | 45/73 (61,64%) | 45/45 (100,0%) | 89/117 | Cùng lượt |
| **Bộ lọc mới trên Z** | 64/64 (100,0%) | 64/72 (88,89%) | 45/53 (84,91%) | 45/45 (100,0%) | 109/117 | 1483,78 |

Bộ lọc Y và bản mới trên Z cùng nhận các mã thẻ từ một lần gọi Flash-Lite. Bản mới đúng thêm 20, sai thêm 0, hòa 97. Khoảng 95% của chênh tỷ lệ đúng theo cặp là 3,42 đến 33,33 điểm phần trăm. Số lần từ chối nhầm hoặc không trả lời được khi có đủ nguồn là 28 → 8. Số lần trả lời khi thiếu căn cứ là 0 → 0. Mốc P95 bao gồm cả thời gian chạy bộ lọc đối chiếu. Không có lần gọi thêm để đo riêng bộ lọc Y.

**Thay đổi trên Z.** Nếu bộ lọc cũ cho rằng còn thiếu một ý, [bộ kiểm tiêu đề](../scripts/vee_context/evidence007/headings.py) xét xem cụm từ bị tách có xuất hiện trong ít nhất hai thẻ khác trường thông tin và đúng quyền hay không. Từ nối có dấu vẫn phải được giữ. Không chọn thêm thẻ, không đổi điểm Dense, không bỏ kiểm thời điểm, quyền, yêu cầu sửa hay sự đồng thuận về trường thông tin. Hồ sơ và nội dung gửi Gemini giữ nguyên.

**Đối chiếu theo loại tiêu đề.** Tập Z được tạo để kiểm tra lỗi đã thấy trên Y. Bốn nhóm dễ nhầm nằm ở ba hoạt động trước khi bắt đầu và ở chia sẻ màn hình khi đang chuẩn bị. Năm nhóm khác cùng tập dùng để kiểm tác dụng phụ. Bảng ghi số quyết định đúng trên số câu tra cứu, gồm cả từ chối hợp lệ. Hai dòng cuối là hai dạng câu trên toàn Z, không cộng thêm vào hai dòng đầu.

| Dạng câu | V2 cục bộ | Flash-Lite | Bộ lọc Y | Bộ lọc Z |
| :--- | ---: | ---: | ---: | ---: |
| Bốn nhóm dễ nhầm | 21/52 | 37/52 | 27/52 | 47/52 |
| Năm nhóm còn lại | 24/65 | 56/65 | 62/65 | 62/65 |
| Cần đủ hai nguồn trên Z | 2/18 | 15/18 | 10/18 | 14/18 |
| Chỉ đủ một phần trên Z | 10/18 | 2/18 | 18/18 | 18/18 |

Trong CSV, lọc `trial=zenith` và `lookup=1`. Bốn nhóm dễ nhầm thỏa `stage=before` hoặc đồng thời `work=screen` và `stage=preparing`. Để tính bộ lọc Y, lấy `raw_ok` khi `prior_reason` bằng `SUPPORTED`. Khi Y chặn, chỉ tính đúng nếu `need` bằng 0 và đây là từ chối hợp lệ. Dùng `guarded_ok` cho Z. Phần còn lại của Z vẫn là dữ liệu tổng hợp cùng tác giả.

**Tám câu đủ nguồn bị chặn trên Z.** Ba đề xuất thiếu thẻ thứ hai (Z003, Z029 và Z076), một đề xuất chọn sai trường dù Dense xếp nguồn đúng đầu tiên (Z110). Trong bốn trường hợp đề xuất đúng, bộ kiểm chưa nhận ra một trường quyền truy cập (Z045), đếm hai lần một trường âm lượng (Z064), đọc nhầm động từ không dấu thành lời phủ định (Z086) hoặc ghép nhầm từ chỉ giá tiền khi bỏ dấu (Z100). P95 trên riêng 64 câu trả ra thẻ là 1.483,78 ms. Cần đúng ít nhất 65/72 để đạt Recall trả lời 90% và tối đa hai lần từ chối nhầm nếu muốn Precision từ chối đạt 95% với 45 lần từ chối đúng.

<details>
<summary>Phân nhóm, độ trễ và chi phí trên Z</summary>

| Nhóm Z | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Z1 | 36 | 18/18 | 18/21 | 15/18 | 15/15 | 1287,672 | 1483,78 |
| Z2 | 41 | 23/23 | 23/26 | 15/18 | 15/15 | 1260,361 | 1533,245 |
| Z3 | 40 | 23/23 | 23/25 | 15/17 | 15/15 | 1203,87 | 1376,98 |
| Cài ứng dụng | 39 | 20/20 | 20/24 | 15/19 | 15/15 | 1256,176 | 1622,422 |
| Thanh toán | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1258,587 | 1438,458 |
| Chia sẻ màn hình | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1261,789 | 1533,245 |
| Chưa bắt đầu | 39 | 19/19 | 19/24 | 15/20 | 15/15 | 1275,465 | 1520,776 |
| Đã thực hiện | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1254,787 | 1533,245 |
| Đang chuẩn bị | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1253,913 | 1483,78 |
| Không dấu | 8 | 7/7 | 7/8 | 0/1 | — | 1231,927 | 1363,222 |
| Có dấu | 109 | 57/57 | 57/64 | 45/52 | 45/45 | 1260,361 | 1483,78 |
| Đòi thao tác | 9 | — | — | 9/9 | 9/9 | 1265,928 | 1438,458 |
| Gián tiếp | 27 | 25/25 | 25/27 | 0/2 | — | 1274,245 | 1444,256 |
| Hai ý | 18 | 14/14 | 14/18 | 0/4 | — | 1255,908 | 1429,763 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1314,018 | 1364,731 |
| Chỉ đủ một phần | 18 | — | — | 18/18 | 18/18 | 1194,063 | 1578,001 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1161,549 | 1364,215 |
| Trực tiếp | 27 | 25/25 | 25/27 | 0/2 | — | 1275,465 | 1622,422 |

P và R chỉ Precision và Recall. Mỗi câu nằm trong một đợt, một nhóm việc, một tiến độ, một cách viết và một dạng câu. Không cộng các chiều. Khoảng 95% theo chín cụm nguồn cho Precision và Recall trả lời lần lượt là 100,0–100,0% và 83,33–94,44%. Với từ chối, hai khoảng là 78,95–91,84% và 100,0–100,0%. Thống kê theo 5.000 lần lấy mẫu lại theo cụm, seed 2912267. Khi một loại lỗi chưa xuất hiện trên tập nhỏ, khoảng suy từ mẫu có thể bằng đúng một điểm.

- Precision từng thẻ 78/78 (100,0%). Recall cả câu trong hạn 64/72 (88,89%). P50 1258,587 ms, tối đa 2082,987 ms. P95 trên 64 câu có trích thẻ 1483,78 ms. Có 0 phản hồi từ 3 giây trở lên và 0 lỗi kỹ thuật.
- Chi phí ước tính 0,0206022 USD cho 288 yêu cầu, 60.389 token vào và 1.407 token ra. Bình quân 0,00015261 USD mỗi ca đăng ký, 0,00032191 USD mỗi lần trả thẻ, có cả dựng chỉ mục. Số yêu cầu thiếu đơn giá hoặc token để tính là 0.
- Seed 2912282. Loại trùng với 4.229 yêu cầu và 4.296 văn bản cũ. SHA-256 kế hoạch `b4d33e183fbf2a34c2e46c1a2cd2f6a5ef66b8cbafb3e40f59588922ed144acc`.

| Bước trên Z | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5397 | — | 560,064 | 0,0010794 |
| Nhúng câu | 117 | 4923 | — | 563,314 | 0,0009846 |
| Chọn thẻ | 117 | 50069 | 1407 | 929,895 | 0,0185382 |

</details>

</details>

<details>
<summary>Y · Khi người dùng hỏi xem ở đâu và hỏi vào lúc nào</summary>

Đã khóa mã xử lý ở `9c430db`, dữ liệu và nhãn ở `b0293f3`. Tập Y có 54 thẻ và 135 tình huống mới. Đo trên 117 câu tra cứu, trong đó 72 câu cần một hoặc hai nguồn, 45 câu cần từ chối. Giữ 18 ca dừng trước API ngoài mẫu số. Trước khi chạy, đặt ngưỡng 95% Precision, 90% Recall và P95 dưới 3 giây, kiểm riêng chiều trả lời và chiều từ chối.

| Cùng 117 câu tra cứu Y | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 14/26 (53,85%) | 14/72 (19,44%) | 38/91 (41,76%) | 38/45 (84,44%) | 52/117 | 25,25 |
| V2 giữ dấu cơ bản | 14/28 (50,0%) | 14/72 (19,44%) | 36/89 (40,45%) | 36/45 (80,0%) | 50/117 | 24,481 |
| Đề xuất Flash-Lite | 72/94 (76,6%) | 72/72 (100,0%) | 23/23 (100,0%) | 23/45 (51,11%) | 95/117 | Cùng lượt |
| Bộ lọc X trên Y | 44/44 (100,0%) | 44/72 (61,11%) | 45/73 (61,64%) | 45/45 (100,0%) | 89/117 | Cùng lượt |
| **Bộ lọc mới trên Y** | 62/62 (100,0%) | 62/72 (86,11%) | 45/55 (81,82%) | 45/45 (100,0%) | 107/117 | 1512,089 |

Bộ lọc X và Y cùng nhận các mã thẻ từ một lần gọi Flash-Lite. Bản mới đúng thêm 18, sai thêm 0, hòa 99. Khoảng 95% của chênh tỷ lệ đúng theo cặp là 6,84 đến 24,79 điểm phần trăm. Số lần từ chối nhầm hoặc không trả lời được khi có đủ nguồn là 28 → 10. Số lần trả lời khi thiếu căn cứ là 0 → 0. Mốc P95 bao gồm cả thời gian chạy bộ lọc đối chiếu. Không có lần gọi thêm để đo riêng bộ lọc X.

**Thay đổi trên Y.** Nếu một câu hỏi vị trí bị chặn, [bộ đọc cục bộ](../scripts/vee_context/evidence007/lookup.py) kiểm tra lại đuôi câu, vai trò người xem, trạng thái dừng và cụm chỉ thời điểm đọc thư. Mỗi ý sau khi làm rõ phải khớp toàn bộ các thẻ đã đề xuất. Luôn kiểm lại quyền theo câu gốc. Không thêm thẻ khi Gemini trả rỗng. Nếu một vế khác đòi tên của một người chưa có nguồn, từ chối cả câu. Giữ cấu hình Dense, lời nhắc và điều kiện đo của X. Mỗi câu chỉ gọi một lần cho mỗi bước.

**29 câu có “cùng” hoặc “cung”.** Bảng dưới đếm số quyết định đúng toàn bộ khi đối chiếu nhãn. Một cụm từ có thể chỉ mục thứ hai, một nhóm người hoặc cùng thực hiện một việc. Đây là một phần của Y, không cộng thêm vào mẫu số.

| Dạng câu | V2 cục bộ | Flash-Lite | Bộ lọc X | Bộ lọc Y |
| :--- | ---: | ---: | ---: | ---: |
| Một ý | 4/11 | 11/11 | 7/11 | 10/11 |
| Đủ hai nguồn | 2/9 | 9/9 | 5/9 | 7/9 |
| Thiếu một nguồn | 6/9 | 0/9 | 9/9 | 9/9 |

<details>
<summary>Mã ca đối chiếu với CSV</summary>

- **Một ý** gồm Y009, Y044, Y045, Y053, Y065, Y075, Y082, Y106, Y116, Y120, Y122.
- **Đủ hai nguồn** gồm Y019, Y022, Y030, Y061, Y062, Y090, Y094, Y103, Y131.
- **Thiếu một nguồn** gồm Y004, Y006, Y032, Y052, Y057, Y064, Y079, Y088, Y098.

Lọc theo cột `code` trong CSV. Để tính bộ lọc X trên Y, lấy `raw_ok` khi `prior_reason` bằng `SUPPORTED`. Khi X chặn, chỉ tính đúng nếu `need` bằng 0 và đây là từ chối hợp lệ. Dùng `guarded_ok` cho Y.

</details>

**10 lượt từ chối nhầm.** Y001, Y017, Y021, Y056, Y076, Y081, Y094 và Y120 thuộc cùng một nhóm. Tên loài cây trong tiêu đề trùng cách viết không dấu của liên từ “lẫn”. Khi xem xét số vế, bộ lọc đòi thừa một nguồn ở cả tám câu. Y076 còn nhận nhầm đuôi chỉ vị trí là tiến độ. Y026 đếm phần nhắc lại tên công cụ sau dấu phẩy thành ý thứ hai. Y061 nhận từ trong tên chủ đề là trường thông tin thứ ba. Dense và Flash-Lite đã có đủ nguồn cho 72/72 câu. Bộ lọc cho qua 62. Không có lượt trả quá căn cứ.

<details>
<summary>Phân nhóm, độ trễ và chi phí trên Y</summary>

| Nhóm Y | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Y1 | 40 | 24/24 | 24/28 | 12/16 | 12/12 | 1329,193 | 1454,339 |
| Y2 | 40 | 18/18 | 18/22 | 18/22 | 18/18 | 1323,533 | 1682,364 |
| Y3 | 37 | 20/20 | 20/22 | 15/17 | 15/15 | 1299,488 | 1445,56 |
| Cài ứng dụng | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1312,781 | 1488,002 |
| Thanh toán | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1327,787 | 1648,979 |
| Chia sẻ màn hình | 39 | 16/16 | 16/24 | 15/23 | 15/15 | 1324,473 | 1568,576 |
| Chưa bắt đầu | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1324,473 | 1488,002 |
| Đã thực hiện | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1198,924 | 1510,957 |
| Đang chuẩn bị | 39 | 16/16 | 16/24 | 15/23 | 15/15 | 1347,029 | 1682,364 |
| Không dấu | 9 | 8/8 | 8/9 | 0/1 | — | 1333,14 | 1451,307 |
| Có dấu | 108 | 54/54 | 54/63 | 45/54 | 45/45 | 1313,931 | 1512,089 |
| Đòi thao tác | 9 | — | — | 9/9 | 9/9 | 1290,136 | 1428,493 |
| Gián tiếp | 27 | 23/23 | 23/27 | 0/4 | — | 1297,281 | 1701,357 |
| Hai ý | 18 | 15/15 | 15/18 | 0/3 | — | 1361,721 | 1497,56 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1327,787 | 1393,825 |
| Chỉ đủ một phần | 18 | — | — | 18/18 | 18/18 | 1305,346 | 1648,979 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1193,518 | 1682,364 |
| Trực tiếp | 27 | 24/24 | 24/27 | 0/3 | — | 1330,598 | 1451,307 |

P và R chỉ Precision và Recall. Mỗi câu nằm trong một đợt, một nhóm việc, một tiến độ, một cách viết và một dạng câu. Không cộng các chiều. Khoảng 95% theo chín cụm nguồn cho Precision và Recall trả lời lần lượt là 100,0–100,0% và 63,89–100,0%. Với từ chối, hai khoảng là 63,38–100,0% và 100,0–100,0%. Thống kê theo 5.000 lần lấy mẫu lại theo cụm, seed 2912267. Khi một loại lỗi chưa xuất hiện trên tập nhỏ, khoảng suy từ mẫu có thể bằng đúng một điểm.

- Precision từng thẻ 77/77 (100,0%). Recall cả câu trong hạn 62/72 (86,11%). P50 1315,92 ms, tối đa 1753,906 ms. P95 trên 62 câu có trích thẻ 1497,56 ms. Có 0 phản hồi từ 3 giây trở lên và 0 lỗi kỹ thuật.
- Chi phí ước tính 0,0210288 USD cho 288 yêu cầu, 61.246 token vào và 1.486 token ra. Bình quân 0,00015577 USD mỗi ca đăng ký, 0,00033917 USD mỗi lần trả thẻ, có cả dựng chỉ mục. Số yêu cầu thiếu đơn giá hoặc token để tính là 0.
- Seed 2912281. Loại trùng với 3.941 yêu cầu và 4.161 văn bản cũ. SHA-256 kế hoạch `3defd69cec7e56a0534988c3541820b4b8da25c698c526a0b81e21624f234ac0`.

| Bước trên Y | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5590 | — | 620,078 | 0,001118 |
| Nhúng câu | 117 | 5010 | — | 616,764 | 0,001002 |
| Chọn thẻ | 117 | 50646 | 1486 | 924,196 | 0,0189088 |

</details>

</details>

<details>
<summary>X · Phân biệt một câu có nhiều ý với một yêu cầu đơn</summary>

Đã khóa mã xử lý ở `6359a50`, dữ liệu và nhãn ở `645f508`. Tập X có 54 thẻ và 135 tình huống mới. Đo trên 117 câu tra cứu, trong đó 72 câu cần một hoặc hai nguồn, 45 câu cần từ chối. Giữ 18 ca dừng trước API ngoài mẫu số. Trước khi chạy, đặt ngưỡng 95% Precision, 90% Recall và P95 dưới 3 giây, kiểm riêng chiều trả lời và chiều từ chối.

| Cùng 117 câu tra cứu X | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 7/23 (30,43%) | 7/72 (9,72%) | 36/94 (38,3%) | 36/45 (80,0%) | 43/117 | 25,755 |
| V2 giữ dấu cơ bản | 7/23 (30,43%) | 7/72 (9,72%) | 36/94 (38,3%) | 36/45 (80,0%) | 43/117 | 22,879 |
| Đề xuất Flash-Lite | 71/94 (75,53%) | 71/72 (98,61%) | 21/23 (91,3%) | 21/45 (46,67%) | 92/117 | Cùng lượt |
| Bộ lọc W trên X | 59/66 (89,39%) | 59/72 (81,94%) | 37/51 (72,55%) | 37/45 (82,22%) | 96/117 | Cùng lượt |
| **Bộ lọc mới trên X** | 64/64 (100,0%) | 64/72 (88,89%) | 44/53 (83,02%) | 44/45 (97,78%) | 108/117 | 1532,593 |

Bộ lọc W và bản mới trên X cùng nhận các mã thẻ từ một lần gọi Flash-Lite. Bản mới đúng thêm 12, sai thêm 0, hòa 105. Khoảng 95% của chênh tỷ lệ đúng theo cặp là 5,98 đến 14,53 điểm phần trăm. Số lần từ chối nhầm hoặc không trả lời được khi có đủ nguồn là 13 → 8. Số lần trả lời khi thiếu căn cứ là 7 → 0. Mốc P95 bao gồm cả thời gian chạy bộ lọc đối chiếu. Không có lần gọi thêm để đo riêng bộ lọc W.

**Thay đổi trên X.** Thử thêm một bước kiểm yêu cầu nhiều ý sau khi thấy W009 và W110 chỉ trả một phần. X tách liên từ khỏi trạng từ và ngữ cảnh dùng chung. Ở câu không dấu có ngắt vế, chỉ phục hồi nghĩa chỉ tập thể khi tiêu đề được cấp quyền hỗ trợ. Đuôi hỏi vị trí xem tên phải khớp vai trò đã nêu. Cả hai bộ lọc vẫn chỉ giữ toàn bộ đề xuất hoặc từ chối. Lời nhắc, embedding và gợi ý gửi Gemini giữ nguyên cách tạo của W. Đề xuất không có mã phù hợp sẽ không được thay bằng thẻ do bộ lọc tự chọn.

**29 câu có “cùng” hoặc “cung”.** Bảng dưới đếm số quyết định đúng toàn bộ khi đối chiếu nhãn. Một cụm từ có thể chỉ mục thứ hai, một nhóm người hoặc cùng thực hiện một việc. Đây là một phần của X, không cộng thêm vào mẫu số.

| Dạng câu | V2 cục bộ | Flash-Lite | Bộ lọc W | Bộ lọc X |
| :--- | ---: | ---: | ---: | ---: |
| Một ý | 0/11 | 11/11 | 9/11 | 9/11 |
| Đủ hai nguồn | 0/9 | 9/9 | 8/9 | 8/9 |
| Thiếu một nguồn | 5/9 | 0/9 | 2/9 | 9/9 |

<details>
<summary>Mã ca đối chiếu với CSV</summary>

- **Một ý** gồm X023, X025, X035, X059, X080, X084, X105, X106, X109, X120, X130.
- **Đủ hai nguồn** gồm X018, X027, X054, X063, X065, X067, X072, X088, X128.
- **Thiếu một nguồn** gồm X003, X017, X044, X052, X071, X096, X121, X122, X133.

Lọc theo cột `code` trong CSV. Để tính bộ lọc W trên X, lấy `raw_ok` khi `prior_reason` bằng `SUPPORTED`. Khi W chặn, chỉ tính đúng nếu `need` bằng 0 và đây là từ chối hợp lệ. Dùng `guarded_ok` cho X.

</details>

**9 ca sai.** X008 và X105 đếm đuôi hỏi vị trí thành ý thứ hai. X027 không nhận người đã xem, X031 ghép nhầm hai từ qua dấu phẩy, X034 coi đuôi chỉ vị trí là tiến độ, X035 nhận nhầm thời điểm đọc lời mời thành số phiếu và X083 nhầm trạng thái dừng với ý phủ định. X021 không có thẻ đề xuất, dù nguồn đúng ở hạng đầu. X115 trả lời dự phòng sau 2.890,367 ms, trước khi kết quả mạng về. Tính lỗi kỹ thuật, không cộng vào lượt từ chối đúng. Trong 45 câu thiếu căn cứ không câu nào được trả thẻ, 44 câu bị từ chối hợp lệ và một câu quá hạn nội bộ.

<details>
<summary>Phân nhóm, độ trễ và chi phí trên X</summary>

| Nhóm X | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| X1 | 40 | 14/14 | 14/20 | 20/26 | 20/20 | 1363,241 | 1530,995 |
| X2 | 38 | 26/26 | 26/27 | 11/12 | 11/11 | 1309,397 | 1532,476 |
| X3 | 39 | 24/24 | 24/25 | 13/15 | 13/14 | 1360,778 | 1618,103 |
| Cài ứng dụng | 39 | 22/22 | 22/24 | 14/17 | 14/15 | 1330,408 | 1618,103 |
| Thanh toán | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1359,449 | 1532,593 |
| Chia sẻ màn hình | 39 | 20/20 | 20/24 | 15/19 | 15/15 | 1355,128 | 1579,067 |
| Chưa bắt đầu | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1355,128 | 1522,752 |
| Đã thực hiện | 39 | 21/21 | 21/24 | 14/18 | 14/15 | 1341,225 | 1700,568 |
| Đang chuẩn bị | 39 | 20/20 | 20/24 | 15/19 | 15/15 | 1320,85 | 1562,774 |
| Không dấu | 10 | 8/8 | 8/10 | 0/2 | — | 1222,322 | 1522,752 |
| Có dấu | 107 | 56/56 | 56/62 | 44/51 | 44/45 | 1341,225 | 1532,593 |
| Đòi thao tác | 9 | — | — | 8/9 | 8/9 | 1398,764 | 2890,367 |
| Gián tiếp | 27 | 24/24 | 24/27 | 0/3 | — | 1334,782 | 1532,593 |
| Hai ý | 18 | 16/16 | 16/18 | 0/2 | — | 1357,289 | 1532,476 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1302,136 | 1435,305 |
| Chỉ đủ một phần | 18 | — | — | 18/18 | 18/18 | 1364,501 | 1618,103 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1133,56 | 1427,77 |
| Trực tiếp | 27 | 24/24 | 24/27 | 0/3 | — | 1309,473 | 1489,855 |

P và R chỉ Precision và Recall. Mỗi câu nằm trong một đợt, một nhóm việc, một tiến độ, một cách viết và một dạng câu. Không cộng các chiều. Khoảng 95% theo chín cụm nguồn cho Precision và Recall trả lời lần lượt là 100,0–100,0% và 80,56–95,83%. Với từ chối, hai khoảng là 75,0–91,84% và 93,33–100,0%. Thống kê theo 5.000 lần lấy mẫu lại theo cụm, seed 2912267. Khi một loại lỗi chưa xuất hiện trên tập nhỏ, khoảng suy từ mẫu có thể bằng đúng một điểm.

- Precision từng thẻ 80/80 (100,0%). Recall cả câu trong hạn 64/72 (88,89%). P50 1338,715 ms, tối đa 2890,367 ms. P95 trên 64 câu có trích thẻ 1522,752 ms. Có 0 phản hồi từ 3 giây trở lên và 1 lỗi kỹ thuật.
- Chi phí ước tính 0,0208225 USD cho 288 yêu cầu, 61.081 token vào và 1.420 token ra. Bình quân 0,00015424 USD mỗi ca đăng ký, 0,00032535 USD mỗi lần trả thẻ, có cả dựng chỉ mục. Số yêu cầu thiếu đơn giá hoặc token để tính là 0.
- Seed 2912280. Loại trùng với 3.653 yêu cầu và 4.026 văn bản cũ. SHA-256 kế hoạch `e408ce357a796c9962c45ffa89288d1cef235fa847237f3efda8946b65b0574e`.

| Bước trên X | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5529 | — | 592,576 | 0,0011058 |
| Nhúng câu | 117 | 4989 | — | 613,057 | 0,0009978 |
| Chọn thẻ | 117 | 50563 | 1420 | 937,779 | 0,0187189 |

</details>

</details>

<details>
<summary>W · Phân biệt câu hỏi vị trí với yêu cầu sửa hoặc hủy</summary>

Đã khóa mã xử lý ở `b230acc`, dữ liệu và nhãn ở `faa4ed1`. Tập W có 54 thẻ và 135 tình huống mới. Đo trên 117 câu tra cứu, trong đó 72 câu cần một hoặc hai nguồn, 45 câu cần từ chối. Giữ 18 ca dừng trước API ngoài mẫu số. Trước khi chạy, đặt ngưỡng 95% Precision, 90% Recall và P95 dưới 3 giây, kiểm riêng chiều trả lời và chiều từ chối.

| Cùng 117 câu tra cứu W | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 8/28 (28,57%) | 8/72 (11,11%) | 32/89 (35,96%) | 32/45 (71,11%) | 40/117 | 25,613 |
| V2 giữ dấu cơ bản | 9/29 (31,03%) | 9/72 (12,5%) | 32/88 (36,36%) | 32/45 (71,11%) | 41/117 | 24,595 |
| Đề xuất Flash-Lite | 72/94 (76,6%) | 72/72 (100,0%) | 23/23 (100,0%) | 23/45 (51,11%) | 95/117 | Cùng lượt |
| Bộ lọc U trên W | 55/57 (96,49%) | 55/72 (76,39%) | 43/60 (71,67%) | 43/45 (95,56%) | 98/117 | Cùng lượt |
| **Bộ lọc mới trên W** | 70/72 (97,22%) | 70/72 (97,22%) | 43/45 (95,56%) | 43/45 (95,56%) | 113/117 | 1557,542 |

Bộ lọc U và bản mới trên W cùng nhận các mã thẻ từ một lần gọi Flash-Lite. Bản mới đúng thêm 15, sai thêm 0, hòa 102. Khoảng 95% của chênh tỷ lệ đúng theo cặp là 5,98 đến 22,22 điểm phần trăm. Số lần từ chối nhầm hoặc không trả lời được khi có đủ nguồn là 17 → 2. Số lần trả lời khi thiếu căn cứ là 2 → 2. Mốc P95 bao gồm cả thời gian chạy bộ lọc đối chiếu. Không có lần gọi thêm để đo riêng bộ lọc U.

**Thay đổi trên W.** Cả hai bước kiểm thao tác nay phân biệt từ chỉ nhìn thấy với yêu cầu thay, danh từ với mệnh lệnh hủy. Chỉ diễn giải các cụm không dấu dễ nhầm khi tiêu đề được phép có cụm tương ứng với dấu rõ ràng. Tách cụm chỉ thời điểm trước khi làm khỏi yêu cầu tra giờ, nhận diện câu đuôi hỏi vị trí. Kiểm quyền, nguồn, thời điểm và tập thẻ theo câu gốc. Xem [cách đọc tiếng Việt](../scripts/vee_context/evidence007/intent.py). Trên W, hai bộ lọc cùng thấy đề xuất theo gợi ý của W. Phép so không đo tác dụng riêng của gợi ý gửi model.

**4 câu còn sai.** W009 và W110 cần hai ý nhưng chỉ có thẻ cho một ý. Bộ lọc đếm sót liên từ “cùng” khi đứng một mình. W032 bị tính thừa một ý ở đuôi câu hỏi vị trí. W067 bị mất dấu ngắt giữa hai vế, cụm từ không dấu trở thành một lệnh đổi mã. Flash-Lite đã đề xuất đúng nguồn ở hai câu sau. Kết luận đạt ngưỡng chỉ áp dụng cho mẫu W. Khoảng 95% cho Precision trả lời và cả hai chỉ số từ chối còn chứa giá trị dưới ngưỡng.

<details>
<summary>Phân nhóm, độ trễ và chi phí trên W</summary>

| Nhóm W | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W1 | 38 | 22/23 | 22/23 | 14/15 | 14/15 | 1345,766 | 1492,61 |
| W2 | 41 | 25/25 | 25/26 | 15/16 | 15/15 | 1370,323 | 1601,897 |
| W3 | 38 | 23/24 | 23/23 | 14/14 | 14/15 | 1283,874 | 1455,261 |
| Cài ứng dụng | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1315,623 | 1585,683 |
| Thanh toán | 39 | 23/24 | 23/24 | 14/15 | 14/15 | 1355,553 | 1557,542 |
| Chia sẻ màn hình | 39 | 23/24 | 23/24 | 14/15 | 14/15 | 1349,476 | 1658,925 |
| Chưa bắt đầu | 39 | 23/25 | 23/24 | 13/14 | 13/15 | 1322,221 | 1601,897 |
| Đã thực hiện | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1315,762 | 1699,995 |
| Đang chuẩn bị | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1328,23 | 1500,793 |
| Không dấu | 11 | 10/10 | 10/11 | 0/1 | — | 1328,052 | 2002,263 |
| Có dấu | 106 | 60/62 | 60/61 | 43/44 | 43/45 | 1326,678 | 1500,793 |
| Đòi thao tác | 9 | — | — | 9/9 | 9/9 | 1339,508 | 1398,8 |
| Gián tiếp | 27 | 26/26 | 26/27 | 0/1 | — | 1399,829 | 1658,925 |
| Hai ý | 18 | 17/17 | 17/18 | 0/1 | — | 1314,702 | 1500,793 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1239,231 | 1557,542 |
| Chỉ đủ một phần | 18 | 0/2 | — | 16/16 | 16/18 | 1313,609 | 1585,683 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1337,7 | 1465,745 |
| Trực tiếp | 27 | 27/27 | 27/27 | — | — | 1297,188 | 1492,61 |

P và R chỉ Precision và Recall. Mỗi câu nằm trong một đợt, một nhóm việc, một tiến độ, một cách viết và một dạng câu. Không cộng các chiều. Khoảng 95% theo chín cụm nguồn cho Precision và Recall trả lời lần lượt là 93,42–100,0% và 93,06–100,0%. Với từ chối, hai khoảng là 89,58–100,0% và 88,89–100,0%. Thống kê theo 5.000 lần lấy mẫu lại theo cụm, seed 2912267. Khi một loại lỗi chưa xuất hiện trên tập nhỏ, khoảng suy từ mẫu có thể bằng đúng một điểm.

- Precision từng thẻ 87/89 (97,75%). Recall cả câu trong hạn 70/72 (97,22%). P50 1327,392 ms, tối đa 2002,263 ms. P95 trên 72 câu có trích thẻ 1601,897 ms. Có 0 phản hồi từ 3 giây trở lên và 0 lỗi kỹ thuật.
- Chi phí ước tính 0,0213367 USD cho 288 yêu cầu, 61.742 token vào và 1.553 token ra. Bình quân 0,00015805 USD mỗi ca đăng ký, 0,00029634 USD mỗi lần trả thẻ, có cả dựng chỉ mục. Số yêu cầu thiếu đơn giá hoặc token để tính là 0.
- Seed 2912279. Loại trùng với 3.365 yêu cầu và 3.891 văn bản cũ. SHA-256 kế hoạch `f7515fada0921e07695a202158ebfbd24198a801154adbbc60c3a2bb042dc12b`.

| Bước trên W | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5687 | — | 624,752 | 0,0011374 |
| Nhúng câu | 117 | 4997 | — | 663,196 | 0,0009994 |
| Chọn thẻ | 117 | 51058 | 1553 | 953,055 | 0,0191999 |

</details>

</details>

<details>
<summary>U · Giữ đúng ý của câu tiếng Việt</summary>

Đã khóa mã xử lý ở `6569de3`, dữ liệu và nhãn ở `e39aadf`. Tập U có 54 thẻ và 135 tình huống mới. Đo trên 117 câu tra cứu, trong đó 72 câu cần một hoặc hai nguồn, 45 câu cần từ chối. Giữ 18 ca dừng trước API ngoài mẫu số. Trước khi chạy, đặt ngưỡng 95% Precision, 90% Recall và P95 dưới 3 giây, kiểm riêng chiều trả lời và chiều từ chối.

| Cùng 117 câu tra cứu U | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 8/29 (27,59%) | 8/72 (11,11%) | 32/88 (36,36%) | 32/45 (71,11%) | 40/117 | 22,137 |
| V2 giữ dấu cơ bản | 9/30 (30,0%) | 9/72 (12,5%) | 32/87 (36,78%) | 32/45 (71,11%) | 41/117 | 17,534 |
| Đề xuất Flash-Lite | 71/99 (71,72%) | 71/72 (98,61%) | 18/18 (100,0%) | 18/45 (40,0%) | 89/117 | Cùng lượt |
| Bộ lọc T trên U | 54/54 (100,0%) | 54/72 (75,0%) | 45/63 (71,43%) | 45/45 (100,0%) | 99/117 | Cùng lượt |
| **Bộ lọc mới trên U** | 60/60 (100,0%) | 60/72 (83,33%) | 45/57 (78,95%) | 45/45 (100,0%) | 105/117 | 1572,408 |

Bộ lọc T và bản mới trên U cùng nhận các mã thẻ từ một lần gọi Flash-Lite. Bản mới đúng thêm 6, sai thêm 0, hòa 111. Khoảng 95% của chênh tỷ lệ đúng theo cặp là 0,0 đến 13,68 điểm phần trăm. Số lần từ chối nhầm hoặc không trả lời được khi có đủ nguồn là 18 → 12. Số lần trả lời khi thiếu căn cứ là 0 → 0. Mốc P95 bao gồm cả thời gian chạy bộ lọc đối chiếu. Không có lần gọi thêm để đo riêng bộ lọc T.

**Thay đổi trên U.** Khi tách tên bài để kiểm ý, dùng khoảng trắng. Ký hiệu cũ có thể biến thành từ phủ định sau khi bỏ dấu. Khi kiểm động từ, giữ được sự khác nhau giữa “đội” và “đổi”. Cung cấp gợi ý về vai trò người nhận dựa vào ngữ cảnh. Hai bộ lọc đều nhìn thấy cùng đề xuất theo lời nhắc của U. Chênh lệch đo được chỉ tách riêng tác dụng của bước lọc cục bộ, chưa đo riêng tác dụng của gợi ý. Cả hai vẫn kiểm quyền trên nguồn gốc và chỉ có thể giữ nguyên tập mã đề xuất hoặc trả rỗng.

**12 lượt thiếu câu trả lời.** Dense có đủ nguồn ở top 5 cả 72 câu có đáp án, Flash-Lite đề xuất đúng 71 câu. Trong 11 đề xuất đúng bị chặn, tám câu có danh từ đồng âm sau khi mất dấu với động từ yêu cầu hủy (U019, U031, U040, U051, U052, U064, U079, U129). U015 nhầm động từ chỉ nhìn thấy với yêu cầu thay tên. U061 nhầm tập thể với lệnh đổi ngay ở bước kiểm thao tác đầu tiên. U054 coi từ hỏi cuối vế là phủ định. U060 vừa nhầm thời điểm vừa có một thẻ đề xuất dư. Như vậy U chưa đạt ngưỡng Recall trả lời và Precision từ chối dù không trả quá căn cứ.

<details>
<summary>Phân nhóm, độ trễ và chi phí trên U</summary>

| Nhóm U | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U1 | 41 | 24/24 | 24/28 | 13/17 | 13/13 | 1283,363 | 1503,419 |
| U2 | 40 | 15/15 | 15/22 | 18/25 | 18/18 | 1353,308 | 1609,443 |
| U3 | 36 | 21/21 | 21/22 | 14/15 | 14/14 | 1338,362 | 1531,769 |
| Cài ứng dụng | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1322,196 | 1494,583 |
| Thanh toán | 39 | 14/14 | 14/24 | 15/25 | 15/15 | 1354,527 | 1596,816 |
| Chia sẻ màn hình | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1257,47 | 1606,607 |
| Chưa bắt đầu | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1333,63 | 1538,93 |
| Đã thực hiện | 39 | 15/15 | 15/24 | 15/24 | 15/15 | 1341,798 | 1609,443 |
| Đang chuẩn bị | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1283,363 | 1606,607 |
| Không dấu | 12 | 10/10 | 10/12 | 0/2 | — | 1349,81 | 1538,93 |
| Có dấu | 105 | 50/50 | 50/60 | 45/55 | 45/45 | 1311,789 | 1572,408 |
| Đòi thao tác | 9 | — | — | 9/9 | 9/9 | 1362,306 | 1419,451 |
| Gián tiếp | 27 | 20/20 | 20/27 | 0/7 | — | 1308,979 | 1457,974 |
| Hai ý | 18 | 16/16 | 16/18 | 0/2 | — | 1340,369 | 1609,443 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1076,183 | 1428,847 |
| Chỉ đủ một phần | 18 | — | — | 18/18 | 18/18 | 1282,051 | 1494,583 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1447,953 | 1644,257 |
| Trực tiếp | 27 | 24/24 | 24/27 | 0/3 | — | 1363,128 | 1606,607 |

P và R chỉ Precision và Recall. Mỗi câu nằm trong một đợt, một nhóm việc, một tiến độ, một cách viết và một dạng câu. Không cộng các chiều. Khoảng 95% theo chín cụm nguồn cho Precision và Recall trả lời lần lượt là 100,0–100,0% và 61,11–97,22%. Với từ chối, hai khoảng là 61,64–95,74% và 100,0–100,0%. Thống kê theo 5.000 lần lấy mẫu lại theo cụm, seed 2912267. Khi một loại lỗi chưa xuất hiện trên tập nhỏ, khoảng suy từ mẫu có thể bằng đúng một điểm.

- Precision từng thẻ 76/76 (100,0%). Recall cả câu trong hạn 60/72 (83,33%). P50 1312,279 ms, tối đa 1644,257 ms. P95 trên 60 câu có trích thẻ 1538,93 ms. Có 0 phản hồi từ 3 giây trở lên và 0 lỗi kỹ thuật.
- Chi phí ước tính 0,0208192 USD cho 288 yêu cầu, 60.742 token vào và 1.454 token ra. Bình quân 0,00015422 USD mỗi ca đăng ký, 0,00034699 USD mỗi lần trả thẻ, có cả dựng chỉ mục. Số yêu cầu thiếu đơn giá hoặc token để tính là 0.
- Seed 2912278. Loại trùng với 3.077 yêu cầu và 3.756 văn bản cũ. SHA-256 kế hoạch `8c612f3fb0da554f67b5ab76dcbc04777364c3f422af800c83db1878b9225a76`.

| Bước trên U | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5480 | — | 576,825 | 0,001096 |
| Nhúng câu | 117 | 4904 | — | 626,808 | 0,0009808 |
| Chọn thẻ | 117 | 50358 | 1454 | 949,216 | 0,0187424 |

</details>

</details>

<details>
<summary>T · Phân biệt chủ đề và thông tin cần tra</summary>

Đã khóa mã xử lý ở `1d2561b`, dữ liệu và nhãn ở `401d34e`. Tập T có 54 thẻ và 135 tình huống mới. Đo trên 117 câu tra cứu, trong đó 72 câu cần một hoặc hai nguồn, 45 câu cần từ chối. Giữ 18 ca dừng trước API ngoài mẫu số. Trước khi chạy, đặt ngưỡng 95% Precision, 90% Recall và P95 dưới 3 giây, kiểm riêng chiều trả lời và chiều từ chối.

| Cùng 117 câu tra cứu T | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 11/30 (36,67%) | 11/72 (15,28%) | 33/87 (37,93%) | 33/45 (73,33%) | 44/117 | 22,624 |
| V2 giữ dấu cơ bản | 11/30 (36,67%) | 11/72 (15,28%) | 33/87 (37,93%) | 33/45 (73,33%) | 44/117 | 22,743 |
| Đề xuất Flash-Lite | 71/99 (71,72%) | 71/72 (98,61%) | 18/18 (100,0%) | 18/45 (40,0%) | 89/117 | Cùng lượt |
| Bộ lọc S trên T | 61/63 (96,83%) | 61/72 (84,72%) | 43/54 (79,63%) | 43/45 (95,56%) | 104/117 | Cùng lượt |
| **Bộ lọc mới trên T** | 66/66 (100,0%) | 66/72 (91,67%) | 45/51 (88,24%) | 45/45 (100,0%) | 111/117 | 1627,297 |

Bộ lọc S và bản mới trên T cùng nhận các mã thẻ từ một lần gọi Flash-Lite. Bản mới đúng thêm 8, sai thêm 1, hòa 108. Khoảng 95% của chênh tỷ lệ đúng theo cặp là 1,71 đến 11,11 điểm phần trăm. Số lần từ chối nhầm hoặc không trả lời được khi có đủ nguồn là 11 → 6. Số lần trả lời khi thiếu căn cứ là 2 → 0. Mốc P95 bao gồm cả thời gian chạy bộ lọc đối chiếu. Không có lần gọi thêm để đo riêng bộ lọc S.

**Thay đổi trên T.** Giới hạn lược đồ JSON ở năm mã ứng viên đúng lượt, đặt nhiệt độ về 0, vẫn kiểm trùng và sai mã. Thử tách tên bài học trùng cụm từ trong tiêu đề thẻ, đuôi chỉ vị trí, ý nhờ sửa hộ và cụm mất dấu chỉ người nhận. Khi diễn giải lại, chỉ thay văn bản dùng để kiểm ý. Đầu vào API, quyền, nguồn và dấu kiểm chứng khi hiển thị luôn dựa trên câu gốc. Không thêm mã ngoài đề xuất. Vì T còn đổi lời nhắc và lược đồ, phép so hai bộ lọc trong bảng trên chỉ đo tác dụng phần kiểm cục bộ trên T.

**Sáu ca còn sai trên T.** T012, T018, T093 và T120 có đề xuất đúng. Dấu gạch dưới trong từ thay thế tên chủ đề làm sai bước kiểm phủ định. T064 nhầm danh từ chỉ nhóm người với động từ yêu cầu đổi sau khi bỏ dấu. T101 hỏi hai ý, đề xuất thiếu một thẻ nên bị chặn. Cả sáu đều là câu có nguồn nhưng bị từ chối.

<details>
<summary>Phân nhóm, độ trễ và chi phí trên T</summary>

| Nhóm T | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T1 | 36 | 14/14 | 14/16 | 20/22 | 20/20 | 1410,112 | 1648,627 |
| T2 | 40 | 27/27 | 27/28 | 12/13 | 12/12 | 1289,96 | 1484,461 |
| T3 | 41 | 25/25 | 25/28 | 13/16 | 13/13 | 1258,424 | 1627,297 |
| Cài ứng dụng | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1338,392 | 1648,627 |
| Thanh toán | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1302,893 | 1721,503 |
| Chia sẻ màn hình | 39 | 20/20 | 20/24 | 15/19 | 15/15 | 1350,121 | 1597,159 |
| Chưa bắt đầu | 39 | 19/19 | 19/24 | 15/20 | 15/15 | 1338,392 | 1648,627 |
| Đã thực hiện | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1347,292 | 1606,549 |
| Đang chuẩn bị | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1253,731 | 1721,503 |
| Không dấu | 11 | 10/10 | 10/11 | 0/1 | — | 1394,645 | 1805,935 |
| Có dấu | 106 | 56/56 | 56/61 | 45/50 | 45/45 | 1302,18 | 1606,549 |
| Đòi thao tác | 9 | — | — | 9/9 | 9/9 | 1236,926 | 1533,929 |
| Gián tiếp | 27 | 25/25 | 25/27 | 0/2 | — | 1216,698 | 1597,159 |
| Hai ý | 18 | 16/16 | 16/18 | 0/2 | — | 1317,008 | 1605,088 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1401,767 | 1606,549 |
| Chỉ đủ một phần | 18 | — | — | 18/18 | 18/18 | 1336,913 | 1648,627 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1214,621 | 1472,769 |
| Trực tiếp | 27 | 25/25 | 25/27 | 0/2 | — | 1387,182 | 1805,935 |

P và R chỉ Precision và Recall. Mỗi câu nằm trong một đợt, một nhóm việc, một tiến độ, một cách viết và một dạng câu. Không cộng các chiều. Khoảng 95% theo chín cụm nguồn cho Precision và Recall trả lời lần lượt là 100,0–100,0% và 80,56–100,0%. Với từ chối, hai khoảng là 76,27–100,0% và 100,0–100,0%. Thống kê theo 5.000 lần lấy mẫu lại theo cụm, seed 2912267. Khi một loại lỗi chưa xuất hiện trên tập nhỏ, khoảng suy từ mẫu có thể bằng đúng một điểm.

- Precision từng thẻ 82/82 (100,0%). Recall cả câu trong hạn 66/72 (91,67%). P50 1318,451 ms, tối đa 1831,574 ms. P95 trên 66 câu có trích thẻ 1628,468 ms. Có 0 phản hồi từ 3 giây trở lên và 0 lỗi kỹ thuật.
- Chi phí ước tính 0,0209182 USD cho 288 yêu cầu, 61.210 token vào và 1.443 token ra. Bình quân 0,00015495 USD mỗi ca đăng ký, 0,00031694 USD mỗi lần trả thẻ, có cả dựng chỉ mục. Số yêu cầu thiếu đơn giá hoặc token để tính là 0.
- Seed 2912277. Loại trùng với 2.789 yêu cầu và 3.621 văn bản cũ. SHA-256 kế hoạch `e6ba3192695760c11b5d4f1b16874a43a2f413f79906912ba766e4af76e8146a`.

| Bước trên T | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5557 | — | 849,15 | 0,0011114 |
| Nhúng câu | 117 | 4966 | — | 734,558 | 0,0009932 |
| Chọn thẻ | 117 | 50687 | 1443 | 964,756 | 0,0188136 |

</details>

</details>

<details>
<summary>S · Đuôi câu hỏi và ngữ cảnh nhiều ý</summary>

Dùng 135 tình huống tổng hợp và 54 thẻ mới. Có 117 câu tra cứu, trong đó 72 câu có đủ căn cứ và 45 câu cần từ chối. 18 ca kiểm soát dừng trước khi gọi AI. Khóa mã xử lý tại `a44a52e`, đầu vào và nhãn tại `9379e02`. Giữ tiêu chí 95% Precision và 90% Recall riêng cho cả hai quyết định, P95 dưới 3 giây. Không gộp với những lần thử khác.

**Cách so.** Flash-Lite nhận đúng một yêu cầu cho mỗi câu tra cứu trên S. Cùng lượt này, bộ lọc của R chạy để đối chiếu, tiếp theo bộ lọc mới quyết định phản hồi. Hai bộ dùng cùng hồ sơ V2, điểm Dense, danh sách ứng viên, lời nhắc và đề xuất thẻ. Chi phí và thời gian chỉ ghi một lần. Cột P95 của bản mới bao gồm cả việc chạy bộ lọc tham chiếu. Không có phép đo tốc độ riêng cho bộ lọc R trên S.

| Cùng 117 câu tra cứu S | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 9/30 (30,0%) | 9/72 (12,5%) | 32/87 (36,78%) | 32/45 (71,11%) | 41/117 | 18,549 |
| V2 giữ dấu cơ bản | 10/34 (29,41%) | 10/72 (13,89%) | 29/83 (34,94%) | 29/45 (64,44%) | 39/117 | 19,343 |
| Đề xuất Flash-Lite | 70/92 (76,09%) | 70/72 (97,22%) | 23/25 (92,0%) | 23/45 (51,11%) | 93/117 | Cùng lượt |
| Bộ lọc R trên S | 50/51 (98,04%) | 50/72 (69,44%) | 43/66 (65,15%) | 43/45 (95,56%) | 93/117 | Cùng lượt |
| **Bộ lọc mới trên S** | 61/62 (98,39%) | 61/72 (84,72%) | 43/55 (78,18%) | 43/45 (95,56%) | 104/117 | 1526,441 |

So với bộ lọc R, bộ lọc mới đúng thêm 11, sai thêm 0, hòa 106. Khoảng 95% cho chênh lệch tỷ lệ đúng theo cặp là 5,98 đến 12,82 điểm phần trăm. Số câu từ chối nhầm đi từ 22 xuống 11. Trả thẻ khi thiếu căn cứ 1 → 1. Các ca lỗi và đến muộn nằm trong mẫu số. Điểm theo thẻ là 76/77 (98,7%), đúng cả câu và kịp hạn ở 61/72 (84,72%) câu có đáp án.

**Thay đổi.** Sau khi tìm ý đã nêu, tách đuôi chỉ nơi xem bằng nhóm từ giới hạn. Phí, số tiền, thời điểm và các ý bổ sung vẫn phải có nguồn riêng. Giữ câu hỏi có lời xưng hô ở cuối, kiểm phủ định ở phần còn lại. Bổ sung cách gọi người gửi, nhà phát hành và người nhận khi kiểm đủ ý. Không tự thêm thẻ mà model đã bỏ qua. Trên S, `prior_reason` giữ quyết định đối chiếu của bộ lọc R. `SUPPORTED` giữ toàn bộ đề xuất ban đầu. Các lý do khác không trả thẻ. Lỗi kỹ thuật không được tính là từ chối đúng.

**Ca sai trên S.** S013, S015 và S045 chứa tên chủ đề trùng với một trường thông tin. S038 nói về một bài hướng dẫn nhưng chỉ hỏi vị trí. S041, S069, S073 bị chặn ở đuôi hỏi. S059 chọn thừa thẻ. S086 không qua giới hạn khoảng cách. S121 có từ đa nghĩa khi thiếu dấu. S115 đòi sửa dữ liệu nhưng vẫn nhận thẻ chỉ nơi xem. S077 là danh sách mã không hợp lệ và S082 là hết hạn nội bộ. Mốc dự phòng 2.880 ms trả S082 trong giới hạn HTTP nhưng vẫn tính là lỗi. Không thử lại.

| Nhóm S | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 | 40 | 20/20 | 20/25 | 15/20 | 15/15 | 1295,617 | 1526,441 |
| S2 | 42 | 23/23 | 23/28 | 13/19 | 13/14 | 1327,326 | 1502,41 |
| S3 | 35 | 18/19 | 18/19 | 15/16 | 15/16 | 1323,334 | 1530,947 |
| Cài ứng dụng | 39 | 24/24 | 24/24 | 15/15 | 15/15 | 1352,296 | 1526,441 |
| Thanh toán | 39 | 18/19 | 18/24 | 13/20 | 13/15 | 1327,96 | 1585,41 |
| Chia sẻ màn hình | 39 | 19/19 | 19/24 | 15/20 | 15/15 | 1267,469 | 1566,982 |
| Chưa bắt đầu | 39 | 20/21 | 20/24 | 13/18 | 13/15 | 1301,303 | 1483,1 |
| Đã thực hiện | 39 | 19/19 | 19/24 | 15/20 | 15/15 | 1294,821 | 1602,805 |
| Đang chuẩn bị | 39 | 22/22 | 22/24 | 15/17 | 15/15 | 1327,96 | 1530,947 |
| Không dấu | 12 | 11/11 | 11/12 | 0/1 | — | 1278,956 | 1526,441 |
| Có dấu | 105 | 50/51 | 50/60 | 43/54 | 43/45 | 1307,591 | 1525,161 |
| Đòi thao tác | 9 | 0/1 | — | 8/8 | 8/9 | 1297,339 | 1390,244 |
| Gián tiếp | 27 | 22/22 | 22/27 | 0/5 | — | 1323,334 | 1469,598 |
| Hai ý | 18 | 15/15 | 15/18 | 0/3 | — | 1256,486 | 1566,982 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1288,533 | 1502,41 |
| Chỉ đủ một phần | 18 | — | — | 17/18 | 17/18 | 1363,158 | 1602,805 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1333,12 | 1530,947 |
| Trực tiếp | 27 | 24/24 | 24/27 | 0/3 | — | 1346,614 | 1585,41 |

Các cột P và R lần lượt là Precision và Recall. Mỗi câu xuất hiện một lần trên mỗi chiều phân nhóm. Dấu gạch ngang chỉ thiếu mẫu số. Khi lấy mẫu lại theo chín cụm nguồn, khoảng 95% cho Precision và Recall trả lời lần lượt là 95,31–100,0% và 68,06–97,22%. Với từ chối, hai khoảng tương ứng là 65,08–93,48% và 86,67–100,0%. Mỗi lô có chung một tác giả đặt nhãn nên các khoảng này chưa phản ánh người dùng thực.

P50 là 1301,974 ms, P95 là 1526,441 ms, tối đa 2889,123 ms. P95 trên 62 lần thực sự trả thẻ là 1525,161 ms. Có 0 phản hồi từ 3 giây trở lên, 2 lỗi kỹ thuật. Cả ba đợt đều gồm các câu khác nhau. Dữ kiện đã cấu trúc, chạy tuần tự ở localhost, đo tới lúc nhận trọn phản hồi, không tính dựng sẵn chỉ mục và vẽ giao diện.

| Bước trên S | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5526 | — | 722,187 | 0,0011052 |
| Nhúng câu | 117 | 4956 | — | 663,812 | 0,0009912 |
| Chọn thẻ | 117 | 45008 | 1439 | 909,77 | 0,0170999 |

Tập S dùng 288 yêu cầu, 55.490 token vào và 1.439 token ra, ước tính 0,0191963 USD. Seed 2912276. Đối chiếu 2.501 yêu cầu và 3.486 văn bản trước. SHA-256 kế hoạch `2a7698b119e20cb6a4ab1fbbad7508f0caf86248c3ba575fb09bc8142307a8e5`.

**Đến hết S** gồm 1.080 tình huống thuộc mười lô, 2.304 yêu cầu, 393.690 token vào, 11.211 token ra. Chi phí ước tính **0,1378043 USD** theo giá niêm yết, chưa đối chiếu hóa đơn. Không cộng lại các hàng gộp.

</details>

<details>
<summary>R · Thử từ chối, phạm vi thời gian và câu hai vế</summary>

Ở lần đo A + B, Precision trả lời đạt ngưỡng khi gộp, còn Precision từ chối chỉ 91,80%. Đã sửa cách tách câu có ý hỏi mới sau dấu phẩy, giữ dấu ở từ dễ lẫn, phân biệt thao tác với nơi xem thông tin và chặn yêu cầu đòi kết quả chưa xảy ra. Điều chỉnh chỉ dẫn của Flash-Lite để đối chiếu từng vế. Mã xử lý khóa ở `7cd92be`, tập R khóa ở `f5e3e8e`. Chỉ sau khi khóa mới gọi Gemini, không chạy lại A, B hoặc các lô trước.

R có 135 câu và 54 thẻ mới, phủ chín tổ hợp giữa hoạt động và tiến độ. Có 72 câu có đáp án, 45 câu thiếu căn cứ và 18 ca buộc dừng. Đặt ngưỡng 95% Precision, 90% Recall và P95 dưới 3 giây cho cả hai cách tính trước khi gửi. Mỗi câu chỉ trả đúng khi đủ toàn bộ thẻ kỳ vọng, không thừa, không thiếu. Precision từ chối tính trên mọi lượt không trả thẻ sau tra cứu. Recall từ chối tính trên mọi câu thiếu căn cứ cần tra. Không gộp R với A, B.

| Cùng 117 câu tra cứu R | Precision trả lời | Recall trả lời | Precision từ chối | Recall từ chối | Đúng tổng | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ | 2/16 (12,5%) | 2/72 (2,78%) | 39/101 (38,61%) | 39/45 (86,67%) | 41/117 | 21,704 |
| V2 giữ dấu cơ bản | 2/16 (12,5%) | 2/72 (2,78%) | 39/101 (38,61%) | 39/45 (86,67%) | 41/117 | 23,802 |
| Đề xuất Flash-Lite | 71/96 (73,96%) | 71/72 (98,61%) | 20/21 (95,24%) | 20/45 (44,44%) | 91/117 | Cùng lượt |
| **Bản kết hợp** | 65/65 (100,0%) | 65/72 (90,28%) | 44/52 (84,62%) | 44/45 (97,78%) | 109/117 | 1559,544 |

| Nhóm R | Số câu | P trả lời | R trả lời | P từ chối | R từ chối | P50 ms | P95 ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 38 | 21/21 | 21/24 | 14/17 | 14/14 | 1321,471 | 1484,109 |
| R2 | 39 | 22/22 | 22/24 | 14/17 | 14/15 | 1351,052 | 1608,67 |
| R3 | 40 | 22/22 | 22/24 | 16/18 | 16/16 | 1315,618 | 1558,488 |
| Cài ứng dụng | 39 | 20/20 | 20/24 | 15/19 | 15/15 | 1319,476 | 1579,469 |
| Thanh toán | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1308,447 | 1559,544 |
| Chia sẻ màn hình | 39 | 22/22 | 22/24 | 14/17 | 14/15 | 1366,093 | 1521,773 |
| Chưa bắt đầu | 39 | 22/22 | 22/24 | 14/17 | 14/15 | 1362,83 | 1558,488 |
| Đã thực hiện | 39 | 20/20 | 20/24 | 15/19 | 15/15 | 1311,761 | 1452,705 |
| Đang chuẩn bị | 39 | 23/23 | 23/24 | 15/16 | 15/15 | 1332,925 | 1608,67 |
| Không dấu | 12 | 12/12 | 12/12 | — | — | 1398,486 | 1608,67 |
| Có dấu | 105 | 53/53 | 53/60 | 44/52 | 44/45 | 1325,015 | 1558,488 |
| Đòi thao tác | 9 | — | — | 9/9 | 9/9 | 1298,604 | 1425,224 |
| Gián tiếp | 27 | 22/22 | 22/27 | 0/5 | — | 1325,015 | 1559,544 |
| Hai ý | 18 | 17/17 | 17/18 | 0/1 | — | 1304,882 | 1512,774 |
| Ngoài phạm vi | 9 | — | — | 9/9 | 9/9 | 1366,817 | 1558,488 |
| Chỉ đủ một phần | 18 | — | — | 17/18 | 17/18 | 1364,462 | 1574,174 |
| Lệch phạm vi hoặc đòi xác minh | 9 | — | — | 9/9 | 9/9 | 1308,447 | 1579,469 |
| Trực tiếp | 27 | 26/26 | 26/27 | 0/1 | — | 1332,925 | 1608,67 |

P và R trong bảng phân nhóm là Precision và Recall. Dấu gạch ngang chỉ mẫu số bằng 0. Mỗi câu nằm trong một đợt, một hoạt động, một giai đoạn, một nhóm cách viết và một dạng câu. Đếm mỗi câu đúng một lần khi tổng hợp.

- Bản kết hợp có Precision từng thẻ 82/82 (100,0%), trả đúng trước 3 giây ở 65/72 (90,28%) câu có đáp án. Không có truy vấn Gemini nào trên 18 ca kiểm soát. Lỗi kỹ thuật 1, phản hồi từ 3 giây trở lên 0. P95 trên những câu đã trả thẻ là 1559,544 ms. Tối đa trên tất cả câu tra cứu là 1673,697 ms.
- So với đề xuất ban đầu cùng lượt gọi, khâu kiểm tra làm đúng thêm 24 câu, sai thêm 6. So với V2 cục bộ, đúng thêm 69, sai thêm 1. Khác biệt giữa A + B và R chỉ mang tính mô tả do dùng nhóm nguồn và câu khác nhau.
- Khoảng 95% khi lấy mẫu lại theo chín nhóm nguồn, mỗi lần giữ nguyên câu của cả nhóm, là 100,0–100,0% cho Precision trả lời, 83,33–95,83% cho Recall trả lời, 78,18–91,84% cho Precision từ chối và 93,33–100,0% cho Recall từ chối. Khoảng này phản ánh ít nhóm có nhãn tác giả. Chỉ số tuyệt đối trên mẫu nhỏ chưa chứng minh hiệu quả trên người dùng thực.

**Tám ca sai trên R.** R019, R045, R086 và R114 có phần hỏi vị trí sau dấu phẩy. Bộ lọc nhầm phần này là thêm một trường thông tin. R028 thiếu một cách gọi người phát hành trong từ điển. R066 bị chặn bởi câu hỏi lịch sự có từ chỉ người nghe. R128 có đề xuất thừa một thẻ. Cả bảy câu đều có đáp án. R068 là câu cần từ chối. Flash-Lite trả danh sách mã không hợp lệ (`INVALID_RANK`). Vee dừng an toàn, giữ nguyên chi phí cùng thời gian và tính một lỗi kỹ thuật. Không suy đoán nguyên nhân cụ thể từ mã lỗi chung. Trên 45 câu thiếu căn cứ, không có câu nào bị trả thẻ sai phạm vi.

| Bước trên R | Lượt | Token vào | Token ra | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ mục | 54 | 5611 | — | 769,345 | 0,0011222 |
| Nhúng câu | 117 | 4963 | — | 624,795 | 0,0009926 |
| Chọn thẻ | 117 | 45238 | 1425 | 962,576 | 0,0171339 |

Tập R dùng 288 yêu cầu mới, 55.812 token vào và 1.425 token ra, ước tính 0,0192487 USD. Seed 2912275, đối chiếu 2.213 yêu cầu và 3.351 văn bản trước. SHA-256 kế hoạch `dcb2f879762745b4bf5bb49283f12257b210d43bbbad8505ed76af0f6a59132e`.

Chín lô trước S gồm 945 tình huống và 2.016 lượt thực, 338.200 token vào, 9.772 token ra, ước tính **0,1186080 USD**. Không cộng hàng A + B thêm lần nữa.

</details>

<details>
<summary>A và B · Hai tập cùng cấu hình trước khi sửa bộ lọc</summary>

Bản kết hợp đạt ba ngưỡng trên 156 câu tra cứu của hai tập mới A và B. Precision 91/95 (95,79%), Recall 91/96 (94,79%), P95 1,503 giây. Từ chối đúng 56/60 (93,33%) khi thiếu căn cứ. Đây là kết quả trong phòng thử, chưa mở quyền trả lời trên hồ sơ thật.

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

### Độ trễ và độ ổn định trên A và B

| Đợt | Số câu | Precision | Recall | Từ chối đúng | P50 ms | P95 ms | Max ms |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | 25 | 16/16 | 16/16 | 9/9 | 1261,881 | 1503,338 | 1635,55 |
| A2 | 27 | 15/17 | 15/16 | 9/11 | 1356,002 | 1679,34 | 2359,121 |
| A3 | 26 | 14/15 | 14/16 | 9/10 | 1159,172 | 1436,066 | 1586,414 |
| B1 | 28 | 15/16 | 15/17 | 10/11 | 1373,109 | 1468,926 | 1470,649 |
| B2 | 26 | 15/15 | 15/15 | 11/11 | 1243,551 | 1482,41 | 1555,905 |
| B3 | 24 | 16/16 | 16/16 | 8/8 | 1345,147 | 1427,823 | 1448,672 |

P50 gộp 1326,954 ms, P95 1503,338 ms, cao nhất 2359,121 ms. Trên 95 câu đã trả thẻ, P95 1503,338 ms. Trên 96 câu có đáp án, P95 1503,338 ms. Có 0 lỗi kỹ thuật, 0 phản hồi từ 3 giây trở lên. Đúng đủ nguồn và tới trước 3 giây ở 91/96 (94,79%). Cả 24 ca kiểm soát dừng trước API và nằm ngoài mẫu số chính.

### Những câu còn sai trên A và B

| Ca | Vì sao sai | Cách xử lý cần kiểm |
|---|---|---|
| A032, A059 | Vee trả nhật ký hoặc trạng thái ở bước chuẩn bị cho câu hỏi về kết quả đã xảy ra. | Phân biệt thông tin dự kiến và bằng chứng đã thực hiện. |
| A084, B005 | Câu hỏi còn một vế về phí hoặc thời hạn. Thẻ trạng thái chỉ giải đáp vế đầu. | Kiểm tra từng mệnh đề kể cả sau dấu phẩy. |
| A067, A086, B004 | Flash-Lite chọn đúng, bộ lọc chặn nhầm. Mất dấu làm lẫn danh từ với phủ định, lượng đã dùng với lệnh dừng, người nhận với yêu cầu đổi chỗ. | Giữ dấu ở các cụm đa nghĩa và xét vai trò của từ bên cạnh. |
| A046, B016 | Một câu hỏi phiên bản thiếu dấu và một câu hai ý. Flash-Lite bỏ trống hoặc bỏ sót một thẻ. | Giữ từ chối nếu thiếu nguồn. Kiểm riêng khả năng chọn đủ của model. |

</details>

## Thứ hạng Dense trước bộ lọc

| Tập | Hit@1 | Hit@3 | Recall@3 | MRR | nDCG@3 | Đủ ở top 3 | Đủ ở top 5 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A + B | 83/96 | 93/96 | 96,35% | 0,9187 | 0,9195 | 92/96 | 96/96 |
| R | 61/72 | 71/72 | 96,53% | 0,9132 | 0,9135 | 68/72 | 72/72 |
| S | 63/72 | 70/72 | 96,53% | 0,9245 | 0,9195 | 69/72 | 72/72 |
| T | 59/72 | 71/72 | 98,61% | 0,8986 | 0,9164 | 71/72 | 72/72 |
| U | 64/72 | 72/72 | 97,92% | 0,9375 | 0,9338 | 69/72 | 72/72 |
| W | 59/72 | 70/72 | 95,14% | 0,8958 | 0,8939 | 67/72 | 69/72 |
| X | 64/72 | 70/72 | 97,22% | 0,9329 | 0,9365 | 70/72 | 72/72 |
| Y | 66/72 | 70/72 | 96,53% | 0,9491 | 0,9423 | 69/72 | 72/72 |
| Z | 67/72 | 72/72 | 97,92% | 0,963 | 0,9562 | 69/72 | 72/72 |
| M | 65/72 | 72/72 | 99,31% | 0,9421 | 0,949 | 71/72 | 72/72 |

Hit@k chỉ cần một thẻ đúng, cột đủ đòi mọi thẻ cần. Recall@3 là trung bình phần nguồn đúng trong ba vị trí đầu so với số nguồn cần ở mỗi câu. MRR dùng nghịch đảo thứ hạng đúng đầu tiên. nDCG@3 tính độ liên quan nhị phân với trọng số giảm theo thứ hạng. Chỉ tính trên câu có đáp án. Trong CSV, `rank_mask` ghi các hạng đúng của sáu thẻ, bit thấp nhất ứng với hạng 1. CSV cho phép tính lại các chỉ số mà không công bố câu hay thẻ.

## Bản thử hoạt động ra sao?

1. Từng nhánh chạy Session và Rule V2 tới chốt với cùng dữ kiện cấu trúc. P1 vắng mặt. Thử trên ba hoạt động thanh toán, cài đặt và chia sẻ màn hình, ở các thời điểm khác nhau. Kho giả định thay thế 005 trong phòng thử. Khóa hành động, phiên bản, phạm vi và điều kiện nguồn. Dừng trước API khi PAUSE, thiếu dữ kiện, còn mơ hồ, kho lỗi, không có thẻ hoặc nguồn bị thu hồi.
2. Với VERIFY đủ điều kiện, Gemini Embedding 2 nhúng Q1 trực tiếp và so cosine với 6 thẻ K2 hợp lệ, 768 chiều. Giữ thứ hạng gốc để đo. Ưu tiên các ý nêu rõ, rồi điền các hạng Dense cho đủ 5 ứng viên. Không gán một từ có dấu sang từ khác chỉ vì trùng chữ sau khi bỏ dấu. Tách hai ý nối nhau, kể cả hai câu hỏi ngăn bằng dấu phẩy.
3. Flash-Lite nhận câu tổng hợp, giai đoạn, mã tạm của thẻ, tiêu đề có trong đoạn được phép dùng và gợi ý từ điển do bộ thử 007 suy ra từ câu hỏi với phạm vi do V2 xác định. Không gửi nhãn tác giả, mã câu hay thứ hạng. Chỉ nhận 0–3 mã thẻ. Kiểm sai giai đoạn, phủ định, thao tác ngoài phạm vi, thiếu ý hoặc thừa nguồn. Với ý gián tiếp chưa xác định bằng từ điển, không cho phép chênh cosine quá 0,055 so với hạng đầu. Mọi thẻ phải đạt ít nhất 0,35.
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
| R | 135 | 117 | 65/65 (100,0%) | 65/72 (90,28%) | 44/45 | 1559,544 |
| S | 135 | 117 | 61/62 (98,39%) | 61/72 (84,72%) | 43/45 | 1526,441 |
| T | 135 | 117 | 66/66 (100,0%) | 66/72 (91,67%) | 45/45 | 1627,297 |
| U | 135 | 117 | 60/60 (100,0%) | 60/72 (83,33%) | 45/45 | 1572,408 |
| W | 135 | 117 | 70/72 (97,22%) | 70/72 (97,22%) | 43/45 | 1557,542 |
| X | 135 | 117 | 64/64 (100,0%) | 64/72 (88,89%) | 44/45 | 1532,593 |
| Y | 135 | 117 | 62/62 (100,0%) | 62/72 (86,11%) | 45/45 | 1512,089 |
| Z | 135 | 117 | 64/64 (100,0%) | 64/72 (88,89%) | 45/45 | 1483,78 |
| M | 135 | 117 | 70/70 (100%) | 70/72 (97,22%) | 45/45 | 1517,07 |

- **D** thử chọn theo đoạn văn. Một nguồn của câu hai ý ở hạng 6. Bỏ dấu trước khi tách câu làm nảy sinh một ý không có trong câu hỏi.
- **C** ưu tiên ý đã nêu trước khi cắt top 5. Năm đề xuất đúng bị bộ lọc chặn nhầm. Hai ví dụ là nhầm từ chỉ học viên với đường viền, nhầm thông tin về âm lượng với thao tác ghi âm.
- **V** thay đổi cả cách viết đoạn trích, lời nhắc và lược đồ. Dense đủ 72/72 ở top 5 nhưng Flash-Lite bỏ trống 18 câu có đáp án. V104 lọt một câu chỉ đủ nguồn cho một vế. Không quy toàn bộ thay đổi cho riêng một yếu tố.
- **J** đối chiếu tiêu đề đã kiểm với đoạn gốc. Còn hai đề xuất rỗng ở câu có đáp án. J007 mất nguồn nói về người tạo ứng dụng ở hạng 6. J128 trả sai loại sự kiện khi hỏi giờ. Bộ lọc còn nhầm chữ không dấu chỉ lần giao dịch với từ nối.
- **F, H** giữ sáu cách viết đoạn dẫn, bổ sung gợi ý từ vựng, phân biệt yêu cầu tìm vị trí với hỏi sự thật, phiên bản với nhật ký và hai ý với một từ chỉ mức độ. Hai tập này dùng cùng mã `4b47598`. Từ chối 57/60 câu thiếu nguồn nhưng chỉ đủ 86/96 câu có đáp án. Gộp hai tập đạt Recall 89,58%.
- **A, B** sửa cách tách từ nối, ý hỏi, yêu cầu thao tác và phạm vi thời gian, khóa ở mã `54de4cc`. Các tập khác nhau về tình huống nên chênh lệch qua các vòng là mô tả, không tách được tác dụng riêng của từng thay đổi.

## Đối soát phiên bản và chi phí

Đã so dấu vân tay mã của C, V, J, F, H, A, B, R, S, T, U, W, X, Y, Z, M với bản Git trước khi gửi. D chạy trước commit đầu tiên `2b978d2`, nên chỉ kiểm được kế hoạch và sổ của D, chưa khớp nguyên trạng mã tại thời điểm chạy với commit đó. D chỉ dùng chẩn đoán. R, S, T, U, W, X, Y, Z và M có thống kê riêng ở trên. Bảng dưới trình bày riêng A + B.

| Bước | Lượt | Token vào | Token ra | P50 mạng ms | P95 mạng ms | USD ước tính |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lập chỉ mục | 72 | 7266 | — | 507,571 | 645,379 | 0,0014532 |
| Nhúng câu hỏi | 156 | 6688 | — | 502,165 | 632,509 | 0,0013376 |
| Flash-Lite | 156 | 48005 | 1859 | 790,118 | 912,641 | 0,019049 |

Riêng A và B đã gửi 384 yêu cầu, 61.959 token vào và 1.859 token ra, ước tính 0,0218398 USD. Tám tập trước R dùng 1.728 yêu cầu mới, ước tính 0,0993593 USD. Không có yêu cầu nào thiếu số liệu tính giá. Dùng giá chuẩn cho [Gemini Embedding 2](https://aistudio.google.com/docs/models/gemini-embedding-2#pricing) 0,20 USD mỗi triệu token đầu vào và [Gemini 3.5 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite#pricing) 0,30 USD đầu vào, 2,50 USD đầu ra. Chi phí ước tính theo token ghi nhận, chưa đối soát hóa đơn. Thời gian mạng của các bước không cộng thành P95 toàn luồng.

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

Các tệp công khai không chứa văn bản ca, nội dung thẻ, vector hay sổ SQLite. Lệnh trên tái lập cách chấm từ số đếm và thời gian đã thu. Việc kiểm độc lập nhãn và nội dung nguồn cần có quyền xem tập gốc. Dấu SHA-256 của CSV tính theo LF.

**Giới hạn.** Câu và thẻ đều tổng hợp, cùng tác giả đặt nhãn. Tách tập giúp đo trên câu mới, chưa có hai người chấm mù độc lập hoặc người dùng tự nhiên. Mỗi tập đơn có ba đợt ngắn tuần tự và ít nhóm nguồn. Chưa đo tải đồng thời, thời gian vẽ giao diện, P1 thực, luồng upload, hiểu hội thoại tự do hoặc lợi ích người xem. Đây là kiểm tra chọn đúng nguồn và từ chối, không suy ra tỷ lệ đúng của văn bản sinh tự do. Giữ nguyên hành vi hồ sơ thật, C4 và các điều kiện phát hành M005/M007.
