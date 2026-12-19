# Hợp đồng mở rộng đề xuất · 18/12/2026

**003 · Hiện hành** · 12 thao tác Knowledge/feedback gốc đã bật, bổ sung workspace/build và PUT source/proposal. [OpenAPI kèm alias cookie](003-knowledge-release/contracts/knowledge-workflow.openapi.json) · [Quyền và vòng duyệt](003-knowledge-release/workflow.md). Giữ nguyên schema/request/response v4.4; 25/26 thao tác gốc đã mount, models/promote còn ngoài phạm vi.

[Đối chiếu OpenAPI và phần bổ sung 009](009-backend-foundation/contracts/http.md) · [Mô hình dữ liệu](009-backend-foundation/data-model.md) · [Quyền và xóa](009-backend-foundation/lifecycle.md). Các tên assessment_id và request_id cùng chỉ một hồ sơ.

Tài liệu thiết kế cho backend/004–008. Mốc 004 đã có [dịch vụ web cục bộ](../../backend/RUNBOOK.md) gồm 9 đường dẫn. 005 đã mở manifest cho chủ hồ sơ. 006 đã mở bốn thao tác đọc trong một tổ chức. 007 đã mở review dùng chat đã xác nhận theo [phạm vi tích hợp](007-human-review/integration.md). Các API đọc byte và 008 vẫn ở mức đề xuất. Bổ sung cho [26 thao tác nền](../frontend/001-frontend-experience/contracts/api.md), giữ nguyên đường dẫn v1 hiện có. Tiền tố U là /api/v1/deepfake, A là /api/v1/admin. Các đường dẫn trong bảng nối trực tiếp với tiền tố. Thời gian UTC theo RFC 3339. Mã hồ sơ và mã yêu cầu đầy đủ là định danh bất biến, độc lập với mã tình huống. Mã rút gọn trên màn hình chỉ để đọc.

## Phân kỳ

Theo [kế hoạch](README.md), 004 đã có phần web. 005 ưu tiên manifest cho chủ và ghép tại máy. Tài sản từ xa, conversation của chuyên viên, cursor nâng cao, review và dashboard chỉ bật theo điều kiện từng mốc. 008 đo nội bộ trước, dùng cùng đường dẫn của operations/001 cho bản mở rộng với Accept và Vary theo [HTTP](009-backend-foundation/contracts/http.md). Chỉ công bố khi có schema và ca kiểm.

## Quy tắc chung

- Danh tính và vai trò đến từ phiên máy chủ. Không nhận owner_id, reviewer_id hay role do người dùng chỉ định khi ghi. Từ chối mặc định. Tách vai trò chuyên viên hồ sơ (case_reviewer) khỏi reviewer duyệt tri thức. Không cho người dùng tự cấp vai trò nhân viên.
- Mọi thao tác ghi dùng Idempotency-Key theo miền, chủ thể, đường dẫn và phương thức. Lưu dấu kiểm nội dung riêng để so sánh khi gặp lại khóa. Cùng khóa khác nội dung trả 409. Kiểm tra quyền trước khi phát lại kết quả. Với thay đổi trạng thái yêu cầu expected_version. Trong cùng giao dịch, khóa đối tượng, so phiên bản, kiểm quyền, lưu thay đổi và sự kiện. Xung đột trả 409, tải lại trước khi xác nhận tiếp.
- 401 thiếu phiên, 403 thiếu vai trò, 404 không thuộc phạm vi hoặc đã xóa, 410 tệp hết hạn với chủ hợp lệ, 416 Range sai, 422 dữ liệu sai, 429 hoặc 503 có retry_after_s. Lỗi JSON gồm code, message_vi và trace_id. Không trả stack, khóa kho hoặc dữ liệu nhạy cảm. Phản hồi riêng dùng Cache-Control private, no-store.
- Chỉ nhận dữ liệu thật khi chính sách hết hạn đã xác nhận. Xóa đánh dấu tombstone và khóa đọc ngay, hủy luồng, hàng đợi, yêu cầu kiểm tra và token. Worker dọn bản gốc, bản dẫn xuất, chỉ mục và cache theo chính sách, thử lại có giới hạn, báo lỗi tồn đọng. Tải xuống trước đó không thể thu hồi. Ghi log bằng mã giả danh, mục đích, phiên bản, hành động, thời gian và kết quả. Không ghi mật khẩu, email, clip, lời thoại, câu trả lời, cookie hay URL ký.

