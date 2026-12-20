# Công việc module 002 · Từ điển sự kiện và tiếng Việt

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Ca kiểm](quickstart.md) · [Chỉ số](../metrics.md#m002)

Dự kiến sau duyệt. Đường dẫn tính từ gốc repository. [P] chỉ phần có thể làm song song trên tệp khác. Không nạp bộ DRAFT_ONLY làm dữ liệu thật.

## Phase 1 · Chuẩn bị

- [ ] T001 Khóa phiên bản đối chiếu PATTERNS trên 574729c, phạm vi và quyền vào `reports/agent/002.md`. Đối chiếu `specs/agent/002-agent-data-foundation/research.md` và 001 T003–T004 và backend/005 trước khi nối thật.

## Phase 2 · Nền dữ liệu

- [ ] T002 Xây bộ kiểm ngoại tuyến ở `backend/tests/validate_events.py` theo [data-model.md](data-model.md) `events.id`, `events.name`, `events.boundary`, `events.origin`, `events.sources`, `lexicon.id`, `lexicon.group`, `lexicon.source`, `lexicon.text`, `lexicon.focus`, `lexicon.label`, `lexicon.sources`. Kiểm schema ở `specs/agent/002-agent-data-foundation/contracts/`, tham chiếu chéo, mẫu sai và phiên bản trước khi cho phép thử.
- [ ] T003 [P] Chuẩn bị đầu vào dựng độc lập tại `backend/tests/fixtures_events.py` theo `specs/agent/002-agent-data-foundation/quickstart.md`. Ẩn nhãn khi chạy và lưu riêng trường hợp thiếu quyền.

## Phase 3 · US1 · Phân biệt ý nghĩa gần nhau (P1)

- [ ] T004 [P] [US1] FR-01, FR-02 · Viết đối chứng trước tại `backend/tests/test_events_clauses.py`. EX_AUTH_1 và EX_AUTH_6 lần lượt cần DIRECT và ABSENT cho AUTH. EX_PRESS_6 không tạo yêu cầu gấp.
- [ ] T005 [US1] FR-01, FR-02 · Rà vai nói, phủ định và đường biên mệnh đề tại `backend/app/content_events/clauses.py`. Dùng danh mục 11 ý và tín hiệu đo SYNC riêng. Mỗi ý có định nghĩa, điều kiện hợp lệ, trường hợp loại và nguồn. Ghi riêng yêu cầu trực tiếp, phủ định, trích dẫn, chưa chắc. Câu vô hại có thể không sinh mã. Giữ nhiều ý cùng xuất hiện.

**Kiểm độc lập SC-01** · 11/11 ý có cặp trực tiếp và phản ví dụ. Không gán AUTH cho mã ưu đãi hoặc ADVANCE_FEE_REQUIRED cho “lần đầu”.

## Phase 4 · US2 · Ghi nhận đúng nguồn (P1)

- [ ] T006 [P] [US2] FR-03, FR-04 · Viết đối chứng trước tại `backend/tests/test_events_provenance.py`. Đổi cùng câu từ bản chép có nguồn sang tự khai. Giữ nhãn ngôn ngữ, chỉ bản chép được đi đường quan sát. Tự khai SYNC bị loại.
- [ ] T007 [US2] FR-03, FR-04 · Ánh xạ các loại nguồn sang sự kiện hoặc đề xuất chờ, chặn tự khai tín hiệu đo tại `backend/app/content_events/provenance.py`. Phân biệt lời trong clip, chữ trên khung hình, bản chép tay và tự khai. Mất từ phủ định, không rõ vai hoặc hai nguồn trái nhau phải hạ mức chắc chắn hoặc đánh dấu xung đột. Chỉ phép đo đã kiểm mới cấp SYNC. Cấm suy kỹ thuật từ giọng địa phương, chức danh hoặc lời tự nhận.

**Kiểm độc lập SC-02** · 0 tự khai chưa xác nhận biến thành quan sát, 0 SYNC thiếu phép đo. Báo đúng cực tính trên từng nguồn thử.

## Phase 5 · US3 · Đọc đúng phiên bản (P2)

- [ ] T008 [P] [US3] FR-05, FR-06 · Viết đối chứng trước tại `backend/tests/test_events_vocabulary.py`. EX_FIRST_1 có điều kiện nộp trước. EX_FIRST_6 chỉ là lần đầu. Đổi riêng bộ câu trong ghim cũ phải thất bại.
- [ ] T009 [US3] FR-05, FR-06 · So sánh bộ đọc FIRST cũ và ADVANCE_FEE_REQUIRED mới, kiểm ghim khi khôi phục tại `backend/app/content_events/vocabulary.py`. Tách FIRST cũ và ADVANCE_FEE_REQUIRED mới theo bộ ghim. Cấm dùng lẫn từ điển, câu hỏi và nhãn hiển thị giữa hai nghĩa. Truy vết biến thể về nhóm gốc, quyền và cách tạo. Chỉ nhận ví dụ không chứa thông tin nhận diện.

**Kiểm độc lập SC-03** · 100% hồ sơ cũ mở đúng nghĩa cũ. Ngăn mọi bộ ghim trộn FIRST cũ và ADVANCE_FEE_REQUIRED mới.

## Phase 6 · Hồi quy và bàn giao

- [ ] T010 [P] SC-04 · Đo M002-01 đến M002-05 trên cùng cặp tại `tests/agent/measure_events.py`. Tách ca lỗi và lát thiếu mẫu, đối chiếu ngưỡng và biến thể theo [giao thức](../metrics.md#m002).
- [ ] T011 FR-01–08 · Kiểm lại ca âm và quay lui ở `backend/tests/test_events_rollback.py`. Tất cả cặp quan trọng về bí mật, phủ định và ADVANCE_FEE_REQUIRED qua kiểm duyệt hai người. Không có SYNC do người dùng tự khai.
- [ ] T012 SC-01 đến SC-05 · Ghi mã bản, số đo, giới hạn, lỗi còn mở và quyết định của người duyệt ở `reports/agent/002.md`. Cập nhật `docs/next_turn/README.md` và `docs/rut_kinh_nghiem/README.md`.

## Dependencies & Execution Order

T001 → T002 và T003 → US1 → US2 → US3 → US4 → T010 và T011 → T012. Viết ca thử trước xử lý của cùng US. Sau khi khóa đầu vào có thể soạn T004, T006 và T008 song song trên ba tệp riêng. Chỉ nghiệm thu tích hợp khi đủ phụ thuộc ở [plan.md](plan.md).

## Implementation Strategy

Bước nhỏ nhất có thể kiểm riêng là T001–T005 cho US1. Phải bổ sung US4 trước khi tích hợp. Mở từng phần tiếp theo sau khi qua kiểm độc lập. Chuẩn bị bộ định nghĩa và ví dụ có phiên bản trong phạm vi thử, chặn mở rộng khi vi phạm điều kiện an toàn. Người rà là biên tập ngôn ngữ và người rà nhãn độc lập.

## US4 · Quan sát có nguồn và cùng yêu cầu (P1)

T005–T009, hợp đồng bằng chứng backend/005. Chốt trước khi nối 003. Giữ nguyên mã công việc cũ. Hoàn tất hai mục này trước vòng kiểm hồi quy cuối.

- [ ] T013 [P] [US4] FR-07, FR-08 · Viết đối chứng [ca X03, X04, X07, X10](../acceptance.md) tại `tests/agent/test_vee_002.py`. So clip có lời nhờ thanh toán và lời giục học bài với clip giục thanh toán đúng hóa đơn. Thử thêm bản chép thiếu phủ định có dấu hiệu chất lượng kém.
- [ ] T014 [US4] FR-07, FR-08 · Kiểm nguồn và phạm vi trước khi chuyển quan sát cho policy. Cách ly bộ mã ghim sai. Vị trí dự kiến `backend/app/content_events/provenance.py`. Áp [data-model.md](data-model.md) `observations.id`, `observations.request_id`, `observations.bundle`, `observations.event_code`, `observations.polarity`, `observations.speech_act`, `observations.actor_ref`, `observations.target_ref`, `observations.scope_ref`, `observations.source_channel`, `observations.source_ref`, `observations.source_revision`, `observations.clause_ref`, `observations.segment_ref`, `observations.start_ms`, `observations.end_ms`, `observations.extraction_method`, `observations.evidence_status`, `observations.quality_flag`, `observations.observed_at`.

**SC-05** · 0 quan sát mơ hồ được nâng thành yêu cầu trực tiếp. Cả hai cặp khác và cùng yêu cầu đều giữ đúng quan hệ, 0 lần viết lại lịch sử.
