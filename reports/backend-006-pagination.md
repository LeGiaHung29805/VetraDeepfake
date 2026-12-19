# Backend/006 T004–T006 · Tìm kiếm, phân trang và xuất hồ sơ

**Bản review sau bàn giao** · [Review trực tiếp trong Codex](backend-006-local-review.md) sửa điều phối refresh/retry và chuyển quota thành32 tập nhỏ/tổng120.000 thành viên, giữ ngân sách lưu tối đa cũ. Các số12 tập và bằng chứng bên dưới mô tả bản feature ban đầu tại8598cde.

Nhánh `feature/backend-006-case-search-export`, từ develop `35e4bdd`. Worktree `C:/Users/Acer/.codex/worktrees/backend-006-case-search-export/VetraDeepfake`. **TESTED_SYNTHETIC · T004–T006 hoàn tất · Chờ review.**

[Thiết kế/hợp đồng](../specs/backend/006-case-investigation/integration.md) · [Tasks](../specs/backend/006-case-investigation/tasks.md)

## Thay đổi

- Lọc trong tổ chức trước khi chốt tập thành viên, keyset giảm dần theo mốc mở/ID. Snapshot PostgreSQL giữ ID/chủ/thứ tự, không giữ nội dung riêng hay transaction mở qua nhiều lần HTTP. Chèn cùng timestamp hoặc backdate sau trang đầu không làm lệch tập cũ.
- Mỗi lần đọc kiểm lại quyền operator, chủ, tổ chức, trạng thái sống và bộ lọc. Cursor ràng buộc grant, tài khoản, realm, cỡ trang và bộ lọc; dùng Fernet/HMAC đã có để giữ kín ID nội bộ. Có cursor đọc lại trang để refresh quyền không mở tập mới.
- Tập có hạn 10 phút, tối đa 10.000 ca và 12 tập còn hạn mỗi operator. Tập quá lớn bị từ chối nguyên tử, không trả danh sách bị cắt như đã đầy đủ. Advisory lock giữ giới hạn khi nhiều tiến trình tìm đồng thời. Retry-After phản ánh hạn gần nhất.
- Tập trung bộ chọn tóm tắt SQL/model vào history/summary.py; giữ đúng chín trường. Vai trò chuyên viên hoặc quyền xem chat không mở thêm trường cho bản xuất operator. Giữ P1 và lịch sử chốt độc lập với thay đổi quyền.
- Frontend có Trang trước/Trang sau, mốc đọc/hạn, giữ bộ lọc/trang khi Escape hoặc focus. Làm mới lấy tập mới; lỗi cursor/quyền và đổi chủ không giữ chi tiết cũ. Danh sách người dùng vẫn giới hạn và báo truncated.

## Dữ liệu và mở rộng

Migration m12 thêm investigation_snapshots và investigation_snapshot_items, FK cascade theo snapshot/hồ sơ/chủ, kiểm hạn <=10 phút và UNIQUE thành viên. Dùng lại org_history, không tạo chỉ mục lịch sử trùng. App không UPDATE snapshot, worker không có quyền; purge dọn theo hạn. Không sửa P1, mô hình, consent hoặc bản chốt. Sau nâng từ m11, tổng public dự kiến 72 bảng = 71 bảng ứng dụng + alembic_version.

Giới hạn tập/cỡ trang giữ chi phí mỗi yêu cầu hữu hạn; quá 10.000 phải lọc hẹp. Đây chưa phải đo tải sản xuất hoặc tìm kiếm trên toàn bộ kho không giới hạn. Snapshot dùng chung PostgreSQL để các tiến trình API không phụ thuộc bộ nhớ riêng.

## Đối chiếu nghiệm thu

| Task/ca | Bằng chứng |
|---|---|
| T004 · SC03/OP02/CT05 | test_case_pagination.py: nhiều ca trùng timestamp, chèn trùng mốc/backdate, duyệt đủ tập ban đầu, đọc lại trang, đổi bộ lọc/cỡ trang/operator/tổ chức/grant, cursor bị sửa/hết hạn. |
| T005 · SC04/OP01/CT09 | Bản xuất chín trường với canary tên/tệp/nhãn URL, hai lần chốt, P1 rỗng, hai ca cùng clip; operator đồng thời được giao đọc hội thoại vẫn chỉ xuất tóm tắt. Rút chat đóng quyền xem, không sửa P1; xóa/hết hạn chặn tải lại. |
| T006 · A21/giới hạn DB | Kiểm lọc trước phân trang, xóa/đổi chủ/hết hạn giữa trang, hard-delete cascade, snapshot quá lớn rollback, cap cạnh tranh, sweep và quyền/constraint DB. |
| Frontend | operator-pagination.mjs: 43 ca, ba trang, thêm/xóa/đổi chủ, Escape giữ trang 2, reset bộ lọc, cursor hết hạn, mất vai trò và reload; 360/768/1440 px, không tràn ngang hoặc lộ media/chat. Giữ hồi quy operator.mjs cũ. |
| Hợp đồng | test_case_search_schema.py, artifact API/web của 009; các hợp đồng ENG03 v4.4 giữ nguyên. |

## Kiểm thử và môi trường

