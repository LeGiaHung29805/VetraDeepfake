# Backend/009 T021–T024 · Bản bàn giao

**Sau review local** · [Bản sửa và dịch vụ đang chạy](backend-009-local-review.md): xem lại/phân trang biên nhận, giữ lựa chọn và vòng lặp dev Windows. Frontend 5180/API 8452 đã chạy; trạng thái preview bị chặn trong báo cáo gốc bên dưới là lịch sử.

Nhánh `feature/backend-009-api-retention-recovery`, nền local HTTPS `44a368c`. **TESTED_SYNTHETIC · T021–T024 hoàn tất trong phạm vi dưới đây**, chờ người dùng review. Không sửa agent/training hoặc mở suy luận/upload cá nhân. [Thiết kế và cách hoạt động](../specs/backend/009-backend-foundation/integration.md).

## Kết quả và phạm vi

| Task | Thay đổi | Bằng chứng |
|---|---|---|
| T021 | Response models, lỗi chuẩn hóa, context/commands/revisions, OpenAPI API/web riêng | test_foundation_http.py, test_backend_compatibility.py, hiện vật contracts/*.openapi.json |
| T022 | Notice trước multipart, snapshot hạn, receipt sau xóa và phân trang theo chủ, frontend xác nhận/poll/khôi phục | test_retention_http.py, test_retention_extensions.py, server.mjs |
| T023 | m11, backfill tiếp tục được, gate, sổ độc lập có chữ ký/instance, áp lại thu hồi và dọn filesystem | test_recovery.py, test_recovery_edges.py, test_migrations.py, fixture pg_dump/restore toàn schema |
| T024 | Đối soát CT01–09 và đo payload HTTP của 26 thao tác gốc | contract_probe.py, báo cáo artifacts/backend-009/contract-coverage.json và các bộ contract/browser |

Lượt hồi quy cuối: **176 passed, 1 setup error trong 718,85 giây**, không có assertion failure, gồm **7 luồng HTTPS**. Lỗi thiết lập test_admission là PostgreSQL `tuple concurrently updated` khi hai lượt DDL giao nhau ở m01 (có thao tác quyền trên public), dù dữ liệu thử dùng schema UUID riêng. Đã dừng việc chạy DDL đồng thời và kiểm lại test_admission cùng ca pg_dump/restore dùng sổ ghi ra tệp độc lập: **2 passed trong 10,34 giây**. Tổng cộng **177 ca riêng biệt đã đạt qua các lượt**, không cộng trùng ca phục hồi. Hiện vật local: final-tests.xml/log, recheck.xml/log trong artifacts/backend-009; exitstatus=1 của bản contract-coverage ghi đúng lỗi setup của lượt đầy đủ, không bị sửa thành xanh.

Payload HTTP đã đối chiếu schema cho **26/26 thao tác**: 25 có nhánh thành công, models/promote chỉ có nhánh đóng. Frontend typecheck/build, npm test ở 360/768/1440 (HAX và tài khoản/quyền), Ruff, Prettier, diff --check và **42 checksum gốc** qua. Không cài package, browser hoặc CA. Test-only OTP helper đợi qua sát biên chu kỳ; không nới kiểm TOTP của backend.

## Database local và preview

PostgreSQL 15.14 trên loopback 127.0.0.1:55439. Đã dump public của vetra và vetra_test, kiểm mục lục bằng pg_restore rồi nâng **m10→m11**. Mỗi database hiện có **70 bảng public: 69 bảng ứng dụng + alembic_version**, không cộng đôi hai database thành bảng nghiệp vụ mới. Hai bảng thêm là retention_policy_heads và recovery_state. Backfill lần lượt 2/0 hồ sơ; đối chiếu toàn bộ hàng P1 trước/sau không đổi. Backup ở `%LOCALAPPDATA%/VetraDeepfake/postgres/backups/foundation-m11-<UTC>/`, kết quả an toàn ở artifacts/backend-009/local-migration.json. Không đưa dump hoặc credential vào Git.

Bộ duyệt tự động từ chối lệnh khởi động nền API/Vite bằng Start-Process, lý do duy nhất trả về là `blocked by policy`. Chưa có preview thường trực mới ở 5175/8447; các dịch vụ 5173/8445 và 5174/8446 hiện hữu thuộc worktree khác. Không dùng chúng làm bằng chứng chạy mã nhánh này. Bảy luồng browser ở trên đã chạy bản mới qua cổng ngẫu nhiên và schema thử, gồm split Vite/API với TLS được xác minh bằng chứng chỉ sẵn có.

Để mở bản mới từ worktree nhánh này, chạy hai terminal (không cài CA):

```powershell
# Terminal 1, từ gốc worktree
python -m backend.dev --frontend-origin https://localhost:5175 --api-origin https://localhost:8447

# Terminal 2, từ gốc worktree
$env:VETRA_DEV_WEB_ORIGIN='https://localhost:5175'
$env:VETRA_DEV_API_ORIGIN='https://localhost:8447'
cd frontend
npm run dev:local
```

Sau khi hai terminal báo sẵn sàng, mở [localhost:5175](https://localhost:5175/). Dùng Python/backend dependencies và chứng chỉ hiện có theo [DEV-HTTPS](../backend/DEV-HTTPS.md). Cổng phải còn trống. Đổi mã Python cần khởi động lại API.

Thao tác models/promote vẫn BLOCKED, có xác thực operator và trả 503; không có bằng chứng phát hành model hoặc quyền nhận video riêng từ lượt này. Phục hồi là diễn tập PostgreSQL/filesystem cô lập trên dữ liệu tổng hợp. Không dùng fixture để khẳng định chất lượng mô hình, vận hành production, S3 hoặc thời hạn pháp lý.

## Đối chiếu ca nghiệm thu

| Nhóm | Bằng chứng thực thi |
|---|---|
| HTTP01–03 | test_foundation_http: response/schema thực, quyền, Origin/CSRF, lỗi vào/ra, context, stop/reopen/revisions; hiện vật API 58 và web 57 đường dẫn |
| CT01 | test_analysis_contract, test_identity_consent và test_foundation_http: bearer/cookie, realm, CSRF và TOTP |
| CT02–04 | test_verification_history: test_ct02_ct03, test_ct04_ct06_ct07; ID/version, MANUAL_ONLY, stop, reopen, chốt và retry |
| CT05 | test_analysis_lifecycle.test_results và test_verification_history.test_db04_dubbed: cursor/lọc/limit; test_retention_extensions thêm cursor receipt theo chủ |
| CT06–07 | test_ct04_ct06_ct07, test_identity_consent và test_review_races: quyền/version/rút/chốt lặp, client cũ giữ góp mã tắt |
| CT08 | test_system_monitoring: JSON mặc định/ops-v2/406, partial, cửa sổ rỗng và heartbeat thiếu; payload qua contract_probe |
| CT09 | test_case_investigation.test_op01_ct09_investigation: alias do máy chủ cấp, bản xuất an toàn, quyền trong tổ chức |
| DB08–09 | test_recovery/test_filesystem_retention/test_retention*: khóa đọc, retry/BLOCKED/overdue/hết hạn chính xác, đối tượng thật, late orphan, không hồi sinh hồ sơ |
| DB12 | test_recovery/test_recovery_edges/test_migrations: nâng m10→m11 theo lô/dừng/chạy lại, thiếu chủ bị chặn, writer cũ còn ghi được, dump/restore schema đầy đủ |

Mỗi bài DB có schema UUID riêng trong vetra_test; pg_dump/restore chỉ dùng schema thử. Các vai USER/STAFF và role SQL được dựng trong fixture. Browser kiểm sáu MP4 tổng hợp tại frontend/public/samples, điểm cố định, Windows/Chromium có sẵn, độ rộng 360/768/1440. Không đưa credential, payload hay ID thật vào báo cáo HTTP. CONTRACT coverage ghi đủ 26 thao tác gồm cả nhánh lỗi; models/promote chỉ kiểm nhánh đóng, operations/001 T003 chưa được đánh dấu hoàn tất.

## Review giao diện

1. Vào bản local được ghi ở phần bàn giao, đăng ký hoặc đăng nhập tài khoản người dùng. Khu vực STAFF vẫn dành cho ba tài khoản editor/reviewer/publisher đã có.
2. Chọn một video mẫu. Hộp thoại phải hiện hạn lưu trước khi gửi; Hủy gửi không tạo hồ sơ. Xác nhận để gửi mẫu rồi xem mục **Thời hạn lưu của hồ sơ**.
3. Tại hồ sơ, mở tùy chọn và xác nhận xóa. Hồ sơ biến khỏi lịch sử ngay, nhưng **Tiến độ xóa hồ sơ** vẫn có biên nhận, hạn dọn trực tuyến và hạn bản sao riêng. Tải lại trang để kiểm biên nhận được đọc từ backend.
4. Các trạng thái RETRY_WAIT/BLOCKED/overdue và kho lỗi được kiểm bằng fixture trong bộ tự động; không cố làm hỏng kho hoặc đổi đồng hồ máy đang phục vụ để review.

## Tái lập kiểm thử

Từ gốc worktree, dùng Python backend hiện có, Node và Chromium đã cài:

```powershell
python -m scripts.export_backend_contracts
npm --prefix frontend run build
$env:VETRA_BROWSER_TEST='1'
$env:VETRA_DEV_BROWSER_TEST='1'
python -m pytest backend/tests tests/contracts -p backend.tests.contract_probe -q --tb=short --durations=8
npm --prefix frontend test
python scripts/reference.py
```

Đặt CHROMIUM_PATH tới Chromium đã có nếu khác vị trí Playwright mặc định; không tải browser mới chỉ để chạy lại bộ này. Không chạy Alembic hoặc nhiều lượt DB test đồng thời, kể cả schema thử riêng vì m01 còn thao tác quyền trên public. Chứng chỉ mặc định đã có sẵn; không cài CA. Nhánh được push để review, không merge develop/main trong lượt này.