## 004 · Danh tính và quyền sử dụng

| Phương thức | Vai trò | Đầu vào → đầu ra |
|---|---|---|
| POST U/auth/register | Khách | handle, display_name, password → 201 user_id, display_name. Chuẩn hóa tên, kiểm trùng, chỉ cấp user |
| POST U/auth/login hoặc A/auth/login | Đúng miền đăng nhập | handle, password, otp ở miền nhân viên → 200 hồ sơ tối thiểu, csrf_token và cookie phiên. Cổng nhân viên yêu cầu xác thực bổ sung trước khi cấp phiên |
| GET U/auth/me hoặc A/auth/me | Chính phiên | id, display_name, capabilities, expires_at, csrf_token |
| POST U/auth/logout hoặc A/auth/logout | Chính phiên | 204 vô hiệu phiên, các lần gọi sau trả 401 |
| GET U/assessments/{id}/consents | Chủ | version, scopes, notice_version, history rút gọn |
| PUT U/assessments/{id}/consents/{scope} | Chủ | enabled, expected_version, notice_version → 200 trạng thái, version và receipt_id |

Mật khẩu lưu dưới dạng dẫn xuất Argon2id có salt riêng. Cookie HttpOnly, Secure, SameSite, kiểm CSRF trên ghi. Luân chuyển mã phiên sau đăng nhập, giới hạn thử sai và không phân biệt tài khoản không tồn tại với sai mật khẩu. Không triển khai tài khoản demo ở môi trường thật.

Consent là bản đọc theo (assessment_id, scope). Giá trị enabled thuộc từng scope, version lấy từ consent_heads chung cho hồ sơ, notice_version và changed_at lấy từ biên nhận gần nhất. Biên nhận nối tiếp, không sửa đè. media bao gồm hình, tiếng, lời trích và dữ liệu dẫn xuất của video. chat chỉ là hỏi đáp đã xác nhận. training là ý định sử dụng riêng, cần kiểm quyền nguồn và điều kiện nghiên cứu trước khi xuất tập dữ liệu. Rút training loại khỏi các lượt chuẩn bị sau, không tuyên bố xóa ảnh hưởng khỏi model đã huấn luyện. Góp mã chủ đề dùng scope share_codes riêng của backend/002 khi chốt. Cho rút qua PUT consents/share_codes theo hợp đồng 009. Không tính scope này vào hai quyền xem.

## 005 · Bằng chứng theo thời gian

| Phương thức | Phạm vi | Kết quả |
|---|---|---|
| GET U/assessments/{request_id}/evidence | Chủ | 200 manifest, danh sách Evidence theo thời gian. [Đã mở trên mẫu](../../backend/RUNBOOK.md) |
| GET U/assessments/{id}/assets/{asset_id} | Chủ | 200 hoặc 206 có Content-Type, Accept-Ranges, Content-Range khi đọc một phần |
| GET A/reviews/{rid}/evidence và GET A/reviews/{rid}/assets/{asset_id} | Chuyên viên được giao và media | Cùng kiểu dữ liệu sau khi kiểm liên kết giữa yêu cầu, tài sản và hồ sơ |
| GET A/reviews/{rid}/conversation | Chuyên viên được giao và chat | question_id, nhãn câu hỏi, lựa chọn đã xác nhận. Loại bản nháp, văn bản tự do, dữ kiện bị rút |

