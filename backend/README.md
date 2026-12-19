# Backend VetraDeepfake

**009 · Hoàn thiện nền m11** · [T021–T024](../specs/backend/009-backend-foundation/integration.md): hợp đồng API/web, hạn lưu đã ghim, biên nhận xóa bền, backfill theo lô và phục hồi có gate/sổ độc lập. [Bằng chứng và giới hạn](../reports/backend-009-completion.md). Giữ profile Vite/API riêng và chính sách fixture-only.

**Backend/003 US1–US3** · [Quy trình quản trị đã nối frontend](../specs/backend/003-knowledge-release/workflow.md), schema m10, scan bền, duyệt độc lập, build/publish nguyên tử, pin R1/R2 và thu hồi xuyên phiên bản. CLI thủ công còn tương thích. [Bằng chứng](../reports/knowledge-management-workflow.md); chỉ nguồn tổng hợp.

**Backend/008** · Đã có sự kiện đo, heartbeat, dashboard và trace operator trong tổ chức, schema m08. [Thiết kế và giới hạn](../specs/backend/008-system-monitoring/integration.md) · [Kiểm thử](../reports/backend-008.md). JSON v4.4 giữ nguyên; client mới opt-in ops-v2. Một worker CPU fixture, chưa nghiệm thu tải hoặc suy luận thật.

**007 · 19/12/2026** · [Review theo bản chốt dùng chat đã xác nhận](../specs/backend/007-human-review/integration.md), khu vực chuyên viên có TOTP, nâng cấp chỉ mục m07. [Hướng dẫn](RUNBOOK.md).

**006 · 18/12/2026** · [Điều tra hồ sơ theo tổ chức](app/monitoring/cases.py) · [Hướng dẫn thử với tài khoản vận hành](RUNBOOK.md).

**002 · 18/12/2026** · [Xác minh, chốt hướng dẫn và phản hồi](../specs/backend/002-verification-policy/integration.md) · [Thử trên giao diện](RUNBOOK.md).

**001 + 004 T003 · 18/12/2026** · [Chạy giao diện HTTPS, API và worker mẫu](RUNBOOK.md) · [Bằng chứng tích hợp](../reports/acceptance.md).

**009 + 004 · 18/12/2026** · [Khởi động PostgreSQL và HTTPS](RUNBOOK.md) · [Kết quả kiểm thử](../reports/backend-009-004.md). Đã có nền lưu trữ M01–M06 và 9 đường dẫn xác thực, đồng ý. Bảng dưới mô tả các module đích.

## Thư mục chức năng

| Vị trí | Trách nhiệm | Mốc |
|---|---|---|
| [app/content_events](app/content_events/README.md) | Trích sự kiện nội dung | backend/002 |
| [app/access](app/access/README.md) | Phân quyền | backend/001 |
| [app/health](app/health/README.md) | Health và readiness | backend/001 |
| [app/analysis](app/analysis/README.md) | Tiếp nhận video | backend/001 |
| [app/jobs](app/jobs/README.md) | Tiến trình và hủy job | backend/001 |
| [app/inference](app/inference/README.md) | Worker suy luận | backend/001 |
| [app/history](app/history/README.md) | Lịch sử hồ sơ | backend/001 |
| [app/evidence](app/evidence/README.md) | Chuẩn hóa căn cứ | frontend/002 |
| [app/verification](app/verification/README.md) | Điều phối phiên xác minh | backend/002 |
| [app/decision_policy](app/decision_policy/README.md) | Ra quyết định và OneCall | backend/002 |
| [app/feedback](app/feedback/README.md) | Tiếp nhận phản hồi | backend/002 |
| [app/knowledge_sources](app/knowledge_sources/README.md) | Nguồn và tác vụ quét | backend/003 |
| [app/knowledge_review](app/knowledge_review/README.md) | Biên tập và kiểm thử thẻ | backend/003 |
| [app/knowledge_releases](app/knowledge_releases/README.md) | Phát hành và thu hồi | backend/003 |
| [app/feedback_review](app/feedback_review/README.md) | Rà phản hồi | backend/003 |
| [app/model_registry](app/model_registry/README.md) | Quản lý gói mô hình | operations/001 |
| [app/monitoring](app/monitoring/README.md) | Trace và chỉ số vận hành | operations/001 |

## Hướng dẫn phát triển

Hợp đồng mục tiêu gồm 26 thao tác trên 24 đường dẫn. Khi triển khai [bước backend/001](../specs/backend/001-analysis-api/plan.md), đặt mã dịch vụ và worker ở đây. Tách lớp HTTP, lưu trữ phiên/job và adapter inference để kiểm thử từng phần. Dùng PostgreSQL theo tài liệu 03 cho các cập nhật cần giao dịch.

Thứ tự tích hợp là job phân tích → bằng chứng → xác minh → quản trị tri thức → vận hành. Mỗi thay đổi API cần đối chiếu request, response, mã lỗi, quyền và phiên bản trong [OpenAPI](../contracts/ENG03_OpenAPI_v4.4.json).
