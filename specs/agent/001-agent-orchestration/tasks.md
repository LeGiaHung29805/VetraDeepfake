# Công việc module 001 · Vee

[Bản chờ duyệt](spec.md) · [Kế hoạch](plan.md) · [Hợp đồng](contracts/orchestration.md) · [Ca AG](quickstart.md)

Tất cả công việc bên dưới thuộc giai đoạn triển khai sau khi duyệt. `[P]` đánh dấu việc có thể làm song song trong cùng giai đoạn. Đường dẫn mã là vị trí dự kiến từ gốc repo.

## 1. Chuẩn bị

- [ ] T001 Đối chiếu [002 T007](../../backend/002-verification-policy/tasks.md) và ghi kết quả ca AUTH mặc định, số câu, tải lại và mở sửa vào reports/acceptance.md. Giữ lỗi nền ở đúng mốc.
- [ ] T002 [P] Khóa bộ thử, nhãn hành động, phản ví dụ, phiên bản cũ và mới tại backend/tests/agent_fixtures.py. Kiểm [ảnh chụp phiên](contracts/session.schema.json) theo [data-model.md](data-model.md) `session.id`, `session.op`, `session.version`, `session.revision`, `session.action`, `session.mode`, `session.question`, `session.pending`, `session.yes`, `session.finalized`, `session.asked_count`, `session.observed`, `session.explain_used`, `session.technical_ref`, `session.sources`. Tách SYNC dựng, thiếu SYNC, RECOVER và điều kiện trả trước theo [đối chiếu](research.md).

## 2. Điều kiện chung

- [ ] T003 FR-01, FR-07 · Xây bản chiếu đúng chủ, hạn, ghim, nguồn và phiên bản tại backend/app/verification/context.py theo [data-model.md](data-model.md) `Context.scope`, `Context.version`. Không chuyển chat, tệp, điểm hoặc quyền ghi cho bộ chọn.
- [ ] T004 [P] FR-01, FR-05 · Tách từ điển theo bộ ghim tại backend/app/content_events/rules.py, có bộ đọc lịch sử cho FIRST. Chặn nhầm người nhận mới với trả trước, tách lý do đo SYNC khỏi mã tự khai.
- [ ] T005 FR-11 · Ghi sự kiện đã lược và kiểm xóa tại backend/app/monitoring/agent_events.py và backend/tests/test_retention.py theo [data-model.md](data-model.md) `Trace.fields`. Thử thiếu telemetry và cấm ghi dữ liệu thô.

## 3. US1 · Chọn câu hoặc cảnh báo ngay (P1)

Mục tiêu là nhận đúng hỗ trợ ở lượt đầu. Kiểm AG01–04 bằng ngữ cảnh dựng không cần bộ hiểu lời tự do.

- [ ] T006 [P] [US1] FR-01–04 · Viết AG01–04 và ca đổi ID trùng ý ở backend/tests/test_agent_gate.py. Đổi điểm P1 trên hai đầu vào tương đương phải giữ cách hỏi.
- [ ] T007 [P] [US1] FR-02–04 · Cài bộ lọc, thứ tự và lựa chọn ổn định theo [004](../004-agent-question-bank/data-model.md) và [003](../003-agent-rule-base/data-model.md) tại backend/app/verification/gate.py theo [data-model.md](data-model.md) `Gate.mode`, `Gate.question`.
- [ ] T008 [US1] FR-02–04 · Nối start và kiểm lại trước phát câu tại backend/app/verification/service.py và backend/app/verification/store.py. Tách bộ cũ và vi-2 cho A07. Kiểm một câu mở, kiểm dừng, không tăng số khi đọc hoặc thử lại.
- [ ] T009 [US1] FR-01–04 · Hiển thị cảnh báo trước chốt, lý do, nguồn và giới hạn đúng version tại frontend/src/features/verification/Verification.tsx. Kiểm bàn phím và MANUAL_ONLY trong frontend/tests/server.mjs. Không dùng luật demo cho hồ sơ máy chủ.

## 4. US2 · Xác nhận, sửa và giữ quyền kiểm soát (P1)

Mục tiêu là sửa được hướng dẫn mà không thay P1. Kiểm AG05–09 từ một phiên dựng sẵn.

- [ ] T010 [P] [US2] FR-04–08 · Viết thử phiên có câu chờ, hai tab, gửi lại, rút cha, đổi chủ, nội dung chèn lệnh và bí mật giả tại backend/tests/test_agent_turns.py.
- [ ] T011 [P] [US2] FR-05, FR-07 · Chuẩn hóa tiếng Việt, lọc dữ liệu nhạy cảm, xử lý phủ định, trích dẫn và không hiểu tại backend/app/content_events/proposals.py theo [data-model.md](data-model.md) `Context.pending`. Cấm gọi mô hình sinh.
- [ ] T012 [US2] FR-04–08 · Nối Gate 2 sau cập nhật, đóng câu mất điều kiện và chặn hỏi khi PAUSE tại backend/app/verification/store.py theo [data-model.md](data-model.md) `Context.facts`, `Decision.revision`. Kiểm cả confirm khác ý câu đang chờ, retry và reopen.
- [ ] T013 [US2] FR-05–08 · Cho xem đề xuất, sửa, dừng, bổ sung và đối chiếu bản cũ tại frontend/src/features/verification/Verification.tsx. Kiểm tải lại, lý do thay đổi, hiển thị ADVANCE_FEE_REQUIRED đúng bộ và quyền tách biệt trong frontend/tests/server.mjs.

## 5. US3 · Tra đúng bản tri thức (P2)

