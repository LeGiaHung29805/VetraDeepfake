# Vee V2 · Kiểm bộ nhớ, hiểu tiếng Việt và sửa lời khai trên localhost

[Thử CT01 từng bước](../specs/agent/001-agent-orchestration/context-v2/quickstart.md) · [T001–T020](../specs/agent/001-agent-orchestration/context-v2/tasks.md) · [Yêu cầu và ngưỡng](../specs/agent/001-agent-orchestration/context-v2/spec.md)

**Kết quả trên mã `aeb3446`** · Đạt 244/244 ca P0 cục bộ, 24/24 nhánh phát triển và 12/12 phép so P95 sau tối ưu. Lượt đo gốc trước tối ưu đạt 10/12. Đối chứng bổ sung sau tối ưu đạt 12/12. Đây là kiểm phần mềm với dữ kiện mẫu, chưa nghiệm thu AI trên dữ liệu độc lập.

Trong hồ sơ chia sẻ màn hình, Vee giữ yêu cầu chia sẻ sau khi chủ sửa tiến độ. **Sửa** thành “Chưa bắt đầu chuẩn bị” lưu đúng giá trị đó. **Rút** để trống tiến độ. Hai nhánh cùng trở về thẻ K35 và luật R08, nên cần kiểm cả dữ kiện còn hiệu lực để phát hiện nhầm lẫn.

Chế độ `CONTEXT_V2` chỉ mở cho hồ sơ mẫu mới khi bật cờ trên localhost. Phiên cũ tiếp tục theo hợp đồng cũ. Tắt cờ để ngừng cấp phiên thử, giữ bộ đọc tương thích cho các phiên đã ghim. Dùng lại `vee_session_versions` và quy tắc xóa của hồ sơ, không thêm migration. Không thay quyết định của Rule 003, không dùng điểm Shadow làm cảnh báo.

## CT01 từ tải lên đến mở lại

Dùng mẫu `01-voice.mp4`, chủ đề SCREEN và kho TEST_R8. Nhãn kỹ thuật của mẫu phục vụ kiểm giao diện. Không suy ra khả năng phát hiện thật của P1.

| Phiên bản | Hành động | Kết quả quan sát |
|---|---|---|
| 0 | Tải mẫu, mở Vee, xem trước lời về yêu cầu chia sẻ | Q15 đang mở, R13. Xem trước giữ nguyên phiên. |
| 1 | Xác nhận Có | R08 VERIFY, thẻ K35. Đã phát một câu chủ động. |
| 2 | Chủ tự mở tiến độ Q11 | Hỏi đúng việc chia sẻ. Không có lựa chọn PARTIAL. |
| 3 | Xác nhận đã thực hiện | K39 thay K35. Còn yêu cầu chia sẻ. |
| 3 → 4A | “À nhầm, mình mới mở app, chưa bấm chia sẻ.” Chọn tay và xác nhận chưa chuẩn bị | Không chọn sẵn. Q11 thành NOT_STARTED. K39 mất căn cứ, K35 trở lại. |
| 3 → 4B | Trên hồ sơ thứ hai cùng tiền đề, xác nhận rút câu đã chia sẻ | Không còn câu trả lời Q11. Hệ thống báo chưa có thông tin về tiến độ. K35 trở lại. |
| 4 → 5 → 6 | Hỏi “Vậy giờ sao?”, tải lại, chốt, thử sửa khi chốt, mở lại | Vẫn phân biệt A và B. Lệnh khi chốt bị từ chối 409. Mở lại ở STOPPED, số câu chủ động vẫn là một. Không phát lại Q11. |

## Đối chiếu 12 cặp phát triển

**Đạt 24/24 nhánh** trong 60,52 giây trên mã `aeb3446`. Có 22 nhánh qua 289 yêu cầu HTTPS trên 127.0.0.1. Cả 22 đều kiểm tiếp lời “Vậy giờ sao?” và đọc lại. Hai nhánh CT10 ở tầng hợp đồng. Ở bước phân tích câu khác nhau của mỗi cặp, 20 trường hợp có một gợi ý, 3 trường hợp cần chọn tay và 1 giả định chỉ đọc. Không dùng các con số này làm điểm chất lượng trên tập kín.

[Đề bài](../backend/tests/fixtures/vee_context_cases.py) và [cách đưa qua HTTPS](../scripts/vee_or24_loopback.py) tách kỳ vọng khỏi dữ liệu gửi. Mỗi nhánh có tiền đề riêng. CT10 dùng hai việc dựng trong hợp đồng do API công khai không cho khai chứng cứ máy. Không tính CT10 như lưu lượng HTTP.

