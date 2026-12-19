# Backend/003 T001–T006 · Quản trị tri thức và frontend

19/12/2026 · **TESTED_SYNTHETIC · Chờ review**. Nhánh `feature/knowledge-management-workflow`, từ develop `742ca0d`, worktree `C:/Users/Acer/.codex/worktrees/knowledge-management-workflow/VetraDeepfake`. [Thiết kế và giới hạn](../specs/backend/003-knowledge-release/workflow.md) · [Task](../specs/backend/003-knowledge-release/tasks.md) · [OpenAPI](../specs/backend/003-knowledge-release/contracts/knowledge-workflow.openapi.json).

Đã hoàn thành T001–T006 và nối frontend: đăng ký/quét nguồn → biên tập → kiểm riêng tư → test dương/âm → duyệt độc lập → dựng/phát hành → thu hồi/quay lui. Giữ reader manual-v1 và CLI US3, bổ sung workflow-v1 hỗ trợ nhiều document trên một nguồn. Không sửa agent, training, mô hình hoặc P1.

## Bằng chứng kiểm thử

**141/141 ca hồi quy qua trong 509,40 giây**, gồm 11 ca API workflow mới, một ca hợp đồng mới và sáu luồng Chromium HTTPS. Ba ca bị ảnh hưởng bởi chỉnh quyền đọc, ảnh giao diện và artifact OpenAPI đã kiểm lại qua trong **38,22 giây**; vẫn là 141 ca riêng, không cộng thành 144. Bộ tập trung 18 ca trước đó và luồng HTTPS riêng cũng qua. Không có test bị bỏ qua trong lần hồi quy đầy đủ.

Frontend typecheck/build qua; npm test qua ở 360/768/1440 px, các ca K05, timeout, rollback, media, tài khoản/chủ sở hữu và chuyên viên. Ruff, Prettier, git diff --check và 42 checksum tài liệu gốc qua. Đã xem ảnh mới của reviewer ở 1440px và publisher ở 360px sau khi sửa khoảng cách thanh điều hướng/ô nhập. HTTPS test kiểm không tràn ngang ở ba kích thước.

| Task/tiêu chí | Mã và bằng chứng |
|---|---|
| T001 · SC-01 | [Catalog](../backend/app/knowledge_sources/catalog.py), [scan worker](../backend/app/knowledge_sources/scanner.py), [API test](../backend/tests/test_knowledge_workflow.py): S03 quét hai lần chỉ một proposal, duplicate=1, checkpoint sau commit; S04 thiếu quyền/connector URL lạ bị chặn. Kiểm nội dung riêng đã lược và gần trùng vào cách ly; worker mất generation không ghi; mất quyền nguồn trước lưu làm job FAILED. |
| T002 · SC-02 | [Workflow](../backend/app/knowledge_review/workflow.py): reviewer độc lập kiểm riêng tư, ca dương FIRST,PRESS và ca âm FIRST; report gắn hash/version. Editor không tự duyệt dù có hai role, không publish. Sửa thẻ hủy test/approval; stale version bị chặn. Feedback review theo version và replay một lần, phạm vi tổ chức. |
| T003 · SC-03 | Luồng HTTP build/publish/revoke/rollback, [HTTPS](../frontend/tests/knowledge-workflow.mjs) bằng ba tài khoản riêng. R1/R2 giữ pin/bank/index theo hồ sơ; ca 14 P1=0,62 không đổi. Thu hồi thẻ chặn nội dung/alias ở R1 và R2; rollback về R1 không phục hồi thẻ. |
| T004 · SC-04 | 100 đóng góp có đồng ý chỉ tạo hàng chủ đề; candidate_id không build được, không có release tự động. Sửa bản đã duyệt trở về PENDING_PRIVACY; reviewer khác editor bắt buộc. Workspace không trả nội dung chưa duyệt cho operator/publisher. |
| T005 · SC-05 | Rút quyền nguồn sau build làm publish 409, không có release/head dở. Hai publish cùng head chỉ một lệnh thắng, hash giả bị từ chối. Thẻ thu hồi chặn alias/câu dẫn xuất nhưng giữ FIRST tự khai độc lập. Nhiều document cùng nguồn giữ đúng provenance trong manifest. |
| T006 · A09–14/UI02–04/DB06/CT06 | [Release integrity](../backend/tests/test_release_integrity.py) kết hợp 11 ca workflow và browser: tương thích ca 01/03/10/14, pin R1/R2, câu hỏi phụ thuộc, source withdrawal, snapshot/P1, namespace và nguyên tử. [Contract test](../tests/contracts/test_knowledge_workflow_schema.py) giữ schema/body/response/role gốc và artifact đã xuất. |

Tách workflow biên tập ở knowledge_review/workflow.py khỏi reader immutable ở knowledge_releases/service.py; dùng chung publish/pin/revoke thay vì nhân bản kho KB. Bản test readonly trước đây đã được cập nhật đúng phạm vi: app nay cần INSERT manifest khi publish, vẫn không được UPDATE nội dung immutable.

## Database và tương thích

