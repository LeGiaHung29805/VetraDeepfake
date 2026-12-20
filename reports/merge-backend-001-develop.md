# Merge backend/001 vào develop

20/12/2026 · Theo yêu cầu merge `fix/backend-001-sample-retry-review`, chưa merge main.

## Nguồn và phạm vi

- Đích trước merge: develop/origin/develop `529fe4c050e03125bc5ae83238965dc1f9a851e7`.
- Nguồn local/remote: fix/backend-001-sample-retry-review `a67a1a2fd614fc41e5c852c80af65312ecc55190`, gồm feature001 `27f516a` và hai sửa lỗi frontend.
- Main local/remote giữ `165d326a87ac73559f683b6b20a22e61f5e72878`.
- Merge no-ff trong worktree riêng `C:/Users/Acer/.codex/worktrees/backend-001-develop-merge/VetraDeepfake`, sạch, không xung đột. Trước khi thêm biên bản, toàn bộ cây bằng nguồn a67a1a2. Sau biên bản chỉ khác bốn tệp báo cáo/bàn giao, mã sản phẩm/contract/spec bằng nguồn.
- Không đổi cây E: của người dùng đang có thay đổi training và tài liệu; không có delta Agent.md, .agents, agent/training hoặc specs-agent/training trong merge. Không thêm migration, không nâng DB public.

Đã đưa vào develop readiness/probe container/I/O workspace, giới hạn queue/1–2–4 worker, metadata008, xử lý429/503/Retry-After và giữ intent/poll; hai sửa lỗi focus/timer ngắt gửi/xóa lỗi modal và Escape đóng khi busy. Bằng chứng chức năng trước merge: [001](backend-001-readiness-load.md), [sửa frontend](backend-001-retry-review.md). T008–T009 vẫn giữ phần nghiệm thu thật BLOCKED do010/bundle/kho media thật chưa sẵn sàng, không đóng bằng dữ liệu mẫu.

## Kiểm trên cây merge

- `pytest backend/tests/test_analysis_lifecycle.py backend/tests/test_analysis_load.py tests/contracts -k 'not identical_native_fixture_load' -q -p no:cacheprovider`: **26 passed,3 deselected,63,41s**. Ba lần đo1/2/4 worker đã có artifact nguồn, không đo lại trong lượt merge thuần này.
- `npm run test:api-errors`: **4/4**; `npm run build` gồm TypeScript/Vite đạt. Dùng venv/dependency sẵn có, junction node_modules ignored, không cài phần mềm hoặc CA.
- Ruff phần Python001 và42 checksum gốc đạt; git diff/cached --check sạch. Đối chiếu mã sản phẩm với a67a1a2 đạt.
- Preview5192/API8464 trước lượt này đã dừng. Khởi động lại Vite và API trên đúng schema thử cũ trong vetra_test; kiểm schema m12 bằng migrate role, không nới quyền app cho bảng alembic_version. Helper resume không chạy DDL hoặc đụng public data, giữ dữ liệu review cũ.
- HTTP thực Vite5192→FastAPI8464 với chain/hostname được kiểm bằng cert sẵn có: đăng nhập/ready200,503 trước tiếp nhận,queue429/Retry-After2, retry cùng intent trước/sau hoàn tất, polling503 rồi COMPLETED/ABSTAIN, gửi lại ý định từng429 nhận202. Client đóng response202 trước đọc body rồi thử lại cùng key vẫn nhận đúng mã khớp Location cũ. Fault tắt, worker bật lại sau kiểm.

## Review Codex còn bị chặn

Đã thử getTab iab theo đúng URL trước và sau khởi động preview; cả hai trả `Local browser access is unavailable for this chat`. open_in_codex trả queued, không chứng minh trang được quan sát. Chưa thao tác/quan sát trực tiếp gửi mẫu, countdown, focus hay Escape trong UI lượt này. Không mở Chrome cá nhân hoặc thay HTTP cho bằng chứng UI. Giữ trạng thái giới hạn này trong nghiệm thu dù merge đã được người dùng cho phép.

Preview tiếp tục chạy từ worktree001 nguồn (mã sản phẩm bằng cây merge): https://localhost:5192/#dang-nhap, tài khoản mẫu review-001/only-a-test-password. API PID22652/exec92748; Vite PID13064/exec95137. Helper ignored `artifacts/001-review/serve_resume.py`, controls `blocked=false,drain=true,poll_outage=false`; không đưa metadata/schema token hoặc credentials riêng vào Git. Kiểm listener/cmdline trước khi dừng dịch vụ; không dựa PID cũ.

Chỉ push develop sau kiểm; giữ nhánh fix/feature để tra cứu, xác minh SHA remote và detached HEAD để nhả develop. Không merge/push main.
