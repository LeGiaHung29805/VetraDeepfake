# Backend/001 · T008–T009 · Sẵn sàng và tải

20/12/2026 · Nhánh `feature/backend-001-readiness-load-control`, từ develop `529fe4c`. Không thay agent/training, không merge develop/main. Trạng thái **PARTIAL_SYNTHETIC**: đã triển khai và kiểm đường mẫu; nghiệm thu US3 thật **BLOCKED** do chưa có backend/010 T005 và gói được duyệt từ training/004. Không dùng điểm mô phỏng thay suy luận thật.

## Thay đổi

- `Runtime` nhận cấu hình riêng cho chế độ, số worker, hàng đợi, thời gian thử lại và thư mục probe; kiểm biên khi khởi động. Chế độ `real` trả503 trước khi cấp request_id và không chạy worker mẫu.
- Ready và giao dịch tiếp nhận cùng kiểm gói ghim, chính sách hạn lưu, byte của mẫu và công cụ. Tạo MP4/MOV/WebM tổng hợp 16×16/0,2giây, chạy FFprobe và giải mã thật bằng FFmpeg. Dọn ngay sau kiểm. Cache chỉ kết quả thành công theo danh tính công cụ, khóa tránh nhiều yêu cầu cùng khởi động probe.
- Thử ghi/đọc/xóa tại thư mục riêng ngoài frontend trước nhận mới. Đây là workspace cho probe, **chưa phải kho media riêng của người dùng**, không xác nhận ACL/S3/tenant trên production. Đối chiếu 009 T022 và adapter/kịch bản thu hồi riêng có sẵn; không mở upload cá nhân.
- Hàng đợi có giới hạn chung trong DB dưới advisory lock; 429/Retry-After khi đầy. Khôi phục intent cũ trước kiểm phụ thuộc và giới hạn, giữ request_id/hạn lưu. Tăng worker bằng1/2/4 luồng giải mã trong một tiến trình; maintenance chỉ một luồng; heartbeat có danh tính riêng. Không suy ra hiệu năng nhiều máy/process từ số này.
- Telemetry008 ghi đúng số worker cho HTTP, từ chối, worker và heartbeat. Không thêm bảng/cột; giữ m12/72 bảng hiện có. Giới hạn cấu hình phải thống nhất giữa các instance dùng chung hàng đợi.
- Frontend kiểm ready trước mở ý định mới; lỗi 429/503 hiện ngay trong hộp hạn lưu, khóa gửi theo Retry-After, giữ key khi thử lại. Polling giữ hồ sơ đã được tiếp nhận khi gặp lỗi tạm thời, giãn lần hỏi và không POST lại. 401/403/404 vẫn dừng/kiểm lại quyền. Phản hồi proxy không phải JSON giữ trạng thái lỗi thay vì báo nhận thành công.

## A20 · Cùng tải cho1/2/4 worker

[Artifact đã lược](backend-001-load.json). CPU Windows, PostgreSQL local, cùng bundle/manifest, sáu video mẫu lặp hai lần,12 yêu cầu, gửi cách50ms, queue16, không tính lần ready lạnh. Ngân sách P95 total60.000ms khai báo bằng hằng số trước đo, chỉ dùng cho fixture local. Thời gian lấy từ sự kiện HTTP/worker008, không từ thời lượng pytest. `wait` hiện tính từ lúc API nhận yêu cầu đến lần worker đầu chạy nên gồm kiểm đầu vào và chờ; `total` tới commit kết quả, có thời gian chờ. P95 nearest-rank, không cộng hai P95 thành total.

| Worker | Nhận/hoàn tất | Lỗi/timeout | n/missing | P95 wait (ms) | P95 xử lý (ms) | P95 total (ms) |
|---|---|---|---|---|---|---|
|1|12/12|0/0|12/0|18355|1766|19673|
|2|12/12|0/0|12/0|9972|2070|12043|
|4|12/12|0/0|12/0|6614|2053|8015|

