# Mô hình PostgreSQL cho một lần kiểm tra

**Trạng thái local hiện tại:** backend/010 bổ sung inference_results và generation guard, hai public schema vetra/vetra_test đã ở m14, mỗi schema73 bảng gồm alembic_version. [Bàn giao và bằng chứng](../../../reports/backend-010-backend-handoff.md). Các mục theo revision dưới đây mô tả từng lần bổ sung, giữ số liệu lịch sử.

## Bổ sung m11 · Hợp đồng và vòng đời

Thêm hai bảng, tổng public 70 gồm alembic_version. `retention_policy_heads(environment,retention_policy_id,version)` chọn chính sách; app chỉ đọc, đổi chính sách bằng bản mới vì dòng policy bất biến. `recovery_state(singleton,instance_id,state,checkpoint,updated_at)` giữ định danh bộ dữ liệu và gate LOCKED/READY; chỉ migrate được ghi, app/worker đọc để khóa phục vụ và lease.

Policy bổ sung notice_version cùng deletion/backup/receipt TTL có CHECK cửa sổ. `analysis_requests.retention_snapshot` là JSONB theo schema đóng, có fingerprint/notice version và hạn tuyệt đối, giới hạn 8 KiB và bất biến sau ghi. Chỉ mục partial hỗ trợ backfill các dòng NULL theo request_id, SKIP LOCKED và giao dịch mỗi lô; không quét toàn bảng ở từng lô. Thiếu chủ hợp lệ thì dừng. Không sửa P1 hoặc phiên bản ghim.

`deletion_jobs` thêm updated_at, receipt_expires_at và backup_expires_at; chỉ mục theo chủ giả danh/thời gian và hạn biên nhận. Mặc định/trigger tương thích writer trước m11. 202 chỉ là biên nhận nhận việc; VERIFIED là đối soát trực tuyến, còn hạn bản sao riêng. Cursor biên nhận ràng buộc chủ/tổ chức/limit/mốc chụp và hết hạn 10 phút. [Hợp đồng và diễn tập](integration.md).

## Bổ sung m10 · Quy trình tri thức

Thêm knowledge_source_registry (namespace/connector), knowledge_scan_jobs (lease/generation/checkpoint), knowledge_workflow_cards (draft/provenance/privacy/test), knowledge_release_builds (artifact/hash/head version) và knowledge_workflow_events (audit/replay nhỏ). Tái dùng toàn bộ ku_*/proposal_tests/knowledge_base/question_bank/manual_release_heads; không tạo kho kiến thức song song. Tổng 68 bảng public gồm alembic_version. Composite FK org/source, unique org/document và chỉ mục queue/history/expiry bảo vệ luồng nhiều tổ chức. [Thiết kế đầy đủ](../003-knowledge-release/workflow.md) · [Migration](../../../backend/migrations/versions/m10_knowledge_workflow.py).

[Phạm vi](spec.md) · [Hợp đồng ngữ cảnh](contracts/context.md) · [Quyền và xóa](lifecycle.md) · [Thứ tự migration](plan.md)

**Khóa chính của nghiệp vụ là `request_id`.** Một lần tiếp nhận tạo một hồ sơ. Trong hợp đồng 004–008, `assessment_id` là tên khác của chính khóa này. Kết quả kỹ thuật, phiên, hướng dẫn, chốt và rà soát là các bản ghi con khác nhau. Không có bảng “trí nhớ người dùng” dùng chung cho mọi video.

```mermaid
erDiagram
    principals ||--o{ analysis_requests : owns
    analysis_requests ||--|| ku_pins : freezes
    analysis_requests ||--o| p1_assessments : measures
    analysis_requests ||--o{ media_assets : protects
    analysis_requests ||--o{ evidence_items : identifies
    analysis_requests ||--o{ content_events : observes
    analysis_requests ||--o| verification_sessions : resumes
    verification_sessions ||--o{ verification_turns : records
    verification_turns ||--o{ fact_versions : confirms
    analysis_requests ||--o{ decision_snapshots : revises
    decision_snapshots ||--o{ decision_facts : cites
    fact_versions ||--o{ decision_facts : supports
    decision_snapshots ||--o| finalizations : seals
    finalizations ||--o{ case_reviews : requests
    analysis_requests ||--o{ consent_receipts : authorizes
    finalizations ||--o| topic_contributions : permits
    ku_releases o|--o{ ku_pins : selects
    ku_releases ||--o{ release_items : contains
    knowledge_base ||--o{ release_items : supplies
```

