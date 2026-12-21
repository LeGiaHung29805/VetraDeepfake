## 21/12/2026 · Bàn giao backend010 và database local m14

[Báo cáo T013](backend-010-backend-handoff.md) đã chốt IN01–07, môi trường, việc chờ và quyết định từng phạm vi theo yêu cầu chỉ hoàn thiện backend. Đã merge/push9592390 vào develop/2c64218, main giữ nguyên;297/297 backend/contracts đạt729,82s,19/19 frontend/build/Ruff/42 checksum qua. UI/41 bước HTTPS dùng bằng chứng review nguồn cùng mã, không ghi là đã chạy lại browser.

Hai public database local đã nâng m13/72→m14/73 sau backup custom/TOC/readback và rehearsal cấu trúc riêng, không sao dữ liệu cá nhân sang test. Mọi cột dữ liệu cũ trên71 bảng nghiệp vụ mỗi DB giữ nguyên; vetra giữ3 hồ sơ/3 P1, vetra_test giữ0/0, recovery READY và ACL snapshot đúng vai trò. Route ready từ503 SCHEMA_UPGRADE_REQUIRED thành401 khi thiếu đăng nhập; không bỏ xác thực. Không thêm tài khoản public, không bật agent/mô hình/research/upload/promote. T013 hoàn thành phần báo cáo; các task kiểm mô hình/truyền media giữ cho giai đoạn sau như bảng trong báo cáo. Tài liệu bàn giao ở nhánh feature riêng chờ review, chưa merge vào develop/main.

---

## 21/12/2026 · Review010 US3 trực tiếp trong Codex

[Biên bản](backend-010-worker-ui-review.md): đã review Fusion M3/M4 đã lưu, B1/B2/NONE, chuyển hồ sơ, ngắt API/worker lúc RUNNING, phục hồi cùng mã, trace retry và số đo bộ nhớ/độ phủ. Sửa hook workspace chỉ dùng item khớp request hiện tại, sửa NONE non-fixture ghi hai kênh không dùng được thay vì thiếu quan sát. Một ca phục hồi generation2/attempt2 có đúng1 P1/1 snapshot/1 COMPLETED; NONE mới kiểm độ phủ. Sáu snapshot cũ không đổi, tổng8 P1/8 snapshot,0 attempt còn lại; public vẫn m13/72. Chỉ TEST_ONLY, chưa có native model; T012/T013/001 T003 giữ mở phần thật. Chi tiết hồi quy/HTTPS và giới hạn đo trong biên bản, không cộng số ca trùng của lượt trước. Chưa merge nhánh sửa vào develop/main.

---

## 21/12/2026 · Backend/010 T010–T012 · US3 dựng

[Biên bản](backend-010-us3.md) · [Thiết kế](../specs/backend/010-inference-integration/us3.md). T010/T011 có mã và TESTED_SYNTHETIC Windows CPU/một worker: lease/heartbeat/ghi nguyên tử/snapshot m14/dọn crash, bộ đối chiếu khóa trước và frontend Fusion đã lưu/008 đúng loại bộ nhớ. T012 có kiểm dựng, T013 có báo cáo tạm, giữ mở phần thật. Không thay agent/training hoặc mở research/upload. Public vẫn m13/72; m14/73 chỉ schema thử.

| Nhóm nghiệm thu | Tình trạng hiện tại |
|---|---|
| IN01–02 | Kiểm gói/pin/cách ly/rút quyền dựng đạt; loader/probe/gói/quyền thật BLOCKED |
| IN03–04 | Math oracle/tolerance/phía ngưỡng/bốn mode và lỗi tài nguyên dựng đạt; native transform/clip tham chiếu thật BLOCKED |
| IN05 | Hai chủ/cùng byte/evidence/snapshot/readback dựng đạt; 002 UNSUPPORTED_PIN,005 NO_MANIFEST với gói mới còn BLOCKED |
| IN06 | Crash process/generation/heartbeat/xóa/rút gói/timeout/OS memory/reaper dựng đạt; native pipeline và thiết bị khác chưa nghiệm thu |
| IN07 | Số đo008 đúng inference-test/n/job committed memory, comparison protocol đạt; đối chứng mô hình, tải và triển khai thật BLOCKED |

Lượt rộng 296/296 backend/contracts đạt 683,08 giây; sau bổ sung đọc đỉnh bộ nhớ cuối, nhóm worker/comparison/signals/giám sát/contracts 50/50 đạt 118,96 giây, không cộng số ca trùng. Frontend 19/19, typecheck/build/Ruff/Prettier/42 checksum qua.32 bước HTTPS qua Vite kiểm6 hồ sơ worker TEST_ONLY, Decimal60 M3/M4, B1/B2/NONE, quyền404 và0 P1 thay đổi;6 snapshot/0 scratch. UI trực quan US3 trong Codex BLOCKED do browser bridge unavailable; open_in_codex queued, không Chrome cá nhân. Số đo6 ca không phải benchmark ML/A20. Chưa đủ dữ liệu để phê duyệt phạm vi mới, chưa nghiệm thu T013/001 T003. Lịch sử US1/US2 bên dưới giữ phạm vi tại thời điểm bàn giao.

---

## 21/12/2026 · Backend/010 T006–T009 · US2 dựng

[Biên bản](backend-010-us2.md): T007/T008 có numeric Fusion/hiệu chuẩn/ánh xạ/bằng chứng/API đọc/frontend, TESTED_SYNTHETIC. T006 chỉ adapter/chuẩn hóa, native transform/loader thật BLOCKED; T009 có IN03–05 dựng nhưng clip/gói thật BLOCKED. Không có reports/fusion-evaluation.md, không nạp hoặc lấy checkpoint đang train làm gói duyệt. 112/112 backend/contracts, frontend16/16/build,25 request HTTPS fixture qua; UI trực quan chưa kiểm do browser unavailable. Không migration/public DML/agent/training; T010–T013 và runtime/private upload chưa mở.

---

## 21/12/2026 · Backend/010 T001–T005, chuẩn bị US1

[Biên bản](backend-010-us1.md) · [Tích hợp](../specs/backend/010-inference-integration/integration.md). Đã audit training/004 T009: chưa có reports/fusion-evaluation.md hoặc gói cuối/quyền/bản duyệt để đối chiếu. Không thay đổi hoặc chạy agent/training. Không xác nhận quyền thật từ byte dựng.