Đã nâng tuần tự **vetra và vetra_test lên m10**, mỗi bên **68 bảng public** (67 ứng dụng + alembic_version), tăng năm bảng: knowledge_source_registry, knowledge_scan_jobs, knowledge_workflow_cards, knowledge_release_builds, knowledge_workflow_events. [DDL](../backend/migrations/versions/m10_knowledge_workflow.py) có FK/unique/index queue/history/expiry và quyền theo app/worker/purge. Tái dùng các bảng nguồn/document/proposal/test/release/KB/bank/head/pin hiện có.

Đã pg_dump vetra trước nâng và kiểm mục lục bằng pg_restore --list; bản sao lưu ngoài Git ở `%LOCALAPPDATA%/VetraDeepfake/postgres/backups/before-knowledge-workflow-20261219T064515Z.dump`, 168.981 byte. Đây là kiểm dump có mục lục, không tuyên bố đã phục hồi toàn bộ dev. Không có job phân tích đang chạy khi nâng/chuyển API. Số STAFF và manifest giữ nguyên 0; không tự cấp tài khoản, đăng ký nguồn hay kích hoạt bộ trên dev.

Kiểm quyền trực tiếp cả hai DB: app được INSERT manifest, không UPDATE manifest/P1; chỉ UPDATE release_id/version của head, không UPDATE org_id; worker không có quyền publish. Dữ liệu biên tập có namespace/FK tổ chức, trường JSON giới hạn kích thước và provenance riêng. Job/build/event có TTL và purge; release đã xuất immutable và đọc lại nguồn/thu hồi. Hạn/thu hồi không sửa snapshot lịch sử.

12 thao tác Knowledge/feedback gốc được mở đúng schema v4.4. Bốn đường mở rộng có contract riêng: GET workspace, POST build, PUT source và PUT proposal. Xuất 15 đường gốc/16 thao tác, thêm 15 alias cookie trong OpenAPI; schema manifest có manual-v1/workflow-v1. Toàn hệ thống hiện mount **25/26 thao tác và 23/24 đường gốc**; models/promote ngoài phạm vi. Không sửa ENG03_OpenAPI_v4.4.json.

## Bản xem và tái lập

[Quản trị tri thức HTTPS](https://127.0.0.1:8443/#tri-thuc) chạy từ worktree mới; listener **34988**, launcher **13656** tại lúc kiểm. Luôn kiểm lại tiến trình thật trước dừng/khởi động. Đã xác minh TLS bằng chứng chỉ cục bộ, HTML và năm asset JS/CSS khớp byte với dist mới, OpenAPI có 25 thao tác gốc. Tám GET tri thức gốc/web từ chối ẩn danh 401. Không có STAFF mặc định; cần tài khoản/TOTP đúng vai trò theo [runbook](../backend/RUNBOOK.md). Dữ liệu R1/R2 trong ảnh thuộc schema kiểm thử đã dọn, không phải corpus dev.

Từ gốc worktree, dùng môi trường Python hiện có và CHROMIUM_PATH trỏ Chromium đã cài:

```powershell
$env:VETRA_BROWSER_TEST='1'
python -m pytest -v backend/tests tests/contracts
npm --prefix frontend test
npm --prefix frontend run build
python -m ruff check backend/app backend/tests backend/migrations/versions/m10_knowledge_workflow.py tests/contracts
python scripts/reference.py
```

Không chạy Alembic đồng thời pytest DB. Hiện vật bỏ qua bởi Git: artifacts/workflow-regression.txt, workflow-recheck.txt, workflow-api-contracts.txt, workflow-browser.txt, workflow-npm-test.txt, workflow-build.txt, workflow-database.json, workflow-preview.json, workflow-audit.json và ảnh artifacts/review-knowledge-workflow/{editor,reviewer,publisher}-{360,768,1440}.png. Thông tin tài khoản/TOTP thử chỉ truyền stdin cho browser, không lưu trong báo cáo hoặc mã nguồn.

## Giới hạn và review

Chỉ connector tổng hợp `fixture-guidance-v1` đã kiểm, chưa cấu hình nguồn thật hoặc thu thập web. Redaction regex có kiểm duyệt người thật trong quy trình; chưa bảo đảm phát hiện mọi loại thông tin riêng. Chỉ mục là mã/alias xác định, chưa có tìm kiếm ngữ nghĩa. Chưa đo corpus lớn, cursor, vận hành scan đa worker hay chất lượng hướng dẫn trên nguồn thật. Workspace giới hạn 100 mục/nhóm và 20 job gần nhất; poll UI 15 giây, server kiểm lại quyền/thu hồi từng lần đọc. Không thể lấy lại nội dung đã được người xem nhận.

Nhánh mới mang **101 tệp phụ thuộc chưa commit** của feature/003-knowledge-release (bao gồm 007/008) được sao nguyên trạng vào worktree riêng; manifest/hash và bản sao ở artifacts/workflow-dependency.json và artifacts/dependency-manual-knowledge. Diff từ develop gồm cả các phụ thuộc này. Worktree 003/007/008 cũ được giữ nguyên. Review phần phụ thuộc trước khi tích hợp; các thay đổi riêng lần này được liệt kê trong workflow-audit.json.

Main `165d326`, develop `742ca0d` giữ nguyên; index rỗng. Chưa commit, push hoặc merge. Giữ nhánh để người dùng review và đồng ý trước khi merge main theo skill vetra-feature-branch. Thư mục gốc E:/NCKH 2026-2027/VetraDeepfake chỉ thêm ghi chú bàn giao/kinh nghiệm, không sửa mã agent/training.
