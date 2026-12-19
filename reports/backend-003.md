# Backend/003 US3 · Bộ thủ công và frontend

**Báo cáo lịch sử US3/m09.** Đợt tiếp theo đã mở T001–T006 và quyền publish có kiểm soát ở m10. Xem [báo cáo hiện hành](knowledge-management-workflow.md); các tuyên bố API còn hoãn/quyền chỉ đọc trong báo cáo này thuộc thời điểm US3.

19/12/2026 · Nhánh feature/003-knowledge-release, từ develop 742ca0d. Worktree C:/Users/Acer/.codex/worktrees/003-knowledge-release/VetraDeepfake. [Phạm vi và thiết kế](../specs/backend/003-knowledge-release/integration.md) · [Manifest schema](../specs/backend/003-knowledge-release/contracts/manual-manifest.schema.json) · [OpenAPI](../specs/backend/003-knowledge-release/contracts/manual-knowledge.openapi.json).

## Kết quả

**TESTED_SYNTHETIC · 128/128 kiểm thử hồi quy qua trong 371,46 giây**, gồm năm luồng Chromium HTTPS: Vee, điều tra, chuyên viên, giám sát và bộ thủ công. Bốn ca sau bổ sung kiểm hợp đồng/quyền/cạnh tranh qua lại trong 9,76 giây; ca quay lui R2→R1 sau thu hồi kiểm lại qua trong 4,46 giây. Đây vẫn là 128 ca riêng, không cộng thành 133. Bộ 22 ca tập trung trước đó và ca HTTPS riêng cũng qua. Frontend typecheck/build, npm test 360/768/1440 px, Ruff, Prettier, git diff --check và 42 checksum gốc qua.

Đã hoàn thành **003 T007–T008/US3/FR-06** và kết nối frontend theo thứ tự của spec. **T001–T006/US1–US2 còn hoãn**: chưa mở scan nguồn, quy trình biên tập/duyệt/publish trực tuyến, đề xuất từ phản hồi, index ngoài hoặc toàn bộ API tri thức ENG03. Chưa sửa agent, training hoặc suy luận thật.

Hai database vetra và vetra_test đã lên **m09, mỗi bên 63 bảng public** (62 bảng ứng dụng và alembic_version). Thêm manual_release_manifests và manual_release_heads, dùng lại các bảng KB/câu hỏi/nguồn/bản phát hành hiện có. Đã sao lưu vetra trước nâng và kiểm mục lục dump bằng pg_restore; file ngoài Git trong thư mục hồ sơ người dùng. Không tự nhập bộ hoặc tạo nhân viên mặc định trên cụm phát triển.

