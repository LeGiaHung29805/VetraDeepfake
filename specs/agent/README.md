# Vee · Agent 001–008

**[007 · Eval V2, đã duyệt](007-agent-evaluation/spec.md#eval-v2)** · [Kiểm V9](007-agent-evaluation/plan.md#v9) · [Cách chấm](007-agent-evaluation/data-model.md#eval-v2) · [H01–H16](007-agent-evaluation/quickstart.md#eval-v2).

**[C01–C05 trong 001](001-agent-orchestration/context-v2/spec.md)** · P0 cho hồ sơ mẫu gồm bộ nhớ, hiểu tiếng Việt và sửa/rút. [Kiểm tra 12 cặp](001-agent-orchestration/context-v2/quickstart.md). C04–C05 đã duyệt cho thử nghiệm riêng, phần nghiệm thu độc lập vẫn mở.

**[V1 · kết quả và việc còn thiếu](007-agent-evaluation/spec.md#đánh-giá-hướng-dẫn-v1)** · [005 · cách tìm](005-agent-knowledge-base/spec.md#thư-viện-v1-và-kiểm-điều-kiện-truy-hồi) · [006 · điều kiện hiển thị](006-agent-response-templates/spec.md#chọn-hướng-dẫn-v1-có-nguồn) · [Bản thử và dữ liệu đối chiếu](../../reports/vee-v1.md).

**[Vee và Gemini · đã cải thiện gì, còn thiếu gì](007-agent-evaluation/spec.md#vee-và-gemini)** · [Ba lượt trên cùng 44 câu](../../reports/vee-gemini.md) và [kế hoạch đối chứng](007-agent-evaluation/plan.md#đối-chứng-gemini). Thử nghiệm dùng 18 bài viết riêng. Không gửi nội dung TEST_R8 hoặc hồ sơ người dùng.

**[Giám sát trong 001](001-agent-orchestration/implementation-review.md)** · Đã duyệt D01–D10, giữ một Orchestrator.

**[D08–D10](review-rag-llm-ci.md)** · Kho TEST_R8, bộ kiểm FLEX_V1 và CI trên nhánh tính năng.

**[Vee V2 · D01–D07](review-vee-v2.md)** · [24 ca theo tầng](001-agent-orchestration/review-24.md) và [kết quả](../../reports/vee-auto-miss.md). Chỉ bật tự động trên bộ mẫu local.

**[Agent 008 · Phiếu duyệt trace M01](008-vee-monitoring/quickstart.md)** · [Đặc tả nối Vee V2 vào Backend 008](008-vee-monitoring/spec.md) · [Đối chiếu FIN19](008-vee-monitoring/research.md). [Đã duyệt và triển khai trên localhost](../../reports/vee-monitoring.md).

[Tiến độ triển khai và lệnh chạy thử lõi Vee](../../backend/app/vee/README.md) · Thiết kế R8 đã được chủ dự án duyệt.

**[Duyệt Vee R8 · K23–K40, ca hợp lệ, đánh giá độc lập và kho thiếu tri thức](review-r8.md)** · Đã duyệt thiết kế, chưa phát hành.

[Duyệt EXPLAIN của Agent 001 và 006](review-explain.md) · [Đã thử giả lập cục bộ](../../reports/vee-explain-acceptance.md), có ca từ chốt đến diễn giải và fallback.

**[Orchestrator lần 3 · đã duyệt phạm vi](001-agent-orchestration/orchestrator.md)** · [24 tình huống](001-agent-orchestration/scenarios.md) · [EXPLAIN linh hoạt](006-agent-response-templates/explain.md) · [Risk Policy v1.0 · 36 ca và 12 đối chứng](001-agent-orchestration/risk-score.md) · [28 nhóm nghiệm thu](001-agent-orchestration/contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất).

**[Vee V2 · Tiến độ và đánh giá 73 chỉ số ngày 24/12](metric-review.md)**

Đã chạy phiên cục bộ, kiểm 14 luật, ngân hàng câu hỏi, kho mẫu và EXPLAIN giả lập. [T007-4](007-agent-evaluation/tasks.md) có kết quả trên mẫu. [Kế hoạch tiếp theo](007-agent-evaluation/plan.md) ưu tiên nhãn độc lập, quyền nguồn và trải nghiệm người xem. [N1–N3 đã chạy trên mẫu](../../reports/vee-ml0-dev.md). [M001-04 đạt trên mẫu sau sửa](../../reports/vee-early-pause.md). Chưa đủ bằng chứng phát hành.

**Phạm vi V2 cục bộ.** Một Vee dùng bảy module. Backend quyết định hành động. Người xem có thể bỏ qua toàn bộ câu hỏi. Chưa phê duyệt phát hành, gọi nhà cung cấp hay thu thập dữ liệu thật.

| Người đọc | Tài liệu chính | Cần quyết định |
|---|---|---|
| Chủ dự án | [Phiếu duyệt](review.md) · [33 ca đối chứng](acceptance44.md) | Chốt nghĩa của hành động, phạm vi và lời khuyên |
| Thiết kế hội thoại | [18 câu và 88 lựa chọn](004-agent-question-bank/catalog44.md) | Duyệt lời hỏi, lý do, đáp án và các trường hợp cần im lặng |
| Backend và dữ liệu | [Hợp đồng phiên](001-agent-orchestration/contracts/orchestration.md) · [ML0](002-agent-data-foundation/spec.md) | Phân phiên bản và kiểm tra bằng chứng trước khi ghép |
| QA và nghiên cứu | [Bộ kiểm](validation.md) · [73 chỉ số](metrics.md) · [Căn cứ tham chiếu](standards.md) | Tách kiểm mẫu khỏi kết quả thực nghiệm |

Đọc [phiếu duyệt và ví dụ](review.md), [điều kiện EXPLAIN](001-agent-orchestration/contracts/orchestration.md) và [đối chiếu tài liệu gốc 01–12](sources.md) trước. 001–007 là bảy phần của cùng một quy trình.

**Phần nền** gồm kết quả kỹ thuật và giới hạn, ML0, policy, chat có xác nhận, tra cứu KB ghim và mẫu trả lời. Mặc định xử lý cục bộ theo V2. V3 là phép thử bật diễn giải có điều kiện. MATCH dùng mẫu và nguồn, HINT chỉ đề cử câu hỏi. Chỉ VERIFY + MISS đủ căn cứ sau khi chốt mới xét 0–1 lượt cho cả hồ sơ.

**Giữ để duyệt sau** gồm EE1, thu thập quy mô lớn, NLP chuyên sâu và crawl tự động. Mã vee-review/0.4 và nhãn Vee V4 ở một số schema cũ là phiên bản tài liệu mẫu, độc lập với phép so V0–V3. QB-C.2 và EE1 là bộ thử lịch sử, xem [ba câu cần đổi nghĩa](004-agent-question-bank/spec.md) trước khi dùng lại.

[Agent 002 · 6 tài liệu quản trị mở rộng](002-agent-data-foundation/spec.md) · [Mục tiêu và số mẫu hiện có](002-agent-data-foundation/governance/DATASET_CARD.md)

[Agent 002 · 5 kho trích xuất sự kiện](002-agent-data-foundation/data-model.md) · [Duyệt 12 mã và 52 tình huống](002-agent-data-foundation/catalog.md) · [20 chỉ số của Agent 002](002-agent-data-foundation/evaluation.md)

[Đối chiếu 10 tài liệu chuẩn và hướng dẫn](standards.md) · [Xác minh K01–K40](005-agent-knowledge-base/verification.md)

[8 câu bổ sung và đối chiếu FIN-19](004-agent-question-bank/research.md) · [49 luồng kiểm thử](007-agent-evaluation/samples/question_paths.json) · [5 gợi ý sau khi trả lời](006-agent-response-templates/data-model.md)

Rà soát 21/12/2026 · 80 nguồn trong sổ tham khảo, 40 thẻ dự thảo, 89 phép thử điều kiện nền và 162 phép thử bổ sung bên cạnh 60 ca hội thoại. Không cấp quyền xuất bản hay gửi nhà cung cấp.

[Quyết định và ví dụ trước/sau](review.md) · [18 câu nền](004-agent-question-bank/spec.md) · [Bộ cũ](004-agent-question-bank/catalog.md) · [40 thẻ](005-agent-knowledge-base/catalog.md) · [29 mẫu](006-agent-response-templates/catalog.md) · [60 ca](examples.md) · [73 chỉ số](metrics.md) · [Kiểm tra](validation.md)

Video → kiểm tra kỹ thuật và nội dung → hiển thị hành động sớm → hỏi 0–3 câu nếu hữu ích → áp dụng xác nhận → tra lại kho đã ghim → chốt mẫu → kiểm điều kiện EXPLAIN.

**Mặc định 0 lần gọi.** Chỉ có một ngân sách cho toàn bộ hồ sơ. Sửa câu trả lời, tải lại và cập nhật tri thức đều không cấp thêm lượt. Câu trả lời dùng được ngay cả khi chưa có nội dung đủ quyền gửi nhà cung cấp.

| Mốc | Giá trị với người dùng | Đối chiếu |
|---|---|---|
| [001 · Điều phối một phiên Vee](001-agent-orchestration/spec.md) | Người xem nhận được hướng dẫn ngay cả khi không trả lời câu nào. Một Vee điều phối các bước. Chỉ backend quyết định hành động và quyền tiếp tục. | [Schema và mẫu](001-agent-orchestration/data-model.md) |
| [002 · Dữ kiện và ngữ cảnh người xem](002-agent-data-foundation/spec.md) | Người xem phân biệt được điều video thể hiện, điều họ đã xác nhận, nội dung người đăng tự công bố và phần hệ thống chưa đo được. | [Schema và mẫu](002-agent-data-foundation/data-model.md) |
| [003 · Luật hành động và dừng hỏi](003-agent-rule-base/spec.md) | Người xem nhận cảnh báo đúng yêu cầu đang xét. Cùng một bộ căn cứ phải cho cùng hành động dù đổi thẻ hay cách diễn đạt. | [Schema và mẫu](003-agent-rule-base/data-model.md) |
| [004 · Question Bank C](004-agent-question-bank/spec.md) | Người xem chỉ được hỏi về điều họ có thể quan sát hoặc biết thêm. Hệ thống không chuyển việc chẩn đoán kỹ thuật sang người dùng. | [Schema và mẫu](004-agent-question-bank/data-model.md) |
| [005 · Tri thức, thu thập và phát hành](005-agent-knowledge-base/spec.md) | Vee có thể cập nhật kiến thức thường xuyên mà vẫn biết điều gì đã được kiểm tra, ai được phép dùng và khi nào phải rút. | [Schema và mẫu](005-agent-knowledge-base/data-model.md) |
| [006 · Câu trả lời cục bộ, LLM và mẫu dự phòng](006-agent-response-templates/spec.md) | Mỗi phản hồi giúp người xem biết nên làm gì tiếp, căn cứ đến từ đâu và còn điều gì chưa xác định. Vee vẫn làm được việc này với 0 lần gọi. | [Schema và mẫu](006-agent-response-templates/data-model.md) |
| [007 · Đánh giá độc lập và điều kiện phát hành](007-agent-evaluation/spec.md) | Người duyệt biết V3 có trả lời đúng, hữu ích và ít tốn lượt hơn ở đâu, nhóm nào bị giảm chất lượng và khi nào phải giữ bản cục bộ. | [Schema và mẫu](007-agent-evaluation/data-model.md) |

## Hai loại cập nhật

- Ngữ cảnh cá nhân được xác nhận trong hồ sơ, có thể sửa hoặc rút. Vee chỉ tính lại phần liên quan. P1 không đổi.
- Nguồn được biên tập thủ công trước, tự động hóa sau thí điểm, phản hồi tự nguyện chỉ gợi ý chủ đề. Dữ liệu phải qua kiểm tra và phát hành trước khi dùng chung. [Quy trình](005-agent-knowledge-base/spec.md) · [Nguồn](sources.md).

Dùng V0–V3 theo tài liệu 10. Phân biệt ngưỡng đề xuất, kiểm tài liệu và số đo cục bộ theo [bảng bằng chứng](metric-review.md). Không có kết quả thử trên người dùng thật.
