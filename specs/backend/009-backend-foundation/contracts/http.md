# Ranh giới HTTP và đề xuất tương thích

**Nền m11 · T021–T024** · [Hợp đồng API](backend.openapi.json) và [hợp đồng web](web.openapi.json), công bố tại `/openapi.json` và `/web/openapi.json`. Không sửa hiện vật ENG03 v4.4. Phản hồi mở rộng có schema đóng, lỗi validation dùng Error và không phản chiếu input; native cookie và alias web khai báo Origin/CSRF khi ghi. Monitoring thêm khai báo 406 cho thương lượng không được hỗ trợ, phản hồi JSON mặc định giữ nguyên. [Tích hợp hạn/biên nhận và phạm vi models/promote đang chặn](../integration.md).

**003 US1/US2 · m10** · Đã mount đủ 12 thao tác tri thức/feedback theo schema gốc; bốn extension phục vụ biên tập và build riêng. [OpenAPI máy đọc](../../003-knowledge-release/contracts/knowledge-workflow.openapi.json) có đường gốc bearer và alias cookie/CSRF. [Luật quyền, version và publish](../../003-knowledge-release/workflow.md).

[OpenAPI ENG03 v4.4](../../../../contracts/ENG03_OpenAPI_v4.4.json) là chuẩn gốc. [Bảng 004–008](../../contracts-v2.md) và phần mở rộng bên dưới là đề xuất. Đã bật xác thực và quyền 004, phân tích 001 cùng [xác minh 002](../../002-verification-policy/integration.md) trên môi trường mẫu. Tên tệp contracts-v2.md là vòng thiết kế, không đổi tiền tố URL. U = `/api/v1/deepfake`, A = `/api/v1/admin`.

## 1. Giữ đường cơ sở

| Chủ trì | Giao diện gốc | Đầu ra cần kiểm |
|---|---|---|
| 001 | GET U/health, GET U/ready | Vai trò user, chỉ trả trạng thái. Health 200 khi tiến trình sống và đã xác thực. Thiếu DB, kho hoặc gói cần thiết thì ready 503 theo Error. |
| 001 | POST U/analyze, GET và DELETE U/jobs/{request_id}, GET U/assessments | Media → 202 Accepted và Location theo giao thức. GET 200 Assessment hoặc Page. DELETE 202 Receipt. |
| 002 | POST U/verify/start, POST U/verify/answer, GET U/verify/sessions/{session_id} | Start hoặc Turn → 200 Session. GET không làm phát sinh lượt. |
| 002 | POST U/verify/finalize, POST U/feedback | Finalize → 200 Assessment, Feedback → 200 Receipt. |
| 003 · editor | POST A/knowledge/sources, POST A/knowledge/scan, GET A/knowledge/scan/{job_id}, POST A/knowledge/proposals | Receipt, ScanResult 202 rồi 200, Card. job_id quét nguồn khác request_id. |
| 003 · reviewer | GET A/knowledge/proposals, POST A/knowledge/test, POST A/knowledge/review, POST A/feedback/review | Danh sách Card, Report, Card, Receipt. Không trao quyền case_reviewer. |
| 003 · publisher | GET A/knowledge/releases, POST A/knowledge/publish, POST A/knowledge/revoke, POST A/knowledge/rollback | Danh sách Release, Release, Receipt, Release. |
| operations/001 và 008 · operator | POST A/models/promote, GET A/monitoring/overview, GET A/monitoring/traces/{trace_id} | Receipt, Monitoring, Trace. Xác minh approved_by với bằng chứng duyệt phía server. |

26 thao tác trên 24 đường dẫn. Cả 26 thao tác kế thừa bearerAuth, kể cả health và ready. Nếu cần kiểm tiến trình nội bộ khi mất dịch vụ xác thực, tách probe hạ tầng khỏi API này. Đối chiếu x-required-role theo từng thao tác và kiểm quyền đối tượng trong giao dịch. Mọi POST/DELETE của bản gốc cần Idempotency-Key. Tất cả ghi nghiệp vụ mở rộng kể cả PUT cũng dùng khóa. Với đăng nhập không phát lại cookie từ cache, buộc xác thực lại cho phiên mới. Lỗi chung theo Error, thời gian UTC, nội dung riêng private, no-store.

## 2. Các điểm cần đối chiếu với client cũ và mới