API HTTPS đã khởi động từ worktree 003: HTML/asset mới/OpenAPI 200, schema cũ giữ nguyên, hai GET mới và alias /web từ chối ẩn danh 401. TLS kiểm bằng chứng chỉ cục bộ. [Vận hành](https://127.0.0.1:8443/#van-hanh) → **Bộ hướng dẫn**, cần operator/TOTP. Chưa nhập bộ thì danh sách rỗng và hồ sơ tiếp tục dùng bộ cơ bản. R1/R2 trong ảnh là dữ liệu schema thử đã dọn.

## Bằng chứng nghiệp vụ

| Ca | Kết quả |
|---|---|
| A09, A12, DB06 | [API/dịch vụ](../backend/tests/test_release_integrity.py): R1/R2 giữ riêng pin và câu hỏi, thẻ khớp lưu cùng snapshot. Ca 14 giữ P1=0,62. Gói mô hình và quyết định kỹ thuật không bị đổi khi thay hướng dẫn. |
| A13–14, SC-06 | Thu hồi K05 chặn văn bản và alias FIRST trên cả bản cũ/mới; quay lui R2 về R1 không phục hồi nội dung. FIRST tự khai đã xác nhận vẫn tồn tại. Câu phụ thuộc đang chờ bị giấu, gửi đáp án cũ bị chặn và không tăng số câu. |
| Quyền nguồn và duyệt | Từ chối thiếu quyền, nguồn hết hạn, người duyệt trùng người soạn, vai trò bị rút hoặc ca âm vẫn khớp. Không để lại nguồn/bộ dở sau giao dịch lỗi. Manifest do quy trình thủ công ngoài ứng dụng cung cấp, publisher nhập qua CLI; chưa có vòng duyệt tương tác US1. |
| Toàn vẹn | Hash manifest/thẻ/câu hỏi/index, version bất biến, namespace tổ chức. Thay payload hoặc prompt trong ngân hàng câu hỏi khiến reader dùng bộ cơ bản, không trả nội dung giả. Mất bảng phụ không làm hỏng xác minh cơ bản. |
| Cạnh tranh | Hai publisher cùng expected head: một người thắng, người còn lại nhận xung đột. Thêm đua install với revoke nguồn; thứ tự khóa install→head→source tránh vòng chờ, quyền nguồn được kiểm lại trước đổi pointer. |
| API và database | USER không vào danh sách STAFF; operator không được activate; người khác không xem nguồn hồ sơ. Đổi tổ chức/thu hồi vai trò có hiệu lực khi đọc tiếp. Query org_id lạ trả 422. App không được INSERT manifest hoặc UPDATE head. |
| Hợp đồng | [Kiểm schema](../tests/contracts/test_manual_knowledge_schema.py): giữ mọi component ENG03, thêm Manual* riêng và Error đúng cho lỗi; xuất manifest JSON Schema và bốn GET gồm hai alias cookie. Không công bố nhầm knowledge/publish đầy đủ. |
| Tương thích | Ca 01/03/10/14 qua manual bank; ngoại lệ OTP vẫn áp dụng. Nền migration/dump/restore, bản chiếu chuyên viên, quyền và xóa từ các mốc trước qua hồi quy. |
| Frontend | [Chromium](../frontend/tests/knowledge.mjs): chủ thấy R1 và K05/version/source; operator thấy R2 hiện hành và R1. Khi thu hồi từ server, giao diện đang mở tự bỏ văn bản/thẻ sau lần poll. Kiểm và xem ảnh ở 360/768/1440 px, không tràn ngang. |

## Tái lập và giới hạn

Theo [runbook](../backend/RUNBOOK.md), bật VETRA_BROWSER_TEST=1 và CHROMIUM_PATH rồi chạy pytest backend/tests tests/contracts. Chạy npm test và npm run build trong frontend. Không chạy Alembic đồng thời với test tạo schema. CLI `python -m backend.knowledge --help` đã kiểm; lệnh ghi tương tác trên cụm phát triển chưa được thực hiện vì chưa nạp bộ thật. Các thao tác install/activate/revoke được kiểm trên PostgreSQL cô lập bằng dịch vụ dùng chung với CLI.

manual-v1 chỉ fixture/vi, chọn câu và điều kiện mã vẫn thuộc bộ luật cố định. Alias là gợi ý, không tạo dữ kiện. 250 KB/50 nguồn/100 thẻ/11 câu hỏi; danh sách 100 bộ có truncated, chưa có cursor. Poll frontend 15 giây/khi trở lại, quyền/thu hồi server kiểm mỗi lần đọc. Không lấy lại được nội dung người xem đã nhận. Hạn nguồn làm ngừng phục vụ; chính sách lưu/dọn nguồn thật còn cần chốt trước khi mở môi trường đó. Không đo chất lượng mô hình hoặc tải 2/4 worker ở lượt này.

Hiện vật cục bộ bị Git bỏ qua: artifacts/003-targeted.txt, 003-browser.txt, 003-regression.txt, 003-recheck.txt, 003-rollback-recheck.txt, 003-frontend-test.txt, 003-build.txt, 003-database.json, 003-preview.json; ảnh artifacts/review-003/owner-{360,768,1440}.png và releases tương ứng. Tài khoản/TOTP và hồ sơ thử nằm trong schema tạm đã dọn. Ban đầu ca browser chờ nút Đăng xuất ở trang không có nút đó; đã sửa điểm chờ đúng trang mẫu, luồng sản phẩm giữ nguyên.

## Review và Git

Nhánh này nhập snapshot **80 tệp phụ thuộc 007–008 chưa commit**; manifest/hash và bản sao ở artifacts/backend-003-dependency.json và artifacts/dependency-008/. Worktree 007/008 và cây nguồn gốc giữ nguyên. Diff từ develop có cả các phần phụ thuộc, cần review hoặc tách commit phù hợp khi tích hợp. Chưa commit, push hoặc merge; main 165d326 và develop 742ca0d giữ nguyên. Không coi yêu cầu tiếp tục hoặc test qua là đồng ý merge main.