Bản triển khai cục bộ trả schema [Manifest](../../backend/app/evidence/media.py) trong OpenAPI, tách khỏi Assessment v4.4. `assessment_id` là request_id đầy đủ, `expires_at` là hạn hồ sơ. `source_sha256` dùng để ghép tệp, không cấp quyền truy cập. Mỗi phần tử `evidence` có `id` dùng làm evidence_id khi phản hồi, nguồn, mốc ms, nhãn, phiên bản, cờ minh họa và `seekable`. Nếu không khớp đoạn, danh sách rỗng và `missing_reasons.content=NO_SEGMENT`. Các đường dẫn tài sản và evidence chuyên viên vẫn đóng. Conversation chuyên viên đã mở ở 007 cho chat được cấp quyền theo đúng bản chốt.

Ví dụ rút gọn của manifest mở rộng cho một clip dựng độc lập với sáu ca chuẩn. Không dùng làm payload Evidence v4.4 hay làm nguồn mốc thời gian của 002. Xem [quy ước 005](005-media-evidence/plan.md).

```json
{
  "assessment_id":"case-a","duration_ms":18000,"synthetic":true,
  "channels":{"video":"available","audio":"missing","sync":"abstain"},
  "evidence":[{"id":"ev-1","kind":"content","source":"MANUAL","illustrative":true,"start_ms":6000,"end_ms":12000,"quality":null,"asset_id":"video-a"}],
  "missing_reasons":{"audio":"NO_TRACK","sync":"NO_AUDIO"}
}
```

Khi có tệp, Asset có sha256, source_sha256, expires_at, content_type, byte_length và assessment_id. Mọi đoạn dùng [start_ms, end_ms) trong thời lượng. Sự kiện MANUAL thiếu thời gian giữ null ở cả hai đầu, không tạo nút tua. Bản đồ nhiệt phải gắn target_class, frame_ms, vùng cắt và gói mô hình. Dạng sóng phải kèm tần số lấy mẫu và độ dài bin. Chỉ báo lệch khi sync_valid=true. Không coi biên độ hoặc mức chú ý là xác suất giả. Kiểm digest trước ghép, khóa nội dung không cùng clip. Không đưa URL kho bền vào JSON. Kiểm quyền lại ở từng lần đọc, cả Range và thumbnail. Khi thu hồi, hủy luồng mở, báo client dừng phát và giải phóng bộ đệm. Không cam kết lấy lại byte đã giao.

## 006 · Điều tra vận hành

| Phương thức | Vai trò | Kết quả cho phép |
|---|---|---|
| GET A/users | operator | subject_ref, biệt danh, created_at, last_case_at, opened_count, finalized_count |
| GET A/cases | operator | case_ref, subject_ref, scenario_code, opened_at, state, action_risk, model_id, release_id, has_timeout |
| GET A/cases/{id} | operator | Thêm p1 nullable, calibration_id, policy_id, số trả lời và các revision gồm thời gian, quyết định, method, calls, card_id và trace_id |
| GET A/cases/{id}/summary | operator | Tệp JSON chỉ gồm case_ref, synthetic, scenario_code, model_id, release_id, p1, revision, decision, review_state |

**Đã triển khai T001–T003** · A là `/api/v1/admin`. Mỗi GET dùng cookie phiên STAFF đã đăng nhập bằng TOTP và vai trò operator còn hiệu lực. Giao diện gửi thêm X-CSRF-Token để phát hiện đổi phiên. Đường dẫn chi tiết và tải xuống dùng case_ref UUID đầy đủ do máy chủ cấp. Không nhận mã tổ chức hay quyền từ trình duyệt. Xem [schema phản hồi](../../backend/app/monitoring/cases.py) và [kiểm quyền](../../backend/tests/test_case_investigation.py).

