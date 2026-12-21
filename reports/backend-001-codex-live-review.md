# Backend/001 · Review trực tiếp trong Codex

20/12/2026 · `fix/backend-001-codex-live-review` từ develop574729c. **TESTED_UI / TESTED_SYNTHETIC**. Sau khi khởi động lại Codex, browser iab đã kết nối được. Chỉ dùng tab trong Codex và tài khoản mẫu trong schema riêng, không mở Chrome cá nhân.

## Khôi phục preview

Tab cũ giữ lỗi import/HMR từ lúc dịch vụ dừng. Khi reload, trang lỗi kết nối bị chặn theo data URL; tạo tab mới trên cùng browser iab theo API được hỗ trợ, sau khi bật lại dịch vụ, đã tải và đăng nhập được. Không vượt cảnh báo chứng chỉ hoặc thay chính sách browser. Khởi động lại cụm PostgreSQL15 có sẵn và API/Vite5192/8464; không init/restore/migrate public, cài dependency hay CA. Dùng schema review cũ và chứng chỉ sẵn có. Viewport mặc định, không tuyên bố kiểm responsive/trình đọc màn hình.

## Những luồng đã thao tác thật

| Luồng | Quan sát | Kết quả |
|---|---|---|
| Đăng nhập/gửi mẫu01 | Mở danh sách, xem hạn lưu, xác nhận gửi, nút gửi/hủy khóa khi busy, mở hồ sơ Nhờ chuyển tiền | PASS |
| Queue đầy | Giữ mẫu02 QUEUED, capacity1, gửi03 nhận429 trong modal; thông báo rõ, countdown2giây và nút retry khóa rồi mở | PASS |
| Giữ lỗi qua làm mới nền | Modal/thông báo429 vẫn còn sau hơn30giây; sự kiện REJECTED được đối chiếu có tuổi52,3giây. Ẩn/hiện browser vẫn giữ modal và thông báo503 | PASS |
| Dịch vụ chưa sẵn sàng | Tạm chặn gate, thử lại03 nhận503/Retry-After2 trong modal; mở gate và worker rồi retry tạo hồ sơ03 thành công | PASS |
| Escape | Khi đang giữ phản hồi sau commit, Escape không đóng modal; trước khi gửi, Escape vẫn đóng được | PASS |
| Mất phản hồi sau commit | Tạm giữ202, xác minh DB đã có đúng một jobQUEUED rồi dừng đúng tiến trình API thử. UI báo lỗi và giữ thao tác retry. Khởi động lại, retry08 mở đúng request_id cũ; tổng số hồ sơ không tăng thêm | PASS |
| Gián đoạn khi polling | Dừng API lúc08 đang chờ; UI giữ mã/khối hồ sơ. Khi API chạy lại, tự cập nhật sang Video thiếu tín hiệu, hết lỗi và kết quảABSTAIN | PASS |
| Kiểm lại bản sửa | Lặp mất phản hồi với14: UI báo chưa rõ tiếp nhận, nút thử lại khóa theo countdown5giây, nút đóng ghi Đóng thông báo. Đóng, mở lại14 và gửi vẫn mở cùng request_id, không tạo thêm hồ sơ | PASS |
| Hoàn tất | Sau bật worker,14 tới kết quả; không còn alert. DB xác nhận COMPLETED, đúng một P1, retry không tăng số hồ sơ | PASS |

Mất kết nối được tạo bằng cách dừng riêng API fixture sau khi transaction tiếp nhận đã commit và trước gửi body202; không chỉ thay thông điệp giả trong DOM. Proxy trả500 khi socket bị ngắt. Các controls giữ worker/gate/phản hồi chỉ nằm ở helper ignored, không đưa endpoint điều khiển thử vào sản phẩm. Các lỗi mạng và locator trong lúc trang chuyển là một phần thao tác thử; không tuyên bố console sạch trong lúc cố ý ngắt dịch vụ.

## Lỗi tìm được và sửa

Trước sửa, sau mất phản hồi202 UI ghi “Không thể xử lý yêu cầu” và nút “Hủy gửi”, trong khi backend đã có job. Cách diễn đạt này có thể khiến người dùng tưởng chắc chắn thất bại hoặc đóng modal sẽ hủy job.

- Chỉ tại POST/analyze, phân loại lỗi chưa có xác nhận thành ACCEPTANCE_UNCONFIRMED phía client: mạng/timeout, proxy5xx và lỗi lưu trữ không bảo đảm biết kết quả commit. Giữ lỗi trước tiếp nhận có mã rõ (queue, bundle, decoder, policy...) và thời gian Retry-After gốc.
- Thông báo mới: “Chưa rõ mẫu đã được nhận hay chưa. Hãy thử gửi lại để kiểm tra cùng yêu cầu.” Dùng khoảng chờ gốc hoặc5giây trước retry, kể cả proxy500. Giữ key đang có, không POST tự động.
- Khi có lỗi, nút đóng ghi Đóng thông báo. Thao tác này chỉ đóng hộp, không biểu thị đã hủy yêu cầu trên server. Đã kiểm đóng rồi mở lại vẫn cùng hồ sơ trong phiên hiện tại.

Không đổi API/backend/schema/retention/quyền hoặc kết quả kỹ thuật; code lỗi mới chỉ dùng phía client. Không thay agent/training hoặc mở upload riêng. Khả năng khôi phục key sau tải lại toàn bộ trang/đóng trình duyệt không nằm trong bằng chứng này; không tuyên bố có lưu key bền vững.

## Kiểm tự động và bàn giao

- `npm run test:api-errors`: **8/8** gồm phản hồi mất sau commit, retry cùng key, lỗi gate giữ lý do/Retry-After, timeout và STORAGE chưa rõ commit. Ca mới đã đỏ khi chưa có adapter, sau sửa đạt.
- `npm run build`:TypeScript/Vite đạt. Prettier các tệp sửa, git diff --check và42 checksum gốc đạt.
- `pytest tests/contracts -q -p no:cacheprovider`: **8/8,11,61s**, hợp đồng wire giữ nguyên. Không đo lại tải hoặc chạy training.

Tóm tắt fixture ignored ở artifacts/001-review/ui-review-summary.json; metadata/baseline/mã hồ sơ chi tiết ở các tệp ui-lost-response*.json, không commit. Cả hai lần mất202 đều đối chiếu mã thật từ DB với URL UI, cuối cùng0 hồ sơ phát sinh thêm do retry và1 P1/hồ sơ.

Giữ tab Codex tại hồ sơ14 đã phục hồi, preview https://localhost:5192/. API fixture PID25020/exec30256 và Vite exec83928; kiểm listener/cmdline trước khi dừng. Controls cuối blocked=false,drain=true,poll_outage=false,hold_accepted_s=0. Không tự dừng preview khi bàn giao. Nhánh sửa được push để review; chưa merge develop/main. T008–T009 nghiệm thu inference/kho media thật vẫn BLOCKED010/gói được duyệt; kết quả UI mẫu không đóng các phụ thuộc đó.
