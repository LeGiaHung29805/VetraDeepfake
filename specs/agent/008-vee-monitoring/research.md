# Căn cứ chọn phạm vi · Agent 008

[Đặc tả](spec.md) · [M01 đã chạy](quickstart.md) · Đọc mã tại Vetra `f9b21e0` và FIN19 `d6c4926f`. Chỉ áp dụng cách quan sát. Chính sách cảnh báo và quyền thuộc Vetra.

## Kiểm chứng trên Vetra

| Nguồn | Đã biết | Giới hạn khi nối |
|---|---|---|
| [008 tích hợp](../../backend/008-system-monitoring/integration.md), [tổng hợp và trace](../../../backend/app/monitoring/overview.py), [bằng chứng](../../../reports/backend-008.md) | `finalizations` đếm chốt cũ, `decision_snapshots` đếm thẻ cũ. `explain_calls` là 0 cố định trên mẫu. Danh sách loại sự kiện đóng. | Không đổi nghĩa số cũ. Chưa có lý do Vee trong ba sự kiện M01. |
| [Phiên](../001-agent-orchestration/contracts/session-api.md), [dịch vụ](../../../backend/app/vee/service.py), [frontend 007](../../frontend/007-vee-v2-session/spec.md) | m15 có phiên bản, lần phát và trạng thái. Khi trả lời, dịch vụ ghép căn cứ hiện hành và có thể trả kết quả khác khi đọc cùng phiên bản. | Không chạy lại luật hôm nay để dựng quyết định quá khứ. Tách phiên bản lệnh, revision Shadow và lượt đọc. |
| [002](../002-agent-data-foundation/spec.md), [003](../003-agent-rule-base/data-model.md), [004](../004-agent-question-bank/catalog44.md), [điều kiện hỏi](../../../reports/vee-question-card-gates.md) | Quyết định theo từng việc. Q07/Q11 tự mở. Q16/Q17/Q19 phụ thuộc khả năng đổi thẻ. | Không ghi dữ kiện, đáp án hay câu đề cử như câu đã phát. |
| [005](../005-agent-knowledge-base/sample-integration.md), [kho mẫu](../../../backend/app/vee/sample_knowledge.py), [kho phát hành](../../../backend/app/vee/published_knowledge.py), [PAUSE](../../../reports/vee-early-pause.md) | Không có thẻ có nhiều nguyên nhân. Đường đọc bổ sung có thể trả thẻ mà không lưu phiên mới. | Cần mã tại nơi kiểm tra nhánh. Không thêm lượt đọc kho để phục vụ trace. |
| [Shadow](../../../reports/vee-risk-shadow.md), [ghi sau phản hồi](../../../backend/app/vee/risk_shadow.py), [m18](../../../backend/migrations/versions/m18_vee_risk_shadow.py) | Một revision có thể có nhiều dòng hoặc chưa kịp ghi. Dòng NA cũng được lưu. | Thống kê trạng thái lưu. Không gọi lại bộ tính, không mở điểm hay dùng làm quyết định. |
| [006](../006-agent-response-templates/spec.md), [m17](../../../backend/app/vee/explain.py), [EX-01–14](../../../reports/vee-explain-acceptance.md) | Bản thử thanh toán có trạng thái và các mốc giao. Hàm `project` của phiên có thể cập nhật `used_at` hoặc chuyển FALLBACK. | Monitoring chỉ đọc trực tiếp các cột cho phép. Không dùng đường đọc của chủ hồ sơ để dựng trace. |
| [007](../007-agent-evaluation/plan.md), [73 chỉ số](../metric-review.md), [Operations 001](../../operations/001-operations-acceptance/tasks.md) | Các ca phát triển có thể dùng đối soát. | Không kết luận Recall, FPR, mức hiểu hay chất lượng thương mại từ số đếm. Giữ điều kiện thí điểm riêng. |

## Đối chiếu ENG03 v4.4

[03 Protocol](../../../docs/design/ENG03_03_Core_Features_and_Protocol_v4.4.docx) phân biệt trace trước tiếp nhận với request sau tiếp nhận. [08 Orchestrator](../../../docs/design/ENG03_08_Agent_and_Orchestrator_v4.4.docx) tách lượt chủ động khỏi sửa và xem lại. [09 Monitoring](../../../docs/design/ENG03_09_MLOps_and_Monitoring_v4.4.docx) yêu cầu màn hình chỉ đọc và độ phủ. [10 AgentOps](../../../docs/design/ENG03_10_AgentOps_and_Evaluation_v4.4.docx) nêu mã bước, lần thử và tỷ lệ đặt trên assessment. Giữ khóa nối và mã dữ kiện nhạy cảm ở nguồn nội bộ. [11 Testing](../../../docs/design/ENG03_11_Testing_and_Acceptance_v4.4.docx) và [12 Knowledge](../../../docs/design/ENG03_12_Knowledge_Update_v4.4.docx) là căn cứ kiểm phiên bản và thu hồi.

Điểm cần phân biệt khi duyệt là m15 chứng minh lệnh chốt đã lưu, còn việc người dùng thực sự xem hướng dẫn ở revision đó chưa được đo. Trong đợt này ghi rõ “lượt chốt đã lưu”. Không dùng lệnh chốt hay `used_at` thay cho bằng chứng người dùng đã đọc.

## FIN19 và quyết định áp dụng

| Đã đọc ở FIN19 | Quyết định cho Vetra | Phương án đã cân nhắc |
|---|---|---|
| [Risk orchestrator](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926f/src/transactions/risk_orchestrator.py) lưu trạng thái, lý do, độ trễ và dự phòng | Ghi tại điểm ra quyết định, một kết quả cuối cho một lần xử lý, có lý do lỗi gốc. | Đọc log chữ thiếu định danh, dễ lộ nội dung và đếm đôi lỗi. |
| [Trace](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926f/src/api/engine_monitoring.py#L403) ghép đánh giá, phiên và hành động cuối | Giữ trace từ tiếp nhận, kể cả ca bị từ chối. Ghép Vee sau khi kiểm quyền và khóa hồ sơ. | Làm dashboard mới gây lệch quyền và mẫu số với 008. |
| [Từ điển đo](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926f/docs/engine-monitoring.md) tách lượt hỏi, dừng, đặt chỗ, gọi thật, đo thiếu và giới hạn nguồn | Phân biệt sự kiện lịch sử và cấu hình tiến trình. Giữ cửa sổ, phân vị, giới hạn và chu kỳ 008. | Không chép cửa sổ 7 ngày, ngân sách hai câu hay mẫu số VERIFY của giao dịch. |
| [Quyết định AP04–05](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926f/docs/approval/activation-decision-register.md) phân biệt phê duyệt thiết kế với hiệu lực Shadow | Hiện chế độ cấu hình, chế độ thực tại mốc ghi, phiên bản và số bản lưu. | Không đưa công thức P2, quyền chuyển tiền hay điểm cuối của FIN19 sang Vetra. |

## Khuyến nghị

Ưu tiên bằng chứng từ chốt và các bước làm thay đổi hướng dẫn. Đếm số hồ sơ, lượt và tình trạng thiếu sau khi một trace đã đúng. Mở rộng đọc theo phiên bản mới vì [kiểu 008](../../../backend/app/monitoring/models.py) cấm trường lạ. Nối bằng sự kiện có cấu trúc vì bảng phiên, chốt và Shadow không chứng minh một thẻ từng được trả. Giữ tách biệt [đề xuất AUTO_MISS](../001-agent-orchestration/contracts/orchestrator-local.md), chỉ dùng lại từ vựng trạng thái.
