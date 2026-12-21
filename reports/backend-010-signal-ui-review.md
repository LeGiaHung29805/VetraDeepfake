# Review 010 · Chi tiết kỹ thuật trong Codex

21/12/2026 · Nhánh `fix/backend-010-signal-ui-review` từ `feature/backend-010-channels-fusion-results`/fdf2007. Không merge develop/main. [Phạm vi US2](backend-010-us2.md).

Đã nối được browser Codex và review trực tiếp bằng DOM, ảnh và thao tác giao diện. Tab cũ trắng do frontend đã dừng; chạy lại Vite5194/API8466, resume đúng schema thử cũ trong vetra_test/m13, không migration hoặc reseed hồ sơ cũ. Tab cũ giữ trang lỗi nội bộ nên mở tab mới trong cùng browser Codex. Không Chrome cá nhân, không cài CA hoặc thư viện.

## Hai lỗi đã sửa

1. **Không mở được chi tiết khi phiên xác minh chưa có hoặc đã hết hạn.** Nút Tùy chọn hồ sơ trước đây chỉ ở các bước đã có ngữ cảnh. Đã quan sát ca COMPLETED bị lỗi mở phiên và không có nút mở chi tiết. ServiceCase bổ sung lối mở ở trạng thái chưa có ngữ cảnh/hết hạn; giữ kiểm chủ hồ sơ tại API. Đã kiểm lại trên ca TEST_ONLY: backend/002 vẫn từ chối UNSUPPORTED_PIN nhưng người sở hữu đọc được kết quả kỹ thuật.
2. **Báo sai nguyên nhân chưa hỗ trợ.** Verification coi UNSUPPORTED_PIN như xung đột phiên bản thông thường. Nay giải thích hồ sơ chưa hỗ trợ mở phiên xác minh và chỉ chỗ xem Chi tiết kỹ thuật; không chạy nhánh tải lại do xung đột. Các lỗi 409 khác giữ cách xử lý hiện hành. Đã quan sát thông báo mới trên chính hồ sơ TEST_ONLY.

Không sửa API, hợp đồng, schema, thuật toán Fusion, luật quyết định, agent hoặc training. Không biến thông báo thành cho phép mở phiên chưa được hỗ trợ.

## Giao diện đã kiểm

| Tình huống | Quan sát trực tiếp |
|---|---|
| Mẫu B3 cũ | Điểm mẫu0,79; hai kênh NOT_RECORDED, không dựng q hoặc tham số Fusion |
| Mẫu NONE cũ | Không có điểm hiệu chuẩn; không có tín hiệu dùng được; giữ nhãn minh họa |
| B1 dựng | Hình có q80%; giọng thiếu NO_VOICE; P1 null, không hợp nhất một kênh |
| B2 dựng | Hình thiếu NO_FACE; giọng DEGRADED/q0% và LOW_QUALITY; P1 null |
| NONE dựng | NO_FRAMES/NO_TRACK; P1 null, không giả điểm bằng0 |
| B3 giới hạn dựng | Hình DEGRADED/q20%, giọng q70%; điểm mẫu0,79; không giả thông số Fusion |
| B3 numeric TEST_ONLY | Điểm0,96555 từ compose/Fusion với logit cố định; q80% mỗi kênh; nhãn kiểm thử dựng; 002 chưa hỗ trợ vẫn xem được chi tiết |
| Mất kết nối | Dừng riêng API8466, bấm Cập nhật: hiện lỗi, không giữ số cũ như kết quả đọc mới. Resume API cùng schema, thử lại phục hồi |
| Quyền và dữ liệu cũ | Đăng xuất, đăng nhập chủ khác, mở URL hồ sơ cũ: Không tìm thấy hồ sơ; không hiện lại điểm. Sau đó trả về tài khoản review ban đầu |
| Bàn phím/bố cục | Enter mở Chi tiết kỹ thuật; Escape đóng modal và trả focus về nút mở. Modal680×619,2 nằm trong viewport mặc định, có cuộn nội dung |

Bốn ca trạng thái được seed thêm trong schema thử, mọi prediction minh họa có model_version TEST_ONLY_UI. Ca numeric thứ năm dùng gói synthetic inference-test đã có, accept/claim/compose/complete chỉ trong helper thử. Chúng kiểm hiển thị/truyền dữ liệu, **không phải chạy model trên video hoặc kết quả nghiên cứu**. Không thay các P1 cũ. Không kiểm viewport mobile hoặc mọi lỗi thiết bị trong lượt UI này.

## Kiểm thử và giới hạn

- **13/13 backend/contracts đạt29,45s**: test_inference_signals.py và tests/contracts. Quyền, bất biến P1, kiểm gói mới còn chặn và API tương thích đều qua.
- **16/16 frontend đạt**: signals4, status4, API errors8. Build/typecheck đạt; build3,50s. Prettier hai tệp bằng CLI có sẵn với single-quote/no-semi/print-width100/end-of-line auto;42 checksum baseline và git diff checks qua. Không thêm dependency hoặc test chỉ kiểm cấu trúc nút; luồng lỗi/nút được tái hiện rồi kiểm lại bằng browser thật.
- Đối chiếu toàn bộ **8 P1 trước/sau review:0 trường thay đổi**. Helper/log chỉ ở artifacts/010-us2 ignored: ui-regression.txt, ui-frontend-tests.txt, ui-p1-check.json, seed_ui.py, seed_inference_ui.py và private-ui-cases.json.

Giao diện nói rõ chưa lưu thông số hợp nhất và không tính lại từ P1. Lưu/đọc variant, g và metadata Fusion còn thuộc T010; native adapter và clip/gói tham chiếu T006/T009 vẫn BLOCKED. Lượt review này không đóng các task đó, không mở upload riêng hoặc runtime mô hình thật.

## Bàn giao local

[Preview Codex](https://localhost:5194/) vẫn chạy, tab mới giữ mở ở Chi tiết kỹ thuật ca numeric TEST_ONLY; các trạng thái khác qua Lịch sử. Owner `review-010-us2` / `only-a-test-password`. API8466 PID25688/exec1957, Vite5194 PID1656/exec74189; kiểm listener/cmdline trước dừng ở lượt sau. Helper resume artifacts/010-us2/serve_resume.py không DDL hoặc reseed. Preview5193 cũ không bị sửa.

Push nhánh sửa, đối chiếu remote rồi detached worktree để nhả nhánh theo Agent.md §5; giữ cây E đang có thay đổi của người dùng. Tiếp theo nhận gói/tham chiếu duyệt cho phần thật hoặc triển khai T010 khi được yêu cầu.