| Vấn đề | Xử lý đề xuất và phép thử |
|---|---|
| Phiên cookie ở 004 và bearer gốc | Lớp web cùng nguồn giữ cookie phiên, kiểm CSRF, ánh xạ sang bearer nội bộ ngắn hạn đúng realm và actor. Backend kiểm hiệu lực auth_id tại mỗi lần dùng. Chặn header giả danh từ trình duyệt. Không tự thêm cơ chế cookie vào OpenAPI gốc. ID02, CT01. |
| Session thiếu question_id, Turn không có stop/reopen, Assessment không có lịch sử | Dùng giao diện đọc bổ sung và lệnh tường minh bên dưới. Client cũ không đoán ID từ chữ, không gửi op lạ. CT02–CT04. |
| Page có next_cursor nhưng GET assessments chưa khai báo đầu vào cursor | Đề xuất thêm query cursor và limit trong tài liệu kế tiếp. 20 mặc định, 1–100. Client cũ chỉ dùng trang đã nhận. CT05. |
| Assessment và Xai43 thiếu nội dung để phát video | Manifest riêng của 005, liên kết bằng R và evidence_id. Kiểm hết hạn trước khi phát, không tự nhúng base64 vào Assessment. EV01–04. |
| Finalize.share_codes không có phiên bản quyền. UI cho rút sau chốt | Thêm xác nhận theo phiên bản quyền bên dưới. Không dùng training hay chat thay thế. CT06–CT07. |
| Summary không có cờ mô phỏng, Monitoring và Trace đóng schema | Tách môi trường thật và mẫu. Với 008 dùng phiên bản phản hồi thương lượng trên cùng đường dẫn. CT08. |
| case_ref vừa là đầu vào Media vừa là mã hiển thị vận hành | Ghi đầu vào tùy chọn thành client_case_ref riêng tư sau kiểm định. case_ref vận hành do server cấp, không dùng để cấp quyền. CT09. |

Không sửa các schema có `additionalProperties:false` trong hiện vật gốc. Đề xuất một bản OpenAPI kế tiếp tách file, giữ nguyên đường dẫn cũ. Với Monitoring và Trace mở rộng, yêu cầu `Accept: application/vnd.vetra.ops-v2+json`, đáp ứng đúng Content-Type và Vary: Accept. Mặc định application/json luôn theo v4.4. Trước khi bật thêm endpoint, header hoặc query phải có schema máy đọc và ca kiểm cả client cũ lẫn mới. Phần thiếu ở bản mẫu thuộc T021.

## 3. Hợp đồng bổ sung cho chủ hồ sơ

Các phản hồi của ứng dụng dưới tiền tố `/web` có thêm dữ liệu hiển thị Vee. API bearer giữ hợp đồng ENG03 và schema context hiện hành. Xem [bảng ánh xạ](../../../frontend/001-frontend-experience/vee-live-states.md).


Các mã {id} đều là request_id đầy đủ, {sid} là session_id. Không truyền owner_id. GET không tạo phiên. Trường có dấu ? được bỏ qua nếu không có. Không nhận trường ngoài danh sách.

| Đề xuất | Dữ liệu vào | Kết quả |
|---|---|---|
| GET U/verify/sessions/{sid}/context | Phiên đang còn hạn | 200 request_id, session_id, version, state, asked_count, stopped, current_question?, pending_proposal?, facts, revision, finalized, consent_version, expires_at |
| POST U/verify/sessions/{sid}/stop | expected_version, client_event_id | 200 Session, EARLY_STOPPED. Chỉ dừng hỏi chủ động. |
| POST U/verify/sessions/{sid}/reopen | expected_version, client_event_id, revision | 200 Session với revision mới. Dừng quyền review cũ trong cùng giao dịch. |
| GET U/assessments/{id}/revisions | cursor?, limit? | 200 items theo revision giảm dần, next_cursor?. Mỗi mục có revision, parent_revision?, action, reason_codes, evidence_ids, changed_fact_codes, policy_version, release_id?, finalized_at?, availability. |
| GET U/assessments/{id}/summary | Không có body | 200 tóm tắt cho chủ theo cùng danh sách trường an toàn của 006. Nếu chưa có quyết định thì bỏ trường tương ứng. |
| PUT U/assessments/{id}/consents/share_codes | enabled, expected_version của consent_heads, notice_version | 200 version, enabled, receipt_id. Cho rút ngay. Bật lại chỉ cho phép chốt tiếp theo, không tự tạo đóng góp từ bản cũ. |

