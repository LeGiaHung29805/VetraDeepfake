# Tích hợp 007 với giao diện chuyên viên

19/12/2026 · Phạm vi triển khai từ develop 742ca0d trên nhánh feature/007-human-review.

## Nguồn và phân quyền

Bản này tiếp nhận review khi bản chốt hiện hành còn hạn và có ít nhất một dữ kiện chat đã xác nhận cùng quyền chat. Chỉ chiếu fact_code và lựa chọn YES/NO/UNKNOWN từ decision_facts của đúng revision. quick giữ question_id đã cấp; dữ kiện confirm từ lời nhập có question_id=null. Nhãn câu hỏi ưu tiên question_bank của đúng question_bank_version đã ghim. Khi ngân hàng mẫu default-v1 chưa có hàng, dùng từ vựng cố định của 002; phiên bản khác thiếu nhãn giữ mã dữ kiện, không ghép nhãn của bản khác. Conversation trả question_bank_version. Không suy ID từ nhãn. Không trả lời nhập, đề xuất chưa xác nhận, dữ kiện đã rút, transcript, tài khoản hoặc khóa kho.

Backend/005 hiện ghép video tại máy, chưa phục vụ byte từ xa. Vì vậy quyền media không tạo nguồn xem trong bản 007 này. Sources.media_available mặc định false là điểm nối adapter 005 sau khi có chính sách lưu, tài sản còn hạn và EV01–04. Cùng một Sources dùng cho cấp/rút quyền, lệnh review và dọn định kỳ. Cờ training và share_codes không được dùng thay quyền xem. Không gia hạn tài sản.

## HTTP đang mở

U = /api/v1/deepfake; A = /api/v1/admin. Dùng cookie USER hoặc STAFF của 004. STAFF đăng nhập bằng TOTP và phải có case_reviewer hiện hành. Ghi yêu cầu Origin cùng nguồn, X-CSRF-Token và Idempotency-Key. Không nhận người xử lý, chủ hoặc tổ chức từ payload. Schema phản hồi được công bố riêng trong /openapi.json, không sửa 26 thao tác ENG03.

| Thao tác | Đầu vào và kết quả |
|---|---|
| POST U/assessments/{id}/reviews | revision, expected_version của phiên đã chốt → 201 Review |
| GET U/assessments/{id}/reviews | History gồm items, truncated, revision, session_version, eligibility |
| DELETE U/assessments/{id}/reviews/{rid} | If-Match là version review, dạng số hoặc strong ETag → Review CANCELLED |
| GET A/reviews | limit mặc định 20, tối đa 100 → items, truncated |
| POST A/reviews/{rid}/claim | expected_version của review → ASSIGNED |
| POST A/reviews/{rid}/resolve | expected_version, outcome, reason theo hợp đồng → CLOSED |
| GET A/reviews/{rid}/conversation | Chỉ chuyên viên đang được giao, đúng revision và quyền chat → Conversation |

Review chứa review_id, revision, state, version, created_at, closed_at, cancel_reason và outcome nullable. Outcome có outcome, reason, resolved_at. History trả tối đa 100 mục mới nhất. eligibility có can_request, reason và sources.chat/media. reason thuộc READY, NOT_FINALIZED, NO_VIEWABLE_SOURCE, ALREADY_REQUESTED. Hàng chờ chỉ lộ review_id, revision, state, version, created_at; gồm PENDING trong tổ chức và ASSIGNED của chính mình. Chưa hỗ trợ cursor; báo truncated để tiếp tục sau khi xử lý các mục hiện có.

## Giao dịch và mở rộng

Khóa theo hồ sơ → phiên xác minh → consent_heads → review. Kiểm lại vai trò sau khi chờ khóa. Chỉ mục one_review đã có từ m04 bảo vệ một yêu cầu PENDING/ASSIGNED/CLOSED theo (request_id,revision); CANCELLED cho phép tạo mã mới. m07 chỉ thêm chỉ mục hàng chờ và lịch sử, không viết lại bản chốt hoặc thay thời hạn lưu. Adapter tương thích của nền 009 gọi cùng state machine 007.

Claim, resolve, hủy và tạo đều ghi outbox bằng tham chiếu. Resolve ghi review_outcomes, CLOSED và REVIEW_CLOSED trong cùng giao dịch; khóa R, version, PK outcome và biên nhận lệnh ngăn tạo kết quả/thông báo thứ hai. Không sửa P1, snapshot tự động hoặc tri thức. Bản đầu hiển thị thông báo bằng việc đọc trạng thái trên giao diện, chưa gửi email hay gọi dịch vụ ngoài.

Mở sửa, xóa và mất nguồn cuối hủy ngay trong giao dịch tương ứng. Thu hồi vai trò hoặc hết hạn còn được đối chiếu khi đọc hàng chờ/lịch sử và bởi sweep định kỳ. Quyền đọc luôn kiểm tại từng lần gọi, không chờ sweep. Hủy do điều kiện thay đổi được commit riêng trước lệnh tiếp theo để lỗi 409 không làm phục hồi một yêu cầu đã mất hiệu lực. Sau CLOSED không mở lại chat; chủ vẫn xem ý kiến kèm revision cũ.

## Giao diện

Trên HTTPS, chủ mở Tùy chọn hồ sơ, cấp quyền chat rồi Gửi yêu cầu chuyên viên. Có thể hủy và xem trạng thái, ý kiến theo từng bản. #chuyen-vien dùng phiên STAFF riêng, nhận ca từ hàng chờ, xem chat được cấp quyền và chọn nhận định/lý do có cấu trúc. Không có trường nhận xét tự do. Khi ẩn, đổi phiên hoặc lỗi quyền, xóa chi tiết; khi quay lại, kiểm lại. Trang đang mở kiểm lại mỗi 15 giây. Giữ lựa chọn nhận định trong cùng review/version khi kiểm lại, xóa khi đổi người hoặc gửi xong. HTTP vẫn quyết định quyền ngay cả khi giao diện chưa đến kỳ cập nhật.

[Đặc tả](spec.md) · [Hợp đồng chung](../contracts-v2.md) · [Kiểm thử API](../../../backend/tests/test_human_review.py) · [Đua giao dịch](../../../backend/tests/test_review_races.py) · [Chromium](../../../frontend/tests/human-review.mjs).
