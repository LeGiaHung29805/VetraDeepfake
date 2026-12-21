# Backend · Kế hoạch cho đề tài VetraDeepfake

**Backend/010 US1–US3** · [Kiểm gói/ghim](010-inference-integration/integration.md), [kênh/Fusion/kết quả](010-inference-integration/us2.md), [worker/phục hồi/đối chiếu](010-inference-integration/us3.md). T010/T011 có mã và kiểm TESTED_SYNTHETIC Windows CPU, T013 đã chốt [bàn giao backend](../../reports/backend-010-backend-handoff.md). Hai database local đã nâng m14/73 bảng sau backup và rehearsal; snapshot/P1 cũ giữ nguyên. Frontend Fusion/giám sát/phục hồi đã review. T003/T005/T006/T009/T012 dành cho giai đoạn tích hợp mô hình; chưa triển khai agent/mô hình hoặc mở research/upload/promote. [Bằng chứng US3 ban đầu](../../reports/backend-010-us3.md).

**Backend/009 T021–T024** · [Tích hợp](009-backend-foundation/integration.md): hợp đồng máy đọc API/web, thông báo hạn trước gửi, receipt xóa và diễn tập nâng m11/phục hồi cô lập. Frontend đọc cùng policy và trạng thái dọn. [Bằng chứng và giới hạn](../../reports/backend-009-completion.md). Chỉ dữ liệu tổng hợp; models/promote vẫn bị chặn theo điều kiện vận hành.

**Backend/003 T001–T008** · [Quy trình quản trị tri thức](003-knowledge-release/workflow.md), m10: nguồn, scan, biên tập/riêng tư/test/duyệt, build/publish/revoke/rollback và frontend. Giữ reader/CLI US3 và pin cũ. [Bằng chứng](../../reports/knowledge-management-workflow.md); nguồn tổng hợp, connector thật và tải lớn chưa nghiệm thu.

**19/12/2026 · 008 T001–T008** · [Tích hợp](008-system-monitoring/integration.md), [báo cáo](../../reports/backend-008.md): m08, operator dashboard và trace qua HTTPS; chỉ nguồn tổng hợp và một worker CPU. 001 T009, 010 IN07 và operations/001 còn điều kiện riêng.

18/12/2026 · [Danh mục dự án](../README.md) · [Chạy thử](../../backend/RUNBOOK.md) · [Nghiệm thu](../../reports/acceptance.md) · [Bằng chứng nền](../../reports/backend-009-004.md)

Mục tiêu vòng đầu là tái lập kết quả hình và tiếng trên video có quyền sử dụng, chỉ ra căn cứ theo thời gian và kiểm tra hướng dẫn độc lập với điểm kỹ thuật P1. Số thư mục là mã tham chiếu. Cột ưu tiên dưới đây dùng cho lập kế hoạch, tách biệt với tên điểm P1.

## Phạm vi và thứ tự

| Ưu tiên | Mốc | Phần cần đạt | Giữ cho giai đoạn sau |
|---|---|---|---|
| P0 | 009 + 004 + 001 | Giữ nền PostgreSQL, quyền theo hồ sơ, job, lịch sử và xóa. Hoàn thiện hợp đồng web và biên nhận xóa | Cấp quyền triển khai ngoài môi trường nghiên cứu |
| P0 | 005 | Đã kiểm [manifest và ghép tại máy](005-media-evidence/tasks.md) trên 6 mẫu | Truyền byte, xem từ xa và lưu media cho chuyên viên |
| P0 | 010 + 001 T003 | Đối chiếu suy luận thật trên clip được phép trong môi trường cô lập sau training/004 T009 | Mở nhận video cá nhân khi đủ điều kiện |
| P1 | 002 | Đã kiểm ngoại lệ OTP trên mẫu ở [002 T007](002-verification-policy/integration.md). Nối căn cứ thật sau 005 và 010. Giữ luật cố định | Agent, chọn câu tự động, diễn giải qua mạng |
| P1 | 008 | [Đã nối bộ đo và dashboard](008-system-monitoring/integration.md), trace tối thiểu, m08 và một worker CPU fixture | Tải 2/4 worker, số đo suy luận thật và nghiệm thu vận hành đầy đủ |
| P2 | 003 + 006 | Quy trình tri thức có kiểm duyệt, bản ghim và thu hồi; điều tra theo tổ chức | Adapter nguồn thật, chỉ mục ngữ nghĩa và phân trang quy mô lớn |
| P3 | 007 | Đã triển khai review theo bản chốt dùng chat đã xác nhận, [tích hợp và điều kiện](007-human-review/integration.md) | Media chuyên viên từ xa sau EV01–04 |

**Việc tiếp theo** · Review [bàn giao backend](../../reports/backend-010-backend-handoff.md) và tiếp tục agent/mô hình ở giai đoạn riêng theo kế hoạch của chủ dự án. Các ca001 T003/T008–T009,002 T008,005 T008 và010 còn mở sẽ kiểm khi có đầu vào tích hợp tương ứng;005 T005–T006 chỉ làm khi mở quyền truyền media. Giữ kiến trúc một dịch vụ chia module, PostgreSQL và worker theo nhu cầu. Không tự mở runtime, upload hoặc promotion từ kết quả mẫu.

