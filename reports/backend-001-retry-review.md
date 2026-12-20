# Backend/001 · Rà luồng gửi mẫu và thử lại

**Cập nhật20/12/2026:** đã kết nối và review trực tiếp các luồng trong Codex; xem [báo cáo mới](backend-001-codex-live-review.md). Các ghi nhận BLOCKED dưới đây là trạng thái lượt trước.

20/12/2026 · Nhánh `fix/backend-001-sample-retry-review` từ `feature/backend-001-readiness-load-control`/`27f516a`. Không merge develop/main; không thay agent/training/backend/database hoặc chứng chỉ.

## Kết quả và giới hạn

**Chưa hoàn tất review UI trực tiếp.** Đã yêu cầu mở https://localhost:5192/#dang-nhap qua open_in_codex, công cụ trả queued. CUA được khởi tạo lại sau inactivity, nhưng inventory có browsers rỗng và lỗi `Local browser access is unavailable for this chat`; createBrowserTab iab cũng trả cùng lỗi. Người dùng đã mở tab và yêu cầu thử lại; kiểm lại vẫn không có kết nối browser. Không thao tác Chrome cá nhân, không cài thêm browser/CA hoặc dùng HTTP để tuyên bố UI đã kiểm.

## Hai lỗi phát hiện khi rà mã

1. Focus/pageshow/visibility và timer30giây gọi refresh qua cùng runner, có thể abort command đang gửi, tăng epoch khiến bỏ phản hồi thành công, hoặc xóa thông báo429/503 trong modal. Bỏ đồng bộ nền khi có command hoặc hộp xác nhận gửi mẫu; giải phóng active controller sau khi command hiện tại kết thúc. Thông báo đổi phiên qua BroadcastChannel và kiểm quyền ở từng API vẫn hoạt động.
2. Nút hủy khóa khi gửi nhưng sự kiện cancel của dialog vẫn gọi close trực tiếp. Escape có thể đóng modal trong lúc request đã tới máy chủ, gây hiểu nhầm đã hủy. Ngăn hành vi đóng mặc định; chỉ đóng bằng Escape khi hết busy, thống nhất với nút hủy.

Đây là các lỗi xác định từ mã; chưa xác minh thao tác focus/Escape trong browser do giới hạn kết nối trên. Không đổi hợp đồng HTTP, key, quyền, hạn lưu hoặc kết quả kỹ thuật.

## Kiểm chứng đã chạy

- `npm run test:api-errors`:4/4 đạt, gồm429/key,503 không JSON/Retry-After, metadata thời gian lỗi và phản hồi200 không JSON.
- `npm run build`:TypeScript/Vite đạt. Prettier hai tệp, git diff --check và42 checksum gốc đạt. Không cài dependency.
- HTTP hai tiến trình thật Vite5192→FastAPI8464 trên schema thử riêng: đăng nhập, ready200,503 trước tiếp nhận,429 khi queue đầy/Retry-After2giây, retry cùng intent trước/sau hoàn tất, poll503 rồi COMPLETED/ABSTAIN, gửi lại ý định từng bị429 thành202.
- Mất phản hồi202: client đóng response trước đọc body sau khi máy chủ tiếp nhận, gửi lại cùng key vẫn nhận request_id khớp Location cũ. Không tạo ý định mới để xử lý lỗi này. Chỉ video mẫu, kiểm chain/hostname bằng chứng chỉ sẵn có; không ảnh hưởng dữ liệu public. Bằng chứng local ignored ở artifacts/001-review/http-review.json, helper tạo prefix key mới cho từng lượt.

## Chờ kiểm trực tiếp trong Codex

Sau khi kết nối browser của phiên chat hoạt động: đăng nhập `review-001`/`only-a-test-password`, mở mẫu/xem hạn/gửi, ép queue đầy rồi quan sát thông báo và countdown trong modal; quay lại cửa sổ và chờ timer trong lúc đang gửi/chờ retry; thử Escape khi busy và sau khi idle; tạo mất phản hồi202, retry cùng mã và giữ hồ sơ khi polling lỗi. Không đánh dấu những ca này đã đạt chỉ từ build hoặc HTTP.

Preview giữ chạy tại https://localhost:5192/#dang-nhap, API8464; Vite phục vụ hai sửa lỗi mới qua HMR. Helper ở artifacts/001-review dùng schema tạm từ lượt trước, controls đã tắt lỗi và bật worker trở lại. Chờ người dùng review nhánh fix; nhánh này gồm cả commit nền001 chưa merge develop.