Hai danh sách giữ `items, truncated`. Dùng subject_ref đầy đủ, q là tiền tố mã giả danh người dùng hoặc mã hồ sơ khi tìm ca. alias là tám ký tự đầu subject_ref. opened_count đếm lượt mở còn truy cập được, finalized_count đếm từng lần chốt của các hồ sơ này. GET cases có thêm scenario_code, opened_from, opened_before, risk, state và has_timeout. Lọc theo khoảng UTC nửa mở. action_risk lấy từ quyết định hiện tại của chính sách đã ghim, thiếu quyết định thì null. model_id là UUID gói đã ghim. answer_count chỉ đếm câu hỏi đã được trả lời. Mỗi revision phân biệt created_at và finalized_at. JSON tóm tắt chỉ chứa chín trường trong bảng, dùng revision hiện tại. Truy vấn mặc định 20 mục, limit từ 1 đến 100.

**US2/m12** · GET cases nhận cursor tùy chọn, thêm `page_cursor`, `next_cursor` nullable, `as_of`, `snapshot_expires_at`. Tập ID chốt trong 10 phút, tối đa 10.000 ca; lọc trước phân trang, đọc lại quyền/chủ/trạng thái sống mỗi trang. Ca mới, kể cả trùng thời điểm hoặc backdate, không gia nhập tập cũ. Cursor giữ kín ID nội bộ và ràng buộc operator/tổ chức/grant/bộ lọc/cỡ trang. Hết hạn hoặc sai phạm vi trả 400 CURSOR; quá tập trả 422 SEARCH_TOO_BROAD, quá 32 tập còn hạn hoặc tổng 120.000 thành viên snapshot/operator trả 429 SEARCH_LIMIT với Retry-After thực. GET users vẫn giới hạn và báo truncated, chưa có cursor. [Chi tiết và kiểm thử](006-case-investigation/integration.md).

**Hoãn T004–T006** · Cursor mờ gắn bộ lọc, phạm vi quyền, mốc as_of và cặp (opened_at, id) giảm dần. Không dùng hash tệp để gộp hai lượt kiểm tra. Dùng snapshot tập ID ngắn hạn khi cursor cần cố định tập kết quả kể cả ca đến muộn cùng thời điểm. Luôn loại ca đã mất quyền hoặc bị xóa. Quyền operator không mở media hoặc chat dù đã có đồng ý. Từ chối truy vấn khác phạm vi tổ chức. Không trả nguyên đối tượng ORM.

## 007 · Xử lý yêu cầu chuyên viên

**Đã triển khai dùng chat đã xác nhận** · [Schema và giới hạn](007-human-review/integration.md). Bản này chưa phục vụ media từ xa. Mọi phản hồi dùng private, no-store và kiểm cookie/CSRF theo miền; claim, resolve và quyền đọc đều kiểm vai trò case_reviewer. Hàng chờ và lịch sử có giới hạn, trả truncated; không hỗ trợ cursor.

| Phương thức | Vai trò | Hành vi |
|---|---|---|
| POST U/assessments/{id}/reviews | Chủ | revision, expected_version → 201 review_id, state=PENDING, version. So expected_version của phiên xác minh đã chốt, cần ít nhất một quyền xem có dữ liệu còn hạn |
| GET U/assessments/{id}/reviews | Chủ | Các mốc trạng thái theo revision và kết quả đã đóng |
| DELETE U/assessments/{id}/reviews/{rid} | Chủ | If-Match theo phiên bản → 200 CANCELLED |
| GET A/reviews | case_reviewer | Hàng chờ tối thiểu, ca đã giao cho mình. Không có dữ liệu kênh |
| POST A/reviews/{rid}/claim | case_reviewer | expected_version → 200 ASSIGNED, gán người đang đăng nhập |
| POST A/reviews/{rid}/resolve | Người được giao | expected_version, outcome, reason → 200 CLOSED, tạo thông báo cho chủ đúng revision |

