# Backend/008 · Giám sát và frontend vận hành

19/12/2026 · Nhánh `feature/008-system-monitoring`, HEAD/develop `742ca0d`. Worktree `C:/Users/Acer/.codex/worktrees/008-system-monitoring/VetraDeepfake`. [Thiết kế](../specs/backend/008-system-monitoring/integration.md) · [OpenAPI](../specs/backend/008-system-monitoring/contracts/monitoring.openapi.json).

## Kết quả và phạm vi review

**TESTED_SYNTHETIC · 110/110 ca hồi quy qua trong 350,32 giây**, gồm bốn luồng Chromium HTTPS: Vee, điều tra, chuyên viên và giám sát. Kiểm thêm hai ca biên cửa sổ/quyền ghi và hợp đồng sau xuất: 2/2 qua trong 9,15 giây; không cộng thành 112 ca riêng. Frontend typecheck/build, npm test tại 360/768/1440 px, Ruff, Prettier, git diff --check và 42 checksum gốc đều qua.

Database vetra và vetra_test đã lên m08, mỗi bên 61 bảng public; có ba bảng mới monitoring_events, monitoring_channels, service_heartbeats và hai cột mốc claim của job_leases. Bản dump trước nâng nằm ngoài Git trong `%LOCALAPPDATA%/VetraDeepfake/postgres/backups/`, đã kiểm đọc mục lục bằng pg_restore. API đã khởi động lại từ worktree 008; TLS kiểm bằng chứng chỉ cục bộ, HTML/asset mới/OpenAPI 200, hai đường giám sát ẩn danh 401. [Mở vận hành](https://127.0.0.1:8443/#van-hanh) → **Sức khỏe dịch vụ**, cần operator/TOTP đã cấp riêng.

Nhánh 008 mang snapshot 46 tệp phụ thuộc 007 chưa commit. Worktree 007 giữ nguyên; manifest hash và bản sao đối chiếu nằm cục bộ tại artifacts/backend-008-dependency.json và artifacts/dependency-007/. Diff so với develop gồm cả phụ thuộc 007; phải review cùng hoặc tách commit phụ thuộc khi được yêu cầu. Không tự commit, push hoặc merge. main vẫn `165d326`, develop vẫn `742ca0d`. Agent và training không đổi.

| Ca | Bằng chứng |
|---|---|
| MO01, SC-01 | [API](../backend/tests/test_system_monitoring.py) và Chromium: 3 ca, 4 bản chốt, 2 timeout cùng ca, 1 ca ảnh hưởng. Phát lại một event tăng deliveries, không tăng lỗi hoặc mẫu. Finalization tổng hợp SQL riêng, tách completed từ trạng thái và completion_events. |
| MO02, SC-03 | [Bộ tính](../backend/tests/test_monitoring_denominators.py): 100/200/600/null cho n=3, P95=600; null/NaN/inf/số âm/bool không biến thành 0; thời gian 0 hợp lệ vẫn giữ. Độ phủ chỉ dùng bản ghi quan sát. |
| MO03, SC-03 | Heartbeat cũ giữ as_of UTC và partial; mất bảng telemetry vẫn đọc được số ca, attempts/độ trễ null. Lọc thiết bị khi mất nguồn gắn ca trả null; vượt cap báo truncated, không công bố tổng hoặc phân vị một phần. |
| SC-02, CT08 | Hai operator ở hai tổ chức; USER và vai trò khác bị chặn. Thu hồi role có hiệu lực ở lần đọc kế tiếp. Xóa ca đóng trace. Chỉ trả trường trong danh sách, không phản chiếu tên, hash nguồn, transcript, object_ref hoặc dữ kiện. |
| SC-04 | Tệp bị từ chối trước cấp mã có trace_id riêng, case_ref/pins=null. Gửi lặp tệp không tăng số ca; tách attempts, duplicate command, retry và redelivery. Ca synthetic không vào cửa sổ thật. |
| Cửa sổ và quyền DB | Đầu [from,before) tính cả, cuối loại trừ. App không được UPDATE total_ms hoặc DELETE event. DDL giới hạn org/trace/synthetic/model/TTL theo hồ sơ. Kiểm migration, dump/restore và quyền nền qua trong hồi quy. |
| Hợp đồng | [Kiểm schema](../tests/contracts/test_monitoring_schema.py) giữ toàn bộ component v4.4; thêm Ops* qua media type, 406, Vary, bearer STAFF và cookie gateway. OpenAPI riêng có 4 đường gồm 2 alias /web. |
| Frontend | [Chromium](../frontend/tests/monitoring.mjs): bộ đếm, nguồn/CPU/worker/gói, trace, hai bản chốt, không lộ marker riêng; đổi sang phiên USER đóng dữ liệu và trace. Đã xem ảnh overview/trace tại 360/768/1440 px. |

## Một worker CPU

Sáu MP4 allowlist được gửi HTTP rồi xử lý tuần tự bằng một fixture worker, có giải mã ffmpeg. Pipeline `fixture`; manifest bundle `df0b136d9bcdd562e9dc1f58bc7b7ca1ae8ba466709ff0d8c5db5fc2b14309f8`; manifest fixture `5d7d386df5b7648a4dc2e92812071032780623881d952ab67695331e255d2ad1`. Không tải model hoặc chạy training. Số quan sát ở lần hồi quy này:

| Giai đoạn | n | P50 ms | P95 ms | Thiếu |
|---|---|---|---|---|
| Nhận → claim đầu | 6 | 229 | 363 | 0 |
| Claim cuối → hoàn tất | 6 | 431 | 449 | 0 |
| Nhận → hoàn tất | 6 | 660 | 798 | 0 |

Hoàn tất 6/6; ERROR=0, TIMEOUT=0. RAM đỉnh tiến trình cha 309,735,424 byte (295.39 MiB), gồm lịch sử của tiến trình kiểm thử; chưa đo RSS ffmpeg con hoặc RAM riêng từng ca. VRAM=null/CPU_ONLY. Hình và tiếng usable=5/observed=5, còn 1 ca ABSTAIN/NONE chưa quan sát kênh riêng; sync chưa quan sát. Báo cáo partial cho thiếu kênh này, không suy độ phủ toàn tập là 100%. Ngân sách tải chưa công bố: NOT_DECLARED; các số trên chỉ mô tả lượt đo, không phải SLA.

| Phạm vi | Trạng thái |
|---|---|
| A20 / 1 worker CPU fixture | MEASURED_SYNTHETIC |
| A20 / 2 và 4 worker, mất DB dưới tải | NOT_RUN; giữ 001 T009 mở |
| GPU / VRAM / 010 IN07 | NOT_RUN; chờ nguồn suy luận thật đã duyệt |
| Promote/rollback và operations/001 đầy đủ | NOT_RUN; chưa tự đổi gói hoặc KB |

## Tái lập và hiện vật

Theo [runbook](../backend/RUNBOOK.md), đặt VETRA_BROWSER_TEST=1 và CHROMIUM_PATH tới Chromium cục bộ, chạy `python -m pytest -v backend/tests tests/contracts -x --tb=short`. Chạy npm test và npm run build trong frontend. Không chạy nhiều Alembic/test-schema migration đồng thời trên cùng test DB.

Hiện vật cục bộ bị Git bỏ qua: artifacts/008-regression.txt, 008-recheck.txt, 008-frontend-test.txt, 008-build.txt, 008-one-worker.json, 008-database.json, 008-preview.json; ảnh artifacts/review-008/overview-{360,768,1440}.png và trace tương ứng. Danh tính/TOTP kiểm thử ở schema tạm đã dọn. Không tạo nhân viên mặc định trong database phát triển.

Trong lượt đầu, kiểm hồi quy gặp TOTP đổi cửa sổ lúc đăng nhập helper cũ. Đã cố định cùng thời điểm cho tạo và kiểm OTP trong helper kiểm thử; xác thực sản phẩm giữ nguyên. npm test ban đầu có cảnh báo font do node_modules nối sang worktree phụ thuộc; harness nay cho phép đúng thư mục frontend và realpath node_modules, lượt sau không còn cảnh báo. Không thay gói hoặc lockfile.