Mục tiêu là dùng được K02, K05 đúng nguồn. Kiểm AG10–11 với hai bộ dựng trước khi nối 003.

- [ ] T014 [P] [US3] FR-09 · Viết ca thiếu điều kiện, đối chứng, phát hành, thu hồi giữa hai lượt và quay lui tại backend/tests/test_agent_knowledge.py.
- [ ] T015 [P] [US3] FR-09 · Lọc và ánh xạ kết quả bộ đọc của 003 tại backend/app/verification/knowledge.py theo [data-model.md](data-model.md) `Knowledge.hit`. Bảo toàn dữ kiện độc lập. Lỗi tra không sinh MISS.
- [ ] T016 [US3] FR-01, FR-09 · Kiểm lại nguồn khi chốt, tải lại và đọc bản cũ tại backend/app/verification/views.py. Theo [005](../005-agent-knowledge-base/data-model.md), kiểm hợp đồng đọc nguồn theo revision trước khi hiển thị trích dẫn và giới hạn tại frontend/src/features/verification/Verification.tsx. Kiểm không dùng event_id thay evidence_id. Tách kết quả dựng và tích hợp thật.

## 6. US4 · Diễn giải một lượt bằng mô phỏng (P3)

Mục tiêu là chứng minh giới hạn ngân sách. Kiểm AG12–14 với bộ giả lập không có đường ra mạng.

- [ ] T017 [P] [US4] FR-10 · Dùng bộ giả lập đếm lần gọi tại backend/tests/test_agent_explain.py. Kiểm từng điều kiện cấm, hai lần chốt đồng thời, timeout, tiến trình chết, phản hồi muộn và sai nghĩa.
- [ ] T018 [P] [US4] FR-10 · Đối chiếu quyền của backend/migrations/versions/m04_release_review.py. Tái dùng khóa duy nhất, kiểm chốt, giữ chỗ, kết thúc và xóa tại backend/app/decision_policy/explain.py theo [data-model.md](data-model.md) `Explain.key`, `Explain.status`. Nếu thiếu quyền, thêm migration tối thiểu trong backend/migrations/versions/ và kiểm quay lui.
- [ ] T019 [US4] FR-07, FR-10 · Ghép giao dịch chốt với kiểm nguồn và mẫu dự phòng ở backend/app/verification/service.py và backend/app/verification/views.py. Cờ bật riêng chỉ có trong bộ thử. Kiểm client cũ, MFI-01 và schema đóng tại tests/contracts/test_agent_explanation.py.

## 7. Hồi quy và bàn giao

- [ ] T020 [P] FR-11 · Kiểm replay AG15 tại backend/tests/test_agent_replay.py. Dùng [M001](../metrics.md#m001) và [007](../007-agent-evaluation/data-model.md). Tính V0–V3 theo phần đã triển khai, số tuyệt đối, mẫu số và lỗi trên cùng nhóm tại reports/agent-evaluation.md.
- [ ] T021 [P] FR-02, FR-08, FR-11 · Thử AG16, mất bộ chọn, thiết bị và bàn phím theo frontend/tests/server.mjs. Ghi thao tác đã quan sát tách khỏi thử hiểu với người tham gia tại reports/hax.md.
- [ ] T022 FR-01–13 · Chạy lại các ca thuộc đợt bàn giao. Ghi phiên bản, nguồn, quyền, ca chưa chạy, điều kiện dừng và kết quả quay lui tại reports/acceptance.md. Cập nhật docs/next_turn/README.md và docs/rut_kinh_nghiem/README.md.

## Phụ thuộc và chiến lược

T001 và T002 → T003, T004 và T005 → US1 → US2 → US5 → hồi quy T020–T022 cho bản tối thiểu. T001 có thể kiểm song song T002. Sau khi có hợp đồng đầu vào, viết ca thử song song với bộ xử lý theo từng cặp T006/T007, T010/T011, T014/T015, T017/T018. Nối giao dịch sau khi các thành phần độc lập đã kiểm.

US3 dùng lại US1–US2 và US5. Kiểm lại bằng chứng 003 T007–T008 trước khi nối bộ thật. US4 dùng kết quả tra cứu US3 đã kiểm. Lặp T020–T022 khi thêm mỗi phần. Chưa thực hiện US3 hoặc US4 thì ghi rõ phạm vi còn thiếu, không đánh dấu hoàn tất toàn bộ. Điều kiện nguồn thật theo [kế hoạch](plan.md).

## US5 · Điều phối một phiên Vee (P1)

Phụ thuộc T003, T007–T008 và module 004. Kiểm cùng AG01, AG05, AG08 và AG14 trước T022. Giữ nguyên mã công việc cũ. Hoàn tất hai mục này trước vòng kiểm hồi quy cuối.

- [ ] T023 [P] [US5] FR-12, FR-13 · Viết đối chứng [ca X01, X02, X08, X09](../acceptance.md) tại `tests/agent/test_vee_001.py`. Một video đang xử lý có yêu cầu mã xác thực. Hiện cảnh báo có nguồn ngay. Thử hoàn tất, hủy và lỗi trên ba bản riêng.
- [ ] T024 [US5] FR-12, FR-13 · Kiểm các chuyển trạng thái, đóng câu ở mọi PAUSE của bộ mới và từ chối kết quả muộn. Vị trí dự kiến `backend/app/verification/service.py`.

**SC-08** · 0 phiên được tạo do kết quả muộn sau hủy hoặc lỗi cứng. Mọi nhánh còn quyền giữ cảnh báo đủ căn cứ qua tải lại.