## Quy ước và bất biến

- Tên trong bảng là mô hình logic đích. Đối chiếu m01–m06 với [runbook](../../../backend/RUNBOOK.md) trước khi bổ sung migration. PK là khóa chính, U là duy nhất, FK là khóa ngoại, dấu ? là trường cho phép rỗng. R viết tắt cho `request_id`, S cho `session_id`, V cho `revision`. ID nội bộ mới dùng UUID sinh phía máy chủ, mã phiên bản và mã nghiệp vụ dùng text có danh mục. Thời gian là timestamptz UTC, khoảng nửa mở. Phiên bản ghi là bigint không âm. Điểm là số hữu hạn. Hash tệp SHA-256 lưu 32 byte. Luôn có thời điểm tạo.
- Tất cả bảng con chứa R đều trỏ về analysis_requests. Định danh con có thể là UUID duy nhất toàn hệ thống nhưng vẫn cần U(R,id) để FK ghép luôn kiểm cùng hồ sơ. Bảng dùng S có FK (R,S). Bảng gắn quyết định có FK (R,V). Dùng FK trì hoãn đến commit cho vòng tham chiếu giữa phiên, lượt và snapshot. Tạo snapshot đầu trước khi tạo S nếu cần. Cấm nối bằng hash, alias hiển thị, tên file hay mã tình huống. Mỗi yêu cầu thuộc đúng một chủ trong tổ chức. Bản đầu có thể dùng một tổ chức nội bộ.
- Khóa ngoại và CHECK xử lý bất biến trong dòng. Khác dòng như thời lượng, quyền, phiên đang mở và quan hệ phụ thuộc được kiểm trong giao dịch khóa dòng cha. Thu hồi quyền ghi trực tiếp ngoài vai trò module. Không cho tài khoản ứng dụng sở hữu schema. Xóa đặc quyền theo thứ tự con trước cha, không cascade xuyên sang KB hay chủ khác.
- Chỉ JSON có schema, giới hạn kích thước và phiên bản cho cấu hình biến đổi, XAI rút gọn, danh sách mã đã kiểm. Không dùng JSON cho quyền, liên kết đa hồ sơ, trạng thái hoặc toàn bộ transcript. Tệp, tensor, ảnh mặt, âm thanh và bí mật không vào bản ghi hồ sơ.

## 1. Danh tính, nhận việc và phiên bản

| Quan hệ | Khóa, trường và điều kiện |
|---|---|
| principals | PK principal_id, org_id, realm USER/STAFF, handle_norm, display_name, password_hash, status. U(org_id,realm,handle_norm), U(org_id,principal_id). Gán mã subject_ref ngẫu nhiên riêng cho tra cứu. |
| role_grants, auth_sessions | Vai trò theo principal_id, org_id, role, valid_from, revoked_at?. Phiên đăng nhập có PK auth_id, FK principal, realm, token_digest U, expires_at, revoked_at?, mfa_at? cho nhân viên. Không dùng S để đăng nhập. |
| model_bundles, model_pointers | PK bundle_id, manifest_hash U, pipeline_id, model_version, transform_version, calibration_version?, nhánh, đích, digest từng thành phần, approval_ref, synthetic. Bất biến. Pointer PK environment, bundle_id FK, version. Chỉ chuyển cả gói. |
| analysis_requests | PK R, FK (org_id,owner_id) → principals, trace_id, case_ref hệ thống U, client_case_ref?, idempotency_key đã băm có khóa, digest nội dung yêu cầu, source_sha256, state, deadline, created_at, expires_at, deleted_at?, version, synthetic, retention_policy_id. U(org_id,owner_id,idempotency_key). Không unique trên source_sha256. |
| ku_pins | PK/FK R, bundle_id FK, policy_version, release_id?, question_bank_version, index_version?, locale, environment, fallback_version. Ghi cùng giao dịch nhận. Không release thì dùng bộ mặc định đã định danh, không tự chuyển sang release mới. Khi có release, kiểm FK ghép khớp toàn bộ bộ ba phiên bản. |
| job_leases | PK/FK R, generation tăng mỗi lần nhận, worker_id?, lease_until?, heartbeat_at?, attempt, available_at. Chỉ worker có generation hiện hành, chưa quá hạn, state RUNNING mới được hoàn tất. |
| idempotency_records | PK (realm,actor_id,method,resource_key,key_digest), payload_mac, response_kind, result_id, result_version?, expires_at. resource_key gồm đường dẫn đã gắn ID. Chỉ giữ tham chiếu an toàn, không lưu body, cookie hoặc token trả về. |

