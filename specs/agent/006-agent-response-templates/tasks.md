# Công việc module 006 · Mẫu hội thoại và giải thích

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Ca kiểm](quickstart.md) · [Chỉ số](../metrics.md#m006)

Dự kiến sau duyệt. Đường dẫn tính từ gốc repository. [P] chỉ phần có thể làm song song trên tệp khác. Không nạp bộ DRAFT_ONLY làm dữ liệu thật.

## Phase 1 · Chuẩn bị

- [ ] T001 Khóa phiên bản đối chiếu bốn câu ADVICE cố định của backend/002, phạm vi và quyền vào `reports/agent/006.md`. Đối chiếu `specs/agent/006-agent-response-templates/research.md` và 001, 003 và đầu ra hợp lệ của 005 khi có trước khi nối thật.

## Phase 2 · Nền dữ liệu

- [ ] T002 Xây bộ kiểm ngoại tuyến ở `backend/tests/validate_templates.py` theo [data-model.md](data-model.md) `templates.id`, `templates.action`, `templates.text`, `templates.requires`, `templates.slots`, `templates.fallback`, `templates.sources`. Kiểm schema ở `specs/agent/006-agent-response-templates/contracts/`, tham chiếu chéo, mẫu sai và phiên bản trước khi cho phép thử.
- [ ] T003 [P] Chuẩn bị đầu vào dựng độc lập tại `backend/tests/fixtures_templates.py` theo `specs/agent/006-agent-response-templates/quickstart.md`. Ẩn nhãn khi chạy và lưu riêng trường hợp thiếu quyền.

## Phase 3 · US1 · Đọc hành động trước (P1)

- [ ] T004 [P] [US1] FR-01, FR-02 · Viết đối chứng trước tại `backend/tests/test_templates_render.py`. OTP_1 cần AUTH_NOW, MEDIA_5 cần BASE_INSUFFICIENT và giới hạn kênh. Không điền P1=0.
- [ ] T005 [US1] FR-01, FR-02 · Đối chiếu mẫu với bốn hành động và nguồn hiện hành tại `backend/app/verification/render.py`. Có mẫu cơ bản độc lập cho bốn hành động. Mọi cách diễn đạt phải giữ hành động và mức chắc chắn. Chỉ nêu khẳng định cụ thể khi có căn cứ và nguồn đúng hồ sơ. Không suy danh tính, động cơ, an toàn hay nguyên nhân giả mạo.

**Kiểm độc lập SC-01** · 4/4 hành động có mẫu cơ bản cùng nghĩa. 0 câu khẳng định an toàn do điểm P1 hoặc thiếu tín hiệu.

## Phase 4 · US2 · Hiểu và sửa dữ kiện (P1)

- [ ] T006 [P] [US2] FR-03, FR-04 · Viết đối chứng trước tại `backend/tests/test_templates_slots.py`. Mô phỏng PROPOSE với nhãn PRESS đã duyệt rồi RETRACT. Thử chèn biến ngoài danh sách, phải bỏ thông báo đó. Kiểm CHANGE trước và sau.
- [ ] T007 [US2] FR-03, FR-04 · Khóa tập biến theo mẫu, kiểm không lộ chat và nhầm xuất xứ tại `backend/app/verification/slots.py`. Hỗ trợ lý do hỏi, chờ duyệt, không hiểu, dừng, sửa, xung đột và rút mà không yêu cầu nhập bí mật. Mỗi biến chỉ nhận nội dung đã chuẩn hóa theo danh mục. Không chèn chat, tên, URL, đánh dấu thực thi hoặc mốc thiếu căn cứ.

**Kiểm độc lập SC-02** · 22/22 mẫu kiểm đúng điều kiện, tập biến và đường dự phòng. 0 biến lấy thẳng từ chat.

## Phase 5 · US3 · Đọc được khi thiếu dịch vụ (P2)

- [ ] T008 [P] [US3] FR-05, FR-06 · Viết đối chứng trước tại `backend/tests/test_templates_fallback.py`. Ép TIMEOUT, REVOKED và STALE riêng. Tải lại bằng bàn phím, xác nhận thông báo chỉ đọc một lần. Mất quyền hoàn toàn phải chặn đọc.
- [ ] T009 [US3] FR-05, FR-06 · Thử fallback không vòng và bàn phím trên giao diện Vee tại `backend/app/verification/fallback.py`. Thiếu biến, sai nguồn, hết giờ hoặc nhận kết quả muộn thì trả mẫu độc lập phù hợp bản hiện tại. Mất quyền thì chặn trả. Thông báo thay đổi không cướp tiêu điểm hoặc đọc lặp. Mọi chức năng chính dùng được bằng bàn phím.

**Kiểm độc lập SC-03** · Đúng toàn bộ ca mất quyền, rút nguồn, tải lại và thông báo thay đổi. Luồng chính hoàn thành bằng bàn phím.

## Phase 6 · Hồi quy và bàn giao

- [ ] T010 [P] SC-04 · Đo M006-01 đến M006-05 trên cùng cặp tại `tests/agent/measure_templates.py`. Tách ca lỗi và lát thiếu mẫu, đối chiếu ngưỡng và biến thể theo [giao thức](../metrics.md#m006).
- [ ] T011 FR-01–08 · Kiểm lại ca âm và quay lui ở `backend/tests/test_templates_rollback.py`. Không đổi hành động, không có phát biểu sai nguồn hoặc biến chứa thông tin riêng. Bốn hành động đều có đường dự phòng.
- [ ] T012 SC-01 đến SC-05 · Ghi mã bản, số đo, giới hạn, lỗi còn mở và quyết định của người duyệt ở `reports/agent/006.md`. Cập nhật `docs/next_turn/README.md` và `docs/rut_kinh_nghiem/README.md`.

## Dependencies & Execution Order

T001 → T002 và T003 → US1 → US2 → US3 → US4 → T010 và T011 → T012. Viết ca thử trước xử lý của cùng US. Sau khi khóa đầu vào có thể soạn T004, T006 và T008 song song trên ba tệp riêng. Chỉ nghiệm thu tích hợp khi đủ phụ thuộc ở [plan.md](plan.md).

## Implementation Strategy

Bước nhỏ nhất có thể kiểm riêng là T001–T005 cho US1. Phải bổ sung US4 trước khi tích hợp. Mở từng phần tiếp theo sau khi qua kiểm độc lập. Chuẩn bị mẫu tiếng việt và danh mục biến trong phạm vi thử, chặn mở rộng khi vi phạm điều kiện an toàn. Người rà là biên tập trải nghiệm và kiểm thử tiếp cận.

## US4 · Hai kết quả và ba phần giải thích (P1)

Sau khi khóa đầu ra 001 và 003. Tạo mẫu nền trước khi kiểm tích hợp KB ở T009. Giữ nguyên mã công việc cũ. Hoàn tất hai mục này trước vòng kiểm hồi quy cuối.

- [ ] T013 [P] [US4] FR-07, FR-08 · Viết đối chứng [ca X01, X02, X05, X12](../acceptance.md) tại `tests/agent/test_vee_006.py`. Đọc hai cặp điểm cao và thấp, thử thiếu âm thanh và phát ngôn bị gán cho một người nổi tiếng. Yêu cầu người xem chỉ đúng nguồn của từng khẳng định.
- [ ] T014 [US4] FR-07, FR-08 · Dựng riêng hai kết quả và ba phần giải thích, kiểm thứ tự đọc, mất quyền và thiếu đoạn. Vị trí dự kiến `frontend/src/features/verification/Verification.tsx`.

**SC-05** · 100% ca đối chứng tách hai kết quả, 0 kết luận an toàn hoặc xác thực danh tính dựa vào điểm, công bố, tên hay watermark.
