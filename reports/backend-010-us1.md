# Backend/010 T001–T005 · Cổng gói và bản ghim

21/12/2026 · Nhánh `feature/backend-010-model-bundle-gates`, từ `fix/backend-001-codex-live-review`/88c17ec. [Thiết kế và lệnh tái lập](../specs/backend/010-inference-integration/integration.md). Chờ người dùng review; không merge develop/main.

## Phạm vi đã triển khai

Cấu hình research/inference-test tường minh; kho tạm tách khỏi gói, dấu duyệt và kho fixture. Schema đóng có phiên bản cho identity/M1/M2/Fusion và catalog bên ngoài gói. Kiểm quyền/phạm vi/hạn/revoke, hash manifest/artifact/báo cáo và nội dung ba sidecar trước mọi nạp. Không thực thi hoặc deserialize trọng số.

Registry nội bộ bất biến, con trỏ CAS. m13 bổ sung hash 32 byte và khóa ngoại ghép vào ku_pins, guard request/gói/môi trường/nguồn, ngân sách attempt/lease/heartbeat và chỉ mục claim; không thêm bảng. Admission ràng buộc intent/môi trường, chỉ test actor với verifier đúng mới được nhận inference-test. HTTP vẫn chỉ nhận mẫu. Worker claim exact môi trường/nguồn và giữ bộ ghim qua A→B→A; worker fixture không nhận job của inference-test. Hash file ngoài khóa dòng; mỗi poll giới hạn 32 ca hỏng.

GET readiness có hợp đồng máy đọc cho owner/operator; web dùng cookie/quyền hiện có. Owner đọc metadata nhẹ, operator kiểm sâu thủ công. DTO không chứa đường kho, bundle_id, approval_ref, dữ liệu báo cáo hay trọng số. Frontend hiển thị chế độ mẫu và điều kiện bàn giao/gói ở Sức khỏe dịch vụ, bỏ phản hồi cũ khi đổi tài khoản. Các mã lỗi trước tiếp nhận giữ nguyên để không báo nhầm đã gửi mẫu. Đăng ký gói không bật runtime/private upload; models/promote vẫn 503.

## T001 · Audit bàn giao

Đã kiểm `specs/training/004-fusion-evaluation/tasks.md`: T009 chưa được đánh dấu; `reports/fusion-evaluation.md` không tồn tại trong nhánh tích hợp lẫn cây người dùng ở thời điểm kiểm. Không nhận được tập gói cuối kèm quyền và bản duyệt có thể đối chiếu. Không suy quyền từ checkpoint hoặc báo cáo khác, không sửa hoặc chạy training.

**BLOCKED_REAL:** Chưa xác nhận quyền nguồn thật, chọn M1/M2/Fusion cuối, ngưỡng hoặc loader/probe trên clip tham chiếu. T003/T005 giữ mở phần thật. T001 hoàn tất việc audit và ghi thiếu, T002 cấu hình và T004 cơ chế pin đạt trên dữ liệu dựng. T006–T013 chưa triển khai.

## Ma trận US1