**Trạng thái job** · QUEUED → RUNNING → COMPLETED hoặc FAILED. Khi hết lease, nếu còn hạn và còn lượt thử thì chuyển lại QUEUED với thế hệ mới. Quá hạn hoặc hết lượt thì FAILED. Xóa khi chưa xong đặt CANCELLED và deleted_at. Xóa sau khi hoàn tất đặt deleted_at độc lập với trạng thái nghiệp vụ. Mọi truy vấn phục vụ phải lọc deleted_at và expires_at trước.

## 2. Bằng chứng và kết quả bất biến

| Quan hệ | Khóa, trường và điều kiện |
|---|---|
| media_stream_snapshots | PK (R,stream_no), kind, codec, duration_ms, time_base, pts_origin, width?, height?, status, reason?, expires_at. Thiếu kênh ghi lý do, không dựng stream có dữ liệu. |
| media_assets | PK (R,asset_id), kind, object_ref nội bộ U, source_sha256, sha256, content_type, byte_length, expires_at, purge_state. Cùng digest nguồn với R. Dẫn xuất không sống lâu hơn nguồn theo mặc định. |
| extracted_features | PK (R,extractor_version,part_id), mask, asset_id?, expires_at. Chỉ giữ tham chiếu tạm tới kho riêng. |
| model_predictions | PK (R,branch,model_version), channel, logit?, calibrated_score?, calibration_version?, quality?, latency_ms, status, reason?. Phải khớp bundle đã ghim. Thiếu hiệu chuẩn thì không điền calibrated_score. |
| p1_assessments | PK/FK R, mode, status, strategy?, score?, target?, category?, calibration_version?, reason?, xai_json?, committed_at. Chỉ INSERT khi có kết quả cuối. Không UPDATE/DELETE bằng vai trò thông thường. Điểm nếu có thuộc [0,1], cần đích và calibration tương ứng. |
| evidence_items | PK (R,evidence_id), source, start_ms?, end_ms?, label, quality_codes, asset_id?, extractor_version, illustrative, xai_meta?. FK (R,asset_id). Hai mốc cùng rỗng với MANUAL không định thời hoặc 0 ≤ start < end ≤ duration. frame_ms riêng cho ảnh. Khi dọn tệp, giữ mã căn cứ và trạng thái thiếu trong hạn hồ sơ. Giữ dòng metadata tài sản ở trạng thái PURGED và xóa object_ref sau đối soát. object_ref chỉ rỗng ở trạng thái này. |
| content_events, event_evidence | PK (R,event_id), source ASR/OCR/MANUAL, actor_code, target_code, label, polarity, confidence?, start_ms?, end_ms?, extractor_version, conflict_group?, alias_card_version?. Bảng nối PK (R,event_id,evidence_id) có hai FK ghép. Không trộn tự khai vào nguồn trích xuất. |
| p2_shadow_assessments | Bản v3.5 nếu đã có chỉ đọc trong miền tương thích. Cài mới dành tên, không cần tạo bảng rỗng. Không ghi P2 hay trả xác suất lừa đảo. |

