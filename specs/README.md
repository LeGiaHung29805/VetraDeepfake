# Danh mục đặc tả

**[Agent 007 · Eval V2, dự thảo chờ duyệt](agent/007-agent-evaluation/spec.md#eval-v2)** · [Hồ sơ mẫu và ca kiểm](agent/007-agent-evaluation/quickstart.md#eval-v2) · [Thứ tự thực hiện](agent/007-agent-evaluation/tasks.md#eval-v2).

**[Vee V2 · Ngữ cảnh nhiều lượt](agent/001-agent-orchestration/context-v2/spec.md)** · [Thử sửa và rút trên localhost](agent/001-agent-orchestration/context-v2/quickstart.md) · [Thiết kế thử Gemini và RAG](agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md).

**[Vee V1 · kiểm nghiệm truy hồi](agent/007-agent-evaluation/spec.md#đánh-giá-hướng-dẫn-v1)** · [70 hướng dẫn, nguồn và kết quả](../reports/vee-v1.md). Thử tại máy, chưa gắn vào phiên hồ sơ.

**[Vee và Gemini · tổng hợp và đặc tả thử tiếp](agent/007-agent-evaluation/spec.md#vee-và-gemini)** · [Kết quả ba lượt](../reports/vee-gemini.md) · [Bảng theo câu](../reports/vee-gemini.csv). [Tra cứu trong hồ sơ mẫu và trace 008](../reports/vee-001-rag-pipeline.md) chỉ dùng trên localhost. Chưa bật cho hồ sơ thật.

**[Vee V2 · Giám sát trong Orchestrator 001](agent/001-agent-orchestration/implementation-review.md)** · Một luồng điều phối, không tách Supervisor.

**[D08–D10 đã duyệt](agent/review-rag-llm-ci.md)** · Truy hồi có kiểm nguồn, FLEX_V1 và CI.

**[Vee V2 · OR-T1–OR-T4](agent/review-vee-v2.md)** · [Kết quả 24 ca theo tầng](agent/001-agent-orchestration/review-24.md) và [bằng chứng localhost](../reports/vee-auto-miss.md).

[Phiếu duyệt Vee R8](agent/review-r8.md) · [Lõi Vee và tiến độ triển khai](../backend/app/vee/README.md).

Mỗi mảng đánh số riêng từ 001. Ghi đủ mảng và mã khi dẫn task, ví dụ `frontend/001 T001`. Xem [pipeline](PIPELINE.md) và [runbook nghiên cứu](research-runbook.md).


**Backend/003 US1–US3** · [Quy trình quản trị nối frontend](backend/003-knowledge-release/workflow.md), scan/biên tập/duyệt/phát hành/thu hồi, reader theo phiên bản và schema m10. [Bằng chứng](../reports/knowledge-management-workflow.md); chỉ nguồn tổng hợp, chưa có adapter nguồn thật.
**Backend/008** · [Giám sát đã nối frontend](backend/008-system-monitoring/integration.md), schema m08, số đo có mẫu số/nguồn thiếu và trace operator đã lược. [Bằng chứng](../reports/backend-008.md); tải 2/4 worker và suy luận thật vẫn chờ.


Sau workspace/001 có thể làm song song frontend/001 bằng mẫu và training/001–004. Backend bắt đầu ở [nền 009](backend/009-backend-foundation/plan.md), làm danh tính 004 trước tiếp nhận 001. Xem [thứ tự tích hợp](backend/README.md) cho bằng chứng, xác minh, quản trị và vận hành.

## [Agent](agent/README.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Vee hỗ trợ xác minh video](agent/001-agent-orchestration/spec.md) | [Plan](agent/001-agent-orchestration/plan.md) | [Tasks](agent/001-agent-orchestration/tasks.md) | [M001](agent/metric-review.md#m001) · API phiên, EXPLAIN giả lập và Shadow đã chạy cục bộ. M001-04 đạt trên mẫu sau khi tách lượt đọc thẻ khỏi PAUSE. |
| 002 | [Từ điển sự kiện và tiếng Việt](agent/002-agent-data-foundation/spec.md) | [Plan](agent/002-agent-data-foundation/plan.md) | [Tasks](agent/002-agent-data-foundation/tasks.md) | [M002](agent/metric-review.md#m002) · ML0 đã nhận dữ kiện gắn nhãn. Còn N1–N3 và phép đo trích xuất từ đầu vào thực. |
| 003 | [Luật khuyến nghị và điều kiện dừng](agent/003-agent-rule-base/spec.md) | [Plan](agent/003-agent-rule-base/plan.md) | [Tasks](agent/003-agent-rule-base/tasks.md) | [M003](agent/metric-review.md#m003) · 14 luật khớp 100 ca đối chứng dựng. Cần chấm riêng cảnh báo thừa và thời điểm phải dừng. |
| 004 | [Ngân hàng câu hỏi xác minh](agent/004-agent-question-bank/spec.md) | [Plan](agent/004-agent-question-bank/plan.md) | [Tasks](agent/004-agent-question-bank/tasks.md) | [M004](agent/metric-review.md#m004) · 18 câu nền, khớp 33/33 quyết định ở bước đầu. Còn so QB-B, thử trình đọc màn hình và hội thoại tự nhiên. |
| 005 | [Nguồn và thẻ tri thức](agent/005-agent-knowledge-base/spec.md) | [Plan](agent/005-agent-knowledge-base/plan.md) | [Tasks](agent/005-agent-knowledge-base/tasks.md) | [M005](agent/metric-review.md#m005) · Đã thử TEST_R8 và quyền mô phỏng cho K35/K39. Chưa đủ chứng từ phát hành thật. |
| 006 | [Mẫu hội thoại và giải thích](agent/006-agent-response-templates/spec.md) | [Plan](agent/006-agent-response-templates/plan.md) | [Tasks](agent/006-agent-response-templates/tasks.md) | [M006](agent/metric-review.md#m006) · V2 và EXPLAIN giả lập đã có kiểm thử. Còn đo đọc hiểu, độ trễ giao diện và chi phí. |
| 007 | [Đánh giá độc lập và cải tiến](agent/007-agent-evaluation/spec.md) | [Plan](agent/007-agent-evaluation/plan.md) | [Tasks](agent/007-agent-evaluation/tasks.md) | [M007](agent/metric-review.md#m007) · T007-4 xong trên mẫu, T007-8 xong phần kiểm bảng điểm. [Eval V2](agent/007-agent-evaluation/spec.md#eval-v2) chờ duyệt. Tiếp theo khóa thiết kế và nhãn độc lập theo T007-1, T007-R8-1 và T007-R8-2. |
| 008 | [Trace và giám sát Vee V2](agent/008-vee-monitoring/spec.md) | [Plan](agent/008-vee-monitoring/plan.md) | [Tasks](agent/008-vee-monitoring/tasks.md) | [Hồ sơ duyệt M01](agent/008-vee-monitoring/quickstart.md) · [Đã nối Backend 008 trên localhost](../reports/vee-monitoring.md) |

[Tiến độ và bằng chứng 73 chỉ số](agent/metric-review.md) · [Bảng chỉ số Agent](agent/metrics.md) · [Nguồn tham khảo](agent/sources.md)

## [Frontend](frontend/README.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Trải nghiệm Vệt và thiết kế giao diện](frontend/001-frontend-experience/spec.md) | [Plan](frontend/001-frontend-experience/plan.md) | [Tasks](frontend/001-frontend-experience/tasks.md) | Thiết kế, hợp đồng giao diện và 27 task |
| 002 | [Kết quả kỹ thuật, timeline và căn cứ](frontend/002-evidence-ui/spec.md) | [Plan](frontend/002-evidence-ui/plan.md) | [Tasks](frontend/002-evidence-ui/tasks.md) | Trình phát, nguồn và giới hạn tín hiệu |
| 003 | [Âm thanh và lời thoại](frontend/003-audio-speech/spec.md) | [Plan](frontend/003-audio-speech/plan.md) | [Tasks](frontend/003-audio-speech/tasks.md) | Bản mẫu cục bộ |
| 004 | [Điều tra hồ sơ](frontend/004-case-investigation/spec.md) | [Plan](frontend/004-case-investigation/plan.md) | [Tasks](frontend/004-case-investigation/tasks.md) | Đã kiểm vận hành qua HTTPS trên mẫu |
| 005 | [Quyền riêng tư theo hồ sơ](frontend/005-privacy-consent/spec.md) | [Plan](frontend/005-privacy-consent/plan.md) | [Tasks](frontend/005-privacy-consent/tasks.md) | Bản mẫu cục bộ |
| 006 | [Chuyên viên kiểm tra kết quả](frontend/006-human-review/spec.md) | [Plan](frontend/006-human-review/plan.md) | [Tasks](frontend/006-human-review/tasks.md) | Bản mẫu cục bộ |

## [Huấn luyện ML và DL](training/README.md)

[Tra đặc tả và công việc theo mô hình](training/README.md) · Mở nhanh kế hoạch từng nhánh

- **Metadata** · [M0](training/models/M0/plan.md) · [Kết quả V1](../reports/m0-metadata.md)
- **Hình** · [M1 · Phát hiện khuôn mặt giả](training/models/M1/spec.md) · [Kế hoạch thử nghiệm](training/models/M1/plan.md) · [Công việc](training/models/M1/tasks.md)
- **Tiếng** · [M2 · Phát hiện giọng nói giả](training/models/M2/spec.md) · [Kế hoạch thử nghiệm](training/models/M2/plan.md) · [Công việc](training/models/M2/tasks.md)
- **Fusion** · [Chọn M1 và M2](training/model-selection.md) · [Train lại Fusion](training/004-fusion-evaluation/plan.md) · [M3](training/models/M3/plan.md) · [M4](training/models/M4/plan.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Kiểm kê dữ liệu và khóa split](training/001-data-protocol/spec.md) | [Plan](training/001-data-protocol/plan.md) | [Tasks](training/001-data-protocol/tasks.md) | Manifest, hash và báo cáo split |
| 002 | [Trích xuất hình và tiếng · M1C, M2B](training/002-media-branches/spec.md) | [Plan](training/002-media-branches/plan.md) | [Tasks](training/002-media-branches/tasks.md) | Cache, điểm đóng băng và độ phủ |
| 003 | [Train đơn kênh và chọn M1, M2](training/003-single-channel-training/spec.md) | [Plan](training/003-single-channel-training/plan.md) | [Tasks](training/003-single-channel-training/tasks.md) | M0 riêng, hai bảng so sánh và cặp đã khóa |
| 004 | [Train lại M3 và M4, hiệu chuẩn và kiểm định](training/004-fusion-evaluation/spec.md) | [Plan](training/004-fusion-evaluation/plan.md) | [Tasks](training/004-fusion-evaluation/tasks.md) | Điểm ngoài fold, báo cáo so sánh và gói Fusion đã khóa |

## [Backend](backend/README.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Tiếp nhận video và quản lý tác vụ](backend/001-analysis-api/spec.md) | [Plan](backend/001-analysis-api/plan.md) | [Tasks](backend/001-analysis-api/tasks.md) | Dịch vụ phân tích và lịch sử |
| 002 | [Xác minh dữ kiện và chốt hướng dẫn](backend/002-verification-policy/spec.md) | [Plan](backend/002-verification-policy/plan.md) | [Tasks](backend/002-verification-policy/tasks.md) | Phiên và lịch sử quyết định |
| 003 | [Duyệt, phát hành và thu hồi tri thức](backend/003-knowledge-release/spec.md) | [Plan](backend/003-knowledge-release/plan.md) | [Tasks](backend/003-knowledge-release/tasks.md) | Bản tri thức và danh sách thu hồi |
| 004 | [Tài khoản và quyền theo mục đích](backend/004-identity-consent/spec.md) | [Plan](backend/004-identity-consent/plan.md) | [Tasks](backend/004-identity-consent/tasks.md) | Hợp đồng đề xuất |
| 005 | [Bằng chứng hình, tiếng và lời thoại](backend/005-media-evidence/spec.md) | [Plan](backend/005-media-evidence/plan.md) | [Tasks](backend/005-media-evidence/tasks.md) | Hợp đồng đề xuất |
| 006 | [Danh sách người dùng và điều tra ca](backend/006-case-investigation/spec.md) | [Plan](backend/006-case-investigation/plan.md) | [Tasks](backend/006-case-investigation/tasks.md) | Đã kiểm T001–T006 trên mẫu, m12 và phân trang |
| 007 | [Tiếp nhận và phản hồi chuyên viên](backend/007-human-review/spec.md) | [Plan](backend/007-human-review/plan.md) | [Tasks](backend/007-human-review/tasks.md) | Đã kiểm review theo bản chốt dùng chat đã xác nhận |
| 008 | [Sức khỏe dịch vụ và giám sát vận hành](backend/008-system-monitoring/spec.md) | [Plan](backend/008-system-monitoring/plan.md) | [Tasks](backend/008-system-monitoring/tasks.md) | [Đã kiểm trên mẫu](backend/008-system-monitoring/integration.md) · [Theo dõi Vee V2](agent/008-vee-monitoring/spec.md) |
| 009 | [Nền dữ liệu và ngữ cảnh hồ sơ](backend/009-backend-foundation/spec.md) | [Plan](backend/009-backend-foundation/plan.md) | [Tasks](backend/009-backend-foundation/tasks.md) | Thiết kế dùng chung, triển khai trước tích hợp |
| 010 | [Gói, tín hiệu và worker](backend/010-inference-integration/spec.md) | [Plan](backend/010-inference-integration/plan.md) | [Tasks](backend/010-inference-integration/tasks.md) | Backend TEST_ONLY đã bàn giao, local m14/73; tích hợp mô hình ở giai đoạn sau |

## [Nền tảng dự án](workspace/README.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Khởi động workspace và đọc hồ sơ mẫu](workspace/001-developer-workbench/spec.md) | [Plan](workspace/001-developer-workbench/plan.md) | [Tasks](workspace/001-developer-workbench/tasks.md) | Trang React đọc tệp cục bộ, bundle demo và manifest nguồn |

## [Vận hành](operations/README.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Vận hành và nghiệm thu](operations/001-operations-acceptance/spec.md) | [Plan](operations/001-operations-acceptance/plan.md) | [Tasks](operations/001-operations-acceptance/tasks.md) | Hồi quy và quy trình rollback |