| Cặp | Nhánh A | Nhánh B | Tầng luồng |
|---|---|---|---|
| CT01 | Cần chọn tay trước khi sửa | Rút tiến độ | HTTPS |
| CT02 | Đang chuẩn bị | Chưa bắt đầu chuẩn bị | HTTPS |
| CT03 | Chỉ báo giá, R14 | Chuyển khoản, R06 | HTTPS |
| CT04 | Khác tên nhận, R03 PAUSE | Đổi ngân hàng chưa đủ so tên, giữ R06 | HTTPS |
| CT05 | Sửa thành chỉ hỏi lại cùng tài khoản | Rút kết quả đối chiếu | HTTPS |
| CT06 | Số quen không nghe máy | Gọi số quen, bên kia xác nhận | HTTPS |
| CT07 | Sửa tiến độ dùng mã | Rút tiến độ dùng mã. Cả hai còn R01 PAUSE từ nguồn độc lập | HTTPS |
| CT08 | Tự nhập, R14 | Được yêu cầu gửi mã, R01 | HTTPS |
| CT09 | Giả định, chỉ đọc | Đã chuyển khoản, có xác nhận | HTTPS |
| CT10 | Khoản phí mới được xác nhận riêng | Không gán việc đã trả khoản cũ cho phí mới | Hợp đồng |
| CT11 | Rút yêu cầu, mất cả tiến độ phụ thuộc | Rút tiến độ, giữ yêu cầu. Cả hai giữ Q07 | HTTPS |
| CT12 | Khẳng định không dấu, R08 | Phủ định không dấu, R14 | HTTPS |

## Bằng chứng theo mốc

