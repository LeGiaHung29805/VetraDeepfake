# Công việc module 007 · Đánh giá độc lập và cải tiến

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Ca kiểm](quickstart.md) · [Chỉ số](../metrics.md#m007)

Dự kiến sau duyệt. Đường dẫn tính từ gốc repository. [P] chỉ phần có thể làm song song trên tệp khác. Không nạp bộ DRAFT_ONLY làm dữ liệu thật.

## Phase 1 · Chuẩn bị

- [ ] T001 Khóa phiên bản đối chiếu V0, V1, V2, V3 và các lượt bỏ từng thành phần, phạm vi và quyền vào `reports/agent/007.md`. Đối chiếu `specs/agent/007-agent-evaluation/research.md` và giao thức đã khóa trước khi chỉnh 002–006 và đầu ra ứng viên khi đo trước khi nối thật.

## Phase 2 · Nền dữ liệu

- [ ] T002 Xây bộ kiểm ngoại tuyến ở `tests/agent/validate_cases.py` theo [data-model.md](data-model.md) `cases.id`, `cases.group`, `cases.topic`, `cases.context`, `cases.observed`, `cases.flags`, `cases.yes`, `cases.unknown`, `cases.expected`, `cases.expected.initial`, `cases.expected.question`, `cases.expected.reply`, `cases.expected.after`, `cases.expected.next`, `cases.expected.eligible_card`, `cases.expected.external_calls`, `cases.sources`, `cases.split`, `scorecard.id`, `scorecard.metric`, `scorecard.status`, `scorecard.run_id`, `scorecard.pair_ref`, `scorecard.manifest_sha256`, `scorecard.cohort`, `scorecard.numerator`, `scorecard.denominator`, `scorecard.value`, `scorecard.ci95`, `scorecard.missing_reason`, `labels.id`, `labels.case_id`, `labels.step`, `labels.action`, `labels.acceptable`, `labels.card`, `labels.reason`, `labels.basis`, `labels.split`, `labels.independent_review`. Kiểm schema ở `specs/agent/007-agent-evaluation/contracts/`, tham chiếu chéo, mẫu sai và phiên bản trước khi cho phép thử.
- [ ] T003 [P] Tách nhãn mẫu khỏi phiếu chấm mù và sổ phân xử theo [quy trình](data-model.md). Chuẩn bị đầu vào dựng độc lập tại `tests/agent/fixtures_cases.py` theo `specs/agent/007-agent-evaluation/quickstart.md`. Ẩn nhãn khi chạy và lưu riêng trường hợp thiếu quyền.

## Phase 3 · US1 · Khóa dữ liệu và nhãn (P1)

- [ ] T004 [P] [US1] FR-01, FR-02 · Viết đối chứng trước tại `tests/agent/test_cases_splits.py`. Đặt hai biến thể TRANSFER_1 và TRANSFER_2 vào hai tập thử tạm. Phải phát hiện rò nhóm và hủy phép đo.
- [ ] T005 [US1] FR-01, FR-02 · Khóa nhóm, sổ nhãn độc lập và phiên bản đánh giá tại `tests/agent/splits.py`. Gom ca theo clip gốc, người, bản chép, biến thể và nguồn liên quan trước khi chia. Tách biên soạn, xác nhận phát triển và kiểm định giữ kín. Hai người gán nhãn độc lập, ẩn dự đoán. Ghi bất đồng, phân xử và mức không đủ căn cứ. Tách nhãn phù hợp nghiệp vụ khỏi nhãn kỹ thuật.

**Kiểm độc lập SC-01** · 0 nhóm gốc lọt giữa phát triển và tập kín. 100% ca kín có biên bản hai người trước khi chấm.

## Phase 4 · US2 · So sánh công bằng (P1)

- [ ] T006 [P] [US2] FR-03, FR-04 · Viết đối chứng trước tại `tests/agent/test_cases_paired_runs.py`. Giữ OTP_1 và TRANSFER_1 cùng quyền ở V2/V3. Thử thay P1 riêng V3, kết quả kiểm phải thất bại. V0 bỏ trống chỉ số policy.
- [ ] T007 [US2] FR-03, FR-04 · So cặp trên từng hồ sơ, kiểm khuyết dữ liệu và sai khác theo nhóm tại `tests/agent/paired_runs.py`. So từng thành phần và bỏ từng lớp một. Báo mẫu số thực, ca thất bại, ca thiếu, số nhóm và bất định. Không so hai tỷ lệ từ hai tập không tương ứng. Đo độ lệch theo kênh, cách diễn đạt, vai và nhóm tình huống khi có quyền và đủ mẫu. Không suy nhóm nhân khẩu từ giọng hay mặt.

**Kiểm độc lập SC-02** · 100% cặp có trạng thái và mẫu số. V2/V3 không có khác biệt P1 hoặc hành động trên cùng căn cứ.

## Phase 5 · US3 · Quyết định tiếp tục hoặc dừng (P2)

- [ ] T008 [P] [US3] FR-05, FR-06 · Viết đối chứng trước tại `tests/agent/test_cases_acceptance.py`. Phiếu NOT_RUN có value=0 là sai. Thử MEASURED tử lớn hơn mẫu, thiếu hash, thiếu lượt và một ca lộ bí mật giả. Từng lỗi phải bị phát hiện.
- [ ] T009 [US3] FR-05, FR-06 · Rà điều kiện dừng, thống kê và xác nhận tái lập trước bàn giao tại `tests/agent/acceptance.py`. Bất biến an toàn ưu tiên hơn chỉ số trung bình. Không dùng tập kiểm định để chỉnh luật. Lưu kết quả từng nhóm, lý do chấp nhận hoặc giữ bản cũ, người duyệt và cách tái lập. Tách kiểm phần mềm, mô phỏng và thử người dùng.

**Kiểm độc lập SC-03** · 7/7 chỉ số chính có trạng thái hợp lệ. Chặn mọi bản thử có rò bí mật, mất truy vết hoặc số giả.

## Phase 6 · Hồi quy và bàn giao

- [ ] T010 [P] SC-04 · Đo M007-01 đến M007-05 trên cùng cặp tại `tests/agent/measure_cases.py`. Tách ca lỗi và lát thiếu mẫu, đối chiếu ngưỡng và biến thể theo [giao thức](../metrics.md#m007).
- [ ] T011 FR-01–08 · Kiểm lại ca âm và quay lui ở `tests/agent/test_cases_rollback.py`. Không có nhóm gốc xuất hiện ở nhiều tập, không có kết quả tự gán làm chuẩn, không trình bày số mô phỏng như số thực nghiệm.
- [ ] T012 SC-01 đến SC-05 · Ghi mã bản, số đo, giới hạn, lỗi còn mở và quyết định của người duyệt ở `reports/agent/007.md`. Cập nhật `docs/next_turn/README.md` và `docs/rut_kinh_nghiem/README.md`.

## Dependencies & Execution Order

T001 → T002 và T003 → US1 → US2 → US3 → US4 → T010 và T011 → T012. Viết ca thử trước xử lý của cùng US. Sau khi khóa đầu vào có thể soạn T004, T006 và T008 song song trên ba tệp riêng. Chỉ nghiệm thu tích hợp khi đủ phụ thuộc ở [plan.md](plan.md).

## Implementation Strategy

Bước nhỏ nhất có thể kiểm riêng là T001–T005 cho US1. Phải bổ sung US4 trước khi tích hợp. Mở từng phần tiếp theo sau khi qua kiểm độc lập. Chuẩn bị kịch bản phát triển và mẫu báo cáo trong phạm vi thử, chặn mở rộng khi vi phạm điều kiện an toàn. Người rà là phụ trách đánh giá độc lập và người duyệt nghiên cứu.

## US4 · Đánh giá tác dụng của Vee (P1)

Khóa phương pháp trước khi chỉnh các module khác. Đo sau T005–T009 khi đủ dữ liệu. Giữ nguyên mã công việc cũ. Hoàn tất hai mục này trước vòng kiểm hồi quy cuối.

- [ ] T013 [P] [US4] FR-07, FR-08 · Viết đối chứng [ca X01–X12](../acceptance.md) tại `tests/agent/test_vee_007.py`. Chạy đối chứng có và không hỏi, có và không KB. Tách lượt cấp sẵn dữ kiện khỏi lượt tương tác. Dùng các ví dụ xã hội thiếu yêu cầu giao dịch.
- [ ] T014 [US4] FR-07, FR-08 · Kiểm chia nhóm, tạo ma trận đối chứng và lưu bằng chứng đã lược theo tầng đánh giá. Vị trí dự kiến `tests/agent/paired_runs.py`.

**SC-05** · 100% ca đăng ký có trạng thái. Không trùng họ nguồn giữa các tập. Báo cả thay đổi có ích và gây hại theo đúng mẫu số.