## Bằng chứng và điều kiện chuyển bước

- **Hiện có** · 009 m11, 004, 001, 002, phần xem tại máy của 005 và [điều tra/phân trang trong tổ chức của 006 m12](006-case-investigation/tasks.md) đã có kiểm thử cục bộ với PostgreSQL và Chromium, chỉ sáu MP4 tổng hợp, điểm theo kịch bản và câu hỏi cố định. Nhãn ASR/OCR trên mẫu là minh họa. 007 và 008 đã kiểm dịch vụ trên mẫu; phần media từ xa, tải và vận hành đầy đủ vẫn chưa nghiệm thu. 010 US1 đã có cổng kiểm gói/ghim và IN01–02 dựng, chưa nghiệm thu suy luận thật. Xem [trạng thái từng nhóm ca](contract-tests.md).
- **Đối chiếu nội bộ** · Chỉ dùng clip ngoài train có quyền, kho cô lập và thời hạn được phép cho lần đo. Kiểm [IN01–07](010-inference-integration/quickstart.md). Ghi riêng phần 002/005 chưa nối. Không dùng kết quả mẫu hay phép tái lập để khẳng định chất lượng cảnh báo.
- **Trước nhận tệp cá nhân** · Cần quyết định bằng văn bản về [hạn và xóa](009-backend-foundation/lifecycle.md), thông báo trước gửi, kiểm quyền, kho riêng, dọn và phục hồi, gói đã duyệt và kiểm tải A20. Chỉ bật đọc từ xa sau EV01–04. Quyền xem không kéo dài hạn lưu. Thiếu điều kiện thì vẫn đóng đường tương ứng.
- **Thí điểm** · [Operations/001](../operations/001-operations-acceptance/spec.md) quyết định theo G2/G5, chất lượng, tải, quyền, rollback và hồi quy 26 thao tác. Các phần hoãn vẫn phải báo NOT_RUN hoặc BLOCKED khi đánh giá toàn bộ ENG03.

## Đọc theo công việc

[Bản đồ dữ liệu](009-backend-foundation/data-model.md) · [Ngữ cảnh](009-backend-foundation/contracts/context.md) · [Hợp đồng HTTP](009-backend-foundation/contracts/http.md) · [Xác minh 002](002-verification-policy/integration.md) · [API 004–008](contracts-v2.md) · [12 ca DB và 9 ca CT](009-backend-foundation/quickstart.md) · [19 ca dịch vụ](contract-tests.md)

## Danh mục theo mã

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Tiếp nhận video và quản lý tác vụ](001-analysis-api/spec.md) | [Plan](001-analysis-api/plan.md) | [Tasks](001-analysis-api/tasks.md) | Dịch vụ phân tích và lịch sử |
| 002 | [Xác minh dữ kiện và chốt hướng dẫn](002-verification-policy/spec.md) | [Plan](002-verification-policy/plan.md) | [Tasks](002-verification-policy/tasks.md) | Phiên và lịch sử quyết định |
| 003 | [Duyệt, phát hành và thu hồi tri thức](003-knowledge-release/spec.md) | [Plan](003-knowledge-release/plan.md) | [Tasks](003-knowledge-release/tasks.md) | Bản tri thức và danh sách thu hồi |
| 004 | [Tài khoản và quyền theo mục đích](004-identity-consent/spec.md) | [Plan](004-identity-consent/plan.md) | [Tasks](004-identity-consent/tasks.md) | Phiên và quyền theo hồ sơ |
| 005 | [Bằng chứng hình, tiếng và lời thoại](005-media-evidence/spec.md) | [Plan](005-media-evidence/plan.md) | [Tasks](005-media-evidence/tasks.md) | Mở rộng theo giai đoạn |
| 006 | [Danh sách người dùng và điều tra ca](006-case-investigation/spec.md) | [Plan](006-case-investigation/plan.md) | [Tasks](006-case-investigation/tasks.md) | Đã kiểm 6/6 trên mẫu, m12 và frontend |
| 007 | [Tiếp nhận và phản hồi chuyên viên](007-human-review/spec.md) | [Plan](007-human-review/plan.md) | [Tasks](007-human-review/tasks.md) | Mở rộng theo giai đoạn |
| 008 | [Sức khỏe dịch vụ và giám sát vận hành](008-system-monitoring/spec.md) | [Plan](008-system-monitoring/plan.md) | [Tasks](008-system-monitoring/tasks.md) | Mở rộng theo giai đoạn |
| 009 | [Nền dữ liệu và ngữ cảnh hồ sơ](009-backend-foundation/spec.md) | [Plan](009-backend-foundation/plan.md) | [Tasks](009-backend-foundation/tasks.md) | Nền PostgreSQL m11 trên mẫu, hợp đồng và receipt |
| 010 | [Tích hợp suy luận thật](010-inference-integration/spec.md) | [Plan](010-inference-integration/plan.md) | [Tasks](010-inference-integration/tasks.md) | Gói đã kiểm, đối chiếu với training và worker |
