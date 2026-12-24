# Agent 008 · Đối soát M01 trên localhost

24/12/2026 · Bản được duyệt [3830450](https://github.com/LeGiaHung29805/VetraDeepfake/tree/3830450/specs/agent/008-vee-monitoring) · [Phiếu bảy câu](../specs/agent/008-vee-monitoring/quickstart.md) · [Hợp đồng](../specs/agent/008-vee-monitoring/contracts/monitoring.md) · [Công việc](../specs/agent/008-vee-monitoring/tasks.md)

## Cách xem

Trong cửa sổ operator, chọn **Sức khỏe dịch vụ → Ca mẫu → Vee V2 → Truy vết hồ sơ** rồi chọn ca đã chốt. Nhấn Enter để mở trace. Mở một mốc để xem mã, việc, phiên bản, thời điểm và thời lượng khi có. Escape đóng trace. Khi đổi tab, ứng dụng gỡ chi tiết cũ và kiểm lại quyền lúc quay về.

**Chủ dự án đã duyệt M01 ngày 24/12/2026.** Không ghi nhận riêng số câu trả lời đúng hoặc thời gian đọc của người duyệt. Khi đo lại SC-01, bắt đầu tính hai phút lúc mở trace và trả lời bảy câu trước khi xem bảng đối chiếu.

| Mốc trong cùng hồ sơ | Đối chiếu |
|---|---|
| Upload và mở v0 | Tệp mẫu số 01 được nhận. P1 chờ. R13 trả INSUFFICIENT. Q01 phân biệt tự nhập với chia sẻ. Shadow r0 lưu NA |
| Nhận trả lời v1 | R01 trả PAUSE khi P1 còn chờ. Dừng hỏi sau 1/3. Hoãn tra kho. Shadow r1 lưu RANGE |
| Đọc bổ sung | TEST_R8 khớp K06 một lần. Hoãn đọc không làm tăng số lượt trượt. Không lưu lựa chọn hoặc điểm vào trace |
| Worker và đọc lại | START và COMPLETE là mốc worker. P1 sau đó được gắn vào phiên. Quyết định vẫn là PAUSE |
| Chốt v2 và gửi lại | Một lệnh chốt có hiệu lực. Không phát câu mới, không có revision mới. Ngoài thử nghiệm EXPLAIN thanh toán, 0 đặt, 0 giao, 0 gọi ngoài |

Trong cùng lứa một ca, nhóm Vee có 1 phiên, từng chốt 1, hiện đã chốt 1, lượt chốt 1, mở lại 0, chưa từng chốt 0. Có 1/1 câu trả lời chủ động, 1 hồ sơ khớp thẻ, 2 bản Shadow thuộc 2 revision và 1 bản có khoảng điểm. Nhóm xác minh cũ vẫn có 0 chốt và 0 thẻ. Chốt chỉ chứng minh lệnh được lưu.

| Chiều rộng Chromium | Tổng quan | Tóm tắt trace |
|---|---|---|
| 360 px | [Tổng quan](vee-monitoring/m01-overview-360.png) | [Trace](vee-monitoring/m01-summary-360.png) |
| 768 px | [Tổng quan](vee-monitoring/m01-overview-768.png) | [Trace](vee-monitoring/m01-summary-768.png) |
| 1440 px | [Tổng quan](vee-monitoring/m01-overview-1440.png) | [Trace](vee-monitoring/m01-summary-1440.png) |

Ảnh lưu cùng biên bản chỉ lấy hai vùng không có mã hồ sơ, mã trace hoặc định danh tài khoản. Bản chụp cả dòng thời gian dùng mã giả của schema thử, nằm tại `artifacts/review-008/m01-full.png` trong worktree chạy kiểm thử.

## Rà giao diện sau duyệt

[CI Agent 008](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/51530361168) đạt trên `b86e3eb`. Bản sửa `fix/frontend-008-typography` tách các nhóm của M01 thành hàng nhãn và giá trị. Trên màn hình nhỏ, giá trị nằm dưới nhãn. Tách số, đơn vị và thông tin phụ trên thẻ tổng quan. Giữ giới hạn dòng theo nội dung, cho phép mã dài xuống dòng. Bộ lọc dùng chung kiểu chữ Be Vietnam Pro và có chiều cao tối thiểu 44 px.

Bộ kiểm [monitoring.mjs](../frontend/tests/monitoring.mjs) đo vị trí nhãn và giá trị, kiểm cuộn ngang khi mở chi tiết, font của bộ lọc và đường bàn phím. Bộ kiểm [frontend.mjs](../frontend/tests/frontend.mjs) chạy thêm ở 360, 768 và 1440 px cho các luồng mẫu, tài khoản, lịch sử và quản trị. Ảnh ở trên là bản sau chỉnh giao diện.

Kiểm sau sửa gồm 23/23 ca Node, bộ giao diện mẫu, 42 tệp gốc và build frontend. Sáu ca HTTPS gồm M01, 008 cũ, danh sách operator, Vee với hai chế độ kho và website người dùng. Lượt đầu 5/6 đạt. Ca kho đã duyệt hết thời gian khi chờ lỗi giả lập sau tải lại trang, trùng lúc build lại thư mục dist. Chạy riêng trên bản build cố định đạt 1/1, giữ nguyên giới hạn chờ và điều kiện kiểm. Không dùng bộ kiểm trình duyệt tự động để suy ra thời gian đọc của người dùng.

## Nguồn và giới hạn

- m15 xác nhận lần mở, chốt và mở lại. m17 ghi tối đa một lượt EXPLAIN. m18 ghi Shadow theo phiên bản dữ kiện. m19 thêm mã lý do tại nhánh xử lý. Trả lời, lựa chọn, lời diễn giải, mã nội bộ của việc và điểm không thuộc hợp đồng operator.
- Ghi lô sau khi trả phản hồi thành công bằng kết nối riêng để PAUSE không chờ ghi. Giao dịch lỗi không tạo phiên bản tương ứng. Khóa ngoại, kiểm tra hồ sơ còn hiệu lực và cascade ngăn ghi sau xóa. Khi chuyển một lượt đã chấp nhận sang dự phòng, dùng savepoint lưu mốc chấp nhận cũ trước khi m17 thay thời gian hoàn tất.
- Đây là quan sát có thể mất khi tiến trình dừng. Thiếu mốc chuyển phiên thì hạ độ phủ, các nhóm phụ thuộc hiện thiếu. Không thể phát hiện mọi lần GET bị mất riêng lẻ. Không phục dựng bằng cách chạy lại luật, kho hay bộ chấm. Các nguồn có đồng hồ riêng nên hai mốc rất gần nhau có thể lệch thứ tự. Dùng version và revision khi đối soát.
- Mã thẻ mẫu được ẩn bảo thủ khi có thu hồi trong kho mẫu của tổ chức hoặc không kiểm được nguồn quyền. Kho đã xuất bản chỉ báo kết quả và số thẻ. Màn hình đọc lại sau 15 giây. Cấu hình chỉ mô tả tiến trình phục vụ yêu cầu.
- Giữ nguyên v4.4 và ops-v2. Chọn v3 đích danh. Khi máy chủ trả 406, giao diện thử lại v2 và ghi nhãn. Để dừng ghi mới, đặt `VETRA_VEE_MONITORING=0`, dùng UI cũ, giữ TTL. Không hạ migration, không tự kích hoạt lại tác vụ.

## M11 và M001-04

Mỗi dòng có 5 cặp làm nóng và 160 cặp đo đảo thứ tự. Mốc đo là lúc gửi phản hồi PAUSE cho ca P1 chờ. Mỗi nhánh có 2 lượt lấy kết nối trước phản hồi, không đợi đọc thẻ. Bảng đo chi phí trên đường trả lời, không đo thời gian hoàn tất ghi nền hoặc tải nhiều worker.

| So sánh | Kết nối | P95 đối chứng (ms) | P95 bật (ms) | Thay đổi |
|---|---|---:|---:|---:|
| V2 → Shadow, cùng bật đo | Mới | 199,711 | 207,879 | +4,09% |
| V2 → Shadow, cùng bật đo | Tái sử dụng | 18,394 | 18,582 | +1,02% |
| Tắt → bật đo, cùng bật Shadow | Mới | 198,517 | 199,059 | +0,27% |
| Tắt → bật đo, cùng bật Shadow | Tái sử dụng | 18,580 | 18,572 | −0,04% |

Cả bốn đều dưới trần tăng 10%. [Bộ đo](../backend/tests/test_vee_risk_benchmark.py) dùng `VETRA_RISK_BENCH=1`, `VETRA_RISK_PAIRS=160`, lần lượt chạy `test_pending_pause` với cặp cờ `VETRA_BENCH_OBSERVATIONS` và `VETRA_RISK_POOL` là 00, 01, 10, 11. Tệp tổng hợp và mẫu cặp tại `artifacts/vee-risk/`. Các số trên được lấy trong lượt triển khai trước chỉnh sửa hiển thị, lược bước lặp và tăng kiểm tra bản ghi.

## Tái lập

Dùng [môi trường thử backend](../backend/RUNBOOK.md), PostgreSQL `vetra_test`, ffprobe và Chromium. Chạy từng lệnh từ gốc repo. Cần đặt `CHROMIUM_PATH` nếu dùng bản cài cục bộ khác bản Playwright mặc định. Không chạy đồng thời hai bộ tạo schema.

```powershell
$py = 'backend/.venv/Scripts/python.exe'
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
& $py -B -m pytest -p no:cacheprovider -q (Get-ChildItem backend/tests/test_vee_monitoring*.py).FullName tests/contracts/test_monitoring_schema.py
$env:VETRA_BROWSER_TEST = '1'
& $py -B -m pytest -p no:cacheprovider -q backend/tests/test_browser.py::test_vee_monitoring_website backend/tests/test_browser.py::test_monitoring_website
```

[Fixture M01](../backend/tests/test_vee_monitoring.py) tạo một hồ sơ, chạy từ upload qua worker đến gửi lại lệnh. Kiểm trình duyệt đăng nhập MFA bằng tài khoản tạm. Mỗi lần chạy có mã mới. Không đưa thông tin đăng nhập vào Git.

## Kết quả theo tiêu chí

| Tiêu chí | Bằng chứng và giới hạn |
|---|---|
| SC-01 | Chromium mở trace M01 ở 360, 768, 1440 px. M01 đã duyệt. Chưa có số đo riêng cho 7/7 trong hai phút |
| SC-02 | M01 và M02 đọc từ PostgreSQL. Lứa hỗn hợp có 3 hồ sơ, chốt cũ 1, hai phiên Vee, chốt Vee 2 lần trên cùng một hồ sơ, mở lại 1. Thêm hồ sơ chưa mở không tăng số phiên. M03 kiểm lệnh cũ 409, Q11, sửa, rút và SKIP. Q07 và hai tab có đối chứng ở bộ phiên và Shadow |
| SC-03 | M04 giữ PAUSE trước kho. M05 xác nhận lỗi đọc và rút K35 không thành NO_CARD. M06 giữ NA, RANGE và lịch sử thay đổi, mất m18 không làm mất chốt. M07 kiểm đặt chưa giao, giao giả lập, chấp nhận, trả và rút. Bộ EX-01–14 kiểm timeout, căn cứ, quyền và ngân sách. Không gọi nhà cung cấp. Một số nhánh hiếm như cách ly được tiêm ở kiểm thử cổng, chưa có ảnh từng nhánh |
| SC-04 | M09 dùng 201 quan sát trong schema thử, thứ tự ổn định, trace cắt tại 200, tổng quan vẫn đếm đủ. Kiểm riêng khi mất bảng, thiếu quan sát cũ và phân vị 100, 200, 600, thiếu. Biên 20/21 và 5.000/5.001 dùng danh sách lứa dựng tại đầu đọc. Biên 50.000/50.001 và số lần truy vấn dùng nguồn thay thế. Đây là kiểm logic giới hạn, chưa đo tải thực ở các kích thước đó |
| SC-05 | M11 so từng cặp phản hồi, mất m19 vẫn chốt và ghi Shadow. Kiểm cờ tắt, kiểm khóa, trùng và xung đột nội dung. Xem bảng P95 ở trên |
| SC-06 | M08 kiểm operator khác tổ chức, reviewer, rút quyền, xóa, kiểm hạn trước trả và cascade khi purge. M10 đọc 10 cặp overview và trace, chặn gọi lại project/lookup, đối chiếu trạng thái, mốc dùng và số dòng. Chromium kiểm chuyển phiên, 406, bàn phím và đổi nguồn |

Đối chứng hệ thống đã chạy 323 kiểm thử gồm nền HTTP, 008 cũ, Shadow, PAUSE sớm, EXPLAIN, kho, ngữ cảnh, phiên, protocol, Rule và bộ chọn thẻ. Nhóm 29 kiểm thử nghiệm thu gồm giao diện, Agent 008, PAUSE, hợp đồng monitoring và nền HTTP. Sau khi thêm mốc gửi lại, kiểm tra trường theo loại bước và xử lý phản hồi muộn, chạy lại 31 kiểm thử gồm 15 ca Agent 008, 2 ca Chromium, 2 ca hợp đồng và 12 ca cổng EXPLAIN, đều đạt. Các nhóm có ca chung. Kiểm cục bộ thêm Ruff, 42 tệp gốc, compileall theo workflow và build frontend.

Chỉ dùng dữ kiện mẫu và tài khoản thử. Chưa diễn tập mất toàn DB, tải 2/4 worker, chuyển gói mô hình, đánh giá tập độc lập, chạy ML/DL hoặc ASR/OCR. Chưa bật AUTO_MISS, FLEX_V1 hay EXPLAIN thật. M01 đã duyệt trong phạm vi mẫu.