| Ca | Expected / observed | Trạng thái |
|---|---|---|
| IN01 cấu hình/gói hợp lệ | Metadata và byte TEST_ONLY khớp schema/hash/dấu duyệt thử; I/O kho đọc/ghi/xóa được. Không nạp mô hình, runtime vẫn false | TESTED_SYNTHETIC |
| IN01 gói lỗi | Từ chối trọng số thay, hash/transform/quyền/schema/path sai, hiệu chuẩn lỗi, report đổi, duyệt bị rút/hết hạn; sidecar sai nội dung dù đã cập nhật hash cũng bị chặn | TESTED_SYNTHETIC |
| IN01 cách ly | Không dùng inference-test ở DB thường, không dùng synthetic trên research, không dùng chung kho fixture; hàng chờ cùng tồn tại và worker chỉ claim đúng môi trường/nguồn | TESTED_SYNTHETIC |
| IN02 A→B→A | Retry hồ sơ đầu giữ A khi pointer đang B; claim hồ sơ A khi pointer B vẫn A; hồ sơ mới lần lượt A/B/A. Không repin | TESTED_SYNTHETIC |
| IN02 revoke/commit | A bị rút thì job chờ A lỗi; job đang chạy không heartbeat/commit được, không có P1 mới; B tiếp tục, không thay gói cứu job A | TESTED_SYNTHETIC |
| DB | Sửa tuple/hash/nguồn/gói bị chặn; lease sai hash bị từ chối; m12 có pin được backfill m13 và giữ trạng thái/ngân sách mặc định | TESTED_SYNTHETIC |
| HTTP | 401 thiếu đăng nhập, 403 reviewer, operator được kiểm sâu; DTO lược dữ liệu kín; real ready/analyze 503 không tạo request | TESTED_SYNTHETIC |
| CLI | check chỉ đọc file, không kết nối DB và luôn trả runtime/private_media=false | TESTED_SYNTHETIC |
| IN01–02 loader/gói thật | Chưa có báo cáo/quyền/gói thật; không nạp hoặc chạy model để thay bằng byte dựng | BLOCKED |
| IN03–07 | Ngoài phạm vi lượt này | NOT_RUN |

## Giới hạn còn lại

Schema sidecar là hợp đồng backend, chưa phải adapter cho checkpoint đang train; khi bàn giao phải đối chiếu đầu ra training thực tế với bản duyệt trước khi đăng ký. Catalog bên ngoài gói dựa vào quyền ghi file riêng của người bàn giao, không có cơ chế ký/PKI mới. Dịch vụ chỉ đọc catalog; không cấp cho client quyền tự duyệt.

Chưa có loader, biến đổi/chấm M1/M2, Fusion, phép đối chiếu số thực, worker suy luận thật, lưu/xóa media thật hoặc phép đo tải suy luận thật. Ngân sách RAM/VRAM là cấu hình đã kiểm miền giá trị; probe thiết bị và thực thi hạn khi chạy thuộc T006/T010. Không dùng kết quả dựng để nghiệm thu chất lượng cảnh báo, A20 thật, EV hoặc mở video cá nhân. Tất cả flag readiness cho runtime và private media vẫn false.

## Kết quả kiểm mã

- Lượt rộng `pytest backend/tests tests/contracts`: 225 đạt, 2 lỗi, 9 bỏ qua trong 589,34 giây. Hai lỗi là fixture DB06 cũ dùng pipeline `new` ở môi trường fixture và danh mục hợp đồng chưa tính hai route readiness. Đã sửa fixture thành đúng phạm vi fixture; bổ sung kiểm GET/security/schema cụ thể cho hai route, giữ nguyên 26 thao tác ENG03.
- Lượt liên quan sau sửa: 65 đạt, 1 lỗi trong 69,83 giây; gồm **58 backend đạt**, trong đó **36 ca 010**, và 7 contract đạt. Ca contract còn lỗi do module đã được import trước khi sửa danh mục; chạy tiến trình mới cho toàn bộ contracts **8/8 đạt trong 8,66 giây**. Không tuyên bố có một lượt toàn bộ xanh. Qua các lượt, 232 ca riêng biệt đã đạt; 9 ca browser opt-in chưa chạy bằng runner.
- Các ca mới kiểm thêm sidecar sai dù hash khớp, JSON trùng khóa, bool/số không được đổi nghĩa cờ final/dấu logit, kho fixture dùng chung, A được claim khi pointer B, revoke khi đang chạy, sai hash lease, hai hàng chờ cùng tồn tại, CLI check không DB và backfill m12 có pin.
- Rà cuối bổ sung đọc JSON tối đa limit+1 byte kể cả khi file tăng sau stat, chỉ nhận tệp thường; ca manifest quá giới hạn bị chặn. Chạy mới riêng **36/36 ca 010 đạt trong 18,38 giây** sau thay đổi này. Build frontend sau định dạng cũng đạt.
- Frontend build/typecheck đạt; API errors 8/8 và cấu hình local 4/4 đạt. Ruff check, định dạng tệp Python thay đổi, Prettier frontend thay đổi, kiểm diff và **42 checksum baseline** đạt. Export lại OpenAPI backend 60 path/web 59 path và ba JSON Schema US1. Không thêm dependency/cài phần mềm.