| Phạm vi | Tình trạng |
|---|---|
| T001 audit, T002 cấu hình/kho, T004 pin/hash/môi trường/lease | Đã triển khai; kiểm bằng dữ liệu dựng |
| T003 kiểm schema/hash/quyền ngoài gói, T005 IN01–02 và frontend | Có mã và kiểm TESTED_SYNTHETIC; giữ mở nghiệm thu loader/probe/gói thật |
| T003/T005 trên gói được duyệt | BLOCKED: thiếu báo cáo/quyền/gói, chưa có bộ nạp mô hình thật |
| T006–T013, IN03–07 | NOT_RUN, ngoài yêu cầu lượt này |

m13 không thêm bảng, không đổi P1/bản chốt. Metadata/artifact VERIFIED không mở suy luận hoặc video riêng; runtime_ready/private_media_enabled luôn false. Kết quả kiểm, migration và review giao diện được ghi riêng trong biên bản, không suy nghiệm thu toàn bộ từ fixture.

---

# Nghiệm thu Vetra

## 20/12/2026 · Backend001 · TESTED_UI trong Codex

[Review trực tiếp](backend-001-codex-live-review.md) đã hoàn thành sau khi kết nối browser hoạt động lại: gửi mẫu/hạn lưu/QUEUED/kết quả,429/countdown/giữ lỗi qua30giây,503→retry, Escape busy/idle, ngắt API thật sau commit202 và retry cùng request_id, đóng rồi mở lại vẫn cùng hồ sơ, polling giữ ca/tự phục hồi. Hai lần mất202 không tạo hồ sơ thừa, P1 đúng một bản;08 ABSTAIN và14 hoàn tất. Sửa diễn đạt tiếp nhận chưa rõ và nút Đóng thông báo, backoff proxy500; không đổi backend/DB/agent/training. Frontend8/8/build/typecheck, contracts8/8 trong11,61s, Prettier/42 checksum đạt. Tab live trong Codex, không Chrome cá nhân/CA mới, fixture/schema riêng; chưa merge nhánh fix vào develop/main. T008–T009 inference/kho thật vẫn BLOCKED010/bundle, không suy từ UI mẫu.


## 20/12/2026 · Merge001 vào develop

[Báo cáo merge](merge-backend-001-develop.md): ghép a67a1a2 (gồm27f516a) lên develop529fe4c, không xung đột, mã sản phẩm bằng nguồn. Trên cây merge26/26 backend/contracts đạt63,41s, frontend API4/4/build/typecheck/Ruff/42 checksum đạt. Khởi động lại preview5192/API8464 và dùng đúng schema thử cũ, không migrate public/đổi CA; HTTP ready/429/503/Retry-After/pollABSTAIN và mất body202→retry cùng mã đạt. UI Codex trực tiếp vẫn BLOCKED do getTab trả browser unavailable; không mở Chrome cá nhân. Chỉ cập nhật develop theo yêu cầu, main165d326 giữ nguyên, không thay agent/training. T008–T009 nghiệm thu thật giữ BLOCKED010/bundle/kho media.


## 20/12/2026 · Rà luồng gửi mẫu001 · PARTIAL

[Báo cáo](backend-001-retry-review.md): sửa hai lỗi từ rà mã (focus/timer ngắt gửi/xóa lỗi modal, Escape đóng khi busy), API errors4/4, build/typecheck/Prettier/42 checksum đạt. HTTP Vite5192→API8464 trên schema tạm kiểm429/503/Retry-After/poll/ABSTAIN và mất body202 rồi retry cùng key giữ mã khớp Location. **Review UI trực tiếp BLOCKED**: CUA không có browser, vẫn lỗi sau người dùng đã mở tab và thử lại; không mở Chrome cá nhân, không gọi HTTP là bằng chứng UI. Không thay agent/training/DB/backend/CA, không merge develop/main.


## 20/12/2026 · Backend/001 T008–T009 · PARTIAL_SYNTHETIC

[Báo cáo](backend-001-readiness-load.md) · [Số đo](backend-001-load.json). Đã nối ready với tiếp nhận, probe/giải mã MP4/MOV/WebM tổng hợp và I/O thư mục riêng, cấu hình queue/1–2–4 worker, heartbeat/telemetry và frontend xử lý429/503/Retry-After, giữ intent/hồ sơ khi thử lại/poll. Không thêm migration/bảng; không thay agent/training. Load12 mẫu/cấu hình: cả ba12/12 hoàn tất,0 lỗi/timeout/missing; P95 total19,673/12,043/8,015giây, ngân sách mẫu60giây khai báo trước. Queue cạnh tranh và đóng kết nối DB thật của schema thử kiểm429/503/rollback/phục hồi riêng. Không dùng thời lượng pytest làm P95.

Các lượt6/6 load,20/20 hồi quy,3/3 pool/decoder,14/14 monitoring/kho/contracts đều đạt (có trùng, không cộng). Sau sửa metadata HTTP,1/1 ca rejection4 worker và12/12 monitoring/contracts kiểm lại đạt. API frontend4/4, build/TypeScript, Ruff/định dạng/42 checksum đạt. Kiểm HTTP qua Vite5192→FastAPI8464 có đăng nhập/ready/429/503/retry cùng mã/ABSTAIN; chứng chỉ cũ được kiểm chain/hostname, không cài CA. Review UI trực tiếp BLOCKED vì công cụ không có kết nối browser, không mở Chrome cá nhân. T008–T009 giữ mở nghiệm thu thật: còn010 T005/IN07, bundle được duyệt và kho media theo hồ sơ; workspace probe không thay kho riêng thật, không tuyên bố toàn bộ A20 đạt.


## 20/12/2026 · Merge 006 vào develop

[Biên bản](merge-backend-006-develop.md): merge fix/backend-006-local-search-review1a3da93 lên develop35e4bdd, không xung đột và mã giữ nguyên bản đã review. Kiểm lại8/8 contracts, typecheck/build và42 checksum đạt; chỉ thêm báo cáo/bàn giao, không đổi agent/training, database hoặc dịch vụ. Chỉ cập nhật develop; main165d326 giữ nguyên. Bằng chứng chức năng tiếp tục theo review local006 bên dưới, không tính chạy lại toàn bộ hồi quy trong lượt merge này.

## 20/12/2026 · Review 006 trực tiếp trong Codex

