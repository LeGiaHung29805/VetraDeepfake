# Backend 009 · Công việc triển khai

18/12/2026 · [Bằng chứng PostgreSQL và kiểm thử](../../../reports/backend-009-004.md). T001–T020 ghi nhận phần nền trên fixture. T021–T024 còn mở. T019 kiểm hợp đồng gốc ở mức tĩnh. Các thao tác HTTP đầy đủ thuộc các mốc tích hợp.

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Ca nghiệm thu](quickstart.md). Tất cả đường dẫn triển khai tính từ gốc repo. [P] là phần có thể làm song song sau khi thỏa phụ thuộc.

## 1. Chuẩn bị

- [x] T001 Tạo backend/pyproject.toml và backend/tests/conftest.py cho môi trường thử cô lập, đồng hồ giả, hai kết nối DB và chặn mạng provider.
- [x] T002 [P] Tạo backend/alembic.ini và backend/migrations/env.py, kiểm DSN, tách quyền migration, ứng dụng, worker và dọn dữ liệu. Không đưa bí mật vào Git.

## 2. Điều kiện chung

- [x] T003 Tạo M01 trong backend/migrations/versions/m01_core.py cho danh tính, gói, ghim, quyền sở hữu và thời hạn theo [data-model.md](data-model.md) `principals.handle_norm`, `auth_sessions.realm`, `auth_sessions.expires_at`, `model_bundles.manifest_hash`, `model_pointers.version`, `analysis_requests.owner_id`, `analysis_requests.idempotency_key`, `analysis_requests.expires_at`, `ku_pins.release_id`, `ku_pins.question_bank_version`, `ku_pins.index_version`.
- [x] T004 Xây giao dịch chống lặp và outbox tại backend/app/storage/transactions.py theo [data-model.md](data-model.md) `idempotency_records.key_digest`, `idempotency_records.payload_mac`, `outbox_events.event_id`, `consumer_receipts.event_id`. Kiểm DB11.
- [x] T005 [P] Xây bộ lọc quyền và kiểm hạn tại backend/app/access/scope.py theo [data-model.md](data-model.md) `analysis_requests.org_id`, `analysis_requests.deleted_at`, `role_grants.revoked_at`. Chặn mặc định khi thiếu danh tính.

## 3. US1 · Hồ sơ và P1 (P1)

Mục tiêu FR-01–02. Kiểm độc lập DB01, DB02, DB11 trên hai chủ, không cần bộ suy luận thật.

- [x] T006 [P] Dựng ca gửi lặp, liên kết chéo, worker chết và xử lý trễ tại backend/tests/test_foundation.py.
- [x] T007 Tạo M02 tại backend/migrations/versions/m02_analysis.py cho lease, tài sản, P1, audit, xóa theo [data-model.md](data-model.md) `job_leases.generation`, `job_leases.lease_until`, `media_assets.source_sha256`, `media_assets.object_ref`, `media_assets.purge_state`, `media_assets.sha256`, `media_assets.byte_length`, `media_assets.expires_at`, `media_stream_snapshots.duration_ms`, `extracted_features.expires_at`, `model_predictions.calibrated_score`, `p1_assessments.request_id`, `p1_assessments.mode`, `p1_assessments.status`, `p1_assessments.score`, `p1_assessments.category`, `p1_assessments.target`, `p1_assessments.calibration_version`, `p1_assessments.reason`, `p1_assessments.strategy`, `evidence_items.start_ms`, `evidence_items.end_ms`, `evidence_items.frame_ms`, `evidence_items.asset_id`.
- [x] T008 Lưu hồ sơ, ghim, biên nhận và giới hạn hàng chờ trong backend/app/analysis/store.py theo [data-model.md](data-model.md) `analysis_requests.state`, `analysis_requests.digest`, `ku_pins.bundle_id`, `ku_pins.policy_version`. Kiểm tranh chấp khóa khi nhận.
- [x] T009 [P] Tạo cơ chế claim, heartbeat, complete và hàng rào generation tại backend/app/jobs/leases.py. Dùng adapter thử trong backend/tests/fakes/inference.py, kiểm cả ABSTAIN và FAILED.
- [x] T010 Đọc lịch sử theo chủ tại backend/app/history/queries.py và chạy DB01–02, CT05, CT09. Bàn giao lớp lưu trữ cho 001 và 004.