| mode | status cuối dự kiến | strategy | Phạm vi |
|---|---|---|---|
| B3 | OK hoặc DEGRADED có lý do | M3 hoặc M4 | Ít nhất một kênh bị can thiệp. Chỉ có category nếu có đầu bốn lớp được duyệt. |
| B1 / B2 | DEGRADED | M1 / M2 tương ứng | Chỉ hình / chỉ tiếng. Trong [010](../010-inference-integration/contracts/inference.md) bản đầu, score và category rỗng. Muốn trả điểm phải chứng minh ánh xạ hiệu chuẩn riêng đúng nhánh và đích. |
| NONE | ABSTAIN | null | Từ chối chấm, score và category rỗng, có lý do. |

Không ghi PENDING hoặc FAILED thành kết quả hợp lệ. Khi trả trạng thái tạm hoặc lỗi, ánh xạ theo Technical của v4.4. Không sinh fusion ngoài B3. Không điền 0 thay cho dữ liệu thiếu.

## 3. Phiên riêng và lịch sử quyết định

| Quan hệ | Khóa, trường và điều kiện |
|---|---|
| verification_sessions | PK S, U(R), U(R,S), FK R → p1_assessments, state, version, asked_count, stopped_at?, current_revision, expires_at. Một phiên logic trong suốt đời hồ sơ, 0 ≤ asked_count ≤ 3. |
| asked_questions | PK (R,S,question_id), U(S,ordinal), ordinal 1–3, question_bank_version, intent_code, reason_code, issued_version, answered_turn_id?. U(S,intent_code) chống hỏi lại cùng ý. Câu đang chờ tối đa một. Lưu closed_version? và close_reason? cho skip, stop, chốt hoặc mất điều kiện để phân biệt với câu chưa trả lời. |
| verification_turns | PK (R,S,turn_id), U(S,client_event_id), U(S,version_after), op, payload_mac, question_id?, status, supersedes_id?, version_after, result_revision, receipt_id. FK cùng phiên cho quan hệ thay thế. Mỗi thao tác được nhận ghi một dòng kể cả finalize. |
| fact_proposals | PK (R,S,proposal_id), source_turn_id FK, codes, state PENDING/CONFIRMED/REJECTED/EXPIRED, resolved_turn_id?. Chỉ giữ mã và lựa chọn đề xuất. Một đề xuất chờ tại một thời điểm. codes gồm cặp mã và giá trị chuẩn hóa duy nhất theo mã. |
| fact_versions | PK (R,fact_id), S, turn_id FK, fact_code, value YES/NO/UNKNOWN, source SELF_REPORT, proposal_id?, previous_fact_id?, effective_from, effective_until?. FK tới lượt xác nhận hoặc quick. Hiệu lực theo [version đầu,version cuối). Không trùng khoảng cho cùng (R,fact_code). |
| fact_dependencies | PK (R,parent_fact_id,child_fact_id). Hai FK tới fact_versions cùng R. Cha có trước con. Cấm chu trình. Chỉ khai báo quan hệ thực sự cần để diễn giải câu trả lời. |
| decision_snapshots | PK (R,V), parent_revision?, S?, session_version?, action, reason_codes, policy_version, hit?, card_id?, card_version?, trigger, created_at. FK R → p1_assessments và (R,parent_revision) → bản trước. V bắt đầu 1, tăng tuần tự dưới khóa R. Bản đầu có thể có trước S. Bất biến. |
| decision_facts, decision_events, decision_evidence | Ba bảng nối PK (R,V,fact_id), (R,V,event_id), (R,V,evidence_id). Mỗi bảng có FK tới snapshot và bản ghi nguồn cùng R. Ghi cả căn cứ phủ định và xung đột cần giải thích. |
| finalizations | PK (R,V), S, turn_id, finalized_at, include_explanation, share_codes, method, receipt_id U. FK (R,V) → snapshot và (R,S,turn_id) → lượt chốt. Bất biến. Số lần chốt đếm bảng này. |
| explanation_calls | PK (R,purpose), purpose EXPLAIN, V, reserved_at, status, grounded?, elapsed_ms?. Dành cho tương lai, hiện không tạo dòng. Không lưu prompt, đoạn hội thoại hoặc khóa nhà cung cấp. |