[Báo cáo](backend-006-local-review.md): tương tác trong iab, 43 ca mẫu/ba trang, tìm theo mã/chủ, bộ lọc kết hợp, Escape, hai file JSON tải thật (P1=0,79/revision3 và P1=null), xóa ca đang mở, hết hạn cursor và mất vai trò. Sửa mất danh sách khi chi tiết404, quota12 tập quá chặt và thử lại sai bộ lọc/báo rỗng sai. Giới hạn mới32 tập nhỏ nhưng tổng120.000 thành viên/operator, giữ trần lưu cũ; rollback/quyền/TTL giữ nguyên. Backend/contracts21/21 đạt trong106,92s; cạnh tranh cả số tập và ngân sách2/2 đạt trong8,94s (có ca trùng). Build/typecheck đạt, không dùng Chrome cá nhân hoặc thay agent/training. Preview5191/API8463 là schema thử riêng, không sửa public data hoặc migration. Chờ review nhánh fix/backend-006-local-search-review, chưa merge develop/main.

## 20/12/2026 · Backend/006 T004–T006

[Báo cáo và tái lập](backend-006-pagination.md): snapshot/keyset có hạn, tìm theo mã trong tổ chức, lọc trước phân trang, chèn trùng timestamp/backdate, thu hồi/xóa/đổi chủ và xuất allowlist chín trường dù có vai trò chuyên viên. Nối frontend giữ trang/bộ lọc, hết hạn và quyền. Đối chiếu SC03–04, OP01–02, A21, CT05, CT09 trên dữ liệu tổng hợp. Lượt rộng184 đạt/1 lỗi tham chiếu schema/2 bỏ qua trong1273,18s; đổi tên CaseExportSummary, giữ baseline và kiểm lại24/24 trong264,92s (gồm hai bài tách cổng và toàn bộ contracts). Có187 ca riêng biệt đạt qua các lượt, không phải một lượt cuối187/187. Build/npm test, 4 cấu hình, Ruff/Prettier/42 checksum qua. Hai DB local đã backup ngoài Git rồi nâng m12/72 bảng/READY. Preview5190/API8462 TLS mặc định, không JS error; không thay agent/training hoặc nghiệm thu suy luận/tải sản xuất. Chờ review nhánh feature/backend-006-case-search-export, chưa merge develop/main.

## 20/12/2026 · Merge 009 vào develop

Theo yêu cầu merge 7df9840 lên develop 3a06f67, giữ User/STAFF và Vee mới. [Báo cáo](merge-backend-009-develop.md): xử lý xung đột, bố cục 320×640 và lifecycle StrictMode/refresh khi chốt. Lượt rộng 32 đạt/1 lỗi; hai ca bị ảnh hưởng kiểm lại 2/2 đạt sau sửa trong 268,34 giây, tổng 33 ca riêng biệt. Kiểm năm viewport, sáu mẫu, focus giữa finalize và 23 biên nhận đến VERIFIED. Build/npm test/4 cấu hình HTTPS/Ruff/Prettier/42 checksum qua. Hai DB local phục hồi crash bằng cụm sẵn có, không restore/migrate public. Push develop theo ủy quyền, không merge/push main, không thay training hoặc specs-agent.

## 19/12/2026 · Review local backend/009

Nhánh fix/backend-009-local-retention-review từ f6c5757. [Báo cáo](backend-009-local-review.md): sửa biên nhận cũ bị ẩn, lựa chọn khi làm mới và callback Proactor của Windows dev. Bộ liên quan 14/14 đạt trong 162,21 giây; profile/split HTTPS sau sửa 15/15 đạt trong 104,31 giây, có ca trùng không cộng. Kiểm 23 biên nhận, phân trang 20, ID ngoài trang đầu, đóng/mở/làm mới, HTTP404 sau xóa, polling VERIFIED và hạn backup riêng. Live headless trên 5180/8452, build/npm test, Ruff/Prettier/42 checksum qua. Codex mở đúng URL; E2E dùng phiên headless riêng vì công cụ điều khiển tab Codex không kết nối. Không sửa agent/training hoặc migration; chờ người dùng review, không merge develop/main.

## 19/12/2026 · Backend/009 T021–T024 và frontend hạn lưu/xóa

**TESTED_SYNTHETIC** · [Bằng chứng và cách chạy/review](backend-009-completion.md) · [Thiết kế](../specs/backend/009-backend-foundation/integration.md). Lượt cuối 176 passed, 1 lỗi setup DDL trong 718,85 giây; ca đó cùng ca phục hồi sổ ngoài dump kiểm lại riêng 2/2 đạt trong 10,34 giây. Tổng **177 ca riêng biệt đạt**, gồm **7 luồng HTTPS**, không cộng trùng lượt kiểm lại. CT01–09/HTTP01–03/DB08–09/DB12 đối chiếu trong báo cáo. Probe kiểm payload của **26/26 thao tác gốc**; 25 có thành công, models/promote giữ 503 BLOCKED_OPERATIONS_APPROVAL. Không đánh dấu operations/001 T003 hoặc phát hành model thành công.

Hai database local vetra/vetra_test lên **m11, mỗi bên 70 bảng public (69 ứng dụng + alembic_version)**, có pg_dump trước nâng, backfill 2/0 hồ sơ và P1 không đổi. Diễn tập full schema pg_dump/restore, sổ ký ghi ra tệp độc lập, áp lại xóa/thu hồi/quyền/TOTP, gate/lease và filesystem thật chỉ chạy trên schema UUID thử. Không phục hồi public/live, chưa nghiệm thu S3/production hoặc video cá nhân. Frontend notice trước multipart, kiểm lại policy tại acceptance, hạn tuyệt đối, receipt/retry/BLOCKED/overdue và tải lại được kiểm; build/npm test/Ruff/Prettier/42 checksum qua. Auto-review chặn lệnh preview nền với lý do blocked by policy; báo cáo có lệnh chạy tay bằng chứng chỉ sẵn có, không cài CA. Nhánh feature/backend-009-api-retention-recovery chờ review, không merge develop/main; agent/training không đổi.

## 19/12/2026 · Backend/003 T001–T006 và frontend