## 4. US2 · Lượt, dữ kiện và chốt (P1)

Mục tiêu FR-03–05. Kiểm DB03–05 và CT02–04 bằng chuỗi sự kiện định trước.

- [x] T011 [P] Dựng ca 01/10, xung đột hai tab, rollback và replay tại backend/tests/test_context_store.py.
- [x] T012 Thêm M03 tại backend/migrations/versions/m03_context.py theo [data-model.md](data-model.md) `content_events.polarity`, `verification_sessions.request_id`, `verification_sessions.state`, `verification_sessions.version`, `verification_sessions.asked_count`, `verification_sessions.expires_at`, `verification_sessions.current_revision`, `asked_questions.ordinal`, `asked_questions.intent_code`, `verification_turns.client_event_id`, `verification_turns.version_after`, `fact_proposals.state`, `fact_proposals.codes`, `fact_versions.value`, `fact_versions.effective_from`, `fact_versions.effective_until`, `fact_dependencies.parent_fact_id`, `decision_snapshots.revision`, `decision_snapshots.parent_revision`, `finalizations.revision`. Bao gồm các quan hệ quyền của T015. Kiểm lớp schema ở [context.schema.json](contracts/context.schema.json) và quy tắc liên trường tại service.
- [x] T013 Viết backend/app/verification/store.py cho ghi phiên, lượt, xác nhận, rút theo phụ thuộc, chốt và mở sửa theo [hợp đồng](contracts/context.md). Dùng quyết định dựng cố định để kiểm lưu trữ. Không cài agent.
- [x] T014 [P] Viết bộ đọc nhất quán và đối chiếu snapshot tại backend/app/history/replay.py. Kiểm lịch sử có chốt và chưa chốt, từ chối bản hết hạn và không xuất lời thô.

## 5. US3 · Quyền, đóng góp và xóa (P1)

Mục tiêu FR-06–09. Kiểm DB06–10, CT01, CT06–08 bằng quyền dựng sẵn. Phần xóa tối thiểu thực hiện cùng US1.

- [x] T015 Xử lý quyền và đóng góp tại backend/app/access/consent.py theo [data-model.md](data-model.md) `consent_heads.version`, `consent_scopes.scope`, `consent_scopes.enabled`, `consent_receipts.notice_version`, `feedback_events.revision`, `topic_contributions.request_id`, `kb_candidates.count`. Thử rút giữa chốt và xử lý.
- [x] T016 [P] Thực hiện xóa và khôi phục tại backend/app/storage/purge.py, backend/tests/test_retention.py theo [data-model.md](data-model.md) `deletion_jobs.state`, `deletion_jobs.deadline`, `audit_and_orchestration_logs.expires_at`. Làm trước cho M02 rồi mở rộng inventory khi thêm M03–04.
- [x] T017 Tạo M04 trong backend/migrations/versions/m04_release_review.py theo [data-model.md](data-model.md) `ku_sources.provider_allowed`, `ku_documents.revision_hash`, `ku_proposals.version`, `proposal_tests.test_ref`, `knowledge_base.version`, `question_bank.version`, `ku_releases.manifest_hash`, `ku_current_release.version`, `ku_revocations.effective_at`, `case_reviews.state`, `case_reviews.revision`, `review_outcomes.review_id`. Kiểm rút quyền và rollback.
- [x] T018 Kiểm đường đọc tối thiểu tại backend/tests/test_access_projections.py cho chuyên viên, biên tập và vận hành. Đối chiếu phần lưu trữ DB06–10, ID01–05 và RV01–05, chưa truyền byte hoặc mở dịch vụ review.

## 6. Tích hợp và bàn giao

