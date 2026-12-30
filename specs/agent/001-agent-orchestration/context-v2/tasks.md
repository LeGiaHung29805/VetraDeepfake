# Tiến độ C01–C05 trong Vee V2

[Phạm vi](spec.md) · [Thứ tự tích hợp](plan.md) · [Cách kiểm](quickstart.md)

**C01–C03** có [biên bản P0](../../../../reports/vee-context-p0.md) cho T001–T020. **C04–C05** được duyệt ngày 28/12/2026. [Biên bản thăm dò](../../../../reports/vee-context-v2.md) ghi riêng 24 nhánh cục bộ, 12 phép so P95, nguồn của sáu nhóm và số lượt Gemini thực gửi. Dấu hoàn thành T021–T032 ghi nhận phần triển khai, kiểm thử và báo cáo theo điều kiện. T032 đã gửi đủ 68/68 lượt sinh có điều kiện áp dụng, gồm 52 lượt Flash và [16 lượt Flash-Lite](../../../../reports/vee-context-v2.md#flash-lite). G3 không có ca đủ điều kiện. Đã nhận 62/62 vector hợp lệ. Không dùng dấu hoàn thành để kết luận đạt chỉ tiêu AI hoặc nghiệm thu tập kín.

Mã T chỉ thuộc `001/context-v2`. Đường dẫn tính từ gốc dự án. `[P]` cho phép làm song song khi đầu vào chung đã sẵn sàng. Viết và xác nhận ca thất bại trước khi sửa hành vi.

## Phase 1 · Chuẩn bị

- [X] T001 Khóa tập ca LEGACY và điều kiện so với V2 trong `backend/tests/test_vee_context_compat.py`, gồm quyền, P1, luật, hỏi, Shadow, m17 và m20. FR-001, FR-009, SC-004.
- [X] T002 [P] Soạn dữ liệu CT01–CT12 mới trong `backend/tests/fixtures/vee_context_cases.py` theo [hồ sơ mẫu](quickstart.md), phân loại UI/API/hợp đồng. Không đưa oracle vào tải tin. FR-010, SC-005.

## Phase 2 · Hợp đồng dùng chung

- [X] T003 Cập nhật đồng thời `specs/backend/009-backend-foundation/contracts/backend.openapi.json` và `specs/backend/009-backend-foundation/contracts/web.openapi.json` theo [C03](contracts/revision.md), kèm kiểm tương thích ở `tests/contracts/test_vee_context.py`. FR-001, FR-005, FR-007, SC-001.
- [X] T004 [P] Khai báo điều kiện phụ thuộc từng đích, chặn tổ hợp chưa kiểm trong `backend/app/vee/context_questions.py` và `backend/tests/test_vee_context_targets.py`. Dùng [`Fact.target`, `Fact.parents`](data-model.md#fact) và kiểm cấm PARTIAL. FR-002, FR-008, SC-003.
- [X] T005 Ghim chế độ thử chỉ cho phiên mới tại `backend/app/vee/service.py` và kiểm đọc bản cũ trong `backend/tests/test_vee_context_compat.py`. Áp dụng [`Memory.profile`, `Memory.scope`](data-model.md#memory). FR-001, FR-003, SC-001.

## Phase 3 · US1 · Conversation Memory · P0

**Kiểm riêng.** Dùng lệnh có cấu trúc, tải lại và so từng lời theo việc, người, thời điểm, nguồn. Đổi chủ, xóa và thu hồi phải mất quyền trên cả dẫn xuất.

- [X] T006 [P] [US1] Viết kiểm thử dựng lại, lẫn hai việc, hai tổ chức, hết quyền, không ghi vào base và dọn lịch sử trong `backend/tests/test_vee_memory.py`. FR-001, FR-002, FR-003, SC-001.
- [X] T007 [P] [US1] Định nghĩa kiểu ảnh chỉ đọc và kiểm tương thích trong `frontend/src/features/verification/veeSession.ts` và `frontend/tests/vee-memory.mjs`. FR-002, FR-003, SC-001.
- [X] T008 [US1] Dựng chỉ mục nguồn và lịch sử có phiên bản tại `backend/app/vee/context_memory.py` theo [`Fact.id`, `Fact.target`, `Fact.value`, `Fact.origin`, `Fact.state`, `Fact.parents`, `Fact.predecessor`](data-model.md#fact). FR-002, FR-008, SC-001, SC-003.
- [X] T009 [US1] Tích hợp ảnh hiện hành vào `backend/app/vee/session.py` và `backend/app/vee/service.py` theo [`Memory.scope`, `Memory.profile`, `Memory.version`, `Memory.context_revision`, `Memory.binding`](data-model.md#memory). Kiểm xóa đồng bộ ở `backend/app/storage/purge.py`. Nếu cần đổi schema, thêm migration cộng được ở `backend/migrations/versions/` và kiểm quay lui. FR-001, FR-002, FR-003, SC-001.
- [X] T010 [US1] Hiện mục căn cứ, nguồn và quyền thao tác trong `frontend/src/features/verification/ServiceVeeCase.tsx`, che dữ liệu khi đổi hồ sơ hoặc mất quyền. FR-003, SC-001.

## Phase 4 · US2 · Hiểu tiếng Việt · P0

**Kiểm riêng.** Phát cùng ảnh và cặp câu gần nghĩa, ghi dự đoán đầu tiên. Xác nhận không đổi version, lượt hỏi hoặc điểm trước khi ghi.

- [X] T011 [P] [US2] Tạo bộ kiểm câu ngắn, phủ định, trích dẫn, nhiều đích, Unicode, bí mật và chỉ thị lồng tại `backend/tests/test_vee_context_vi.py` và `backend/tests/test_vee_context_language.py`. FR-004, FR-005, SC-002.
- [X] T012 [P] [US2] Kiểm giới hạn, chủ, CSRF, gửi lặp, câu đóng, binding hết hiệu lực và không ghi lời thô ở `backend/tests/test_vee_context_preview.py`. FR-005, FR-006, SC-001, SC-004.
- [X] T013 [US2] Dùng `backend/app/vee/vietnamese.py` làm mốc, xây bộ đề xuất cục bộ ở `backend/app/vee/context_vi.py` theo [`Proposal.reading`, `Proposal.support`, `Proposal.intent`, `Proposal.target`, `Proposal.decision`, `Proposal.reason`, `Proposal.selections`](vietnamese.md#proposal). Không cho 002 gọi LLM. FR-004, FR-005, FR-006, SC-002.
- [X] T014 [US2] Nối giao tiếp chỉ xem trước ở `backend/app/vee/api.py`, `backend/app/vee/api_models.py` và `frontend/src/features/verification/veeSession.ts`, xác thực phiên hiện tại, kiểm đích và lọc đầu ra. FR-005, FR-006, SC-001, SC-002.
- [X] T015 [US2] Hiện gợi ý, chọn tay và hủy nháp trong `frontend/src/features/verification/ServiceVeeCase.tsx`, kiểm mất quyền, hủy nháp và câu tự mở tại `frontend/tests/vee-preview-context.mjs`. FR-005, FR-006, SC-002.

## Phase 5 · US3 · Sửa và rút · P0

**Kiểm riêng.** So CT01, CT05, CT07, CT11 sau xác nhận, nhắc lại, tải lại, chốt và mở lại. Kiểm từ chối phiên cũ và không sinh tác dụng phụ hai lần.

- [X] T016 [P] [US3] Thêm ca sửa, rút, cùng giá trị, hai tab, lỗi commit, thêm lại thao tác cũ và nguồn độc lập tại `backend/tests/test_vee_revision.py`. FR-007, FR-008, SC-003.
- [X] T017 [P] [US3] Thêm ca P1 muộn, PAUSE, câu đã phát, dừng, thu hồi và EXPLAIN hoàn tất sau sửa tại `backend/tests/test_vee_revision_guards.py`. FR-009, FR-014, SC-004.
- [X] T018 [US3] Thay quy tắc bỏ theo thứ tự bằng đóng phụ thuộc trong profile mới tại `backend/app/vee/session.py` và `backend/app/vee/context_memory.py` theo [`Fact.state`, `Fact.parents`, `Fact.predecessor`](data-model.md#fact). FR-007, FR-008, SC-003.
- [X] T019 [US3] Kiểm lặp, phiên và giao dịch nguyên tử ở `backend/app/vee/service.py`. Kiểm lại phần phụ thuộc tại đặt, nhận, hoàn tất và đọc ở `backend/app/vee/auto_miss.py`. Không thay chính sách 003 hoặc Shadow. FR-008, FR-009, SC-003, SC-004.
- [X] T020 [US3] Nối xem trước ảnh hưởng, xác nhận, rút, làm mới khi 409 và bỏ phản hồi cũ ở `frontend/src/features/verification/veeSession.ts`, `frontend/src/features/verification/ServiceVeeCase.tsx` và `frontend/src/features/verification/service-vee.css`. Kiểm bàn phím, màn hẹp và hai tab tại `frontend/tests/vee-revision.mjs`. FR-007, FR-008, SC-003.


## Phase 6 · US4 · Đánh giá theo cặp · P1

**Kiểm riêng.** Cố ý để một lời cũ quay lại ở lần nhắc. Phải trượt cả cặp và chỉ đúng bước lỗi đầu tiên. Dừng thử sau khi gửi một đầu vào rồi tiếp tục mà không phát lại.

- [X] T021 [P] [US4] Kiểm tách nhóm, mù nhãn, [phân bố ứng viên](evaluation.md#candidate-matrix), tính điểm cặp, mẫu số khi từ chối và lỗi ở `scripts/vee_context/test_pairs.py`. FR-010, SC-005.
- [X] T022 [P] [US4] Kiểm hạn mức, quyền, tương thích model, sai JSON, thiếu token và phục hồi lượt dở tại `scripts/vee_context/test_resume.py`. FR-011, FR-012, SC-006.
- [X] T023 [US4] Xây phần đọc đề, khóa manifest và chấm theo [`Pair.family`, `Pair.prefix`, `Pair.delta`, `Pair.probe`, `Pair.gold`, `Pair.rights`](evaluation.md#pair) ở `scripts/vee_context/pairs.py` và `scripts/vee_context/score.py`. Tách người giữ nhãn khỏi tiến trình dự đoán. FR-010, FR-012, SC-005, SC-006.
- [X] T024 [US4] Nối [lệnh chạy](quickstart.md), sổ tiếp tục, M0–M2 và G1 ở `scripts/vee_context/run.py` và `scripts/vee_context/provider.py`. Dùng adapter `backend/app/vee/gemini.py` qua profile thử riêng, giữ V1. FR-006, FR-011, FR-012, SC-002, SC-006.
- [X] T025 [US4] Xuất báo cáo theo cặp, nhóm, phương pháp, độ bất định, chi phí và thời gian tại `scripts/vee_context/report.py`. Dữ liệu thực nghiệm vào `artifacts/vee-context/` theo [C04](evaluation.md#resume). FR-011, FR-012, SC-005, SC-006.

## Phase 7 · US5 · Căn cứ từng ý và RAG · P1

**Kiểm riêng.** Ca cần tri thức phải thay đổi khi tắt phần truy hồi. Đưa thẻ sai tiến độ lên hạng đầu và rút quyền một nguồn trong khi chờ. Phải chặn nội dung mất căn cứ, không biến thành NO_CARD.

- [X] T026 [P] [US5] Soạn ca dương và âm KB1–KB6 ở `backend/tests/test_vee_context_grounding.py`. Kiểm bản nháp bị khóa, nguồn độc lập, điều kiện loại trừ, thời hạn và rút giữa hai bước. FR-013, FR-015, SC-007, SC-008.
- [X] T027 [P] [US5] Viết kiểm thẻ trùng cha, quyền trước xếp hạng, RRF, vector sai chiều, truy vấn trái nghĩa, thiếu ý sau đóng gói, G4a và G4b tách biệt tại `scripts/vee_context/test_retrieval.py`. FR-011, FR-013, FR-014, SC-006, SC-007.
- [X] T028 [US5] Gắn và kiểm [`Support.kind`, `Support.claim`, `Support.facts`, `Support.sources`, `Support.verdict`](grounding.md#support) tại `backend/app/vee/retrieval.py` và `backend/app/vee/flex.py`. Kiểm D08 qua `backend/app/vee/auto_miss.py`, giữ quyền hạn chế hiện hành. FR-013, FR-014, SC-004, SC-007.
- [X] T029 [US5] Chuẩn bị kho thí nghiệm độc lập tại `scripts/vee_context/corpus.py`. Đối chiếu sáu nhóm với các nguồn, phân quyền và khả năng biểu diễn. Không thay bản 005 đang ghim. FR-013, FR-015, SC-008.
- [X] T030 [US5] Thực hiện Q0–Q2, K0–K2, R0–R6 và G2–G4 theo điều kiện trong [hợp đồng thử](contracts/rag-gemini.md) ở `scripts/vee_context/retrieve.py` và `scripts/vee_context/provider.py`. Chặn model khác, không dùng mô phỏng để tính điểm. FR-011, FR-012, FR-013, FR-014, SC-006, SC-007.

## Phase 8 · Đối chiếu toàn luồng

- [X] T031 Chạy luồng mới theo `specs/agent/001-agent-orchestration/context-v2/quickstart.md` trong môi trường tách biệt. Ghi kết quả mới theo tầng thực thi tại `reports/vee-context-v2.md`. Kiểm nhóm PAUSE từng cấu hình. Không phát lại các phiên đã gửi. FR-008, FR-009, FR-010, SC-001, SC-002, SC-003, SC-004, SC-005.
- [X] T032 Khi manifest, quyền và ngân sách đã đạt, dùng `scripts/vee_context/run.py` trên phần chưa gửi. Đợt tiếp nối dùng [bộ chạy Lite](../../../../scripts/vee_context/lite/__main__.py) cho bốn cặp chưa gửi theo [hợp đồng](contracts/rag-gemini.md#lite-only). Bổ sung số đo LIVE, lỗi và phần còn thiếu vào `reports/vee-context-v2.md`. Nếu bị chặn, ghi rõ và không tuyên bố nghiệm thu AI. FR-011, FR-012, FR-013, FR-014, FR-015, SC-006, SC-007, SC-008.

## Phase 9 · Câu hỏi nối tiếp trên tập dev mới

- [X] T033 [US2] Tách câu hỏi tiếp khỏi khai, sửa, rút ở [bộ đọc M2](../../../../backend/app/vee/followup.py). Kiểm dấu, chủ thể, thao tác, phiên bản và việc không ghi bằng [66 ca](../../../../backend/tests/test_vee_followup.py), gồm API của chủ hồ sơ. Xem [quy tắc](vietnamese.md#followup-v2).
- [X] T034 [US4] Khóa [phép thử theo cặp](evaluation.md#dev-followup), [hai chỉ dẫn và cách chọn M2](../../../../scripts/vee_context/followup/methods.py). Kiểm mất quyền, phản hồi bị loại, chặn gửi trùng và đối chiếu sổ bằng [20 ca](../../../../scripts/vee_context/test_followup.py). Không dùng kiểm thử phần mềm làm điểm mô hình.
- [X] T035 [US4] Đo hai bản Flash-Lite trên 36 lượt mỗi bản. Chấm ngoại tuyến các lượt khớp, ghi cả thay đổi bất lợi, tách hiệu quả chỉ dẫn khỏi hiệu quả dự phòng và đối chiếu đủ biên nhận ở [báo cáo dev](../../../../reports/vee-followup-dev.md). Không mở lại phiên cũ hoặc thay đổi điều kiện nghiệm thu 007.

- [X] T036 [US2, US4] Sửa cách nhận lời xin hướng dẫn, hỏi về thao tác, đại từ và lời thuật yêu cầu. Kiểm xung đột giữa loại yêu cầu và tiến độ. Đối chiếu ngoại tuyến bằng [biên nhận đã khóa](../../../../scripts/vee_context/followup/offline.py), giữ nguyên số đo đầu và tách [40 ca M2 mới](../../../../reports/vee-followup-dev.md#sau-khi-xem-loi).
- [X] T037 [US2] Phân biệt lời tự khai với hành động của người khác trong cùng câu. Kiểm [30 ca về chủ thể](../../../../backend/tests/test_vee_followup_clauses.py) và cả hai nhánh [CT07](../../../../backend/tests/test_vee_revision_guards.py) ở API. Giữ `AUTH` trực tiếp và `PAUSE` của R01 khi chủ hồ sơ xác nhận sửa tiến độ. Đối chiếu [kết quả đã khóa](../../../../reports/vee-followup-dev.md) tại máy, không gọi lại mô hình.

**Đối chiếu tiếp T028/T030/T033–T037, 28–29/12.** [Lời hỏi tiếp, kiểm thẻ và phục hồi M2](../../../../reports/vee-grounding.md). Giữ riêng lần mở nhãn và hồi quy. Tập 24 câu mới được chấm tại máy. Phép so truy hồi và phối hợp Lite chỉ đọc biên nhận cũ.

## Độ trễ và độ tin cậy

- [x] LT2 Kiểm thời hạn và căn cứ G4a, G4b bằng hai sổ đã đóng. Đối chiếu [thiết kế](latency.md) và [biên nhận tổng hợp](../../../../reports/vee-latency.md). Lệnh xem kết quả không có đường gửi lại yêu cầu.
- [x] LT3 Đối chiếu 108 biên nhận, thử từ chối, kiểm tệp tổng hợp và [CI của bản B](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52360823661).
- [ ] Kiểm ích lợi và thời gian toàn luồng theo 007, C4 và điều kiện phát hành ở cuối [LT3](latency.md). Giữ V2 trong hồ sơ.

## Dependencies & Execution Order

T001 và T002 xác định mốc. T003 và T004 có thể làm song song, sau đó T005. C01 trước C02, C02 trước đường nhập tự do của C03. Có thể kiểm đường lệnh tay của C03 sau C01. C04 dùng dữ liệu đã khóa, C05 dùng sổ lượt và quyền của C04. Hoàn tất kiểm cục bộ trước T032. Chỉ chấm hoàn thành khi có bằng chứng tương ứng.

| Nhóm yêu cầu | Có thể làm song song sau khi đủ tiền đề | Điểm hợp nhất |
|---|---|---|
| US1 | T006 và T007 | T008–T010, kiểm dựng lại. |
| US2 | T011 và T012 | T013–T015, kiểm không ghi. |
| US3 | T016 và T017 | T018–T020, kiểm cả hai nhánh và kết quả muộn. |
| US4 | T021 và T022 | T023–T025, kiểm phép chấm và phục hồi. |
| US5 | T026 và T027 | T028–T030, kiểm nguồn và hiệu quả tăng thêm. |

**Bản kiểm thủ công** đến T020 theo [CT01](quickstart.md). Đối chiếu các mục còn chờ trong [kết quả P0](../../../../reports/vee-context-p0.md) trước khi kết luận nghiệm thu. Không dùng các ví dụ mở để suy rộng chất lượng mô hình.


## Nối tra cứu chỉ đọc trên localhost

- [X] T038 [RG01–RG02] Nối lựa chọn từ Q11 đã xác nhận vào API tra cứu của chủ. Kiểm cô lập, quyền, phiên, hai tab và PAUSE.
- [X] T039 [RG03] Nối bộ chọn Gemini với kiểm tra nguồn 007, hạn nhận, sổ chi phí và chống gửi lại.
- [X] T040 [RG04–RG05] Kiểm từ upload tới chốt và đối chiếu từng lượt với dashboard, trace và biên nhận thật. Xem [hợp đồng](contracts/rag-gemini.md).

[Đối chiếu lô L](../../../../reports/vee-001-rag-pipeline.md) · Ba việc RG01–RG05 dùng T038–T040 để phân biệt với T033–T035 của phần hỏi tiếp. Đã chốt 18/18 hồ sơ, khớp 54 biên nhận và 180 sự kiện RAG. Chưa đạt Precision từ chối. Kết quả sửa L11 chỉ là hồi quy ngoại tuyến. Điều kiện nghiệm thu 007 vẫn mở.

## Kiểm lại L11 trên dữ liệu mới

- [x] T041 [RG06] Khóa trước ba nhóm, so sánh quyết định L11 trên cùng đề xuất Gemini mà không gọi lại.
- [x] T042 [RG07] Giảm thời gian kiểm định dạng, giải mã tệp mẫu và mở kết nối. Bảo toàn điều kiện dừng, quyền và các đường dự phòng.
- [x] T043 [RG08] Đo từ trước upload đến phản hồi chốt trên localhost, đối chiếu 008 và công bố số liệu từng nhóm theo [hợp đồng](contracts/rag-gemini.md).
- [x] T044 [RG06–RG08] Tách tên bài học khỏi thuộc tính màn hình, kiểm câu ghép và trạng từ thời gian, giữ nguyên kiểm tra số nguồn và thử lại trên D–F hoàn toàn mới.
- [x] T045 [RG06–RG08] Phân biệt “đựng” trong danh từ với “đừng” phủ định, đối chiếu G–I trên cả hồ sơ đủ và thiếu căn cứ.
- [x] T046 [RG06–RG08] Chặn yêu cầu đổi thiết lập, phân biệt vị trí tên và cửa sổ với thời điểm xem, kiểm cả lượt trả muộn và đối chiếu U–W.
- [x] T047 [RG06–RG08] Rút gọn chỉ dẫn chọn nguồn, chặn nhầm bài ở trường giờ và nơi xem, đo X–Z và đối chiếu mức tải toàn máy.
- [ ] T048 [RG06–RG08] Kiểm lại tên người mời và yêu cầu xem mức loa, giảm chi phí kiểm định dạng tệp mẫu, đo R–T mới từ upload đến chốt. **Dừng khi lập chỉ mục** do HTTP 503 ở lượt thứ tư. Không có số đo R–T, giữ việc này mở trong lịch sử và cấm phát lại.
- [ ] T049 [RG06–RG08] Cách ly cả R–T và kiểm bản xử lý T048 trên J, K, N mới. Giữ mọi ca trong mẫu, đối chiếu lỗi, chi phí và 008. **Dừng sau J** do một lượt chọn trả 503. K, N chưa phát và đã khóa.
- [x] T050 [RG06–RG08] Xác minh động từ trong tiêu đề, sửa cách hiểu J16 và gợi ý J12, kiểm nghiệm độc lập trên AA–AC sau khi khóa hai đợt lỗi. [AA–AC](../../../../reports/vee-001-l11-verified.csv) đạt 51/54, Precision 92,86%, Recall 96,30%, P95 2,223 giây.
- [ ] T051 [RG06–RG08] Sửa AB10, AC03, kiểm gợi ý AC10, chặn lẫn thao tác với tra vị trí và đo BA–BC mới. **Dừng sau BA**, hai lượt không hoàn tất. [18 hồ sơ BA](../../../../reports/vee-001-l11-limited.csv) đã chốt, BB và BC chưa gửi.
- [ ] T052 [RG06–RG08] Kiểm nghiệm giới hạn 64 token với dữ liệu đầu vào rút gọn trên CA–CC, đo 54 hồ sơ và đối chiếu dashboard 008. **Dừng ở lượt nhúng đầu CA** do HTTP 503, chưa có hồ sơ.
- [ ] T053 [RG06–RG08] Giữ cấu hình đã chốt, kiểm độc lập trên DA–DC và đối chiếu đầy đủ chi phí, trace và dashboard 008. **Dừng tại DB05**, [23 hồ sơ đã chốt](../../../../reports/vee-001-l11-timeout.csv). Giữ nguyên lỗi nhúng chưa có biên nhận và khóa 31 hồ sơ chưa phát.
- [x] T054 [RG06–RG08] Ràng buộc câu hỏi một trường trước khi chọn nguồn, tối ưu kiểm định dạng và kiểm thử EA–EC trên 54 hồ sơ mới theo hạn mức đã duyệt. Đối chiếu các lần chốt, nguồn, dự phòng, sổ gọi và 008.

[Bảng kiểm T041–T054 và biên nhận](../../../../reports/vee-001-l11-latency.md). EA–EC đã đo đủ 54 hồ sơ, đúng 9/9 câu gần L11. P95 2.023,598 ms, Precision từ chối 27/30 và Recall 27/27. Chưa đạt RG08. Giữ riêng T048, T049 và T051–T053 vì năm đợt đó không hoàn tất. Không phát lại.

- [x] T055 [RG06–RG08] Kiểm câu hỏi tra lịch sử sau khi dừng, giữ nhánh không có nguồn và kiểm chứng FA–FC mới bằng Gemini thật tới chốt, đối chiếu 008 và chi phí.
- [x] T056 [RG03, RG08] Chặn thao tác mở lại khi chỉ có thẻ vị trí, kiểm cùng quy tắc đối với cụm “tra ở đâu” sau tên bài. [Đối chiếu ngoại tuyến](../../../../reports/vee-001-l11-read-only.csv) giữ nguyên Gemini, thứ hạng, quyền và nguồn. Trong 491 hồ sơ, chỉ FA03 và FC01 đổi quyết định. Kiểm thêm [30 ca thao tác](../../../../scripts/vee_context/test_owner_restart_intent.py) và [68 ca vị trí, thời điểm và nguồn](../../../../scripts/vee_context/test_owner_locator_suffix.py), đạt 98/98 tại máy.

[FA–FC](../../../../reports/vee-001-l11-timeline.csv) chốt 54/54, đúng 52/54, P95 1,917 giây, Precision và Recall từ chối cùng 26/27 (96,30%). Đạt ba chỉ tiêu trên tập này, chưa đạt RG08 vì FA03. T055 xác nhận đã đo và công bố, T056 chỉ kiểm lại tại máy. [Báo cáo](../../../../reports/vee-001-l11-latency.md) giữ riêng kết quả thật, năm đợt gián đoạn và kết quả sau khi biết lỗi. Không còn lượt được phép phát.