Review(review_id, assessment_id, revision, reviewer_id, state, version, created_at, closed_at). Ràng buộc duy nhất có điều kiện trên (assessment_id, revision) khi PENDING, ASSIGNED hoặc CLOSED. Cho phép yêu cầu lại sau hủy bằng mã mới, không tạo lần hai sau CLOSED. PENDING → ASSIGNED → CLOSED. PENDING hoặc ASSIGNED → CANCELLED khi chủ hủy, mở sửa, xóa hoặc rút quyền xem cuối cùng. Khóa cùng thứ tự hồ sơ → phiên xác minh → quyền → yêu cầu để tránh hai người cùng nhận. Kiểm trạng thái và revision ngay trước ghi. Khi đang xử lý, chỉ đọc nếu người được giao còn vai trò, hồ sơ tồn tại, đúng revision, còn đúng scope và chưa hết hạn. Đóng, hủy hoặc mất phân công làm mất quyền ngay.

Outcome gồm AGREE, FLAG_ERROR, INSUFFICIENT. Reason gồm VERIFY_SOURCE, MISSING_SIGNAL, WRONG_CONTEXT, SECRET_REQUEST, PAYMENT_REQUEST. Không ghi đè P1 hay tự phát hành thẻ. Thông báo qua outbox chống lặp theo review_id và version. Từ chối ghi nhận xét văn bản tự do trong bản đầu.

## 008 · Sức khỏe và truy vết

Mở rộng GET A/monitoring/overview và GET A/monitoring/traces/{trace_id} của operations/001 cho operator, không tạo endpoint song song. Tham số from, before, device, model_id, synthetic. Cửa sổ UTC nửa mở theo thời điểm mở hồ sơ, tách thiết bị, môi trường và gói. Trả as_of, partial, missing_sources, services, denominators, current_model, candidate_model và số đếm. Lọc trace theo quyền và loại mọi nội dung cá nhân.

- Số hồ sơ đếm theo request_id dù chưa chốt. Khi phân nhóm theo kết quả chốt chỉ lấy lần cuối mỗi hồ sơ, báo riêng nhóm chưa chốt. Tổng lượt chốt theo revision. Tách attempts, explain_calls, timeout_events, affected_cases, retries, duplicate_events. Khử trùng theo event_id trước khi tổng hợp.
- P95 sắp tăng và lấy phần tử hạng ceil(0,95 × n), chỉ dùng mẫu có duration_ms hợp lệ. Không có quan sát thì trả null kèm mẫu số 0. Coverage từng kênh là số ca có kênh dùng được trên số ca đã quan sát kênh đó. Báo riêng số không quan sát được.
- Khi mất heartbeat trả partial=true, giữ as_of cuối, không kết luận dịch vụ khỏe. Lỗi diễn giải dùng quy tắc dự phòng trong ngân sách một lượt. Không tự chuyển model. Diễn tập lỗi và quay lui trong môi trường thử, kiểm quyết định ghim của hồ sơ cũ.

## Backend/008 đã tích hợp

Hai GET monitoring giữ JSON v4.4 và thêm biểu diễn ops-v2 qua Accept, cùng đường dẫn; `/web` là gateway cookie STAFF. [Chi tiết](008-system-monitoring/integration.md) · [OpenAPI riêng](008-system-monitoring/contracts/monitoring.openapi.json) · [Bằng chứng](../../reports/backend-008.md). Tách lứa hồ sơ với từ chối trước tiếp nhận, lần chốt với ca, lỗi với ca ảnh hưởng và retry với duplicate; n/missing/partial là một phần hợp đồng. Không công bố bộ đếm dựng như nguồn thực. Candidate, promote/rollback và tải 2/4 worker chưa nghiệm thu.

## Backend/003 US3 đã tích hợp

[Tích hợp](003-knowledge-release/integration.md) · [OpenAPI](003-knowledge-release/contracts/manual-knowledge.openapi.json) · [Manifest schema](003-knowledge-release/contracts/manual-manifest.schema.json). Hai GET mới: U/assessments/{request_id}/knowledge cho chủ và A/knowledge/manual/releases cho STAFF operator/editor/reviewer/publisher; alias /web dùng cookie. Giữ P1 và pin, thu hồi áp dụng cả bộ cũ, alias không tạo fact/MATCH. Không suy bộ thủ công đã hoàn thành quy trình US1/US2 còn hoãn.