Python 3.12, PostgreSQL 15, Node 22; dùng venv và Chromium 1255 đã có, node_modules dùng lại qua junction. Không tải browser/package mới, không cài CA. HTTPS test dùng schema vetra_test cô lập; test controls chỉ có trên app fixture, không nằm trong create_app hoặc OpenAPI sản phẩm. Không chạy DDL test song song.

Giai đoạn đầu: sáu ca backend mới đạt trong 36,71 giây; sau tăng kiểm vai trò kép, ca đó đạt trong 13,54 giây. Hai luồng HTTPS mới/cũ đạt trong 38,54 giây. Sau đó rà cuối bổ sung giữ kín ID cursor, constraint m12 và quyền/giới hạn cạnh tranh; cần dùng kết quả kiểm lại bên dưới để nghiệm thu bản cuối, không cộng các lượt trùng thành số ca độc lập.

Lượt rộng: **184 đạt, 1 lỗi, 2 bỏ qua trong 1.273,18 giây**. Hai bài bỏ qua là profile Vite/API tách cổng cần VETRA_DEV_BROWSER_TEST. Ca mới test_case_cursor_and_export_contract phát hiện tên Summary trùng schema lịch sử trong ENG03: JSON HTTP đúng nhưng OpenAPI tham chiếu sai. Đổi model thành CaseExportSummary, giữ nguyên schema Summary gốc và xuất lại hai artifact; ca hợp đồng này kiểm lại 1/1 đạt trong 2,10 giây. Không sửa hợp đồng baseline để che lỗi.

**Bản cuối: 24/24 đạt, không bỏ qua, trong 264,92 giây.** Gồm bảy ca phân trang/giới hạn/quyền mới, bốn ca điều tra cũ, HTTPS phân trang, HTTPS operator cũ, hai bài Vite/API tách cổng, artifact API/web và toàn bộ tests/contracts. Đã kiểm lại cursor giữ kín ID, CHECK hạn/UNIQUE thành viên, quyền DB, cạnh tranh tạo snapshot và hợp đồng xuất không trùng tên. Bài tách cổng dùng TLS thật với chứng chỉ sẵn có. Tổng 187 ca riêng biệt của lượt rộng đã có kết quả đạt qua các lượt; không phải một lượt cuối 187/187 và không cộng các ca chạy trùng.

Build/typecheck đạt sau chỉnh cuối CSS; npm test đạt HAX/tài khoản/quyền ở 360/768/1440 px; bốn kiểm cấu hình HTTPS, Ruff, Prettier và 42 checksum tham chiếu đạt. Lượt Node cấu hình đầu dùng nhầm Python hệ thống thiếu sqlalchemy; đặt VETRA_TEST_PYTHON về venv có sẵn rồi 4/4 qua, không cài phụ thuộc mới. Build chồng với lúc format từng đọc tệp giữa lần ghi; đã chạy lại tuần tự thành công.

## Local và review

Đã pg_dump trước nâng cho cả vetra/vetra_test, kiểm pg_restore --list đọc được mỗi backup. Dump ở `%LOCALAPPDATA%/VetraDeepfake/backups/backend-006-20261219T183605Z`, ngoài Git; không coi kiểm danh mục dump là diễn tập restore mới. Sau nâng, hai public schema đều **m12/72 bảng/READY**. Thêm 2 bảng ứng dụng so với m11, không chạy restore hoặc sửa P1/consent/bản chốt.

Review tại [frontend 5190](https://localhost:5190/staff/#van-hanh), API https://localhost:8462, chỉ loopback và chứng chỉ sẵn có. API exec89501/PID18784, Vite exec85939; kiểm listener/cmdline hiện tại trước khi dừng, không dựa PID cũ. Bản 5180/8452 cũ vẫn giữ nguyên và không phải preview của 006 US2. Dùng tài khoản operator đã cấp; nếu chưa có, xem CLI cấp quyền trong backend/RUNBOOK.md.

Headless trên bản local này, context riêng và xác minh TLS mặc định: frontend/OpenAPI 200, schema CaseExportSummary đúng, proxy auth/me 401 khi chưa có phiên, không lỗi JavaScript/tràn ngang ở 360/1440 px. Không đăng nhập hoặc thay dữ liệu người dùng khi smoke preview. Đã gửi mở URL trong Codex; công cụ trả queued, không coi đó là bằng chứng tab đã hiển thị. Ảnh/log ở artifacts/backend-006. Nhánh được push theo ủy quyền và nhả bằng detached HEAD để review; chưa merge develop/main.

Lệnh kiểm từ gốc, đặt CHROMIUM_PATH và VETRA_TEST_PYTHON tới công cụ có sẵn:

```powershell
$env:VETRA_BROWSER_TEST = '1'
$env:VETRA_DEV_BROWSER_TEST = '1'
& $py -m pytest backend/tests tests/contracts -q --tb=short
npm --prefix frontend run build
npm --prefix frontend test
npm --prefix frontend run test:local-config
& $py scripts/reference.py
```

Ảnh mẫu và log ở artifacts/backend-006 (ngoài Git). Không triển khai agent/training, suy luận thật, streaming Range hoặc phát hành mô hình. Chờ người dùng review nhánh; không tự merge develop/main.
