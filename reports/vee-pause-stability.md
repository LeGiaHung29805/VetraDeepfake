# Agent 008 · Độ ổn định P95 khi Vee trả PAUSE

24/12/2026 · [Bản đối chứng f53dbb2](https://github.com/LeGiaHung29805/VetraDeepfake/tree/f53dbb2) · [M01–M11 và các số đo ban đầu](vee-monitoring.md) · [Cách chạy lại](../specs/agent/008-vee-monitoring/quickstart.md#kiểm-độ-ổn-định-m11-sau-t023)

**Đạt 12/12 phép so trên localhost.** Với kết nối mới, mức tăng cao nhất qua ba vòng là 1,09% khi bật Shadow và 1,06% khi bật ghi quan sát. So sánh hai đợt chẩn đoán riêng cho thấy P95 phản hồi giảm từ 210,548 xuống 172,088 ms (18,27%). Kết quả này chỉ áp dụng cho PAUSE đầu với dữ kiện mẫu và tải tuần tự. Chưa chuyển mốc.

## Vì sao hai lượt đầu vượt 10%?

Hai lượt vượt đều dùng kết nối PostgreSQL mới. Đọc lại đúng phản hồi đứng thứ 152 trong 160 mẫu của từng nhánh. Cột cuối là thời gian phản hồi trừ tổng thời gian lấy kết nối **trên chính phản hồi đó**, gồm cả SQL, xử lý ứng dụng và chờ. Đơn vị là ms. Sai số cộng do làm tròn tối đa 0,001 ms.

| Nhánh | P95 phản hồi | Lấy kết nối | Còn lại |
|---|---:|---:|---:|
| 00 · V2 | 209,090 | 160,950 | 48,141 |
| 00 · Bật Shadow | 233,215 | 165,027 | 68,189 |
| 10 · Tắt ghi quan sát | 216,876 | 163,923 | 52,954 |
| 10 · Bật ghi quan sát | 240,464 | 152,749 | 87,716 |

- **Shadow tăng 11,54%**. Chênh 24,125 ms ở P95, trong đó lấy kết nối tăng 4,077 ms, phần còn lại tăng 20,048 ms. Trong 9 phản hồi chậm nhất mỗi nhánh, trung vị thời gian lấy kết nối tăng từ 174,281 lên 258,909 ms.
- **Ghi quan sát tăng 10,88%**. Chênh 23,588 ms ở P95. Lấy kết nối giảm 11,174 ms nhưng phần còn lại tăng 34,762 ms. Trong 9 phản hồi chậm nhất, trung vị phần còn lại tăng từ 58,115 lên 85,831 ms.

Hai mẫu ở cùng thứ hạng có thể thuộc hai cặp khác nhau. Trung vị chênh lệch trong từng cặp ban đầu chỉ là −0,034 và +1,336 ms. Khi lần lượt bỏ thử một cặp và tính lại P95 trên 159 cặp, cả 160 cách đều vẫn vượt trần ở cả hai cấu hình (00 từ +11,43% đến +12,09%, 10 từ +10,65% đến +20,56%). Không thể giải thích bằng một cặp bất thường. Chạy lại bản cũ cho +0,69% và −5,10%. Hai phép chẩn đoán trước sửa lần này cho +2,77% và −1,00%.

Kết luận có thể kiểm chứng là việc lấy kết nối mới làm tăng mạnh độ trễ và có lúc trùng với phần xử lý còn lại chậm. Dữ liệu gốc không tách SQL, đọc cấu hình và thời gian chờ của từng lượt cũ. Chưa thể quy hết chênh lệch cho một câu SQL, hệ điều hành, Shadow hay ghi trace. Các tác vụ ghi nền chạy sau mốc đo.

## Thay đổi và ranh giới

1. Trước đây middleware mở một kết nối để kiểm trạng thái phục hồi và sự hiện diện của bảng inference_results. Xác thực và xử lý phiên lại mở kết nối thứ hai. Nay bốn thao tác mở, đọc, gửi lệnh và rút EXPLAIN trên cả web và bearer dùng cùng một giao dịch cho các bước trên. Vẫn kiểm trực tiếp trước khi xác thực, chốt giao dịch trước khi trả phản hồi. Không lưu trạng thái READY. Các tuyến khác giữ kiểm tra ở middleware.
2. Trong một lệnh, dùng lại giá trị cấu hình đã đọc từ tệp theo khóa. Biến môi trường vẫn ưu tiên. Xóa khi lệnh kết thúc hoặc lỗi, trước khi giao việc nền. Không lưu kết quả phân quyền hoặc truyền kết nối cho tác vụ nền.
3. Trên các tuyến này, yêu cầu sai origin, thiếu khóa chống lặp hoặc JSON hỏng có thể bị từ chối trước khi vào giao dịch. Khi đồng thời gặp lỗi phục hồi, thứ tự trả mã lỗi có thể khác. Không có đường thực thi nghiệp vụ nếu kiểm tra phục hồi hoặc lược đồ thất bại.

## Phép đo chính

Windows, PostgreSQL cục bộ, ASGI TestClient, dữ kiện OTP mẫu, P1 đang chờ. Đo từ lúc vào ASGI đến phần thân phản hồi đầu tiên của POST mở phiên. Mỗi lượt phải trả PAUSE ngay, không hỏi, chưa tra thẻ hoặc gọi EXPLAIN. So nội dung hai nhánh sau khi bỏ mã hồ sơ, kiểm bản ghi Shadow và quan sát sau phản hồi. Không đo thời gian upload, thời gian mạng, quá trình ghi nền hoặc tải đồng thời.

Mỗi vòng dùng 5 cặp làm nóng rồi 160 cặp mới cho từng phép so, đảo nhánh chạy trước sau mỗi cặp. Thứ tự ba vòng là 00/11/10/01, 10/01/00/11 và 01/10/11/00. Tổng cộng 1.920 cặp, 3.840 phản hồi tính giờ. Giữ ngưỡng **tăng tối đa 10% cho từng lượt**. Tính P95 theo hạng làm tròn lên, sau đó tính tỷ lệ so với P95 đối chứng. Không thay lượt vượt bằng lần chạy lại.

- 00 và 01 so tắt với bật Shadow, giữ ghi quan sát bật.
- 10 và 11 so tắt với bật ghi quan sát, giữ Shadow bật.
- 00 và 10 mở kết nối mới bằng NullPool. 01 và 11 dùng pool có kiểm tra kết nối như máy chủ cục bộ.

| Cấu hình | Vòng | Đối chứng → bật, ms | Δ P95 | Trung vị Δ cặp, ms | Δ P95 khi bỏ thử từng cặp |
|---|---:|---:|---:|---:|---:|
| 00 | 1 | 170,018 → 171,696 | +0,99% | 0,658 | +0,63% đến +1,56% |
| 00 | 2 | 166,519 → 168,338 | +1,09% | 0,043 | +0,61% đến +1,80% |
| 00 | 3 | 171,400 → 170,567 | -0,49% | -0,345 | -0,69% đến -0,32% |
| 10 | 1 | 169,150 → 170,941 | +1,06% | -0,521 | +0,51% đến +1,11% |
| 10 | 2 | 171,068 → 169,769 | -0,76% | -0,074 | -1,54% đến +0,50% |
| 10 | 3 | 169,795 → 169,162 | -0,37% | -0,546 | -1,08% đến +0,15% |
| 01 | 1 | 13,562 → 14,703 | +8,41% | 0,152 | +7,91% đến +9,78% |
| 01 | 2 | 15,312 → 14,705 | -3,96% | -0,045 | -10,50% đến -2,43% |
| 01 | 3 | 14,228 → 13,951 | -1,95% | -0,004 | -4,06% đến -0,62% |
| 11 | 1 | 14,138 → 13,825 | -2,21% | 0,065 | -2,49% đến -1,68% |
| 11 | 2 | 13,919 → 13,168 | -5,40% | 0,037 | -5,77% đến -4,38% |
| 11 | 3 | 18,162 → 19,245 | +5,96% | 0,269 | +2,90% đến +9,19% |

Cột cuối chỉ kiểm độ nhạy với một cặp. Mỗi lần loại cả hai nhánh của cùng một cặp, tính lại hạng 152/159 và báo khoảng thấp nhất đến cao nhất. Tất cả 160 cặp đều được giữ khi xét đạt.

### Gộp 480 cặp theo từng cấu hình

Tính lại phân vị từ mẫu gốc của cùng cấu hình. Không dùng số gộp để xét đạt thay từng vòng.

| Cấu hình | P95 đối chứng → bật, ms | Δ P95 | P95 bật thấp nhất → cao nhất giữa ba vòng, ms |
|---|---:|---:|---:|
| 00 | 169,073 → 171,119 | +1,21% | 168,338 → 171,696 |
| 10 | 170,084 → 170,055 | -0,02% | 169,162 → 170,941 |
| 01 | 14,542 → 14,459 | -0,57% | 13,951 → 14,705 |
| 11 | 14,523 → 14,796 | +1,88% | 13,168 → 19,245 |

### Đánh giá độ ổn định

- **Kết nối mới** có P95 khi bật từ 168,338 đến 171,696 ms. Mức tăng cao nhất trong sáu lượt là 1,09%. Trong phép thử bỏ lần lượt từng cặp, mức tăng cao nhất là 1,80%.
- **Tái sử dụng kết nối** cho P95 thấp hơn nhưng tỷ lệ thay đổi dao động nhiều hơn. Lượt 01 vòng 1 gần trần nhất, tăng 1,141 ms trên 13,562 ms (+8,41%). Lượt 11 vòng 3 tăng ở cả hai nhánh so với vòng 2. P95 lấy kết nối vẫn dưới 0,8 ms nhưng P95 phần còn lại khi bật lên 18,898 ms. Cần theo dõi cả số ms và tỷ lệ.
- Trong cả sáu lượt dùng pool, giá trị lớn nhất của đối chứng rơi vào cặp đo thứ 3 (71,530–89,426 ms). Giữ nguyên các mẫu đó. Chưa có phép đo hệ thống để xác định nguyên nhân. Kết luận đạt 10% không đổi khi thử bỏ từng cặp.

## Đối chiếu trước và sau tối ưu

Hai đợt chẩn đoán độc lập, mỗi đợt 640 phản hồi gồm 00 và 10, mỗi nhánh 160 mẫu. Cùng cơ chế đánh dấu thời gian lấy kết nối, đếm lần đọc tệp cấu hình và thực thi SQL trước phản hồi. Có thêm chi phí đo nên tách riêng khỏi ba vòng chính. Các phân vị trong bảng được tính độc lập, không cộng theo cột.

| Chỉ số | Trước | Sau |
|---|---:|---:|
| Lần lấy kết nối mỗi phản hồi | 2 | 1 |
| Lần đọc tệp mỗi phản hồi | 7 | 1 |
| Số câu SQL mỗi phản hồi | 14 | 14 |
| Phản hồi · P50 / P95, ms | 97,048 / 210,548 | 64,939 / 172,088 |
| Tổng thời gian lấy kết nối · P50 / P95, ms | 49,421 / 161,401 | 24,782 / 133,413 |
| Đọc tệp cấu hình · P50 / P95, ms | 6,213 / 7,844 | 0,973 / 1,425 |
| SQL · P50 / P95, ms | 30,264 / 37,793 | 29,423 / 42,547 |
| Ngoài lấy kết nối · P50 / P95, ms | 45,369 / 56,368 | 38,508 / 55,061 |
| Phản hồi trên 180 ms | 173/640 | 10/640 |
| Trong số đó có ít nhất một lần lấy kết nối từ 100 ms | 172/173 | 10/10 |

Mốc 180 ms và 100 ms chỉ để phân tích, không phải tiêu chí nghiệm thu. Trước sửa, nhóm trên 180 ms có trung vị lấy kết nối 156,151 ms, so với 47,914 ms của nhóm còn lại. Trung vị SQL tương ứng 29,929 và 30,347 ms. Cả lần lấy kết nối thứ nhất và thứ hai đều từng mất ít nhất 100 ms (93 và 90 lượt). Sau sửa, P95 phản hồi trong đợt chẩn đoán giảm 38,460 ms. Đây là mức giảm quan sát giữa hai đợt trên cùng máy. Hai tối ưu được triển khai cùng nhau nên chưa tách riêng tác động nhân quả của từng thay đổi.

Tỷ lệ P95 của hai nhánh trong phép chẩn đoán sau sửa lần lượt là −1,14% (00) và +3,46% (10). P95 SQL tăng từ 37,793 lên 42,547 ms dù số câu không đổi. Không có bằng chứng SQL chạy nhanh hơn.

## Kiểm tra hồi quy

- Đạt 79/79 ca trên localhost, gồm 3 ca trình duyệt HTTPS. Kiểm phiên Vee, PAUSE, Shadow, quan sát, EXPLAIN, hợp đồng, xác thực và phục hồi. Hai phương thức truy cập đều bị chặn khi trạng thái phục hồi bị khóa hoặc thiếu bảng. Lỗi commit không được trả thành công hay giao Shadow. Giá trị đọc tệp được dọn trước việc nền và sau khi phát sinh lỗi.

- Đối chiếu lại công thức chênh lệch trên các tệp mẫu ban đầu, lần chạy lại, trước và sau sửa cùng ba vòng chính. Dùng số micro giây nguyên từ P95 đã làm tròn đến 0,001 ms để tránh lỗi số thực tại đúng 10%. Không thay đổi kết quả nào. Ba kiểm thử độc lập bao gồm mốc đúng 10%, vượt một micro giây, thiếu mẫu, sai thứ tự và đuôi chậm.
- Bộ chạy lưu kết quả cho cả bốn phép so mỗi vòng, báo lỗi nếu có lượt vượt và từ chối ghi đè tên đợt cũ. Kết quả cục bộ nằm trong `artifacts/vee-risk/stable`, `stable-1` đến `stable-3`, `before-1`, `after-1`. Không công khai bản ghi từng yêu cầu.
- Biểu đồ cục bộ được kiểm trên Chromium ở 360, 768 và 1.440 px, cả bốn cấu hình, ba vòng, 320 điểm mỗi lượt và bàn phím chọn cặp. Ruff đạt trên chín tệp Python, kiểm đủ 42 tệp gốc.