**TESTED_SYNTHETIC · 141/141 ca qua trong 509,40 giây**, gồm sáu luồng HTTPS; ba ca bị ảnh hưởng sau chỉnh quyền/ảnh/contract kiểm lại qua trong 38,22 giây, không cộng trùng. T001–T006/SC-01–05, A09–14/UI02–04/DB06/CT06 được kiểm trên nguồn tổng hợp; frontend typecheck/build/npm test 360/768/1440, Ruff/Prettier/42 checksum qua. Hai DB m10, mỗi bên 68 bảng, có dump ngoài Git trước nâng. [Thiết kế](../specs/backend/003-knowledge-release/workflow.md) · [Bằng chứng chi tiết](knowledge-management-workflow.md) · [Bản HTTPS](https://127.0.0.1:8443/#tri-thuc). Cần STAFF/TOTP đúng vai trò, không có tài khoản mặc định. Connector nguồn thật/chỉ mục ngữ nghĩa/cursor/tải lớn chưa nghiệm thu. Nhánh feature/knowledge-management-workflow chờ review, có 101 tệp phụ thuộc chưa commit từ 003/007/008; không sửa agent/training, chưa commit/push/merge.

## 19/12/2026 · Backend/003 US3 T007–T008

**TESTED_SYNTHETIC** · Nhánh feature/003-knowledge-release. [Báo cáo](backend-003.md) · [Tích hợp](../specs/backend/003-knowledge-release/integration.md). 128/128 hồi quy qua trong 371,46 giây; bốn ca bổ sung qua lại 9,76 giây và một ca rollback qua lại 4,46 giây, không cộng trùng. Năm luồng HTTPS, build/typecheck, npm test 360/768/1440, Ruff, Prettier và 42 checksum qua. Hai database m09/63 bảng, dump trước nâng ngoài Git, API mới đã bật.

Bộ thủ công giữ pin R1/R2, P1=0,62, kiểm quyền/hạn, hash, ca dương/âm và hai người soạn–duyệt. Thu hồi K05 chặn thẻ/alias/câu phụ thuộc kể cả sau rollback, giữ FIRST tự khai độc lập. UI kết quả và danh sách vận hành đọc máy chủ, cập nhật sau thu hồi. T001–T006/US1–US2 vẫn hoãn, chỉ fixture. Chưa sửa agent/training, chưa commit/push/merge.

## 19/12/2026 · Backend/008 T001–T008 và frontend giám sát

**TESTED_SYNTHETIC** · Nhánh feature/008-system-monitoring. [Báo cáo](backend-008.md) · [Tích hợp](../specs/backend/008-system-monitoring/integration.md). 110/110 ca hồi quy qua trong 350,32 giây, gồm bốn luồng HTTPS; hai ca sau bổ sung biên cửa sổ/hợp đồng qua lại trong 9,15 giây, không cộng trùng. Build/typecheck, npm test 360/768/1440, Ruff, Prettier và 42 checksum qua. Hai database lên m08/61 bảng, có dump trước nâng, bản HTTPS mới đã bật.

MO01–03: 3 ca/4 chốt/2 timeout/1 ca ảnh hưởng; khử lặp, nguồn thiếu null/partial, tách synthetic, kiểm operator/tổ chức/thu hồi/xóa và trace đã lược. Một worker CPU fixture đo n=6; P95 wait/process/total 363/449/798 ms ở lượt này, RAM đỉnh tiến trình cha 309735424 byte, VRAM CPU_ONLY; không phải SLA hoặc suy luận thật. A20 2/4 worker, mất DB dưới tải, 010 IN07 và operations/001 đầy đủ NOT_RUN. Không sửa agent/training; chưa commit, push hoặc merge.

## 19/12/2026 · Backend/007 T001–T006 và frontend/006 T003

**TESTED_SYNTHETIC** · Nhánh feature/007-human-review từ develop 742ca0d. [Thiết kế/phạm vi](../specs/backend/007-human-review/integration.md) · [Báo cáo và các nhóm kiểm](backend-007.md). Đã kiểm 100 ca riêng biệt: 84 qua ở hồi quy 99 ca, 14 ca SQL qua ở lượt kiểm lại, ca kiểm kê còn lại và một ca schema mới qua trong bộ 4 hợp đồng. Không cộng trùng lượt chạy. Chromium dùng hai phiên, TOTP, tạo/nhận/hủy, thu hồi, outcome/reason, tải lại, bản chốt mới và chặn ý kiến cũ; xem ảnh 360/768/1440 px. Build, npm test, Ruff, Prettier và checksum gốc qua. Hai database đã lên m07, API HTTPS đã khởi động lại.

Chỉ nguồn chat đã xác nhận được mở cho chuyên viên trong bản này. RV05 dùng adapter media dựng để kiểm quyền và trạng thái; chưa nghiệm thu truyền byte EV02/EV04 hoặc video thật. Không tạo nhân viên mặc định, không sửa agent/training. Chưa commit, push hoặc merge.


## 19/12/2026 · Frontend/001 · Vee ghép dịch vụ

**TESTED_SYNTHETIC** · Nhánh 001-vee-integration từ develop 150726a. [Phạm vi](../specs/frontend/001-frontend-experience/integration.md) · [Kết quả và giới hạn](vee-integration.md). Hai bài Chromium HTTPS với PostgreSQL vetra_test qua trong 123,79 giây, gồm sáu mẫu, cùng phiên tài khoản, câu hỏi có ID, chốt và mở sửa, SHA-256, quyền và phản hồi SEGMENT. Lịch sử 13 hồ sơ kiểm qua hai trang 12+1. Kiểm tắt diễn giải, tải bản rút gọn, xóa và đổi chủ, đăng xuất từ tab khác. Khung Vee được xem ở 360/768/1440 px. npm test, build, Ruff, Prettier và diff --check qua.

Không suy ra đã kiểm video thật, toàn bộ 26 thao tác hoặc khảo sát người dùng. Giữ T009–T010 cho nhận tệp thật, T015, T025–T027 cho phần còn lại. Mã agent và training không thay đổi. Đã lưu mã tại 8bd4b05, push nhánh 001-vee-integration tại 1e36535 và merge vào develop tại 0a8fc41 theo yêu cầu người dùng. main giữ nguyên 165d326.

## 18/12/2026 · Backend/006 T001–T003 và frontend/004 T003

**TESTED_SYNTHETIC** · Nhánh `006-case-investigation`. Windows, PostgreSQL 15.14 m06 trong vetra_test, Python 3.12, Chromium HTTPS cục bộ. Dùng [MP4 dựng](../backend/app/analysis/fixtures.json), tài khoản thử có TOTP, hai tổ chức và các vai trò người dùng, vận hành, chuyên viên. [Cách thử](../backend/RUNBOOK.md) · [Hợp đồng](../specs/backend/contracts-v2.md).

| Ca | Kết quả | Bằng chứng |
|---|---|---|
| SC-01, OP01 | PASS | [API](../backend/tests/test_case_investigation.py) lọc trước khi giới hạn, phân biệt hai ca cùng clip. Ca 01 có hai lần chốt ở bản 2 và 4, P1 vẫn 0,79. Đếm một lượt mở và hai lần chốt. Hai sự kiện timeout của một ca chỉ tạo một dòng. |
| SC-02 | PASS | Khác tổ chức nhận 404 khi đọc chi tiết hoặc xuất. Thiếu phiên nhân viên nhận 401. Chuyên viên thiếu quyền vận hành và nhân viên bị rút vai trò nhận 403. Hồ sơ xóa hoặc hết hạn biến mất. Mẫu 08 giữ P1 null. |
| CT09 và phần xuất A21 | PASS trong phạm vi 006 | Đối chiếu chín trường JSON trước và sau khi rút quyền media. Dấu kiểm ở tên người dùng, mã khách gửi và nhãn bằng chứng không xuất hiện. Mã nội bộ của yêu cầu không dùng thay case_ref. Chưa nghiệm thu phần in và toàn bộ nhật ký A21. |
| Frontend/004 SC-01–02 | PASS | [Playwright](../frontend/tests/operator.mjs) đăng nhập vận hành qua 004, chọn người dùng, lọc, xem các tab, nhấn Escape, kiểm tệp tải xuống và kiểm phiên nhân viên mất hiệu lực sau khi chuyển tài khoản. Không có media hay câu trả lời trong màn hình vận hành. Kiểm độ rộng 360, 768 và 1440 px. |
| T004–T006, OP02, CT05, SC-03–04 | NOT_RUN | Hoãn phân trang cố định theo snapshot và kiểm xuất mở rộng. Hiện có giới hạn 20 mục mặc định, tối đa 100, cờ truncated và từ chối cursor. |

Với `VETRA_BROWSER_TEST=1`, `python -m pytest -q backend/tests tests/contracts` qua 88/88 trong 209,79 giây gồm hai bài Chromium HTTPS. Build, npm test, Ruff và Prettier qua. Kiểm tra cục bộ cho thấy bốn đường dẫn đã có schema và yêu cầu phiên STAFF, truy cập ẩn danh nhận 401 private, no-store. Không tạo tài khoản vận hành thật.

## 18/12/2026 · Backend/005 · Bằng chứng tại máy

**TESTED_SYNTHETIC** · Nhánh `005-media-evidence`, PostgreSQL 15.14 trong vetra_test, Python 3.12, Windows, Chromium trên HTTPS loopback. Phiên bản `fixture-content-v2` dùng [sáu SHA-256](../backend/app/analysis/fixtures.json) của MP4 dựng dài 18 giây. [Hướng dẫn thử](../backend/RUNBOOK.md) · [Công việc](../specs/backend/005-media-evidence/tasks.md).

| Ca | Trạng thái | Kỳ vọng và kết quả |
|---|---|---|
| T001, T002 · SC-01, EV03 | PASS | [Kiểm metadata](../backend/tests/test_media_evidence.py) cho thấy mẫu 08 thiếu tiếng, không có đoạn. Probe 5 giây khớp SHA-256, chỉ ánh xạ Grad-CAM ở 2000 ms, giữ quality và các cửa sổ âm thanh 200 ms. Clip thiếu mô tả vùng cắt nên ca dương dùng vùng cắt do test cấp. Thiếu mô tả thì bỏ bản đồ. |
| T002, T003 · SC-02, EV01 phần metadata | PASS | A và B cùng digest, mỗi bên chỉ đọc được hồ sơ của mình. Đổi request trả 404, tráo ID khi gửi phản hồi trả 422, cookie đã đăng xuất trả 401, hồ sơ xóa trả 404. Kiểm liên kết tài sản dẫn xuất ở mức hàm, chưa mở đường đọc ảnh. |
| T004 · SC-03, EV03 | PASS | [Biên nửa mở](../backend/tests/test_evidence_boundaries.py) cho phép cuối bằng thời lượng, chặn đảo mốc, vượt 1 ms, mốc 6000 ms trên clip 5000 ms, sai digest, thiếu lớp đích và sync không hợp lệ. MANUAL không mốc không tua. |
| T003, T007 · A06, SC-05 | PASS | [Chromium](../frontend/tests/server.mjs) ghép cả sáu tệp, chặn tệp khác, chuyển kênh, không hiện bản đồ giả, tua 01/03/10/14 từ giây 6 và 02 từ giây 0. Mẫu 08 không có nút tua. Đối chiếu ID phản hồi SEGMENT, thu hồi quyền, mở lại và đổi chủ qua hai tab. Kiểm khoảng kết thúc bằng API ở 12 và 6 giây. |
| 002 T007 · hồi quy | PASS | Quan sát OTP của hồ sơ v1 còn cảnh báo và giữ 0 câu, không trở thành mục tua v2. Dữ liệu thiếu liên kết trả NO_SEGMENT. |
| T005–T006 · SC-04, EV01 phần byte, EV02, EV04 | NOT_RUN | Chờ quyết định lưu media. Chưa cấp Range, xem từ xa hay hủy luồng. |
| T008 · SC-06 | BLOCKED | Chờ 010 T008 và phép đo được duyệt. Không có kết quả đo chất lượng mô hình từ đợt này. |

Với `VETRA_BROWSER_TEST=1`, lệnh `python -m pytest -q backend/tests tests/contracts` đạt 83/83 trong 185,84 giây, gồm cả Chromium HTTPS. Build TypeScript và Vite, `npm --prefix frontend test` ở 360/768/1440 px và Ruff đều qua. Đã kiểm OpenAPI có schema Manifest và bảo vệ Bearer, trang thử HTTPS trả đúng bản JavaScript. Lần chạy riêng hai tiến trình pytest từng xung đột khi thiết lập schema, kết quả trên là một lần chạy đầy đủ sau khi tách khỏi tiến trình khác.

## 18/12/2026 · Backend/002 T007 · Ngoại lệ OTP

**TESTED_SYNTHETIC** · Nhánh `002-otp-exception`. Với `VETRA_BROWSER_TEST=1`, `python -m pytest -q backend/tests tests/contracts` qua 64/64 ca trong 189,34 giây. `npm run build`, `npm test` và Ruff đều qua. [SC-06](../specs/backend/002-verification-policy/spec.md) · [CT03](../specs/backend/009-backend-foundation/quickstart.md) · [Cách thử](../backend/RUNBOOK.md).

- [Dịch vụ và PostgreSQL](../backend/tests/test_verification_history.py) · Mẫu 03 trả AUTH trực tiếp trong Assessment trước khi có phiên. GET không tạo phiên hoặc quyết định. Start mặc định, đọc lại, tự khai AUTH=NO, chốt, mở sửa và rút xác nhận đều giữ PAUSE, P1 0,08, không có câu chờ và không có dòng cấp câu. Xung đột giữ cả AUTH và CONFLICT.
- Quan sát OCR trực tiếp bổ sung sau khi đã hỏi một câu làm đóng câu đang chờ khi tiếp tục phiên. Số đã hỏi vẫn là 1. Không phát lại câu cũ, không tạo trùng revision. Trên mẫu 03 với lời phủ định, trích dẫn hoặc chưa chắc, câu PRESS vẫn xuất hiện. Tự khai AUTH=YES và PAY kèm PRESS có thể dẫn tới PAUSE nhưng không áp dụng ngoại lệ.
- [Chromium trên HTTPS](../frontend/tests/server.mjs) · Màn hình 360 × 800 hiển thị cảnh báo trước start. Kiểm riêng ba polarity khác bằng thay thế phản hồi GET trong trình duyệt. Sau khi gỡ thay thế, xác nhận start không gửi MANUAL_ONLY. API và giao diện không có câu chủ động sau tải lại, xác nhận trái quan sát và mở sửa.
- Chỉ kiểm dữ liệu dựng. T008, căn cứ thật và chuẩn hóa thời gian đoạn theo 005 còn tách riêng. Không thay đổi P1, agent hay training.

## 18/12/2026 · Backend/002 và giao diện xác minh

**TESTED_SYNTHETIC** · Nhánh `002-verification-policy`. `VETRA_BROWSER_TEST=1` và `python -m pytest -q backend/tests tests/contracts` qua 58/58 ca trong 128,27 giây. Ruff, npm run build và npm test đều qua. Đã kiểm máy chủ HTTPS sau khi cập nhật frontend. [Hợp đồng](../specs/backend/002-verification-policy/integration.md) · [Cách chạy](../backend/RUNBOOK.md) · [Kiểm thử dịch vụ](../backend/tests/test_verification_history.py) · [Kiểm thử API](../tests/contracts/test_analysis_api.py) · [Kiểm thử Chromium](../frontend/tests/server.mjs).

| Mục | Bằng chứng |
|---|---|
| T001 · SC-01 · A04–05, A17 | Mẫu 02 có P1 0,96, công bố nguồn và NO_MATCH. Mẫu 03 có P1 0,08, yêu cầu OTP trực tiếp và PAUSE. Xác nhận trái quan sát vẫn giữ PAUSE và cờ CONFLICT. Kiểm cụm phủ định, trích dẫn, mơ hồ, nguồn ASR/OCR/MANUAL, từ chối trường ghi đè action. |
| T002 · SC-02 · A07, A18, DB03, DB05 | Mẫu 01 chuyển VERIFY → PAUSE → VERIFY, kết thúc version 6, revision 4, chốt bản 2 và 4. P1 0,79 và ghim ban đầu giữ nguyên. Hai lệnh cùng version chỉ một ghi thành công. Cùng event đổi khóa trả lại kết quả cũ, đổi nội dung trả 409. |
| T003 · SC-03 · CT02 | Trên HTTPS, Chromium khôi phục câu thứ hai và đề xuất chưa xác nhận sau tải lại, mở sửa, rút dữ kiện, xem hai lần chốt, gửi phản hồi có biên nhận và rút góp mã. Kiểm 360 × 800 và cửa sổ mặc định 1280 × 720. Đăng xuất ở tab thứ nhất xóa dữ liệu ở tab thứ hai và đổi chủ không cần bấm tải lại. SEGMENT thiếu ID hoặc dùng ID hồ sơ khác trả 422. |
| T004 · SC-04 · A08, DB04, CT03 | Ca 10 rút DUBBED, loại REPOST và DISCLOSE phụ thuộc, giữ APP độc lập. Đổi thành UNKNOWN không xác nhận lồng tiếng. Rút khi còn đề xuất con cũng đóng đề xuất và câu phụ thuộc. Tải lại không tăng bộ đếm. Bỏ qua, dừng và bắt đầu thủ công cho trạng thái riêng. |
| T005 · SC-05 · CT04, CT06–07 | Tối đa một đóng góp sau chốt. Mở sửa hoặc rút quyền đưa về 0. Gửi lại chốt cũ không tái cấp. Sai phiên bản quyền trả 409 và rollback. Client cũ thiếu cả hai header chỉ chốt. Lịch sử phân trang giữ bản cha và kiểm chữ ký cursor. |
| T006 · hợp đồng | Đối chiếu Session, Assessment, Receipt, Page, Error với ENG03 v4.4 và context với schema 009. Có 23 đường dẫn OpenAPI trên máy chủ cục bộ. Thử ngoài quyền, xóa hồ sơ và hết hạn phiên. |

**Giới hạn** · Dùng dữ liệu minh họa của sáu MP4. Không chạy nhận dạng, trích bằng chứng thật, tự chọn câu bằng agent hoặc gọi mô hình sinh. Số gọi diễn giải mạng bằng 0. Chưa kiểm timeout nhà cung cấp tương lai hay quy trình phát hành tri thức 003. Chưa merge vào main.

## 18/12/2026 · Backend/001, backend/004 T003 và frontend/005 T003

**TESTED_SYNTHETIC** · Nhánh `001-analysis-api`. [Cách chạy](../backend/RUNBOOK.md). PostgreSQL 15.14, migration m06. Bộ pytest với VETRA_BROWSER_TEST=1 qua 45 ca trong 76,80 giây. Ruff, uv lock --check, npm run build và npm test qua. Schema thử riêng cho từng ca. Bản chạy 8443 trả 200 cho trang chính, MP4 mẫu và OpenAPI với 14 đường dẫn. GET ready thiếu bearer trả 401.

| Ca | Kết quả và nguồn kiểm |
|---|---|
| SC-01, SC-02, SC-05 · A01–A03 | [Vòng đời](../backend/tests/test_analysis_lifecycle.py) kiểm thiếu gói, thiếu decoder, MIME khai sai, tệp ngoài danh sách, sai container và multipart. FFmpeg dựng MP4 dài 30 giây, thêm hộp free để đủ 31.457.280 byte, cho phép riêng trong test và nhận 202. Thêm một byte trả 413. Kiểm metadata 30.001 ms và diện tích vượt 9.437.184 trả 422. Hàng đợi 16 việc trả 429 và Retry-After cho khóa mới. Khóa cũ giữ mã, thay ý định trả 409. |
| SC-03, SC-06 · A19–A20, DB01–02, DB08, DB11 | [Giao dịch](../backend/tests/test_foundation.py) và [vòng đời](../backend/tests/test_analysis_lifecycle.py) kiểm hai chủ cùng tệp, retry, lease, worker trả muộn, xóa và đọc khi thiếu tệp. Kết quả mô phỏng COMPLETED/OK hoặc COMPLETED/ABSTAIN. Lỗi xử lý FAILED. Xóa trả biên nhận có thể lấy lại theo đúng chủ và khóa. [Kiểm lưu giữ](../backend/tests/test_retention.py). |
| SC-04 | [Hợp đồng HTTP](../tests/contracts/test_analysis_api.py) kiểm sáu thao tác bằng bearer, đối chiếu Health, Accepted, Assessment, Page, Receipt, Error với ENG03 v4.4. [Kiểm kê](../tests/contracts/test_backend_compatibility.py) so phương thức và schema công bố. Không sửa hợp đồng gốc. |
| T003 của 004 và frontend/005 | [Phiên và quyền](../backend/tests/test_identity_consent.py) và [Chromium](../frontend/tests/server.mjs) trên [HTTPS tạm](../backend/tests/test_browser.py). Đăng ký, gửi mẫu, cấp, tải lại, rút, xung đột phiên bản, video hết hạn, xóa, đổi chủ, kiểm tab thứ hai và đăng nhập lại. Không lộ quyền của chủ cũ. |

**Còn mở** · Backend/001 T003 chưa nối engine thật. Dùng sáu MP4 tổng hợp có SHA-256 cố định. Điểm theo kịch bản, không dùng để kết luận video thật giả. Không nhận video riêng. Chưa nghiệm thu model thật, phát lại byte Range của backend/005 hoặc chính sách giữ clip thật. Trường include_explanation được xét khi so ý định, chưa sinh diễn giải.

## Frontend/001 · 17/12/2026

**18/12/2026 · backend/009 và 004 · TESTED_SYNTHETIC** · [Biên bản riêng](backend-009-004.md). 36 kiểm thử qua. Chưa tích hợp frontend/005, upload và Range.

**18/12/2026 · Bước 3 và 4 · TESTED_UI** · Build và npm test qua. Đã kiểm giữ vị trí video và nút thao tác khi đổi tùy chọn, mở bản rút gọn, rút mã chủ đề, cấp quyền và quay lại sửa. Kiểm Chromium ở 320 × 640, 375 × 667, 360 × 800, 768 × 850, 1024 × 600, 1280 × 720, 1366 × 768 và 1440 × 900. Ảnh artifacts/ui-check/vee-three1366.png và vee-four1366.png.

**18/12/2026 · Vee và lựa chọn · TESTED_UI** · Build và npm test qua. Đo tâm Vee, vị trí video, câu hỏi, ô nhập và nút xác nhận qua các lựa chọn ở 320 × 640, 375 × 667, 360 × 800, 768 × 850, 1024 × 600, 1280 × 720, 1366 × 768 và 1440 × 900. Ảnh artifacts/ui-check/vee-screen1366.png và vee-confirm1366.png.

**18/12/2026 · Bước 2 · TESTED_UI** · Build và npm test qua. Kiểm thêm trên Chromium từ 320 × 640 đến 1440 × 900, gồm 1280 × 720 và 1366 × 768, qua ba lượt hỏi và phát video từ mốc 00:06. Ảnh tại artifacts/ui-check/vee-screen1366.png và vee-screen375.png. Chưa kiểm bàn phím ảo trên máy thật.

**Giải thích trong chat · TESTED_UI** · Build và npm test qua. Kiểm lý do theo câu hỏi và thứ tự video, chat, quyền riêng tư. Ảnh sau khi chọn Chưa rõ ở artifacts/ui-check/vee-pair1440.png và vee-explain.png.

**Chat bước 2 · TESTED_UI** · Build và npm test qua. Đã kiểm riêng Shift + Enter, Enter và câu tiếp theo trên mẫu Nhờ chuyển tiền, ảnh ở artifacts/ui-check/vee-chat{360,881,1440}.png.

**Bước 2 · TESTED_UI** · Build và npm test qua. Đã kiểm riêng vị trí câu hỏi, thứ tự các khối và căn hai cột trên Chromium ở 360, 768, 881, 1024 và 1440 px. Thử bốn tab bằng chứng trên hồ sơ mẫu Nhờ chuyển tiền.

**Vee tròn · TESTED_UI** · Build và npm test qua. Chromium 360/768/1440 px chạy 18 tình huống, kiểm vị trí hai mắt ở chế độ giảm chuyển động. Kiểm hoạt họa lặp, tạm dừng và tiếp tục khi nhập, suy nghĩ và kết quả. Đã xem ảnh 360 và 1440 px.

**Vee · TESTED_UI** · npm run build và npm test qua, Chromium 360, 768, 1440 px. Kiểm 18 tình huống mẫu, hoạt họa suy nghĩ, kết quả và giảm chuyển động. Ảnh minh họa là các tư thế trên bảng concept được cung cấp, không thay đổi luật đánh giá.

**Frontend 002–006 · TESTED_UI / TESTED_SYNTHETIC** · npm run build và npm test qua trên Chromium 360, 768, 1440 px. Kiểm 18 kịch bản HAX hiện có, đăng nhập, phân tách chủ, ca 08 thiếu tiếng, nghe đoạn 01, báo sai theo đoạn, cấm operator mở video, xuất theo danh sách cho phép, training không cấp quyền xem, nhận ca rồi chuyển media sang chat, đóng ca và chốt lại, rút quyền cuối. Kiểm riêng video 01 phát 6–12 s và 02 phát 0–6 s trên Vite 5173. Không ghi nhận yêu cầu ngoài qua bộ kiểm thử. [Đặc tả backend](../specs/backend/contracts-v2.md) và [19 ca hợp đồng](../specs/backend/contract-tests.md) chưa triển khai hay nghiệm thu máy chủ. Quyền thử chỉ kiểm giao diện và dữ liệu trong bộ nhớ.


**17/12/2026 · TESTED_UI / TESTED_SYNTHETIC** · [Tài khoản và giám sát](../specs/frontend/001-frontend-experience/accounts-monitoring.md). npm run build và npm test qua. Trên Chromium ở 360, 768, 1440 px, thử trùng tên, sai mật khẩu, tài khoản người dùng bị từ chối tại cổng Admin, chặn URL hồ sơ sau đổi người, đăng nhập lại, lọc và mở ca theo người, kiểm không lộ lời nhập, chia sẻ chủ đề, xóa đúng chủ, diễn tập mất giám sát và dừng bộ xử lý. Tại 360 px thử thêm hủy, lỗi và chạy lại video mẫu. Không có yêu cầu gửi dữ liệu ra ngoài theo bộ kiểm thử. Chưa nghiệm thu backend, quyền thật, xử lý tệp cá nhân hoặc độ trễ thực.

**17/12/2026 · Tổng quan, đối chiếu và Mầm · TESTED_UI / TESTED_SYNTHETIC** · [Đặc tả](../specs/frontend/001-frontend-experience/admin-evidence.md). npm run build và npm test qua. Trên 360/768/1440, kiểm giữ vai trò khi vào Phát hành, nhảy tới đoạn trích, Bỏ qua bằng Enter, mặc định hai lựa chọn tắt, bản tải không có câu gõ, chọn Răng 3,5 giây và tua bàn phím đến 3,55 giây. Kiểm tra thêm lọc trace và lịch sử M0/M1B. Không có yêu cầu ra ngoài theo bộ chặn trong bài thử. SC02 chưa thể nghiệm thu, SC03 chưa khảo sát 4/5 người, SC05 thiếu quyền thật và SC06 chưa thử đầy đủ với công nghệ hỗ trợ.

**17/12/2026 · TESTED_UI / TESTED_SYNTHETIC** · [Phân tích tám vùng mặt và bảy mục quản trị](../specs/frontend/001-frontend-experience/admin-evidence.md). npm run build và npm test qua. Chromium kiểm 18 tình huống ở 360, 768 và 1440 px. Kiểm bổ sung ca 14 K05, thu hồi qua quay lui, ca 10 K02, hết thời gian, tám nút vùng, nhập train/Fusion/paired và từ chối JSON rỗng. Không ghi nhận yêu cầu ra ngoài trong bài thử.

Khung số 4 ở 2 fps, crop (96,73) cạnh 386 trên ảnh đệm 560, đổi về 256 với OpenCV 4 INTER_LINEAR. Ghép 60% ảnh và 40% INFERNO từ intensity.png khớp gradcam.png, sai khác lớn nhất 0. Má phải ảnh 220/255 ở lớp REAL. Không có bằng chứng để kết luận từng vùng bị sửa.

**17/12/2026 · Mầm · TESTED_UI / TESTED_SYNTHETIC** · [Bốn giai đoạn](../specs/frontend/001-frontend-experience/context-chat.md). npm run build và npm test qua trên Windows, Chromium 1255. Kiểm trước chốt không lộ mức, câu mơ hồ, xác nhận câu gõ, dừng, thu hồi, tối đa 3 câu và các mức sau chốt. Kiểm ponder → nod + announce, tắt chuyển động, tua và phát lại. ffprobe xác nhận 6 video H.264, 960×540, 18 giây, không âm thanh. Tài sản frontend/public/samples dựng bằng đồ họa vector từ lời thoại Workbench, không dùng clip nghiên cứu. Chưa kiểm định mức rủi ro thực tế.

**Cập nhật tách User và Admin** · [18 ca HAX](hax.md) trên 3 viewport qua Playwright. Bộ nhập JSON, phát video ghép và xuất báo cáo kỹ thuật nay ở #admin trên dev. Bản build người dùng không chứa màn hình quản trị. Kết quả SC01 bên dưới vẫn áp dụng cho trang kỹ thuật. Người dùng có 6 tình huống, video riêng chỉ xem trước. Chưa xác nhận quyền thật.

Bản phát triển 001-frontend-experience trên nền 165d326. Codex chạy Chromium 1255 (thư mục bản cài Playwright) trên Windows, vai người xem, không kết nối dịch vụ. [Kịch bản](../frontend/tests/frontend.mjs) chạy từ frontend bằng `npm test` với CHROMIUM_PATH. `npm run build` đã qua TypeScript và Vite.

| Phạm vi | Mong đợi và quan sát | Trạng thái |
|---|---|---|
| T001–T004 · SC06 một phần | Trang chủ và ca 01 không tràn ngang ở 360, 768 và 1440 px khi giảm chuyển động. Đổi màn, mở hướng dẫn, Escape đóng, Enter mở lại mẫu sau khi lọc. | TESTED_UI |
| T006–T008 · SC01 | clip.json hiển thị 5 giây, chưa hiệu chuẩn. Mở lại được. Báo lỗi khi JSON sai, P1 = 1,1 hoặc vượt 16 MiB. Video sửa một byte bị chặn. Không ghi nhận yêu cầu gửi tệp. | TESTED_UI |
| T012–T014 · SC03 cục bộ | probe.mp4 ghép thành công, currentTime bằng 0,5 và 2 giây khi chọn mốc tương ứng. Giải mã được ảnh Grad-CAM. Dải P1 đúng tại 0, 0,35, 0,65, 0,85 và 1. | TESTED_UI |
| SC03–04 mẫu | Ca 01 xác nhận và rút thúc ép đổi hướng dẫn, giữ 0,79. Ca 03 điểm 0,08 vẫn tạm dừng. Lọc tài khoản còn 2 ca. Xóa hồ sơ trở lại lịch sử. | TESTED_SYNTHETIC |
| Phần còn lại | Chưa đo trên người dùng, chưa rà đủ HAX và trình đọc màn hình. Chưa nghiệm thu backend, phân quyền, xác minh trực tuyến và vận hành. | NOT_RUN_REAL |

SHA-256 trong tests/fixtures/example

- clip.json · 97a38c8449cc35c7885728e62a1a3504a626233801638f7dc481b2971c31fa2a
- probe.mp4 · 0c6148cc39b9612cff44e0c878132a4b051fcfcc8425ebca94ac7e706b7f397c

Các ca mô phỏng dùng dữ liệu từ Workbench. Không dùng kết quả trên để đánh giá chất lượng mô hình.
# 21/12/2026 · Review UI backend/010 US2

Đã review trực tiếp trong Codex: B1/B2/B3/NONE, số đo chưa lưu, chất lượng 0%, nguồn minh họa/TEST_ONLY, lỗi đọc và thử lại, khác chủ bị chặn. Sửa lối mở Tùy chọn hồ sơ khi chưa có phiên và thông báo UNSUPPORTED_PIN. 13 backend/contracts và 16 frontend đạt; 8 P1 không thay đổi. [Biên bản](backend-010-signal-ui-review.md). Không nghiệm thu native model/T006/T009 thật hoặc phần worker T010.

---

#
