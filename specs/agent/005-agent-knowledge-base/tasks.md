# Công việc module 005 · Nguồn và thẻ tri thức

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Ca kiểm](quickstart.md) · [Chỉ số](../metrics.md#m005)

Dự kiến sau duyệt. Đường dẫn tính từ gốc repository. [P] chỉ phần có thể làm song song trên tệp khác. Không nạp bộ DRAFT_ONLY làm dữ liệu thật.

## Phase 1 · Chuẩn bị

- [ ] T001 Khóa phiên bản đối chiếu mẫu cố định và tra từ khóa trên cùng bộ ca đủ quyền, phạm vi và quyền vào `reports/agent/005.md`. Đối chiếu `specs/agent/005-agent-knowledge-base/research.md` và 002, 004 và backend/003 US3 trước khi nối thật.

## Phase 2 · Nền dữ liệu

- [ ] T002 Xây bộ kiểm ngoại tuyến ở `backend/tests/validate_cards.py` theo [data-model.md](data-model.md) `sources.id`, `sources.publisher`, `sources.region`, `sources.title`, `sources.url`, `sources.locator`, `sources.use`, `sources.checked_on`, `sources.rights`, `sources.provider_allowed`, `sources.approved`, `cards.id`, `cards.version`, `cards.title`, `cards.requires`, `cards.blocks`, `cards.question`, `cards.sources`, `cards.guidance`, `cards.positive`, `cards.negative`, `cards.aliases`, `cards.state`, `cards.fixture_role`, `cards.actions`, `intake.id`, `intake.stream`, `intake.consent`, `intake.topic`, `intake.sources`, `intake.expected`, `intake.can_publish`. Kiểm schema ở `specs/agent/005-agent-knowledge-base/contracts/`, tham chiếu chéo, mẫu sai và phiên bản trước khi cho phép thử.
- [ ] T003 [P] Kiểm bảy ca tiếp nhận, rút đóng góp và tách quyền theo [quy trình](data-model.md). Chuẩn bị đầu vào dựng độc lập tại `backend/tests/fixtures_cards.py` theo `specs/agent/005-agent-knowledge-base/quickstart.md`. Ẩn nhãn khi chạy và lưu riêng trường hợp thiếu quyền.

## Phase 3 · US1 · Sàng lọc nguồn (P1)

- [ ] T004 [P] [US1] FR-01, FR-02 · Viết đối chứng trước tại `backend/tests/test_cards_review.py`. Thử trực tiếp sổ DRAFT, phải từ chối toàn bộ thẻ. Giả lập quyền trong bộ thử riêng rồi đưa K04 vào kết quả, phải chặn.
- [ ] T005 [US1] FR-01, FR-02 · Kiểm sổ nguồn, từ chối quyền thiếu và tự duyệt tại `backend/app/knowledge_releases/review.py`. Theo dõi chủ quản, phạm vi, phiên bản và hạn nguồn. Loại nhận diện và lệnh nhúng. Tách phản hồi chủ đề khỏi tài liệu độc lập. Có ca dương, ca loại trừ và người duyệt khác người soạn. Khi sửa thẻ phải rà lại. Đã duyệt vẫn cần phát hành.

**Kiểm độc lập SC-01** · 14/14 nguồn tham khảo bị chặn khi thử xuất bản trực tiếp. Không chấp nhận tự duyệt.

## Phase 4 · US2 · Áp dụng thẻ đúng tình huống (P1)

- [ ] T006 [P] [US2] FR-03, FR-04 · Viết đối chứng trước tại `backend/tests/test_cards_lookup.py`. MEDIA_2 trước YES là HINT, sau YES đủ K02. MEDIA_3 trả NO nên không khớp. Thử mất kênh, sai bản, thiếu quyền.
- [ ] T007 [US2] FR-03, FR-04 · Đối chiếu điều kiện khớp và trích dẫn với bản ghim tại `backend/app/knowledge_releases/lookup.py`. Lọc theo quyền, ngôn ngữ, thời hạn, nguồn, bản ghim, phủ định và loại trừ trước xếp hạng. Từ khóa đơn độc không tạo dữ kiện. Phân biệt khớp, gợi ý, không khớp, thu hồi và lỗi dịch vụ. Chỉ dẫn nguồn đúng thẻ. Không tạo khẳng định khi vắng căn cứ.

**Kiểm độc lập SC-02** · Đúng cả hai đối chứng trên mỗi thẻ. K02 chỉ khớp khi có đủ phép đo và xác nhận, K04 luôn bị loại khi rút.

## Phase 5 · US3 · Giữ lịch sử và thu hồi (P2)

- [ ] T008 [P] [US3] FR-05, FR-06 · Viết đối chứng trước tại `backend/tests/test_cards_revocation.py`. ACCOUNT_1 cho cùng YES ở R1 và R2. Cả hai VERIFY, chỉ R2 đủ K05. Rút thẻ rồi đọc lại, vẫn giữ ADVANCE_FEE_REQUIRED đã xác nhận.
- [ ] T009 [US3] FR-05, FR-06 · Thử thu hồi cả thẻ, câu phụ thuộc, bí danh sau quay lui tại `backend/app/knowledge_releases/revocation.py`. Ghim đồng bộ thẻ, bộ câu và chỉ mục. Thu hồi chặn cả câu và bí danh phụ thuộc nhưng giữ xác nhận có nguồn độc lập. Khi lỗi tra cứu, dùng mẫu độc lập còn quyền. Không dùng lỗi làm điều kiện mở lượt sinh.

**Kiểm độc lập SC-03** · Đúng toàn bộ ma trận R1/R2 và thu hồi. 0 gợi ý bị rút còn xuất hiện, 0 lỗi tra được ghi là MISS.

## Phase 6 · Hồi quy và bàn giao

- [ ] T010 [P] SC-04 · Đo M005-01 đến M005-05 trên cùng cặp tại `tests/agent/measure_cards.py`. Tách ca lỗi và lát thiếu mẫu, đối chiếu ngưỡng và biến thể theo [giao thức](../metrics.md#m005).
- [ ] T011 FR-01–08 · Kiểm lại ca âm và quay lui ở `backend/tests/test_cards_rollback.py`. Không thẻ ngoài quyền, sai phiên bản hay đã rút xuất hiện. Mỗi thẻ đủ điều kiện phải trỏ được về đúng bản nguồn.
- [ ] T012 SC-01 đến SC-05 · Ghi mã bản, số đo, giới hạn, lỗi còn mở và quyết định của người duyệt ở `reports/agent/005.md`. Cập nhật `docs/next_turn/README.md` và `docs/rut_kinh_nghiem/README.md`.

## Dependencies & Execution Order

T001 → T002 và T003 → US1 → US2 → US3 → US4 → T010 và T011 → T012. Viết ca thử trước xử lý của cùng US. Sau khi khóa đầu vào có thể soạn T004, T006 và T008 song song trên ba tệp riêng. Chỉ nghiệm thu tích hợp khi đủ phụ thuộc ở [plan.md](plan.md).

## Implementation Strategy

Bước nhỏ nhất có thể kiểm riêng là T001–T005 cho US1. Phải bổ sung US4 trước khi tích hợp. Mở từng phần tiếp theo sau khi qua kiểm độc lập. Chuẩn bị danh mục nguồn và thẻ dự thảo trong phạm vi thử, chặn mở rộng khi vi phạm điều kiện an toàn. Người rà là biên tập viên, người duyệt độc lập và người phát hành.

## US4 · Thẻ có nguồn và quyền hiện hành (P1)

T005–T009, backend/003 và 001 US3. Có thể duyệt phần cốt lõi với KB tắt. Giữ nguyên mã công việc cũ. Hoàn tất hai mục này trước vòng kiểm hồi quy cuối.

- [ ] T013 [P] [US4] FR-07, FR-08 · Viết đối chứng [ca X06, X08, X09, X10](../acceptance.md) tại `tests/agent/test_vee_005.py`. Mở hồ sơ R2 đang khớp K05, rút thẻ, quay lui và đọc lại ở hai tab. So với trường hợp nguồn còn quyền nhưng sai phiên bản quyết định.
- [ ] T014 [US4] FR-07, FR-08 · Đối chiếu owner_view, snapshot và sổ thu hồi ở mọi lần đọc. Kiểm quyền nguồn và vô hiệu hóa dẫn xuất. Vị trí dự kiến `backend/app/knowledge_releases/service.py`.

**SC-05** · 0 thẻ sai bản hoặc đã rút được phục vụ. 100% trường hợp không kiểm chứng được nguồn đi đường dự phòng phù hợp quyền.
