# Backend/010 · Review trạng thái gói và quyền local

21/12/2026 · Nhánh `fix/backend-010-local-review`, từ `feature/backend-010-model-bundle-gates`/4ccb533. Không merge develop/main. [Thiết kế US1](../specs/backend/010-inference-integration/integration.md).

Khi kho tạm không ghi được hoặc kho gói không truy cập được, readiness trước đây trả `bundle_state=MISSING` dù con trỏ DB vẫn tham chiếu gói đã đăng ký. Hai ca tái hiện đều lỗi trước sửa: expected REGISTERED, observed MISSING.

Đã tách quan sát đăng ký khỏi probe kho: giữ REGISTERED, thêm mã lỗi lưu trữ, không kiểm sâu artifact và không nâng lên VERIFIED khi kho chưa dùng được. Gói thực sự chưa chọn vẫn MISSING; gói bị rút quyền/hết hạn/sai nội dung vẫn INVALID. `runtime_ready` và `private_media_enabled` luôn false theo phạm vi US1. Không thay schema hoặc quyền của API.

Frontend operator bổ sung lý do bằng tiếng Việt cho lỗi kho, quyền, hết hạn và không khớp gói. Ánh xạ theo danh sách cố định, loại trùng, không hiển thị giá trị/code/đường dẫn lạ từ phản hồi. Thông báo bộ suy luận chưa tích hợp vẫn hiện riêng. Owner giữ thông báo chế độ mẫu, không hiển thị phần chẩn đoán operator.

## Bằng chứng kiểm thử

`pytest backend/tests/test_inference_readiness_review.py backend/tests/test_inference_bundle.py backend/tests/test_analysis_lifecycle.py tests/contracts -q -p no:cacheprovider`: **65/65 đạt trong 101,71 giây**, gồm 6 ca mới, 36 ca gói, 15 ca vòng đời phân tích và 8 ca contract. Không có ca bỏ qua trong lượt này. Hai ca lỗi kho đã tái hiện FAIL trước khi sửa, PASS sau sửa.

Frontend: `npm run test:inference-status` **4/4**, `npm run test:api-errors` **8/8**, build/typecheck đạt. Ruff, định dạng Python/Prettier và 42 checksum baseline đạt. Không cài dependency mới, không sửa contract ENG03, agent hoặc training.

## Kiểm HTTPS thực qua Vite

Dùng hai cookie jar tách biệt, system trust và kiểm hostname, không bỏ kiểm TLS. **28 bước request đạt** trên Vite5193 → API8465. Đây là kiểm transport/API, không phải bằng chứng thao tác giao diện.

| Luồng | Quan sát |
|---|---|
| Chưa đăng nhập | Cả readiness owner/operator trả 401 |
| USER | Đọc metadata REGISTERED; truy cập readiness operator trả 401 |
| Operator | Đọc VERIFIED trên gói dựng hợp lệ; cookie STAFF không truy cập được readiness USER |
| Rút role trong phiên | Cùng cookie operator lập tức nhận 403, không có payload trạng thái gói. Cấp lại đúng role thử bằng grant mới thì đọc được; không xóa hoặc hồi sinh bản grant đã rút |
| Kho tạm lỗi | Thay tạm thư mục trống của đúng fixture bằng tệp TEST_ONLY: gói giữ REGISTERED, có INFERENCE_RESOURCES_UNAVAILABLE, không có MISSING_BUNDLE/VERIFIED |
| Gói bị rút/hết hạn | Lần lượt sửa catalog thử: INVALID với BUNDLE_REVOKED, cả hai cờ runtime/private vẫn false |
| Gửi mẫu01 | 202 → COMPLETED/OK minh họa; POST lại cùng khóa trả cùng request_id |
| Mẫu thiếu tín hiệu khi kho suy luận lỗi | Mẫu08 vẫn 202 → COMPLETED/ABSTAIN; ready fixture vẫn 200, không dùng kho thử suy luận thay cho fixture |
| Phục hồi/đăng xuất | Khôi phục nguyên byte catalog/thư mục, gói VERIFIED trở lại; đăng xuất hai realm rồi đọc lại đều 401 |

Mọi can thiệp chỉ trong schema UUID thử và kho TEST_ONLY đã xác nhận synthetic. Các thao tác khôi phục nằm trong finally; lượt kiểm đã kết thúc thành công với faults_restored=true. Không thay public schema, migration, dữ liệu thật, quyền production hoặc HTTPS/CA. Helper/evidence chi tiết ở `artifacts/010-review` ignored, không commit cookie, token, TOTP hoặc metadata tài khoản.

## Review giao diện còn bị chặn

Ambient Codex báo tab `https://localhost:5193/` đang mở. Tuy nhiên sau khởi tạo lại kernel, getBrowser(iab), getTab đúng URL và listBrowsers đều trả **Local browser access is unavailable for this chat**. Đã thử getTab lại sau khi người dùng gửi “Tiếp tục”, vẫn lỗi. Không thể lấy DOM, ảnh hoặc thao tác tab; không có bằng chứng UI mới. Không mở hoặc điều khiển Chrome cá nhân và không dùng runner UI khác thay CUA.

Chưa xác nhận bố cục, focus, thông báo trực tiếp hoặc thao tác click gửi mẫu. Cần khôi phục kênh điều khiển browser của chat rồi tiếp tục kiểm những phần này. Không đóng T003/T005 phần gói thật từ lượt kiểm dựng/API này.

## Preview và bàn giao

Giữ [user](https://localhost:5193/) / [staff](https://localhost:5193/staff/#van-hanh), Vite PID3488/exec38247. API đã khởi động lại đúng tiến trình review sau khi kiểm listener/cmdline; bản mới PID20524/exec14015, helper `artifacts/010-review/serve_resume.py`. Resume đúng schema thử m13 từ private-fixture.json, không migration/reseed/drop schema. Kiểm PID/listener thực trước khi dừng ở lượt sau.

Owner thử `review-010` / `only-a-test-password`; operator/TOTP chỉ trong metadata ignored. Đã khôi phục role operator và catalog hợp lệ để tiếp tục review. Commit/push nhánh sửa rồi nhả nhánh theo Agent.md §5; chờ người dùng review, chưa merge.