- **Bản kiểm** [aeb3446](https://github.com/LeGiaHung29805/VetraDeepfake/commit/aeb3446c4f33731bf1d00e71a0dc12e879189146) đạt 244/244 ca P0 cục bộ. Trong đó 186 ca kiểm tiếng Việt, gồm [88 ca bổ sung](../backend/tests/test_vee_context_language.py) về người thực hiện, việc chưa xong, nhận mã, ý định xác minh và các khoản dễ nhầm. Giữ đủ 656 khóa ca cũ, [danh sách CI](../scripts/ci_cases.json) có 900 ca. 24 nhánh CT đã nằm trong phần kiểm tương ứng, không cộng hai lần.
- **Trình duyệt** dùng Chromium với HTTPS, PostgreSQL tách biệt, ở 360 × 780 và 1280 × 840. Kiểm thêm chiều rộng 640 px, tăng cỡ chữ phần sửa và bộ nhớ lên 200%, lời nhập dài 449 ký tự, thao tác bằng bàn phím, hủy khi đang chờ, xung đột 409 ở tab khác và mất đăng nhập. Bộ Node đi cùng bài kiểm trình duyệt có 8 ca con. Bản build cùng 4 bộ kiểm frontend hiện hành đạt 23/23 ca.
- **Hợp đồng** xuất khớp 70 đường backend và 69 đường web. 42 tệp tham chiếu, 46 cặp schema, 1.471 dòng, 73 chỉ số và 10 ca tự kiểm CI đạt. Không đổi đáp án OR24.

- **C01** kiểm [chủ, tổ chức, thời hạn, xóa và P1 đến muộn](../backend/tests/test_vee_memory.py), [bản cũ và Shadow](../backend/tests/test_vee_context_compat.py) và [đích câu hỏi](../backend/tests/test_vee_context_targets.py). Mỗi quan hệ dùng đúng căn cứ có khi phát câu và xác nhận, kể cả khi hai nguồn có cùng nhãn.
- **C02** kiểm [đề xuất đầu tiên](../backend/tests/test_vee_context_vi.py) và [xem trước không ghi](../backend/tests/test_vee_context_preview.py). Chỉ có tám loại câu hỗ trợ nhập ngắn. Các đích khác dùng lựa chọn có cấu trúc. Dấu chống gửi lặp của bản xem trước tồn tại tối đa 5 phút trong bộ nhớ tiến trình. Lệnh ghi có biên nhận riêng.
- **C03** kiểm [sửa, rút, rollback và hai lệnh cạnh tranh](../backend/tests/test_vee_revision.py), [cảnh báo sớm, P1, EXPLAIN muộn và giới hạn lượt](../backend/tests/test_vee_revision_guards.py), [web và bearer](../tests/contracts/test_vee_context.py) cùng [Chromium](../frontend/tests/vee-revision.mjs). Giao diện giữ PAUSE khi đang có nháp, ẩn phần hướng dẫn cần kiểm lại và loại bản xem trước đến muộn.

## P95 hành động đầu trên localhost

[Phép đo](../scripts/vee_auto_stability.py) chạy trên Windows, Python 3.12.14 và PostgreSQL 15.14. Cả hai nhánh cùng bật AUTO_MISS, Shadow và ghi quan sát, P1 còn PENDING. Chỉ thay bộ nhớ giữa LEGACY và CONTEXT_V2. Mã **00/01** đo OTP trả R01 PAUSE trước khi đọc kho. **10/11** đo AGREEMENT trả R06 VERIFY và Q09. Chữ số cuối là 0 khi mở kết nối PostgreSQL mới, 1 khi dùng lại kết nối. Đây là so sánh bộ nhớ, không thay cho so sánh tắt/bật AUTO_MISS hay M11.

Mỗi đợt gồm ba vòng đổi thứ tự cấu hình. Mỗi ô làm nóng 5 cặp và đo 160 cặp đảo thứ tự chạy, tổng 1.920 cặp tính giờ. [Bộ kiểm](../backend/tests/vee_auto_benchmark.py) đối chiếu nội dung sau khi loại ID hồ sơ và khối context mới, đúng một lần lấy kết nối, một điểm Shadow, có ghi quan sát và không gọi bộ sinh. Lấy mẫu thứ 152 theo thời gian từ khi POST mở phiên vào ASGI tới phần thân đầu tiên. Từng ô cần tăng không quá 10% và Shadow P95 ≤ 50 ms. Chưa đo thời gian trình duyệt, upload, EXPLAIN hoặc tải đa worker. Các lượt đo chẩn đoán không thay kết quả chính.

### ctx-p0-measure-01 · 10/12 lần đạt

Mã đo [67d1fd4](https://github.com/LeGiaHung29805/VetraDeepfake/commit/67d1fd45e4653b7eac8ef48c92575c61f4e07048). Dấu mã `c661a469c6c6921f11cbabc86c3373b258871ac6df57a66717e946402fedaae6`. SHA-256 của `summary.json` cục bộ là `f3ee8ca3d0a21fd3d08aa11d84ab7d09bd589fe0b56234052cd5d87d7d7fbe41`. P95 cao nhất của phép tính Shadow là 0,038 ms.

| Vòng | Cấu hình | P95 LEGACY → CONTEXT_V2 (ms) | Δ P95 | Trung vị chênh lệch theo cặp (ms) | Kết quả |
|---|---|---|---|---|---|
| 1 | 00 | 203,249 → 192,950 | -5,067% | +0,696 | Đạt |
| 1 | 11 | 31,381 → 28,851 | -8,062% | +0,472 | Đạt |
| 1 | 10 | 207,655 → 186,562 | -10,158% | -1,144 | Đạt |
| 1 | 01 | 23,972 → 26,459 | +10,375% | +0,319 | **Vượt** |
| 2 | 10 | 173,914 → 180,460 | +3,764% | -0,720 | Đạt |
| 2 | 01 | 14,877 → 19,782 | +32,970% | +0,286 | **Vượt** |
| 2 | 00 | 168,584 → 173,552 | +2,947% | -1,006 | Đạt |
| 2 | 11 | 11,611 → 11,970 | +3,092% | +0,398 | Đạt |
| 3 | 01 | 13,011 → 13,205 | +1,491% | +0,144 | Đạt |
| 3 | 10 | 167,797 → 170,138 | +1,395% | +1,058 | Đạt |
| 3 | 11 | 22,302 → 23,907 | +7,197% | +0,492 | Đạt |
| 3 | 00 | 170,931 → 167,418 | -2,055% | +0,474 | Đạt |

- **01, vòng 1**. Hạng 152 ở cặp 46 của LEGACY và cặp 58 của CONTEXT_V2. Lấy kết nối 0,590 → 0,568 ms, phần còn lại 23,382 → 25,890 ms. Bỏ thử từng cặp để kiểm độ nhạy cho Δ từ +10,044% đến +22,960%, 160/160 cách vẫn vượt.
- **01, vòng 2**. Hạng 152 ở cặp 122 của LEGACY và cặp 22 của CONTEXT_V2. Lấy kết nối 0,339 → 0,486 ms, phần còn lại 14,539 → 19,297 ms. Bỏ thử từng cặp để kiểm độ nhạy cho Δ từ +32,801% đến +39,356%, 160/160 cách vẫn vượt.

Gộp 480 cặp mỗi cấu hình để xem xu hướng, vẫn xét ngưỡng riêng từng vòng. 00 -2,144% · 01 +7,552% · 10 -1,270% · 11 -3,708%.

### Tìm nguyên nhân và thay đổi sau lượt đầu

Ở 01 vòng 2, bảy phản hồi chậm nhất của CONTEXT_V2 thuộc nhóm cặp 115–122. Đối chứng cũng chậm trong đoạn đó. Chênh lệch trung vị từng cặp chỉ 0,286 ms. Kết quả nhạy với cụm phản hồi chậm và cách chạy từng yêu cầu.

Để phân tách chi phí, hai lượt chẩn đoán 01 mới, mỗi lượt 160 cặp, có thêm điểm đo trong tiến trình. Cả hai nhánh đều chạy 13 câu SQL trên mỗi phản hồi. Không dùng các lượt có gắn điểm đo để chốt ngưỡng.

| Cách chạy | P95 LEGACY → CONTEXT_V2 (ms) | Từ ASGI tới trước hàm mở phiên ở mẫu P95 mới (ms) | Dựng chi tiết, ràng buộc và kiểm câu mở ở cùng mẫu (ms) |
|---|---|---|---|
| Vòng lặp mới mỗi yêu cầu | 34,125 → 39,997 | 26,015 | 0,188 |
| Duy trì vòng lặp cho từng nhánh | 25,286 → 25,482 | 10,364 | 0,366 |

Điểm đo trước hàm mở phiên bao gồm middleware, lấy kết nối, kiểm sẵn sàng và xác thực. Không thể tách toàn bộ khác biệt của hai đợt thành chi phí của một hàm. Kết quả cho thấy thời gian trước khi vào Vee biến động đáng kể. Giữ phép đo gốc và bổ sung `--reuse-client` để đối chiếu trên cùng máy, vẫn kiểm một kết nối DB cho mỗi phản hồi.

[Đường lưu phiên](../backend/app/vee/service.py) chỉ chuyển các trường đã khai báo sang JSON, bỏ sao chép sâu các tập bất biến. [Kiểm khôi phục](../backend/tests/test_vee_context_encoding.py) đối chiếu cả hai chế độ khi mở, trả lời, sửa và rút. Đo riêng 7 lần × 1.000 lượt trên mẫu Q11 đã trả lời, trung vị mã hóa giảm từ 64,44 xuống 15,94 µs. Đây là thời gian của riêng hàm mã hóa. Thử lại P95 toàn đường bên dưới.

### ctx-p0-measure-02 · 12/12 lần đạt

Mã đo [aeb3446](https://github.com/LeGiaHung29805/VetraDeepfake/commit/aeb3446c4f33731bf1d00e71a0dc12e879189146). Dấu mã `42aae604d207ab74d24894be612b29c19713c7d9c473c89b10f6ddb5df6ff412`. SHA-256 của `summary.json` cục bộ là `9a249a23db1f707a480bf931fe3ea6ae1130146235c2b2d631be93b0b0c25ec6`. P95 cao nhất của phép tính Shadow là 0,028 ms.

| Vòng | Cấu hình | P95 LEGACY → CONTEXT_V2 (ms) | Δ P95 | Trung vị chênh lệch theo cặp (ms) | Kết quả |
|---|---|---|---|---|---|
| 1 | 00 | 163,549 → 156,146 | -4,526% | -0,338 | Đạt |
| 1 | 11 | 11,575 → 11,610 | +0,302% | +0,165 | Đạt |
| 1 | 10 | 164,186 → 166,615 | +1,479% | +0,159 | Đạt |
| 1 | 01 | 12,344 → 11,881 | -3,751% | +0,243 | Đạt |
| 2 | 10 | 158,580 → 161,827 | +2,048% | +0,383 | Đạt |
| 2 | 01 | 11,960 → 11,758 | -1,689% | +0,239 | Đạt |
| 2 | 00 | 163,210 → 160,401 | -1,721% | +0,297 | Đạt |
| 2 | 11 | 11,795 → 11,980 | +1,568% | +0,305 | Đạt |
| 3 | 01 | 11,549 → 11,663 | +0,987% | +0,222 | Đạt |
| 3 | 10 | 164,688 → 169,952 | +3,196% | +0,645 | Đạt |
| 3 | 11 | 11,405 → 11,920 | +4,516% | +0,505 | Đạt |
| 3 | 00 | 165,230 → 161,736 | -2,115% | +0,163 | Đạt |

Gộp 480 cặp mỗi cấu hình để xem xu hướng, vẫn xét ngưỡng riêng từng vòng. 00 -2,738% · 01 -0,753% · 10 +2,232% · 11 +2,794%.

Cả 12 ô đều đạt với cách đo gốc sau tối ưu. Mức tăng lớn nhất là 4,516% ở 11 vòng 3. Với 01, P95 CONTEXT_V2 nằm trong 11,663–11,881 ms qua ba vòng. Tính lại sau khi lần lượt bỏ từng cặp cho 1.920 phép kiểm độ nhạy, không có phép nào vượt 10%, cao nhất 6,295%. Phần đo chính giữ đủ 160 cặp mỗi ô. Máy và dữ liệu cố định nhưng tải nền có thể khác nhau giữa các đợt. Không quy toàn bộ chênh lệch cho thay đổi bộ mã hóa.

### ctx-p0-loop-01 · 12/12 lần đạt

Mã đo [aeb3446](https://github.com/LeGiaHung29805/VetraDeepfake/commit/aeb3446c4f33731bf1d00e71a0dc12e879189146). Dấu mã `42aae604d207ab74d24894be612b29c19713c7d9c473c89b10f6ddb5df6ff412`. SHA-256 của `summary.json` cục bộ là `ba439be5385108cb1b92cffcd2a9290a1cc9f50957d91f167b4b0bcd45afaa20`. P95 cao nhất của phép tính Shadow là 0,027 ms.

| Vòng | Cấu hình | P95 LEGACY → CONTEXT_V2 (ms) | Δ P95 | Trung vị chênh lệch theo cặp (ms) | Kết quả |
|---|---|---|---|---|---|
| 1 | 00 | 160,720 → 161,190 | +0,292% | +0,603 | Đạt |
| 1 | 11 | 13,856 → 14,111 | +1,840% | +0,242 | Đạt |
| 1 | 10 | 161,163 → 155,426 | -3,560% | +0,530 | Đạt |
| 1 | 01 | 10,761 → 11,201 | +4,089% | +0,163 | Đạt |
| 2 | 10 | 161,077 → 159,567 | -0,937% | +0,340 | Đạt |
| 2 | 01 | 10,492 → 10,825 | +3,174% | +0,089 | Đạt |
| 2 | 00 | 164,951 → 160,899 | -2,456% | -0,549 | Đạt |
| 2 | 11 | 10,467 → 10,744 | +2,646% | +0,127 | Đạt |
| 3 | 01 | 10,854 → 10,860 | +0,055% | +0,175 | Đạt |
| 3 | 10 | 155,004 → 157,082 | +1,341% | -0,116 | Đạt |
| 3 | 11 | 10,521 → 10,993 | +4,486% | +0,010 | Đạt |
| 3 | 00 | 159,528 → 157,341 | -1,371% | +0,148 | Đạt |

Gộp 480 cặp mỗi cấu hình để xem xu hướng, vẫn xét ngưỡng riêng từng vòng. 00 +0,292% · 01 +1,544% · 10 -1,351% · 11 +1,022%.

Đây là phép đối chứng bổ sung với `--reuse-client`. Mỗi nhánh dùng một vòng lặp ASGI liên tục. Chế độ kết nối DB vẫn thay theo cấu hình. Cả hai đợt trên `aeb3446` có cùng dấu mã, cùng dữ liệu mẫu và điều kiện kiểm. Đợt đối chứng đạt 12/12, cao nhất +4,486%. Kiểm độ nhạy cao nhất +4,724%. Tổng hai đợt sau tối ưu là 3.840 cặp đo, chưa gồm khởi động. Để tái lập, dùng hai tên lượt mới theo [hướng dẫn](../specs/agent/001-agent-orchestration/context-v2/quickstart.md). Đọc `artifacts/vee-auto/<tên-lượt>/summary.json` và `<vòng>-<cấu-hình>.samples.json` trên máy đo.

## Giới hạn

Các cặp CT là ví dụ công khai dùng để phát triển. Chúng khác 24 ca OR và chưa đủ để suy rộng các chỉ tiêu ngôn ngữ SC-002 hoặc chỉ tiêu độc lập của SC-005. P0 dùng quy tắc cục bộ. Chưa chạy phòng thử C04–C05, chưa gửi lời người dùng cho Gemini, chưa thay kho đang phục vụ và chưa có số đo mới về mô hình, token, chi phí hay độ chính xác trên tập kín. Không phát lại phiên AI cũ.