Cả ba lần không có HTTP429/503 trong workload đo. Kiểm quá tải riêng:8 yêu cầu cạnh tranh, capacity2, đúng2 nhận/6 bị429, không vượt số job; retry intent đã nhận vẫn cùng hồ sơ. Đóng kết nối PostgreSQL thật của schema thử ở ready và ngay trước INSERT nhận mới:503/Retry-After, không ghi dở dang, job đã chờ còn nguyên; sau phục hồi xử lý được cả job cũ và mới. Đây là fault injection trên kết nối riêng, không dừng cụm DB hoặc kiểm sự cố mạng toàn hệ thống.

RAM chỉ là high-water RSS của tiến trình API/worker chung; chưa đo RAM tiến trình con FFmpeg, GPU hoặc inference thật. n12 nhỏ và một máy có tải nền; chưa xác nhận SLO sản xuất hoặc chọn cấu hình triển khai dựa trên bảng này. A20 thật/010 IN07 và kho media thật vẫn BLOCKED, không tuyên bố toàn bộ A20 đạt.

## Kiểm chứng

- Load: `pytest backend/tests/test_analysis_load.py -q -p no:cacheprovider` →6/6,88,44s; tạo artifact ignored từng cấu hình, lỗi/từ chối và phân bố có cỡ mẫu.
- Hồi quy lifecycle/load lỗi/008/contract phân tích:20/20,130,06s; loại ba lần đo đã chạy. Worker pool/decoder lỗi mới:3/3,7,77s.
- Giám sát hệ thống/kho riêng/toàn bộ contracts:14/14,97,27s. Các lượt có ca trùng, không cộng thành một lượt tổng.
- Sau sửa scope metadata cho mọi HTTP: ca capacity/rejection4 worker1/1 đạt12,15s; kiểm lại giám sát/toàn bộ contracts12/12 đạt89,69s. Không cộng các ca trùng.
- Frontend API errors:4/4; build/TypeScript đạt. Ruff, định dạng,42 checksum gốc và xuất lại OpenAPI không đổi hợp đồng wire.
- Hai tiến trình HTTPS riêng Vite5192→FastAPI8464, kiểm chain/hostname với chứng chỉ có sẵn, không cài CA: đăng nhập, ready200, ngừng sẵn sàng503, queue429/Retry-After2, retry cùng mã trước/sau hoàn tất, poll tạm503 rồi COMPLETED/ABSTAIN; thử lại ý định từng bị429 nhận202.
- **Review UI trực tiếp chưa chạy**: công cụ Codex trả `Local browser access is unavailable for this chat`, inventory không có browser. Không mở Chrome cá nhân, không thay kiểm chứng HTTP bằng tuyên bố UI đã đạt.

## Còn lại và tái lập

T008 cần kho media thật/phân quyền theo hồ sơ và010 T005 trên bundle được duyệt. T009 cần đo lại cùng corpus inference thật, thiết bị, ngân sách vận hành và lỗi có tải thực theo010 IN07. Hai task giữ mở với phần đã có bằng chứng, không sửa training để vượt phụ thuộc.

Dùng Python venv hiện có, chạy các lệnh pytest trên lần lượt vì migration chạm quyền schema public; các ca DB tự tạo/dọn schema riêng trong vetra_test. Chạy `npm --prefix frontend run test:api-errors` và `npm --prefix frontend run build`. Xem cấu hình trong `.env.example` và RUNBOOK; artifact đầy đủ nằm ignored ở `artifacts/001-load-{1,2,4}.json`.

Preview thử nghiệm trong worktree này: https://localhost:5192/#dang-nhap, tài khoản `review-001`, mật khẩu `only-a-test-password`; chỉ schema tạm, không có dữ liệu thật. Backend8464 và Vite5192 giữ chạy để review, worker mẫu đã bật lại; cấu hình fault đều tắt. Không dùng tài khoản này cho môi trường public/production.