- [x] T019 [P] Lập kiểm thử trong tests/contracts/test_backend_compatibility.py theo [HTTP](contracts/http.md). Kiểm kê phạm vi CT01–09. Kiểm tĩnh danh mục 26 thao tác gốc. CT08 chỉ kiểm cấu trúc, chưa có thương lượng HTTP. Ghi riêng phần bổ sung chờ module sở hữu, chưa bật trước khi có schema.
- [x] T020 Kiểm phần DDL của DB12 và phục hồi ba bảng mẫu trong backend/tests/test_migrations.py. Ghi giới hạn phép đo trên bảng trống và phần chưa chạy trong reports/backend-009-004.md.

## Phụ thuộc và chiến lược

T001 + T002 → T003 → T004 và T005. US1 có thể dựng T006 song song M02, T008 và T009 sau M02. Thử T016 ngay khi có M02. Chỉ giao bản tối thiểu dùng mẫu sau T010 và kiểm xóa. US2 có thể soạn T011 khi chuẩn bị M03, T013 và T014 dùng chung cấu trúc đã chốt. US3 có thể làm T015 song song phần mở rộng T016, sau đó T017 và kiểm lại các đường xóa. T019 chuẩn bị độc lập từ hợp đồng, xác nhận từng ca khi dịch vụ tương ứng tồn tại. T020 chốt phần nền sau cả ba nhóm. Ngân sách diễn giải chỉ là ràng buộc thiết kế tương lai.

## 7. Hoàn thiện hợp đồng và vòng đời

- [x] T021 [US4] FR-10 · SC-07 · Hoàn thiện schema mở rộng trong backend/app/main.py và các router. Kiểm hợp đồng máy đọc, quyền và phản hồi thật theo HTTP01–03 tại tests/contracts/test_backend_compatibility.py. Giữ nguyên ENG03 v4.4.
- [x] T022 [US3] FR-08 · SC-05 · Thông báo hạn trước gửi, biên nhận và trạng thái dọn theo [lifecycle](lifecycle.md) trong backend/app/storage/purge.py và frontend/src/features/history/ServerCases.tsx. Kiểm chủ, hết hạn, chặn kho và retry tại backend/tests/test_retention.py. Chỉ mở sau kiểm hợp đồng.
- [x] T023 [US3] FR-08 · SC-05 · Kiểm DB08, DB09 và DB12 đầy đủ tại backend/tests/test_migrations.py và backend/tests/test_retention.py. Thử nâng cấp dữ liệu cũ theo lô, dừng, phục hồi bản sao cô lập với sổ độc lập, áp lại thu hồi và kiểm kho thật. Ghi phạm vi phục hồi tại reports/acceptance.md.
- [x] T024 [US4] FR-10 · SC-07 · Đối soát CT01–09 qua HTTP khi từng mốc mở, kể cả CT08 với 008. Gắn kết quả hồi quy toàn bộ 26 thao tác của operations/001 T003 vào reports/acceptance.md.

**Bằng chứng T021–T024** · [Báo cáo](../../../reports/backend-009-completion.md): 177 ca riêng biệt đạt qua lượt đầy đủ và kiểm lại; 7 luồng HTTPS, 26 thao tác gốc có payload kiểm schema (25 có thành công, models/promote vẫn đóng). m11/70 bảng trên hai DB local, dump trước nâng, P1 không đổi. Chỉ phục hồi bản sao test cô lập với filesystem thật; chưa nghiệm thu production, S3 hoặc operations/001 T003 đầy đủ.

## Đối chiếu yêu cầu và nghiệm thu

| Yêu cầu | Tiêu chí | Task chịu trách nhiệm |
|---|---|---|
| FR-01, FR-02 | SC-01, SC-02 | T003–T010, T020 và 010 cho suy luận thật |
| FR-03, FR-04, FR-05 | SC-02, SC-03 | T011–T014, 002 T007 cho ngoại lệ OTP |
| FR-06, FR-07 | SC-04 | T015, T017–T018, 003/005/007 theo đường đọc mở |
| FR-08 | SC-05 | T016, T020, T022–T023 |
| FR-09 | SC-06 | T018, 008 T007–T008 |
| FR-10 | SC-07 | T019, T021, T024 |