Xem [quy tắc khôi phục](contracts/context.md) về khác biệt giữa version, revision và lần chốt.

## 4. Quyền, phản hồi và chuyên viên

| Quan hệ | Khóa, trường và điều kiện |
|---|---|
| consent_heads, consent_scopes | PK R với version chung cho cả hồ sơ. Trạng thái PK (R,scope), enabled, last_receipt_id. Các scope media, chat, training, share_codes mặc định tắt. |
| consent_receipts | PK receipt_id, U(R,receipt_id), U(R,version,scope), enabled, notice_version, changed_at, actor_id, operation_id. Chỉ nối thêm tới khi hết hạn. |
| feedback_events | PK event_id, R, V, target, reason, evidence_id?, consent_ref?, review_state, version, expires_at. FK tới quyết định và bằng chứng cùng hồ sơ. Không tự cho phép góp mã. |
| topic_contributions | PK R, V, receipt_id, topic_code, evidence_group, release_id?, eligibility_version. FK tới lần chốt và biên nhận đồng ý cùng R. Tối đa một đóng góp đang hiệu lực. Chỉ nội bộ được nối ngược. |
| kb_candidates | PK candidate_id, topic_code, evidence_group, dictionary_version, count, intake_state, screened_by?. U theo nhóm mã và phiên bản. Dựng từ đóng góp hợp lệ, không lưu ID cá nhân. Trạng thái chỉ để phân luồng, quyết định duyệt ở ku_proposals. |
| case_reviews | PK review_id, (R,V) FK → finalizations, reviewer_id?, state, version, created_at, closed_at?, cancel_reason?. U có điều kiện (R,V) khi PENDING/ASSIGNED/CLOSED. CANCELLED cho phép gửi lại nếu vẫn đủ điều kiện. |
| review_outcomes | PK/FK review_id, outcome, reason, resolved_at. Mã theo [007](../contracts-v2.md). Ghi cùng giao dịch đóng và thông báo qua outbox. |

## 5. Tri thức được duyệt và vận hành

| Quan hệ | Khóa, trường và điều kiện |
|---|---|
| ku_sources, ku_cursors | PK source_id, host, owner, rights_ref, rights_scope, provider_allowed mặc định false, expires_at, status. Cursor PK/FK source_id, checkpoint, lease_token, lease_until. |
| ku_documents | PK document_id, U(source_id,external_id,revision_hash), fingerprint, redacted_body?, privacy_state. Bản sửa là dòng mới. |
| ku_proposals, proposal_tests | PK proposal_id, document_id FK, version, editor_id, reviewer_id?, applicability, contraindications, evidence_refs, review_state. Test PK test_ref, proposal_id, version, input_hash, positive, negative, passed. Sửa nội dung vô hiệu kết quả duyệt cũ. |
| knowledge_base, question_bank | PK (card_id,version), reason_code, locale, approved_text, source_revision, expires_at, required_codes, excluded_codes, aliases. Câu hỏi PK (question_id,version), rule_id, prerequisites, prompt, answer_map. Không sửa bản đã xuất. |
| ku_releases, release_items | PK release_id, parent_id?, manifest_hash U, kb_hash, questions_hash, index_hash, question_bank_version, index_version, published_at. Thành phần PK (release_id,card_id), FK (card_id,version). Tập câu hỏi theo phiên bản ngân hàng và manifest bất biến. |
| ku_current_release, ku_revocations | PK (environment,locale), release_id FK, version. Thu hồi PK event_id, target_kind, target_id, reason, effective_at, actor_id. Khi đọc phải kiểm cả nguồn, release và thẻ chi phối câu hỏi, alias và chỉ mục. |
| audit_and_orchestration_logs | PK event_id, trace_id, attempt_id?, request_ref?, stage, event_type, result, elapsed_ms?, synthetic, expires_at. Chỉ mã đã cho phép. Không dùng làm bản sao hội thoại. |
| outbox_events, consumer_receipts | PK event_id, aggregate_id, type, schema_version, payload_ref, attempts, next_attempt_at, published_at?. PK (consumer,event_id) ghi cùng hiệu ứng nhận. Không chuyển nội dung riêng qua hàng đợi. |
| deletion_jobs | PK deletion_id, request_ref giả danh, actor_key_mac, delete_key_mac, receipt_id U, state, requested_at, deadline, attempts, next_attempt_at, completed_at?, error_code?. Danh sách đối tượng cần dọn được giữ riêng tới khi đối soát. Sổ xóa tồn tại độc lập hồ sơ. |

