# Công việc module 004 · Ngân hàng câu hỏi xác minh

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Ca kiểm](quickstart.md) · [Chỉ số](../metrics.md#m004)

Dự kiến sau duyệt. Đường dẫn tính từ gốc repository. [P] chỉ phần có thể làm song song trên tệp khác. Không nạp bộ DRAFT_ONLY làm dữ liệu thật.

## Phase 1 · Chuẩn bị

- [ ] T001 Khóa phiên bản đối chiếu SCRIPTS mặc định trên sáu ca dựng, phạm vi và quyền vào `reports/agent/004.md`. Đối chiếu `specs/agent/004-agent-question-bank/research.md` và 002, 003, 001 Gate 2 trước khi nối thật.

## Phase 2 · Nền dữ liệu

- [ ] T002 Xây bộ kiểm ngoại tuyến ở `backend/tests/validate_questions.py` theo [data-model.md](data-model.md) `questions.id`, `questions.rank`, `questions.intent`, `questions.any`, `questions.all`, `questions.parent_yes`, `questions.prompt`, `questions.alternate`, `questions.reason`, `questions.answers`, `questions.answers.YES`, `questions.answers.NO`, `questions.answers.UNKNOWN`, `questions.answers.SKIP`, `questions.sources`. Kiểm schema ở `specs/agent/004-agent-question-bank/contracts/`, tham chiếu chéo, mẫu sai và phiên bản trước khi cho phép thử.
- [ ] T003 [P] Chuẩn bị đầu vào dựng độc lập tại `backend/tests/fixtures_questions.py` theo `specs/agent/004-agent-question-bank/quickstart.md`. Ẩn nhãn khi chạy và lưu riêng trường hợp thiếu quyền.

## Phase 3 · US1 · Hỏi đúng lúc (P1)

- [ ] T004 [P] [US1] FR-01, FR-02 · Viết đối chứng trước tại `backend/tests/test_questions_selection.py`. TRANSFER_3 cần Q03, UNKNOWN mở Q04. Đổi prompt thành alternate không đổi thứ tự. OTP_1 không phát Q01.
- [ ] T005 [US1] FR-01, FR-02 · Kiểm mã đã biết và thứ tự với cặp câu đồng nghĩa tại `backend/app/verification/selection.py`. Chọn đúng một ý đủ điều kiện. Lọc nguồn, ngân hàng, lịch sử và dữ kiện trước khi xếp thứ tự. Mỗi câu có lý do, lời trung tính, biến thể và ánh xạ Có, Không, Chưa rõ. Không hỏi giá trị mã hay tên thật.

**Kiểm độc lập SC-01** · 8/8 ý chỉ mở khi đủ điều kiện. 16/16 cách viết gắn đúng ý. Q03 trước Q04 nếu cùng thỏa.

## Phase 4 · US2 · Giữ quyền kiểm soát (P1)

- [ ] T006 [P] [US2] FR-03, FR-04 · Viết đối chứng trước tại `backend/tests/test_questions_answers.py`. DEVICE_4 bỏ Q03, tải lại không hỏi PRESS. REVIEW_2 và REVIEW_6 không phát câu mới. Thử bốn ứng viên cùng hợp lệ.
- [ ] T007 [US2] FR-03, FR-04 · Đối chiếu lựa chọn nhanh, skip, stop và giới hạn toàn phiên tại `backend/app/verification/answers.py`. Giới hạn ba lần phát trên cả phiên. Dừng, PAUSE, hết quyền hoặc mất điều kiện phải ngăn phát thêm. Xem lý do không tính lượt. Xác nhận nhanh gắn đúng câu. Chữ tự do chờ xác nhận. Bỏ qua không ghi dữ kiện, dừng vẫn cho tự bổ sung.

**Kiểm độc lập SC-02** · 0 câu thứ tư, 0 ý lặp, 0 lựa chọn Chưa rõ hoặc bỏ qua bị ghi thành Không.

## Phase 5 · US3 · Xử lý phụ thuộc (P2)

- [ ] T008 [P] [US3] FR-05, FR-06 · Viết đối chứng trước tại `backend/tests/test_questions_dependencies.py`. Dựng SYNC + SOURCE_CHECK. YES ở Q06, Q07 mở Q08. Rút DUBBED đóng nhánh, DISCLOSE quan sát độc lập vẫn còn.
- [ ] T009 [US3] FR-05, FR-06 · Kiểm phụ thuộc, đóng câu khi thu hồi và tranh chấp hai tab tại `backend/app/verification/dependencies.py`. Kiểm quan hệ cha con không có vòng, chỉ vô hiệu hóa nhánh phụ thuộc. Không cấp lại ý đã hỏi bằng mã câu khác. Kiểm lại nguồn của câu trước khi hiển thị và ghi trả lời. Ghi lý do không hỏi nếu không còn ứng viên.

**Kiểm độc lập SC-03** · 100% chuỗi rút cha đóng đúng nhánh. 0 dữ kiện độc lập bị mất trong ca sửa và thử đồng thời.

## Phase 6 · Hồi quy và bàn giao

- [ ] T010 [P] SC-04 · Đo M004-01 đến M004-05 trên cùng cặp tại `tests/agent/measure_questions.py`. Tách ca lỗi và lát thiếu mẫu, đối chiếu ngưỡng và biến thể theo [giao thức](../metrics.md#m004).
- [ ] T011 FR-01–08 · Kiểm lại ca âm và quay lui ở `backend/tests/test_questions_rollback.py`. Không có câu thứ tư, câu lặp ý hoặc câu mới khi đã PAUSE. Tất cả câu có lý do, ba lựa chọn trả lời và thao tác bỏ qua.
- [ ] T012 SC-01 đến SC-05 · Ghi mã bản, số đo, giới hạn, lỗi còn mở và quyết định của người duyệt ở `reports/agent/004.md`. Cập nhật `docs/next_turn/README.md` và `docs/rut_kinh_nghiem/README.md`.

## Dependencies & Execution Order

T001 → T002 và T003 → US1 → US2 → US3 → US4 → T010 và T011 → T012. Viết ca thử trước xử lý của cùng US. Sau khi khóa đầu vào có thể soạn T004, T006 và T008 song song trên ba tệp riêng. Chỉ nghiệm thu tích hợp khi đủ phụ thuộc ở [plan.md](plan.md).

## Implementation Strategy

Bước nhỏ nhất có thể kiểm riêng là T001–T005 cho US1. Phải bổ sung US4 trước khi tích hợp. Mở từng phần tiếp theo sau khi qua kiểm độc lập. Chuẩn bị ý định, biến thể và ràng buộc câu trong phạm vi thử, chặn mở rộng khi vi phạm điều kiện an toàn. Người rà là thiết kế hội thoại và qa.

## US4 · Câu đã phát và câu được trả lời (P1)

Dùng phạm vi 002, hành động 003, phiên 001 và T005–T009. Giữ nguyên mã công việc cũ. Hoàn tất hai mục này trước vòng kiểm hồi quy cuối.

- [ ] T013 [P] [US4] FR-07, FR-08 · Viết đối chứng [ca X04, X08, X11](../acceptance.md) tại `tests/agent/test_vee_004.py`. Mở Q03 ở hai tab. Trả lời Chưa rõ ở tab A để mở Q04. Gửi Có cho Q03 từ tab B. Không được gán Có cho Q04.
- [ ] T014 [US4] FR-07, FR-08 · Đối chiếu lần phát bất biến với lệnh trả lời, nguồn hiện hành và phiên bản. Kiểm ghi đồng thời. Vị trí dự kiến `backend/app/verification/store.py`. Áp [data-model.md](data-model.md) `issuances.id`, `issuances.request_id`, `issuances.session_id`, `issuances.bundle`, `issuances.question_id`, `issuances.intent`, `issuances.scope_ref`, `issuances.question_text_snapshot`, `issuances.reason_code`, `issuances.ordinal`, `issuances.issued_version`, `issuances.decision_revision`, `issuances.closed_version`, `issuances.close_reason`, `issuances.answer`.

**SC-05** · 0 câu trả lời gắn nhầm lần phát, 0 lần GET làm tăng lượt, 16/16 cách viết giữ nghĩa Có sau biên tập.
