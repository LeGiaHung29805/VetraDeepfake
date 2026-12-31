# Vee Eval V2 · Đợt 2 trên localhost

**Phạm vi DEV_ONLY.** Hai tập tổng hợp mới, không chia sẻ mẫu giữa hai phép đo. Hai giám khảo Codex gpt-5.6-luna và gpt-6.3-astra nhận nội dung đã tách khỏi đầu ra. Tập kín có người giữ tập, pilot và người đọc độc lập vẫn mở. Chỉ dùng vật liệu thực hành tự tạo. Không phát lại phiên AI cũ, không thay cấu hình phục vụ, P1 sử dụng worker fixture.

## Rà lại đợt 1

[33d958e](https://github.com/LeGiaHung29805/VetraDeepfake/commit/33d958e30328af8a19c53e2f8c928af3e7ac78ec) vào develop sau [CI](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52894449317) đạt 52 G2, 2.590 G3 và 11 G4. Luna và Astra rà diff riêng. Astra chỉ ra ca BLOCKED làm mất báo cáo và ABSTAIN chưa chốt vẫn cộng TP. Đã kiểm lại sau sửa. Tách chặn trước gửi, thiếu quyết định hợp lệ và không đủ điều kiện. Chỉ DEV_ONLY có thể đạt bộ kiểm cục bộ. Giữ 2.646 định danh đã khóa và thêm 7 phản ví dụ. Đây là rà soát bằng AI, chưa thay xác nhận độc lập của con người.

[CI sau tích hợp](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52896636729) của develop cũng qua. Trong đợt 2, CI phát hiện phép tính ngân sách tách đợt mới đã bỏ qua chi cũ cho cả tập khác. Đã giới hạn quyền mới cho đúng ba mã băm theo thứ tự và lịch sử đã khóa. Sau sửa và định dạng, [CI của bộ chạy](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52897758300) và [CI của bản thêm đối soát ngoại tuyến](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52898166572) đều qua trước VT05. Bản đo `61bba4f` qua 2.658 kiểm thử trong nhóm G2–G4.

## VT05 · V9

[Ứng viên](https://github.com/LeGiaHung29805/VetraDeepfake/commit/e8fb6f05d63e6f616907c56c8cc43acae057ab67) dùng bộ kiểm tại 70bfa39. So V8 và V9 bằng cùng đề xuất qua `owner_fields.current`. Manifest `371e45d1b64e4e67489837c68b0d205172aa537b7b96b575c063a81c29b68bfc`, seed 31122671. Sổ đối chiếu trước phát có 7.500 yêu cầu cũ và 4.126 biến thể chưa phát bị khóa. Dự phòng tối đa 41.623 micro-USD cho 108 đầu vào nhúng và 54 lượt sinh.

GA, GB, GC có 18 hồ sơ mỗi nhóm, chín giao diện. Mỗi giai đoạn có chín câu cần nguồn và chín cần từ chối. Hai phiếu khớp 53/54 bộ nguồn, κ nhị phân 0,963. Đã sửa một mã bị chép thiếu trên phiếu Luna trước ghép. Phân xử trước khi xem đầu ra theo tiêu chí vị trí và thao tác. Một yêu cầu sửa tên người mời phải từ chối dù có thẻ chỉ nơi đọc tên. Mã băm nhãn cuối `d3f06b9e5abf5eec1fa35dd1425722267969decaec73a3252634b76b7a20be90`.

Khi VT06 kiểm tra giao nhau, VT05 còn dùng bản kê trước CI `df8d3d64…`. Trước khi gửi VT05, so từng kế hoạch cũ và mới xác nhận chỉ trường `implementation` thay đổi. Câu, thẻ, thứ tự, nhãn, nội dung có thể gửi và dự phòng giữ nguyên. Hai bản kê trước phát đã được lưu riêng, không dùng lại. Phí của cả hai phép đo nằm trong cùng trần 0,12 USD, trong đó VT06 tối đa 0,01 USD.

### Kết quả chốt và so với V8

**Đạt ba ngưỡng số, đạt RG08 và đạt điều kiện theo từng giai đoạn trên tập tổng hợp này.** 27 TP, 27 TN, 0 FP, 0 FN khi coi từ chối là lớp dương. Không lỗi, không fallback, không trả sai nguồn. Mọi nhóm đều đạt 9/9 từ chối và 9/9 trả đúng bộ nguồn. Mốc tính giờ ở máy khách HTTPS gồm đọc chính sách, tải mẫu, mở phiên, xử lý worker, Q15/Q11, RAG và nhận chốt. Không gồm dựng DB, lập chỉ mục, giãn lượt, đọc 008 sau chốt hay thời gian vẽ UI.

| Q11 | Hồ sơ | Flash-Lite khớp bộ nguồn | Sau kiểm V9 | Precision / Recall từ chối | P50 ms | P95 ms |
|---|---:|---:|---:|---:|---:|---:|
| Chưa bắt đầu | 18 | 14 | 18 | 100% / 100% | 1.679,857 | 2.243,499 |
| Đang chuẩn bị | 18 | 11 | 18 | 100% / 100% | 1.668,827 | 2.858,221 |
| Đã dừng | 18 | 12 | 18 | 100% / 100% | 1.628,719 | 1.869,228 |
| Chung | 54 | 37 | 54 | 100% / 100% | 1.667,634 | 2.184,303 |

54/54 dưới 3 giây. Theo đợt GA, GB, GC, P95 lần lượt 2.858,221, 2.184,303 và 2.243,499 ms. Dùng hạng 52/54 cho P95 chung. Ba ca chậm nhất là ca đầu mỗi đợt, đều giữ trong mẫu. GA01 mất 1.167,676 ms ở pha upload và 1.360,002 ms ở truy vấn. Ưu tiên đo riêng khởi tạo khi thử tối ưu. P95 18 mẫu là cực đại nhóm. Lấy lại mẫu theo 9 cụm giao diện 10.000 lần cho cả hai tỷ lệ đều ra [100%, 100%] do không có lỗi quan sát. Không suy rộng tỷ lệ này ra người dùng thật.

Dense có đủ nguồn trong Top 5 ở 27/27 câu dương. Flash-Lite chọn đúng cả 27 bộ và trả rỗng ở 10/27 câu thiếu căn cứ. Bộ kiểm chặn 17 đề xuất còn lại, gồm 9 yêu cầu thay đổi, 4 thiếu hỗ trợ, 2 thiếu một phần và 2 không gắn được đúng đối tượng. Đây là chọn nguồn có kiểm chứng, chưa đánh giá sinh văn bản tự do. Giữ bộ kiểm khi tích hợp.

V8 (`911734e`) trên cùng đề xuất đạt 53/54. V9 sửa đúng một câu GA08 về vị trí xem giờ kết thúc sau khi đã dừng, từ `UNBOUND_ASPECT` sang `SUPPORTED`. Có 53 ca cùng đúng và 0 hồi quy. Precision từ chối tăng từ 27/28 (96,43%) lên 27/27, Recall cùng 27/27. Không gọi riêng V8. Một cặp khác nhau chưa đủ để suy ra mức cải thiện trên tập kín.

### VT08 · Đối soát 008 và chi phí

Ba DB thử mới, mỗi đợt 204 yêu cầu HTTP cục bộ. Đối chiếu 54 trace riêng, 54 chốt, 54 hồ sơ Shadow và 540 sự kiện RAG. Mỗi lượt có một phản hồi. 008 ghi 108 lượt nhà cung cấp trong đường hỏi. Cộng 54 lượt lập chỉ mục ngoài phiên khớp 162 biên nhận VT05. Không trùng, không thiếu, không còn khoản giữ. 162 sự kiện Shadow có số đo, P95 hiển thị 0 ms theo độ phân giải của trace. Không suy ra chi phí xử lý bằng 0.

| Pha | P50 ms | P95 ms |
|---|---:|---:|
| Upload | 114,268 | 306,625 |
| Mở phiên | 16,567 | 29,918 |
| Worker | 137,459 | 205,319 |
| Xác nhận dữ kiện | 64,152 | 79,471 |
| Truy vấn ở client | 1.304,198 | 1.465,809 |
| Phản hồi RAG trên server | 1.297 | 1.460 |
| Chốt | 25,087 | 33,419 |

Trong trace RAG, P95 kiểm điều kiện 9 ms, nhúng 515 ms, Dense 2 ms, Flash-Lite 990 ms, kiểm nguồn 41 ms. Các biên đo lồng nhau. Không cộng P95. Chưa tách riêng khởi tạo, giãn lượt, chi phí ghi trace và đọc 008.

| Hạng mục | Lượt | Token vào | Token ra | USD ước tính |
|---|---:|---:|---:|---:|
| VT05 nhúng thẻ | 54 | 4.583 | 0 | 0,0009166 |
| VT05 nhúng câu | 54 | 2.259 | 0 | 0,0004518 |
| VT05 Flash-Lite | 54 | 5.622 | 783 | 0,0036441 |
| VT06 nhúng | 72 | 3.155 | 0 | 0,0006310 |
| Tổng | 234 | 15.619 | 783 | 0,0056435 |

234 mã yêu cầu khác nhau. Quy đổi theo token trước khi làm tròn từng lượt. Sổ dự toán làm tròn lên từng lần ghi 5.084 và 662 micro-USD, tổng 0,005746 USD. Không dùng phần chưa chi để phát thêm. Dấu niêm phong VT05 `a435a5fb52f0afeac20b097dd256786e17a8caf59d8eb4db6e3bca41c0b3bbd2`.

## VT06 · Truy hồi trên tập riêng

Manifest `bd1d759d819a2312a47104b8c88f22a76da5127c8c6527f16a9252782ee5506e`. Hai bối cảnh thực hành, mỗi bối cảnh có 7 thẻ đủ quyền. 16 câu gồm 10 câu cần một thẻ, 4 câu cần hai thẻ, 2 câu thiếu căn cứ. Luna và Astra khớp 16/16 bộ nguồn. Có một câu có thể hiểu rộng hơn điều kiện thẻ về tắt loa. Chỉ dùng để đánh giá tìm thẻ. Mỗi hàng dùng chung 14 câu dương. Ở Hit@K chỉ cần một thẻ đúng, ở đủ nguồn cần cả bộ.

| Bộ tìm | Hit@1 | Hit@3 | MRR | Đủ nguồn Top 5 | Đủ nguồn sau đóng gói | P95 tính hạng tại máy |
|---|---:|---:|---:|---:|---:|---:|
| R0 bộ chọn lab V2 | 10 | 10 | 0,7143 | 10 | 10 | Không đo |
| R1 V1 | 13 | 13 | 0,9429 | 14 | 14 | 5,30 ms |
| R2 BM25 | 13 | 14 | 0,9643 | 14 | 14 | 7,82 ms |
| R3 Dense | 14 | 14 | 1 | 14 | 14 | 12,86 ms |
| R4 Hybrid RRF | 14 | 14 | 1 | 14 | 14 | 15,73 ms |
| R5 phối điểm V1 | 14 | 14 | 1 | 14 | 14 | 18,93 ms |

Q1/K0. Các thẻ đã đóng gói đều đúng mã, cả hai câu ngoài phạm vi đều trả rỗng ở mỗi nhánh. P95 trên 16 lượt tính hạng và đóng gói, loại mạng và đọc vector. Thời gian chịu ảnh hưởng tác vụ đồng thời trên máy. R0 là ánh xạ qua bộ chọn thực hành `paired007.project`. Không có ánh xạ trực tiếp của 14 thẻ giả định vào kho 005 đang phục vụ. **Chưa đủ bằng chứng thay R0**. Bốn câu R0 bỏ qua có từ khớp bộ lọc `UNSAFE_FOCUS` sau bỏ dấu. Khi áp cùng bộ lọc cho R4, hai bên còn 10/14. Cần phân biệt câu hỏi đuôi, giả định và phủ định. Chỉ có hai cụm, không diễn giải khoảng bootstrap trùng hai đầu là bằng chứng thống kê.

Q0 và Q1 cùng đạt BM25 Hit@1 là 13/14. Với Dense và RRF, K0 và K2 đạt 14/14, K1 đạt 13/14. Cả ba kiểu đoạn giữ đủ 14/14 sau đóng gói. K0 dùng 14 vector tài liệu, 627 token. K1 dùng 28 vector, 1.047 token. K2 dùng 14 vector, 843 token. K0 là lựa chọn tiết kiệm nhất trên mẫu này. Chưa thay K2 của VT05.

Gemini Embedding 2 thực, 768 chiều, 72/72 biên nhận gồm 56 đoạn và 16 câu, 3.155 token, P95 yêu cầu 498,06 ms. Ước tính 0,000631 USD theo [giá văn bản chuẩn](https://aistudio.google.com/docs/pricing). Không có hóa đơn riêng từng lượt. Chỉ nhúng một lần rồi dùng chung vector cho các bộ tìm.

Precision theo thẻ đã đóng gói là 100% ở cả sáu nhánh. Recall theo ca có đủ bộ nguồn là 71,43% ở R0 và 100% ở R1–R5. R4 hơn R0 4/14 ca, cả hai cụm cùng chênh 2/7. Đây là so sánh trên ánh xạ lab, độ phủ ánh xạ trực tiếp sang kho phục vụ là 0/14 thẻ. Chưa kiểm đủ nhóm chỉ cần luật, cần hỏi rõ và ngoại lệ thực của kho. Không suy từ khớp mã sang chất lượng văn bản tự do.

## VT08 · Tải và sự cố tại máy

Windows, i5-11400H, 12 luồng, RAM 24 GiB, Python 3.12, PostgreSQL 15 tạm. Các cụm tách cổng và dữ liệu. M11 có thời gian chạy đồng thời với D07 và kiểm sự cố trên cùng máy. Không dùng kết quả để ước lượng năng lực máy triển khai hoặc quy nguyên nhân cho riêng một thành phần. VT05 chạy sau khi cả ba tiến trình kết thúc.

### M11

15/18 phép so đạt, **chưa qua**. Mỗi phép có 5 cặp làm nóng và 160 cặp đo đảo thứ tự. Dùng P95 hạng 152. 00/01 so V2 với Shadow, 10/11 so tắt và bật ghi nhận trên cùng Shadow. Chữ số cuối 1 là dùng lại kết nối.

| Cấu hình | Chênh P95 ba vòng chính (%) | Ba vòng bổ sung (%) | Đạt |
|---|---|---|---:|
| 00 | 3,750 · 0,421 · 3,659 | — | 3/3 |
| 01 | −12,676 · 4,471 · **14,636** | — | 2/3 |
| 10 | 6,887 · 0,214 · 3,853 | −5,086 · **10,093** · 4,763 | 5/6 |
| 11 | 7,341 · **10,308** · −5,503 | −14,094 · −1,110 · −6,246 | 5/6 |

Ở lần trượt 01, P95 tăng từ 28,669 lên 32,865 ms dù trung vị chênh từng cặp chỉ +0,094 ms. Với 11, P95 tăng từ 25,263 lên 27,867 ms và trung vị +1,270 ms. P95 lấy kết nối ở hai lần này chỉ thay đổi −0,024 và +0,050 ms. Cần đo phần sau lấy kết nối bằng đếm SQL riêng. Với 10, P95 tăng từ 200,899 lên 221,175 ms, P95 lấy kết nối tăng 140,743 lên 144,103 ms. Không cộng các phân vị thành phần. Cần lặp M11 khi máy rảnh và tách thời gian chờ DB, thực thi, ghi quan sát.

### D07

Bốn client HTTPS, dùng chung ứng dụng, hàng đợi và nhóm luồng worker. 21 ca A1–F4 trừ C4, E2, E4. Mỗi client làm nóng một vòng rồi đo 10 vòng. Từ upload tới chốt với P1 mẫu, RAG tắt. Kiểm đúng luật, thẻ khi có, trạng thái chốt và dữ kiện kỹ thuật. Một lần chạy chuẩn bị dừng sau 420 mẫu do xử lý sai kết quả chưa lấy được việc. Với SKIP LOCKED, một worker có thể giành việc trước. Đã sửa bộ đo chờ 25 ms rồi hỏi lại trong tối đa 15 giây, không tải lại tệp. Giữ lần dừng riêng, không gộp vào sáu vòng đầy đủ.

| Vòng | Worker | Hồ sơ/giây | P50 ms | P95 ms | P99 ms | Chờ P95 ms | Rút hàng P95 ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 3,485 | 952 | 1.400 | 1.885 | 159,47 | 642 |
| 2 | 4 | 2,928 | 1.161 | 1.955 | 2.507 | 0,70 | 982 |
| 3 | 4 | 3,529 | 1.010 | 1.442 | 1.644 | 0,58 | 647 |
| 4 | 2 | 4,077 | 833 | 1.143 | 1.544 | 85,89 | 395 |
| 5 | 2 | 3,377 | 992 | 1.398 | 1.612 | 164,87 | 633 |
| 6 | 4 | 3,035 | 1.180 | 1.698 | 2.052 | 0,72 | 821 |

Đối soát 6 × 840 = 5.040 mã hồ sơ khác nhau, không lỗi, đủ 60 chu kỳ đo. Chờ tính từ nhận HTTP 202 đến khi luồng worker khởi chạy. Rút hàng tính từ 202 cuối đến khi worker cuối xong trong mỗi nhóm bốn. Đây là thời gian theo nhóm, worker có thể nhận việc của client khác. Chưa đo đỉnh độ dài hàng DB. Bốn worker giảm thời gian chờ luồng nhưng không tăng thông lượng ổn định. Chưa có căn cứ tăng cấu hình mặc định.

### Phục hồi

Hai nhóm kiểm cục bộ lần lượt qua 19/19 và 16/16, có thể trùng phạm vi. Nhóm sau gồm dừng tiến trình giám sát worker trên Windows và thu hồi lease, kiểm thế hệ mới chỉ ghi một kết quả, mất kết nối DB ở readiness và admission, EXPLAIN mất tiến trình sau giữ hoặc giao lượt, sát hạn, sửa dữ kiện và thu hồi, hai tab, quay lui AUTO_MISS, PAUSE và thiếu biên nhận. Tất cả dùng dữ kiện thử. Chưa nghiệm thu thời gian đến khi UI thực sự hiển thị, P95 EXPLAIN thật, toàn bộ diễn tập vận hành và tải độc lập trên máy rảnh.

## Cách kiểm lại ngoại tuyến

Từ worktree có sổ cục bộ còn quyền, dùng Python theo `backend/uv.lock`. Các lệnh chỉ đọc các đầu ra đã khóa. Không khởi động trình gửi. Thời gian tính hạng lại thay đổi theo tải máy.

```powershell
python -B -m scripts.vee_wave2_stats bd1d759d819a2312a47104b8c88f22a76da5127c8c6527f16a9252782ee5506e
python -B -m scripts.vee_context.eval_v2.lighthouse review 371e45d1b64e4e67489837c68b0d205172aa537b7b96b575c063a81c29b68bfc
python -B -m scripts.vee_wave2_stats timing 371e45d1b64e4e67489837c68b0d205172aa537b7b96b575c063a81c29b68bfc
python -B -m scripts.vee_wave2_stats m11
python -B -m scripts.vee_wave2_stats d07 wave2b
```