## Chỉ mục cần kiểm bằng kế hoạch truy vấn

| Đường đọc | Thứ tự cột đề xuất |
|---|---|
| Lịch sử chủ và danh sách vận hành | analysis_requests(org_id,owner_id,created_at DESC,request_id DESC) và (org_id,created_at DESC,request_id DESC) khi deleted_at rỗng. Lọc hạn tại truy vấn. |
| Nhận việc, đòi lease, dọn quá hạn | analysis_requests(state,created_at), job_leases(lease_until), media_assets(purge_state,expires_at), deletion_jobs(state,next_attempt_at) |
| Timeline và nạp lại phiên | evidence_items(R,start_ms,evidence_id), content_events(R,start_ms,event_id), verification_turns(S,version_after), fact_versions(R,fact_code) duy nhất khi effective_until rỗng |
| Review, trace, quyền | case_reviews(reviewer_id,state,created_at), hàng chờ (created_at,review_id) khi PENDING và lịch sử (R,created_at DESC,review_id DESC) từ m07; consent_receipts(R,version DESC), audit_and_orchestration_logs(trace_id,created_at) |
| Gửi sự kiện, kiểm thu hồi | outbox_events(next_attempt_at,event_id) khi published_at rỗng, ku_revocations(target_kind,target_id,effective_at) |

Kiểm chi phí đọc và ghi trên dữ liệu dựng có nhiều chủ, cùng mốc giờ và nhiều revision. Tránh tạo lại chỉ mục đã có từ PK/U. Chỉ phân vùng log hoặc tách kho đọc khi có số đo. Không đánh chỉ mục toàn văn lời riêng.

## Migration m08 · Chỉ số vận hành

[Thiết kế 008](../008-system-monitoring/integration.md) · [DDL](../../../backend/migrations/versions/m08_monitoring.py). Migration cộng thêm từ m07, không đổi P1, bản chốt hoặc dữ kiện.

| Bảng/trường | Khóa, giới hạn và mở rộng |
|---|---|
| monitoring_events | PK event_id; org_id, request_id nullable, trace_id, kind có danh sách; môi trường/nguồn, thiết bị, số worker, model_id; mốc nhận/quan sát/hết hạn, ba độ trễ, đỉnh RAM/VRAM, payload_hash, deliveries. Chỉ REJECTED được thiếu request_id. Trigger so tổ chức/trace/synthetic/gói/hạn với hồ sơ và pin. UNIQUE ACCEPTED/request_id; chỉ mục tổ chức+nguồn+cửa sổ, ca, trace và hạn. Không có payload văn bản hoặc nội dung người dùng. |
| monitoring_channels | PK(request_id, channel), usable; channel visual/audio/sync. Không có dòng nghĩa là chưa quan sát. FK hồ sơ ON DELETE CASCADE. |
| service_heartbeats | PK(org, source, instance, synthetic, environment, device, worker_count); observed_at/expires_at và chỉ mục độ tươi. api/worker là danh sách cố định; instance UUID riêng tiến trình. |
| job_leases | first_started_at giữ lần claim đầu, started_at giữ claim gần nhất; nullable cho dòng trước nâng. |