## Nâng database local

Đã dump custom-format **cả hai public schema**, kiểm `pg_restore --list` đủ 551 mục mỗi bản trước nâng bất kỳ DB nào; sau đó nâng tuần tự lên m13. Không restore, không chạy DDL đồng thời pytest.

| Database / public | Revision | Bảng | Recovery | Hồ sơ / P1 trước → sau |
|---|---|---|---|---|
| vetra_test | m13 | 72 | READY | 0/0 → 0/0 |
| vetra | m13 | 72 | READY | 3/3 → 3/3 |

Backup nằm ngoài Git tại `C:/Users/Acer/AppData/Local/VetraDeepfake/postgres/backups/m13-20261221T035740Z/`, kèm TOC và verification.json. SHA-256 `vetra_test-public.dump`: `a570787bbc2d0256ef1dc5ef5a3237b34e6c8521b098e770a45e6827a9d134e1`; `vetra-public.dump`: `078677c5f0e8e504e991bb0351f1e27d0c2675431ecf3e74f39334db49c78edc`. Kiểm mọi pin đã có hash 32 byte, số hồ sơ/P1 không đổi. Migration forward-only; muốn phục hồi cần quy trình restore cô lập theo 009.

## Frontend và review local

Preview riêng [user](https://localhost:5193/) / [staff](https://localhost:5193/staff/#van-hanh), API `https://localhost:8465`, chứng chỉ và trust có sẵn, không CA mới. Schema thử UUID riêng trong vetra_test; không seed tài khoản thử hoặc gói TEST_ONLY vào public. User thử `review-010` / `only-a-test-password`. Tài khoản operator/TOTP và metadata schema chỉ ở `artifacts/010-review/private-fixture.json` ignored. Helper/API/Vite cùng worktree của nhánh này; giữ chạy cho review, kiểm PID/listener thực trước khi dừng.

**16 bước HTTP thực qua Vite đạt**, dùng system trust/kiểm hostname: HTML hosted và module mới phục vụ được; 401 trước login; owner login/metadata nhẹ/fixture ready; gửi mẫu01 → 202 → COMPLETED minh họa; retry cùng key giữ request_id; logout → 401; operator login bằng TOTP → config VALID, handoff/bundle VERIFIED, đúng inference-test và hai cờ runtime/private false; logout → 401. Không dùng TestClient cho phép kiểm transport này, không bỏ kiểm TLS.

**UI trực tiếp BLOCKED:** cua getBrowser(iab), inventory, createBrowserTab và getTab URL sau yêu cầu mở panel đều báo `Local browser access is unavailable for this chat`; inventory browsers rỗng. `open_in_codex` trả queued, chưa chứng minh tab mở/hiển thị. Không mở Chrome cá nhân, không dùng runner browser khác thay CUA. Chưa xác nhận trực quan bố cục/focus/tràn màn hình, không có ảnh UI mới. Giữ rõ ranh giới kiểm HTTP và kiểm giao diện.

## Việc tiếp theo

Review nhánh US1 và giao diện khi browser Codex nối lại. Để đóng phần thật T003/T005, cần gói cuối và reports/fusion-evaluation.md có quyền/phạm vi/dấu duyệt; sau đó triển khai loader/biến đổi T006, probe nạp trên clip tham chiếu và đối chiếu sidecar theo định dạng bàn giao thực tế. T007–T012 mới nối chấm, kết quả và worker; chưa cần đụng agent hoặc training trong nhánh backend này. Không mở upload cá nhân hoặc models/promote theo kết quả dựng.
