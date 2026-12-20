# Công việc module 003 · Luật khuyến nghị và điều kiện dừng

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Ca kiểm](quickstart.md) · [Chỉ số](../metrics.md#m003)

Dự kiến sau duyệt. Đường dẫn tính từ gốc repository. [P] chỉ phần có thể làm song song trên tệp khác. Không nạp bộ DRAFT_ONLY làm dữ liệu thật.

## Phase 1 · Chuẩn bị

- [ ] T001 Khóa phiên bản đối chiếu policy-4.4 trên cùng tập mã đã chuẩn hóa, phạm vi và quyền vào `reports/agent/003.md`. Đối chiếu `specs/agent/003-agent-rule-base/research.md` và 002 và backend/002 trước khi nối thật.

## Phase 2 · Nền dữ liệu

- [ ] T002 Xây bộ kiểm ngoại tuyến ở `backend/tests/validate_rules.py` theo [data-model.md](data-model.md) `rules.id`, `rules.rank`, `rules.all`, `rules.action`, `rules.why`, `rules.sources`. Kiểm schema ở `specs/agent/003-agent-rule-base/contracts/`, tham chiếu chéo, mẫu sai và phiên bản trước khi cho phép thử.
- [ ] T003 [P] Chuẩn bị đầu vào dựng độc lập tại `backend/tests/fixtures_rules.py` theo `specs/agent/003-agent-rule-base/quickstart.md`. Ẩn nhãn khi chạy và lưu riêng trường hợp thiếu quyền.

## Phase 3 · US1 · Ngăn hành động nhạy cảm (P1)

- [ ] T004 [P] [US1] FR-01, FR-02 · Viết đối chứng trước tại `backend/tests/test_rules_rules.py`. OTP_1 khớp R01. OTP_2 không khớp R01. REVIEW_1 giữ R01 và CONFLICT. Thử thêm PAY+MISMATCH, APP+PRESS và ADVANCE_FEE_REQUIRED+PRESS.
- [ ] T005 [US1] FR-01, FR-02 · So bảng ưu tiên với hàm decide và lý do độc lập tại `backend/app/decision_policy/rules.py`. Ưu tiên AUTH, PAY kèm PRESS hoặc MISMATCH, APP hoặc ADVANCE_FEE_REQUIRED kèm PRESS. Không coi điểm kỹ thuật là đầu vào quyết định. Giữ mọi căn cứ độc lập. Không xóa yêu cầu trực tiếp khi tự khai phủ nhận. Trả đủ lý do, kể cả xung đột.

**Kiểm độc lập SC-01** · Đúng 5/5 hàng PAUSE và các phản ví dụ tương ứng. AUTH kèm phủ nhận vẫn PAUSE và có CONFLICT.

## Phase 4 · US2 · Giữ khoảng cho xác minh (P1)

- [ ] T006 [P] [US2] FR-03, FR-04 · Viết đối chứng trước tại `backend/tests/test_rules_revisions.py`. TRANSFER_1 mở R06 rồi R02. Rút PRESS còn R06. MEDIA_5 mở R13, MEDIA_1 mở R14.
- [ ] T007 [US2] FR-03, FR-04 · Kiểm nhánh dữ kiện thiếu, xung đột và chuỗi rút xác nhận tại `backend/app/decision_policy/revisions.py`. Tách Xác minh, Chưa đủ dữ kiện và Chưa khớp quy tắc. Thiếu kênh không tự bảo đảm an toàn. Chỉ dùng quan sát đủ tin cậy và YES có hiệu lực. Từ khóa, đề xuất, câu hỏi và thẻ chưa đủ điều kiện không được tạo tín hiệu dương.

**Kiểm độc lập SC-02** · Đúng 4/4 hành động và ba bước VERIFY → PAUSE → VERIFY khi bổ sung rồi rút PRESS.

## Phase 5 · US3 · Kiểm mức can thiệp (P2)

- [ ] T008 [P] [US3] FR-05, FR-06 · Viết đối chứng trước tại `backend/tests/test_rules_comparators.py`. Với PAY đơn lẻ, A và C trả VERIFY, B trả PAUSE. Thêm PRESS thì A và B trả PAUSE, C trả VERIFY. Giữ riêng số câu đã phát.
- [ ] T009 [US3] FR-05, FR-06 · Tách quyết định và dừng hỏi, chạy đối chứng rộng và hẹp ngoài luồng thật tại `backend/app/decision_policy/comparators.py`. Sau PAUSE không phát câu mới. Đếm đúng số đã dùng khi bằng chứng đến muộn. Cho phép sửa thủ công. Đánh giá riêng kết quả ban đầu, sau xác nhận và sau sửa. Giữ nguyên hành động nếu chỉ đổi cách diễn đạt.

**Kiểm độc lập SC-03** · Đủ kết quả của cả ba chính sách trên cùng mã. Tách bỏ sót, báo nhầm và mất cơ hội hỏi. 0 câu mới sau PAUSE ở ứng viên.

## Phase 6 · Hồi quy và bàn giao

- [ ] T010 [P] SC-04 · Đo M003-01 đến M003-05 trên cùng cặp tại `tests/agent/measure_rules.py`. Tách ca lỗi và lát thiếu mẫu, đối chiếu ngưỡng và biến thể theo [giao thức](../metrics.md#m003).
- [ ] T011 FR-01–08 · Kiểm lại ca âm và quay lui ở `backend/tests/test_rules_rollback.py`. Mọi hàng của bảng quyết định chuẩn và phản ví dụ bắt buộc đều khớp. Không đổi hành động theo P1 hoặc câu chữ của mẫu.
- [ ] T012 SC-01 đến SC-05 · Ghi mã bản, số đo, giới hạn, lỗi còn mở và quyết định của người duyệt ở `reports/agent/003.md`. Cập nhật `docs/next_turn/README.md` và `docs/rut_kinh_nghiem/README.md`.

## Dependencies & Execution Order

T001 → T002 và T003 → US1 → US2 → US3 → US4 → T010 và T011 → T012. Viết ca thử trước xử lý của cùng US. Sau khi khóa đầu vào có thể soạn T004, T006 và T008 song song trên ba tệp riêng. Chỉ nghiệm thu tích hợp khi đủ phụ thuộc ở [plan.md](plan.md).

## Implementation Strategy

Bước nhỏ nhất có thể kiểm riêng là T001–T005 cho US1. Phải bổ sung US4 trước khi tích hợp. Mở từng phần tiếp theo sau khi qua kiểm độc lập. Chuẩn bị bảng luật và ca đối chiếu trong phạm vi thử, chặn mở rộng khi vi phạm điều kiện an toàn. Người rà là chủ chính sách và qa độc lập.

## US4 · Quyết định theo từng yêu cầu (P1)

Sau khi chốt 002 và trước khi nối 001, 004. Đối chiếu T005–T009. Giữ nguyên mã công việc cũ. Hoàn tất hai mục này trước vòng kiểm hồi quy cuối.

- [ ] T013 [P] [US4] FR-07, FR-08 · Viết đối chứng [ca X01, X02, X04, X11](../acceptance.md) tại `tests/agent/test_vee_003.py`. Hai người nói về hai việc khác nhau tạo PAY và PRESS. Kết quả phải là VERIFY. Liên kết cả hai vào cùng yêu cầu thanh toán thì PAUSE.
- [ ] T014 [US4] FR-07, FR-08 · Tính riêng theo phạm vi rồi chọn hàng thắng và tạo dấu vết lý do đã lược. Giữ bộ đọc cũ. Vị trí dự kiến `backend/app/decision_policy/rules.py`.

**SC-05** · 0 lần PAUSE do ghép khác yêu cầu trên ca bắt buộc. Cùng yêu cầu phải kích hoạt đúng R02–R05. Tái lập được luật thắng.