App/worker được SELECT/INSERT sự kiện/kênh/heartbeat, UPDATE chỉ deliveries và hai mốc heartbeat. Purge được SELECT/DELETE sự kiện và heartbeat; channels xóa theo hồ sơ. Không cấp UPDATE số đo hoặc quyền mới trên P1. FK sự kiện theo hồ sơ CASCADE. Event có request không sống lâu hơn hồ sơ, event từ chối thử giữ bảy ngày, heartbeat một ngày; purge bỏ bản hết hạn. Có thể thêm rollup/cursor hoặc adapter nguồn thật theo migration kế tiếp, không đổi định nghĩa mẫu số hoặc suy luận số thiếu.

## Migration m09 · Bộ hướng dẫn thủ công

[003 US3](../003-knowledge-release/integration.md) · [DDL](../../../backend/migrations/versions/m09_manual_knowledge.py). Thêm hai bảng, nâng tổng public lên 63, không sửa P1/bản chốt và không tự kích hoạt nội dung.

| Bảng | Bất biến và lợi ích |
|---|---|
| manual_release_manifests | PK/FK release_id; org_id, format_version manual-v1, payload JSONB có schema/giới hạn 256 KiB, publisher_id, created_at/expires_at. UNIQUE(org_id,release_id), chỉ mục lịch sử theo tổ chức/thời gian. Lưu manifest thủ công đã chuẩn hóa; nguồn không có hội thoại hoặc dữ liệu hồ sơ. |
| manual_release_heads | PK(org_id,environment,locale), FK ghép (org_id,release_id) → manifest, version. Ngăn pointer trỏ bộ của tổ chức khác; CAS và khóa giao dịch khi thay. |

App chỉ SELECT hai bảng mới; CLI quản trị dùng role migrate sau xác thực publisher/TOTP và kiểm lại các vai trò độc lập. Nguồn/thẻ có namespace tổ chức, question/index version gắn hash manifest. Dùng lại ku_sources/documents/proposals, proposal_tests, knowledge_base/question_bank, ku_releases/release_items/revocations. Reader kiểm nguồn/thu hồi ở từng lần đọc; giữ pin hồ sơ và snapshot. Hạn ngừng phục vụ từng nguồn/bộ không kéo dài retention hồ sơ. Chỉ fixture; chính sách dọn nguồn có quyền thật cần chốt trước khi mở môi trường đó.

## Migration m12 · Tập tìm kiếm vận hành có hạn

[006 US2](../006-case-investigation/integration.md) · [DDL](../../../backend/migrations/versions/m12_case_search.py). Bổ sung từ m11 hai bảng metadata tạm, không đổi các bản phân tích/chốt/quyền. Tổng public khi nâng là 72 bảng = 71 bảng ứng dụng + alembic_version.

| Bảng | Khóa, giới hạn và lợi ích |
|---|---|
| investigation_snapshots | PK snapshot_id; FK tổ chức/operator; mục đích có phiên bản, MAC bộ lọc và grant, cỡ trang 1–100, created_at/expires_at với CHECK hạn không quá 10 phút. Chỉ mục theo hạn và operator/hạn. App tạo/đọc và xóa header để dọn, không UPDATE; purge đọc/xóa, worker không có quyền. |
| investigation_snapshot_items | PK(snapshot_id,opened_at,request_id), UNIQUE(snapshot_id,request_id); chủ tại lúc chốt tập, FK cascade theo snapshot/request/chủ. Chỉ mục request và owner để dọn theo FK. Chỉ giữ ID và thứ tự, không giữ nội dung hồ sơ. |

Dùng lại org_history từ m01 cho keyset hồ sơ. Tập tối đa 10.000 ca; advisory lock giữ tối đa 32 tập còn hạn/operator và tổng 120.000 thành viên khi nhiều tiến trình tìm đồng thời. Tăng số tập nhỏ phục vụ đổi bộ lọc, không tăng ngân sách thành viên tối đa cũ (12 × 10.000). Sweep dọn theo hạn, xóa hồ sơ dọn thành viên theo FK; mỗi trang vẫn kiểm quyền, chủ gốc, hết hạn và xóa. Không dùng snapshot tạm làm nhật ký điều tra bền vững hoặc phục hồi dữ liệu đã rút quyền.
