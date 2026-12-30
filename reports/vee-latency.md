# Vee V2 · Kiểm độ trễ Gemini và PAUSE

**29/12/2026 · localhost Windows · DEV_ONLY** · [Tiêu chí và phần còn thiếu](../specs/agent/001-agent-orchestration/context-v2/latency.md) · [Đợt trước](vee-grounding.md)

**Đã đạt mục tiêu 3 giây cho hai bài thử sinh có giới hạn.** Sau khi chọn cấu hình, cả 60 lượt có sẵn nguồn và 24 lượt thiếu thẻ đều trả đủ câu có căn cứ trước hạn. Chưa có phép đo độc lập về ích lợi so với V2 hay P95 từ đầu đến cuối trên thiết bị. Giữ cổng sinh thật trong phiên đóng. P1, Rule, PAUSE, xác nhận tay và quyết định chốt giữ nguyên.

**M11 đạt 18/18 ở bản B.** P95 khi bật ghi nhận tăng nhiều nhất +0,277% ở 10 và +1,102% ở 11. Ngưỡng từng phép là +10%. Bảng bên dưới giữ cả lượt trượt của bản A và hai lần trượt lịch sử. [Xem các phép đo](#m11--pause).

## Sinh thật tại ranh giới G4

Thử trên cùng tám ca G4a mới, gồm ba ca hai nguồn. Đổi thứ tự ba phương án theo ca. Cùng điều kiện, câu hỏi, cách diễn đạt được phép và bộ kiểm. Mỗi phương án gửi một yêu cầu khác nhau cho mỗi ca. Đồng hồ bắt đầu khi đã có căn cứ, trước ghi giữ chỗ. Đo qua mạng tới khi kiểm xong và nhận câu trên HTTP 127.0.0.1. P95 theo hạng làm tròn lên. Với tám mẫu đó là lần chậm nhất.

| G4a thăm dò | Đúng và kịp | P50 / P95 tới máy (ms) | Token vào / ra | Dùng lại kết nối |
|---|---:|---:|---:|---:|
| 3.6 Flash đối chứng | 7/8 | 1.297 / 1.734 | 1.330 / 484 | 0/8 |
| 3.6 Flash gọn | 8/8 | 1.328 / 2.032 | 879 / 552 | 3/8 |
| 3.5 Flash-Lite gọn | 8/8 | 687 / 843 | 879 / 425 | 6/8 |

- Yêu cầu thứ 6, đối chứng `p02`, trả sau 1.219 ms nhưng trượt `INVALID_GROUNDING`, chỉ giao tín hiệu giữ V2. Không có câu sai trong kết quả nhận. Sổ không lưu nội dung thô, không suy đoán vế nào sai. Thời gian của lần này có trong phân bố thời gian xử lý, lượt đó tính trượt chất lượng.
- [Bản gọn](../scripts/vee_context/latency/runtime.py) giữ điều kiện chung một lần, số câu tối đa theo số nguồn, giữ toàn bộ lựa chọn và mã trích dẫn, giới hạn 192 token ra cho G4a. Tái sử dụng kết nối khi còn mở, không thử lại. Đầu vào giảm 33,9%. Riêng Flash 3.6 có P95 tăng 17,2%. Cải thiện quan sát được thuộc về tổ hợp Flash-Lite, nội dung gọn và kết nối trong cửa sổ này. Chưa tách được tác động riêng của model, mạng và hàng đợi Google.
- Tiêu chí khóa trước ưu tiên đúng kịp, rồi hợp lệ, P95, cuối cùng là giá. Chọn Flash-Lite. P95 thăm dò thấp hơn đối chứng **51,4%**. Không so phần trăm với 0/8 G4a và 0/4 G4b kịp hạn trong lịch sử vì khác mẫu, thời điểm, trạng thái dịch vụ và điều kiện tài khoản. Không gửi lại để tìm nguyên nhân lịch sử.

### Xác nhận trên câu mới

| Nhánh | Vòng | Đúng và kịp | P50 tới máy (ms) | P95 mạng (ms) | P95 kiểm xong (ms) | P95 tới máy (ms) | Token vào / ra |
|---|---:|---:|---:|---:|---:|---:|---:|
| G4a | 1 | 20/20 | 672 | 844 | 844 | 844 | 2.172 / 1.085 |
| G4a | 2 | 20/20 | 641 | 906 | 922 | 922 | 2.192 / 1.068 |
| G4a | 3 | 20/20 | 656 | 797 | 797 | 797 | 2.172 / 974 |
| G4b | 1 | 8/8 | 711,1 | 807,5 | 813,2 | 813,7 | 790 / 835 |
| G4b | 2 | 8/8 | 703,6 | 760,6 | 766,4 | 766,8 | 786 / 832 |
| G4b | 3 | 8/8 | 657,4 | 711,0 | 715,6 | 716,0 | 798 / 789 |

**G4a** dùng [20 chủ đề](../scripts/vee_context/latency/cases.py) riêng, ba cách hỏi mỗi chủ đề, trộn theo seed 29122026 + số vòng. 20/20 chủ đề qua cả ba cách hỏi, gồm 18/18 lượt có hai nguồn. P95 gộp 906 ms, chậm nhất 1.109 ms. Có 59/60 lần dùng lại kết nối. Nội dung là màn hình bài tập hư cấu, nguồn đã chọn. Phép này không đo embedding, xếp hạng hay hỏi nối tiếp trong hội thoại mở.

**G4b** dùng [24 bộ dữ kiện](../scripts/vee_context/latency/miss.py) khác nhau sau MISS giả định, gồm thanh toán, cài ứng dụng, chia sẻ màn hình và khôi phục tài khoản. Mỗi vòng có bốn ca hai ý và bốn ca ba ý. Một quan sát và một hoặc hai xác nhận, tối đa 256 token đầu ra. Kiểm kết quả Gemini thật bằng [FLEX_V1](../backend/app/vee/flex.py) và đối chiếu cách diễn đạt được phép. P95 gộp tới máy 785,1 ms, chậm nhất 813,7 ms, dùng lại kết nối 23/24 lượt. Không suy rộng sang quyết định AUTO_MISS hay chất lượng sinh tự do.

Ở cả hai nhánh, Gemini phải trả nguyên câu và mã. Kiểm đủ ý, đúng nguồn, tín hiệu và quyền khi nhận. Không tính mã chọn câu, token đầu, câu dự phòng hoặc phản hồi muộn là đạt. Kiểm thêm mã băm của tổ hợp câu và mã nguồn bằng cách liệt kê các phương án hợp lệ. 107/107 câu trả lời được nhận khớp chính xác. G4a dùng đồng hồ đơn điệu trên Windows có bước khoảng 15–16 ms. G4b dùng bộ đếm hiệu năng độ phân giải cao. Các mẫu cùng máy, cùng cửa sổ thời gian có tương quan.

### Sổ chi phí

108 yêu cầu sinh có 108 dấu yêu cầu riêng, 11.998 token vào, 7.044 token ra, đủ thông tin sử dụng 108/108. Đối chiếu 202 dấu yêu cầu cũ và 2.364 mục lịch sử tại máy trước khi gửi G4a. G4b còn loại các lượt G4a vừa xong và bốn tổ hợp dữ kiện cũ. Không gửi dữ liệu hồ sơ, tệp, lịch sử, khóa hay nhãn trong nội dung. Ba lần đọc siêu dữ liệu mô hình trong bộ chạy nằm ngoài thời gian sinh.

Đơn giá chuẩn trên một triệu token vào / ra ngày thử. [Flash 3.6](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash#pricing) là 0,75 / 3,75 USD cho 2.209 / 1.036 token. [Flash-Lite 3.5](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite#pricing) là 0,30 / 2,50 USD cho 9.789 / 6.008 token. Tổng quy đổi **0,02349845 USD**, làm tròn lên từng biên nhận là 0,023548 USD. Tổng giữ chỗ 0,138139 USD, trần 0,50 USD. Chưa đối chiếu hóa đơn hay số dư.

## M11 · PAUSE

Hai lần vượt trước đó nằm ở hai dạng kết nối khi bật ghi nhận trong khi Shadow đang bật. Đối chiếu từng phản hồi ở hạng 152/160, tránh cộng hai P95 của các thành phần khác nhau.

| Cấu hình cũ | P95 tắt → bật (ms) | Chênh | Lấy kết nối ở đúng phản hồi (ms) | Phần còn lại (ms) |
|---|---:|---:|---:|---:|
| 10 · kết nối mới, vòng chính 3 | 130,491 → 171,645 | +31,538% | 55,4745 → 135,2639 | 75,017 → 36,381 |
| 11 · pool, vòng bổ sung 2 | 14,586 → 16,147 | +10,702% | 0,4673 → 0,8935 | 14,119 → 15,253 |

Ở 10, số lần lấy kết nối từ 100 ms tăng từ 8 lên 18, vượt điểm cắt 8 mẫu cuối. Trung vị chênh ngoài kết nối theo cặp chỉ +0,1055 ms. Ở 11, phần ngoài kết nối tăng 1,134 ms tại hạng 152, trong khi trung vị chênh toàn phản hồi theo cặp là −0,034 ms. Dấu hiệu tập trung ở đuôi. Chưa có bằng chứng về một chi phí cố định do ghi trace hay một nguyên nhân cụ thể ở hệ điều hành.

[Thay đổi 001](../backend/app/vee/service.py) dùng lại kết quả chiếu bằng chứng OTP đúng giao dịch mở phiên đã khóa. Lệnh sau phải đọc mới, không lưu nội dung chiếu thành lời khai. [Kiểm giao thức](../backend/app/vee/protocol.py) gộp kiểm schema với xung đột phiên cũ. [008](../backend/app/monitoring/vee_steps.py) dùng trực tiếp kết quả luật thắng để ghi PAUSE, tránh quét lại sự kiện. Không đổi pool, hạn, ngưỡng hoặc đường phản hồi. Hai ca [kiểm sớm](../backend/tests/test_vee_early_pause.py) tái hiện đọc hai lần trước sửa.

### Bản A · giảm truy vấn, mã `3c5c1bb`

Mỗi hàng dùng 5 cặp làm nóng rồi 160 cặp đo, luân phiên thứ tự bật và tắt. Mở phiên qua TestClient ASGI, PostgreSQL cục bộ, từ trước khi xử lý yêu cầu đến khi gửi xong thân phản hồi PAUSE đầu tiên. 00/01 so Shadow khi bật ghi nhận. 10/11 so ghi nhận khi Shadow đang bật. 00/10 dùng kết nối mới, 01/11 dùng pool. Ba vòng chính theo [bộ chạy M11](../scripts/vee_pause_stability.py). Ba vòng bổ sung lặp đúng thứ tự 11 rồi 10, 10 rồi 11, 11 rồi 10 của đợt trước. Dùng 2.880 cặp, tổng 5.760 phản hồi sau làm nóng. Không dùng dòng có gắn bộ đếm SQL để xét ngưỡng.

| Mã | Vòng | P95 tắt (ms) | P95 bật (ms) | Thay đổi | Trung vị chênh theo cặp (ms) | Đạt ≤ 10% |
|---|---|---:|---:|---:|---:|---|
| 00 | Chính 1 | 160,421 | 167,335 | +4,310% | −0,1189 | Có |
| 00 | Chính 2 | 160,053 | 164,861 | +3,004% | −0,0860 | Có |
| 00 | Chính 3 | 165,124 | 155,224 | −5,995% | +0,0040 | Có |
| 01 | Chính 1 | 12,700 | 12,211 | −3,850% | −0,1070 | Có |
| 01 | Chính 2 | 13,278 | 12,355 | −6,951% | −0,0731 | Có |
| 01 | Chính 3 | 19,876 | 18,056 | −9,157% | −0,1398 | Có |
| 10 | Chính 1 | 160,766 | 160,303 | −0,288% | +0,2422 | Có |
| 10 | Chính 2 | 164,160 | 166,798 | +1,607% | −1,1677 | Có |
| 10 | Chính 3 | 171,095 | 171,127 | +0,019% | +0,2405 | Có |
| 10 | Bổ sung 1 | 169,818 | 165,895 | −2,310% | +0,1718 | Có |
| 10 | Bổ sung 2 | 164,189 | 166,073 | +1,147% | +0,5699 | Có |
| 10 | Bổ sung 3 | 160,528 | 161,985 | +0,908% | −0,3617 | Có |
| 11 | Chính 1 | 11,489 | 12,617 | +9,818% | +0,0451 | Có |
| 11 | Chính 2 | 13,121 | 12,232 | −6,775% | −0,1090 | Có |
| 11 | Chính 3 | 13,770 | 13,261 | −3,696% | −0,0317 | Có |
| 11 | Bổ sung 1 | 12,469 | 12,865 | +3,176% | +0,1170 | Có |
| 11 | Bổ sung 2 | 12,171 | 13,568 | +11,478% | +0,1099 | **Không** |
| 11 | Bổ sung 3 | 11,733 | 11,335 | −3,392% | −0,0781 | Có |

**Vòng chính 12/12, bổ sung 5/6. Tổng 17/18, đợt trước 16/18.**

| Mã | Số lần đạt trước → sau | Trung vị P95 bật trước → sau (ms) | Chênh P95 cao nhất trước → sau |
|---|---:|---:|---:|
| 10 | 5/6 → 6/6 | 175,356 → 165,984 | +31,538% → +1,607% |
| 11 | 5/6 → 5/6 | 16,279 → 12,741 | +10,702% → +11,478% |

Vòng đầu 11 còn dư 0,0209 ms dưới ngưỡng, có 8/160 lần bật vượt ngưỡng tính theo P95 tắt. Dịch sang hạng 153 cho chênh +10,023%. Đây là kiểm độ nhạy, vẫn chấm theo hạng 152. Cần theo dõi qua nhiều khung tải khác nhau. Các vòng chính có trùng một phần với lệnh cục bộ, thu thập danh sách kiểm thử và phép thử Gemini. Không chạy hai phép dùng PostgreSQL đồng thời. Ở ba vòng bổ sung không còn gọi Gemini. Hai đợt đo khác thời điểm. Không quy toàn bộ thay đổi tuyệt đối cho bản sửa.

Cấu hình 11, bổ sung 2 có **9** lần bật so với **2** lần tắt vượt 13,3881 ms, ngưỡng của cặp phân bố này. Trong 9 lần bật có 4 ở vị trí đầu, 5 ở vị trí sau. Có 6 lần trong 64 cặp đầu. Lấy kết nối tại hạng 152 giảm 0,3374 → 0,3160 ms. Phần còn lại tăng 11,8334 → 13,2522 ms. P95 trượt 0,1799 ms dù trung vị chênh chỉ +0,1099 ms. Giữ nguyên lượt trượt. Đo riêng có gắn bộ đếm không tái hiện được độ trễ này. P95 của phần thu thập trước phản hồi khi bật ghi nhận trên pool chỉ 0,0582 ms, gồm 0,0391 ms cho phần bao quanh lệnh. Không quy toàn bộ chênh lệch cho trace.

Hai phép đo riêng của bản A có tổng cộng 640 phản hồi sau làm nóng. Mỗi phản hồi cần 12 câu SQL và một lần đọc cấu hình, so với 14 câu SQL và một lần đọc ở phép chẩn đoán pool cũ. Ghi trace sau thân phản hồi 160 lần và chạy Shadow 320 lần ở mỗi cấu hình. P95 riêng của SQL ở 11 là 4,404 → 4,314 ms. Ở 10 là 38,295 → 39,021 ms. Đây là số đo ở lượt chẩn đoán, không xác định được câu SQL nào gây lần vượt.

[Thay đổi tiếp theo](../backend/app/monitoring/vee_steps.py) giữ mốc thời gian lúc chuẩn bị gửi. Sau khi bộ gửi ASGI nhận thành công phần cuối của phản hồi 2xx, mới tạo sự kiện PAUSE_SENT và đăng ký ghi. Tạo mã lô trong tác vụ nền, trong cùng ranh giới xử lý lỗi với thao tác ghi. Năm [ca kiểm thứ tự](../backend/tests/test_vee_pause_delivery.py) gồm có và không có Shadow, lỗi gửi, HTTP 503 và lỗi cấp mã. Cả năm phát hiện việc cấp mã sớm hoặc lỗi lan sang xử lý yêu cầu trước khi sửa.

### Bản B · đăng ký trace sau khi gửi

Giữ cách đo, số mẫu và điều kiện đạt như bản A. Bảng so sánh cuối phần dùng bản A làm mốc.

| Mã | Vòng | P95 tắt (ms) | P95 bật (ms) | Thay đổi | Trung vị chênh theo cặp (ms) | Đạt ≤ 10% |
|---|---|---:|---:|---:|---:|---|
| 00 | Chính 1 | 160,427 | 163,563 | +1,955% | −0,0332 | Có |
| 00 | Chính 2 | 159,523 | 162,012 | +1,560% | +0,2337 | Có |
| 00 | Chính 3 | 160,281 | 163,913 | +2,266% | −0,1164 | Có |
| 01 | Chính 1 | 12,239 | 12,084 | −1,266% | −0,0019 | Có |
| 01 | Chính 2 | 11,546 | 11,823 | +2,399% | −0,0319 | Có |
| 01 | Chính 3 | 11,459 | 11,929 | +4,102% | −0,0103 | Có |
| 10 | Chính 1 | 160,159 | 160,602 | +0,277% | +0,1820 | Có |
| 10 | Chính 2 | 161,240 | 159,974 | −0,785% | −0,2106 | Có |
| 10 | Chính 3 | 161,004 | 160,769 | −0,146% | −0,3442 | Có |
| 10 | Bổ sung 1 | 162,900 | 161,250 | −1,013% | −0,3469 | Có |
| 10 | Bổ sung 2 | 164,138 | 163,904 | −0,143% | +0,5522 | Có |
| 10 | Bổ sung 3 | 162,144 | 157,681 | −2,752% | −0,0107 | Có |
| 11 | Chính 1 | 11,614 | 11,693 | +0,680% | +0,0458 | Có |
| 11 | Chính 2 | 11,572 | 11,678 | +0,916% | −0,0244 | Có |
| 11 | Chính 3 | 11,737 | 11,768 | +0,264% | −0,0767 | Có |
| 11 | Bổ sung 1 | 11,891 | 12,022 | +1,102% | +0,1059 | Có |
| 11 | Bổ sung 2 | 11,527 | 11,307 | −1,909% | −0,0602 | Có |
| 11 | Bổ sung 3 | 12,093 | 12,211 | +0,976% | +0,1723 | Có |

**Vòng chính 12/12, bổ sung 6/6. Tổng 18/18, đợt trước 17/18.**

| Mã | Số lần đạt trước → sau | Trung vị P95 bật trước → sau (ms) | Chênh P95 cao nhất trước → sau |
|---|---:|---:|---:|
| 10 | 6/6 → 6/6 | 165,984 → 160,686 | +1,607% → +0,277% |
| 11 | 5/6 → 6/6 | 12,741 → 11,730 | +11,478% → +1,102% |


Bản B dùng riêng PostgreSQL tại máy, không chạy thử Gemini hoặc bộ kiểm khác đồng thời. Cả sáu phép đo mỗi cấu hình 10 và 11 đều đạt. Mức tăng lớn nhất xét cả bốn cấu hình là 4,102% ở 01. Kết nối mới vẫn có chi phí tuyệt đối cao. Hai bản chạy khác khung giờ và tải nền. Không diễn giải chênh lệch A/B như một ước lượng nhân quả.

Ở phép đo chẩn đoán riêng trên pool, khi bật ghi nhận, P95 phần bao quanh lệnh giảm từ 0,0391 xuống 0,0205 ms. Tổng của phần bao, thu luật và hướng dẫn trên từng phản hồi có P95 từ 0,0582 xuống 0,0401 ms, giảm 31,1%. Không gồm bước gửi ASGI hay công việc ghi sau phản hồi. Trên 320 phản hồi được chấm riêng, mỗi lần có 12 câu SQL và một lần đọc cấu hình trước khi trả. Không phát hiện lần ghi trace hoặc chạy Shadow sớm. Chưa thử tải đồng thời hay thiết bị thật.


Bản B hoàn thành vào 02:10 ngày 29/12/2026 (UTC+7), mã `72560b0`. Ba vòng chính và ba vòng bổ sung đã được ấn định trước khi chạy. Không thay lượt trượt của bản A. Ngoài các phép tính giờ, đã chạy lại nguyên hai kịch bản Chromium của Vee V2 trên localhost sau M11, gồm TEST_R8 và kho đã duyệt trong môi trường thử. Cả hai qua trong 119,68 giây, gồm đăng xuất hai tab, không sửa thời hạn.

## Cách đối chiếu không gọi AI

- [Bản thăm dò G4a](https://github.com/LeGiaHung29805/VetraDeepfake/commit/81ca11c10761b4f4b712273d906e506cafbd51eb) và [bản G4b](https://github.com/LeGiaHung29805/VetraDeepfake/commit/99fc72ba6dcf4fc0df291d061f387376a95c1e24) ghi mã đã đo. Đọc sổ gốc tại máy bằng `python -B -m scripts.vee_context.latency report` và `python -B -m scripts.vee_context.latency miss-report`. Hai lệnh chỉ đọc, không nhận khóa. Máy khác không có biên nhận gốc không thể xác thực hai đợt này. Không cấp lại ngân sách từ manifest cũ.
- Dữ liệu bàn giao tại máy trong `artifacts/vee-latency`. Với `gemini.csv`, tách `step`, `phase`, `arm` và `round`, đếm `on_time` trên toàn bộ dòng từng nhóm, sắp `loopback_ms` rồi lấy hạng làm tròn lên của 95% số mẫu. Giữ lỗi trong mẫu số. Đối chiếu `ready_ms`, `network_ms`, `valid`, `reason` và `reuse` riêng. Giá dùng token thực có báo cáo. Tệp không chứa câu gốc, khóa API hoặc định danh cá nhân.
- Với `m11.csv`, tách `build`, `block`, `round`, `test` và `pool`. So hai giá trị P95 phản hồi làm tròn tới micro giây trên từng dòng. Giữ riêng kết nối tại chính phản hồi hạng 152 và P95 lấy kết nối. Đối chiếu mẫu gốc từng cấu hình bằng `observations_sha256` và [hàm summarize](../scripts/vee_pause_stability.py). Muốn đo *một đợt M11 mới* dùng [hướng dẫn 008](../specs/agent/008-vee-monitoring/quickstart.md#kiểm-độ-ổn-định-m11-sau-t023), không mở lại lượt sinh.
- Kiểm tại máy có 422 ca qua, gồm 51 ca mới về độ trễ, căn cứ và giao PAUSE. Kiểm tĩnh qua 42 tệp gốc, 46 cặp schema và 1.471 dòng. Phép thử bằng dữ kiện cố định độc lập với kết quả Gemini thật.
- [CI bản A](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52357011871) có 1/10 ca trình duyệt trượt khi tab hồ sơ chờ nhận đăng xuất ở dòng 532 của `vee-v2.mjs`. [CI bản B](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52360823661) tại `72560b0` qua G1 và 1.367 ca, gồm 52 G2, 1.305 G3, 10 G4. Không đổi kịch bản hoặc thời hạn. Lần trượt cũ chưa xác định được nguyên nhân. Cần người khác kiểm diff theo D10.

| Bằng chứng | SHA-256 |
|---|---|
| LT2 kế hoạch / biên nhận | `62bf0eb740c41e4d578dd3079ead4a16c820ee71584321bc76cfeb707ce4124e` / `9197f65d9a36bf30e22d6fe49f788914633f95ac1c076cdf4b9a0c752d783ce1` |
| LT2b kế hoạch / biên nhận | `e6149d43e9577a0debd4216be4edf975e6edfbd27d5b2552f6336c60b2c1c6aa` / `e6a8f1d475b5863be29183d17757b65b32862de519cad092eee4fafd5bd26bd1` |
| Gemini 108 dòng | `46e6ff0acf2c6c38298a02d2fd7f0a0c2b07bafe4d668446b1c7839d3d703e35` |
| Bộ mã M11 A | `20b70a35561a89d1e8e6abe75a1193bb492885744128c6b87116adf56f549962` |
| Bộ mã M11 B | `a2c0436a55b4ca5017471b2f2c19732220e798ac47d0ef1e2560ea69f4de815e` |
| M11 36 dòng | `efab1a7d532aad54d19ea4892ef5fd156611c5b701b57c8edf4d93ebb206c897` |
| ZIP bằng chứng CI bản B | `f828d55bac46505910d9fbddbc6be65231d2e95a82dcae092ddf676040bef72e` |

**Giới hạn.** Chưa mở Gemini trong hồ sơ. C4 mới kiểm ở tầng hợp đồng. 007 cần kho đã thẩm định và tập kín hai người chấm. Cần đo ích lợi của câu trả và độ trễ toàn luồng với thiết bị thật trước khi xem xét thay đổi V2. Không có thay đổi triển khai, ML/DL hay ASR/OCR.
