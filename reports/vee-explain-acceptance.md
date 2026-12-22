# Nghiệm thu EXPLAIN local · EX-01 đến EX-14

**Mốc kiểm** · develop `c88ce06`, bản thử EXPLAIN_PAY_V1 và KB TEST_R8, PostgreSQL m17 với schema riêng. Không kết nối nhà cung cấp. Báo cáo đo kỹ thuật trên fixture, không đo chất lượng trên tập độc lập. [Ma trận đã duyệt](../specs/agent/review-explain.md#ca-nghiệm-thu).

## Kết quả theo nhóm

| Nhóm | Kết quả quan sát | Mức bằng chứng |
|---|---|---|
| EX-01 · Thành công | Lượt chốt trả V2 và PENDING. Sau đó trả đúng hai câu, giữ R06 và P1 79%. Một chỗ đặt, một lần giao giả lập, một kết quả dùng. | API/PostgreSQL và Chromium. |
| EX-02 · MATCH | Q15 chọn K35, Q11 chuyển K39. Chốt vẫn dùng thẻ và nguồn. 0 lượt EXPLAIN. | API/PostgreSQL, kết hợp bộ kiểm TEST_R8 trước đó cho link. |
| EX-03 · Thiếu hướng dẫn hoặc kho lỗi | HINT, ERROR, QUARANTINE, REVOKED, UNAVAILABLE và MISS thiếu dữ kiện đều giữ V2 và 0 lượt sau chốt. Pilot không phát HINT như một câu thật khi đã chốt. | API với kết quả lookup được tiêm riêng. MISS thiếu dữ kiện đi qua câu trả lời Q10. Việc HINT đề nghị câu trước chốt thuộc điều phối chung. |
| EX-04 · Luồng bị chặn | PAUSE, INSUFFICIENT, NO_MATCH, xung đột, còn câu Q10 và STOP đều 0 lượt. | API, tiêm dữ kiện có cấu trúc cho ca chính sách. MFI-01, SKIP cấp luồng và đề xuất chưa xác nhận được kiểm ở hợp đồng. Các luồng này chưa được bật riêng trong pilot. |
| EX-05 · Chốt không opt-in hoặc tắt cờ | Không đặt chỗ ở lần chốt đầu. Mở lại và chốt với lựa chọn giải thích không cấp lại cơ hội. Ngân sách một lượt hồ sơ còn được kiểm ở EX-06 và EX-12. | API/PostgreSQL. Trần chi phí nhà cung cấp chỉ có trong hợp đồng vì pilot không gọi mạng và có chi phí bên ngoài bằng 0. |
| EX-06 · Hai tab và phiên đăng nhập khác | Một tab chốt, tab sau nhận xung đột phiên bản. Đăng nhập ở thiết bị khác đọc cùng kết quả có quyền. Replay giữ mốc giao cũ. | API/PostgreSQL. |
| EX-07 · Timeout và kết quả đến trễ | Timeout thật của adapter giả lập giữ V2. Kết quả hợp lệ đến đúng hạn giới hạn hoặc sau hạn đều bị bỏ. | API và Chromium, tiêm clock tại biên hạn để kiểm đúng dấu so sánh. |
| EX-08 · Tiến trình bỏ dở | Mất tiến trình trước giao giữ 1/0/0. Mất sau khi đã lấy quyền giao giữ tối đa 1/1/0. Cả hai đóng lượt và không gửi lại, xác định đã giao qua dấu thời gian. | Ghi trạng thái PostgreSQL thật và bỏ qua tiến trình đã xếp. Tình huống mất tiến trình mô phỏng thay vì dừng dịch vụ của người dùng. |
| EX-09 · Sai ý | Bác câu gán danh tính, câu nhầm yêu cầu thành đã thanh toán và đầu ra bỏ mệnh đề thiết yếu. V2 vẫn đúng. | Tiêm đầu ra bộ sinh qua adapter, kiểm đường API thật. |
| EX-10 · Sai định dạng hoặc vượt phạm vi | Bác dữ liệu hỏng, bí danh lạ, URL, thêm/sửa hành động, lặp ý và thêm lời khuyên. 0 câu sai được gắn. | Tiêm đầu ra bộ sinh và kiểm JSON đóng. |
| EX-11 · Thu hồi trước, trong và sau giao | Nguồn bị thu hồi trước giao giữ 1/0/0, trong giao và sau khi đã hiển thị giữ 1/1/0. Gỡ câu bổ sung, giữ V2 còn quyền. | PostgreSQL và API, thêm ca chủ hồ sơ thu hồi rồi tải lại trên Chromium. |
| EX-12 · Sửa khi đang chờ | Mở sửa, rút Q10 hoặc tiêm căn cứ mới có PAUSE làm kết quả cũ hết hiệu lực. Chốt lại không giữ lại lời cũ hoặc tăng số lượt. | Giao dịch API với bộ sinh tạm giữ, và tiêm dữ kiện khẩn mới tại lớp căn cứ. |
| EX-13 · Hết quyền | Khác chủ/tổ chức bị chặn. Đăng xuất, hết hạn và xóa giữa lượt làm đường đọc và lần gắn kết quả từ chối; không trả nội dung hồ sơ. | API/DB, mô phỏng đồng hồ quyền cho hết hạn. Dùng đúng API đăng xuất và xóa. |
| EX-14 · Không gọi mạng | Ca dương vẫn chạy tại localhost. Bộ sinh trả đầu ra đúng khi cấm kết nối socket, kể cả khi đưa biến môi trường giả định chọn nhà cung cấp. | Guard mạng của pytest, kiểm adapter và Chromium. Không nhập tham số cho tài khoản nhà cung cấp. |

`python specs/agent/validate_review.py` kiểm tĩnh cả **30** cấu hình cổng, **21** nhánh phản hồi, cùng dữ liệu phụ thuộc. Phần hợp đồng ở EX-03/04/05 chưa là tuyên bố có đủ các đường runtime tương ứng. Mẫu 38% trong phiếu duyệt là ví dụ thiết kế. Bộ chạy thử lấy 79% của clip 01 và so nguyên dữ liệu kỹ thuật trước/sau.

## Phép đo đối chiếu V2

Đo từ khi yêu cầu vào ASGI đến gói dữ liệu đầu tiên của phản hồi, trên cùng thiết lập và dữ kiện đã sẵn sàng, đổi thứ tự V2/EXPLAIN theo cặp, bỏ lượt làm nóng. P95 dùng phần tử đứng ở vị trí làm tròn lên. Với nền, tắt cờ EXPLAIN. Cả hai chế độ dùng cùng bản ghim và luật. Bước chốt dùng hồ sơ mới cho mỗi cảnh. Do đây là phép kiểm cục bộ trên một số fixture, chưa suy rộng độ trễ đến giao diện hoặc tải thực tế.

| Phép đo | n mỗi chế độ | V2 P50 / P95 | EXPLAIN P50 / P95 |
|---|---:|---:|---:|
| Đọc hành động đầu khi dữ kiện thanh toán đã sẵn sàng | 100 | 114,070 / 229,529 ms | 114,742 / 229,252 ms |
| Đọc PAUSE khi P1 còn chờ | 100 | 121,812 / 267,971 ms | 117,438 / 227,997 ms |
| Gói V2 đầu khi chốt | 18 | 133,529 / 749,041 ms | 136,050 / 249,980 ms |

Cả hai phép đo phản hồi hành động có sẵn nằm trong ngưỡng P95 tăng tối đa 10% của pilot. Ca PAUSE luôn trả cảnh báo trong khi P1 PENDING, giữ 0 lượt EXPLAIN. Kết quả này chỉ mô tả lượt thử cục bộ.

P95 ở phép chốt trùng giá trị lớn nhất vì mẫu nhỏ. Một quan sát V2 cao khiến kết quả này không dùng để kết luận EXPLAIN nhanh hơn V2.

| Xử lý backend từ đặt chỗ đến kết thúc | n | P50 | P95 |
|---|---:|---:|---:|
| Thành công | 6 | 465,990 ms | 566,733 ms |
| Sai căn cứ | 6 | 471,153 ms | 590,408 ms |
| Timeout | 6 | 2.610,653 ms | 2.710,393 ms |
| Gộp ba kịch bản của benchmark | 18 | 482,834 ms | 2.710,393 ms |

Mẫu gộp đạt giới hạn backend 3 giây ở lượt đo này. Trên Chromium, từ bấm chốt đến UI có thông báo là 1.075 ms ở ca thành công, 1.064 ms ở ca sai căn cứ và 3.141 ms ở ca timeout. Đây là ba quan sát có cả HTTP và chu kỳ đọc của UI, chưa đủ tính P95 cho giao diện. Quyết định và P1 không đổi ở ba ca và ca thu hồi. Đánh giá dễ hiểu M006-03 và chi phí nhà cung cấp thật ghi NOT_RUN.

Bộ kiểm chính đạt 46/47 ở lượt đầu. Ca hết hạn dùng phép cập nhật cột thời hạn không hợp lệ với ràng buộc PostgreSQL. Sau khi chuyển sang mô phỏng đồng hồ tại lớp kiểm quyền, chạy lại ba ca EX-13 và phép đo PAUSE đạt 4/4. Tổng hợp hai lượt có 48 ca khác nhau đã đạt. Bốn ca Chromium đạt riêng.

## Chạy lại

```powershell
python -B -m pytest -q -c backend/pyproject.toml backend/tests/test_vee_explain.py backend/tests/test_vee_explain_acceptance.py -p no:cacheprovider
$env:VETRA_EXPLAIN_BENCH = '1'
python -B -m pytest -q -s -c backend/pyproject.toml backend/tests/test_vee_explain_benchmark.py -p no:cacheprovider
```

Chạy bộ dùng DB tuần tự. Phép đo xuất JSON chỉ số trong `artifacts/vee-explain-acceptance`. Chromium chụp ảnh cục bộ trong `artifacts/vee-explain` ở worktree phụ dùng cho preview.