Dùng [JSON Schema của phản hồi context](context.schema.json) cho phiên còn hạn. Kiểm thêm ở service rằng ordinal khớp asked_count, mã thuộc danh mục đã ghim, các fact_id và fact_code không trùng, mọi phụ thuộc còn hiệu lực trong cùng R. Khi hết hạn, GET context trả 409 SESSION_EXPIRED. Metadata EXPIRED chỉ có ở GET sessions gốc.

Ví dụ dữ liệu dựng của GET context sau khi nhận đề xuất, trước confirm. Lời nhập không có trong phản hồi.

```json
{
  "request_id": "example-01",
  "session_id": "s-01",
  "version": 1,
  "state": "ACTIVE",
  "asked_count": 1,
  "stopped": false,
  "current_question": {"question_id": "Q1", "reason_code": "PAY", "ordinal": 1},
  "pending_proposal": {"proposal_id": "P7", "items": [{"code": "PRESS", "value": "YES"}]},
  "facts": [],
  "revision": 1,
  "finalized": false,
  "consent_version": 0,
  "expires_at": "2026-12-19T00:00:00Z"
}
```

Với đề xuất, chỉ nhận text dài 1–350 ký tự theo Propose của v4.4. Từ chối chuỗi chỉ có khoảng trắng. Mỗi fact trả cho chủ gồm fact_id, code, value, confirmed và depends_on là danh sách ID còn hiệu lực. Hiển thị câu bằng question của Session cùng version. Nếu hai lần đọc lệch version thì tải lại. Khi đề xuất còn chờ, cần confirm hoặc reject trước chốt. Với quick phải so question_id hiện hành, chặn câu đã đóng.

**Bỏ qua hội thoại** · Đề xuất header `Verification-Mode: MANUAL_ONLY` trên POST U/verify/start với body Start gốc khi người dùng tắt trợ lý trước khi mở xác minh. Mặc định theo chính sách nếu vắng header. Tạo phiên EARLY_STOPPED, asked_count=0 và không phát câu. Vẫn cần session_id để chốt theo Finalize. Nếu phiên đã tồn tại, start chỉ trả trạng thái hiện tại. Muốn dừng dùng lệnh stop với version, không thay đổi phiên ngầm bằng header. Ghi lựa chọn này vào dấu kiểm chống lặp. Đã kiểm chế độ này trong backend/002 trên môi trường mẫu.

**Chốt và đồng ý** · Giữ body Finalize gốc. Đề xuất thêm hai header `Consent-Version` và `Notice-Version` khi yêu cầu share_codes=true. So cả version của phiên lẫn quyền dưới khóa. Nếu thiếu thông tin đồng ý, không tạo hay bật đóng góp. Trong chế độ tương thích cũ vẫn chốt được hướng dẫn và giữ góp mã tắt, client phải đọc quyền thực tế để hiển thị. Với client mới, yêu cầu cả hai header khi chọn góp mã, sai phiên bản trả 409. Chọn false luôn loại đóng góp hiện hành, ghi biên nhận nếu đổi quyền. Lưu phiên bản thông báo tại thời điểm xác nhận. Phát lại lần chốt cũ sau rút không bật lại.

**Điều kiện lỗi** · 400 thiếu khóa hoặc sai cấu trúc, 401 phiên đăng nhập không hợp lệ, 403 sai vai trò, 404 ngoài phạm vi hoặc hồ sơ đã xóa, 409 xung đột phiên bản, sai bước hoặc sự kiện khác nội dung, 422 tham chiếu hoặc giá trị không hợp lệ. Phiên xác minh hết hạn trả trạng thái EXPIRED khi đọc metadata trong hạn hồ sơ, không trả ngữ cảnh. Ghi vào phiên này bị 409. Tệp hết hạn chỉ trả 410 cho người có quyền biết. 416 áp dụng khi Range sai sau kiểm quyền. 429/503 kèm thời gian thử lại nếu biết. Không phản chiếu lời nhập trong lỗi.

**Chống lặp** · Canonical hóa JSON theo schema và thứ tự khóa ổn định. Tính MAC bao gồm tham số nghiệp vụ và header ảnh hưởng quyền. Với multipart dùng digest byte thực và trường đã chuẩn hóa, bỏ boundary truyền tải. Cùng khóa và cùng ý định trả cùng mã, trạng thái nghiệp vụ gốc sau lọc quyền. Cùng khóa khác ý định trả 409. Cùng tệp với khóa mới là lần kiểm tra mới. Khi đã xóa chỉ cho phát lại biên nhận DELETE cùng chủ, cùng khóa còn hạn qua sổ xóa. Mọi lần đọc nội dung trả 404. Xem [ca kiểm](../quickstart.md).

## 4. Phạm vi nền m06 và tiêu chí mở rộng

Mốc m06 trước đây có 23 đường dẫn, gồm 11 thao tác gốc của 001–002. Sau T021–T024, hợp đồng API có 58 đường dẫn, hợp đồng web có 57; V4.4 vẫn giữ 26 thao tác trên 24 đường dẫn. Đã gọi qua HTTP đủ 26 thao tác; 25 có nhánh thành công và models/promote chỉ có nhánh bị chặn 503. [Biên bản hiện tại](../../../../reports/backend-009-completion.md) ghi riêng bằng chứng và giới hạn; các dòng HTTP01–03 dưới đây là tiêu chí dùng để kiểm.

| Ca | Cần kiểm trước khi đóng 009 T021 |
|---|---|
| HTTP01 | Đối chiếu toàn bộ 11 thao tác gốc với v4.4 và phản hồi thực, gồm lỗi, Content-Type, Location, bearer, vai trò và khóa ghi. Kiểm limit/cursor, Verification-Mode, Consent-Version và Notice-Version cả khi có và vắng. 12 thao tác tri thức và 3 thao tác vận hành còn chờ. |
| HTTP02 | Với 004 khai báo Origin khi ghi, Idempotency-Key, cookie theo miền khi cần, CSRF cho logout và PUT, OTP cho nhân viên. Đối chiếu response đăng ký, login, me và consent với [runbook](../../../../backend/RUNBOOK.md). Hai logout trả 204 không body. Thành công và lỗi phải có schema đúng loại. |
| HTTP03 | Context tham chiếu schema riêng, stop/reopen trả Session, revisions có items và next_cursor tùy chọn. Hai POST yêu cầu Idempotency-Key. Kiểm 401/403/404/409/422 theo trường hợp và lỗi thiếu khóa 400. So dữ liệu thật trả về với schema, không chỉ so tên đường dẫn. |

11 thao tác mở rộng có body JSON thành công đang công bố schema rỗng khi rà. Bổ sung mô hình phản hồi và kiểm bằng payload sai kiểu hoặc thiếu trường bắt buộc. Tài liệu lớp /web cần mô tả Origin, cookie và CSRF cho ghi. Không suy từ thiếu mô tả rằng server miễn kiểm quyền.

GET summary cho chủ còn đề xuất. Giao diện đọc hạn và tình trạng dọn của T022 cũng chưa bật. Khi bổ sung, công bố phiên bản, kiểm schema và cập nhật số thao tác độc lập với mốc 23 đường dẫn ở trên.

## 5. Monitoring backend/008

Đã nối hai GET monitoring gốc và lớp cookie STAFF `/web`; không sửa Monitoring/Trace v4.4. Với Accept `application/vnd.vetra.ops-v2+json`, trả schema Ops* có mẫu số, null/lý do thiếu và trace tối thiểu. Có Vary: Accept, no-store, 406 khi không thể thương lượng. Operator/MFA và tổ chức kiểm mỗi lần đọc; không nhận org_id hoặc ROLE từ query. GET cùng nguồn không cần CSRF; Authorization bị chặn trên lớp `/web`. [Hợp đồng máy đọc](../../008-system-monitoring/contracts/monitoring.openapi.json), [quy tắc cửa sổ và tương thích](../../008-system-monitoring/integration.md). Phần kiểm kê cũ ở mục 4 là mốc lịch sử; kiểm kê hiện tại nằm trong tests/contracts/test_backend_compatibility.py. Không suy hai GET này đã nghiệm thu toàn bộ operations/001.

## 6. Bộ thủ công backend/003

Hai GET bổ sung manual-v1 dùng schema Manual*, bearer USER/STAFF đúng realm hoặc alias /web dùng cookie cùng nguồn. Không nhận org_id/role; kiểm quyền mỗi lần đọc, no-store, lỗi Error. [OpenAPI máy đọc](../../003-knowledge-release/contracts/manual-knowledge.openapi.json) · [Tích hợp](../../003-knowledge-release/integration.md). Các đường knowledge/publish/revoke/rollback đầy đủ chưa bật; CLI thủ công là đường quản trị riêng, có xác thực TOTP. Không đổi component/response ENG03 v4.4.
