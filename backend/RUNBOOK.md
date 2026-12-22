# Vetra Backend 001–010 · Môi trường mẫu

**Agent 001 · Phiên Vee v2.** API mới dùng migration `m15`. [Hợp đồng phiên](../specs/agent/001-agent-orchestration/contracts/session-api.md) ghi đường dẫn, quyền, lệnh và cách P1 được gắn. Chạy thử trên schema test rồi mới áp dụng các bước bàn giao database thường lệ. Đã kiểm Alembic trên schema riêng của pytest, sau đó sao lưu và nâng hai public schema cục bộ lên m15 ngày 22/12/2026. Preview Vee v2 chạy tại https://localhost:8443/.

**010 US3 · Biên bản database tại m14** · [Bàn giao backend](../reports/backend-010-backend-handoff.md), [worker/snapshot/đối chiếu](../specs/backend/010-inference-integration/us3.md). Ở mốc đó, hai public schema vetra/vetra_test ở m14, mỗi schema có 73 bảng gồm alembic_version. Đã backup custom/TOC/readback, thử nâng bản sao cấu trúc và đối chiếu mọi cột dữ liệu cũ; không restore dữ liệu cá nhân sang test. App chỉ đọc snapshot, worker thêm, purge xóa theo lifecycle. Không Alembic đồng thời pytest; giữ backup ngoài Git và không downgrade. Các đoạn theo mốc phía dưới giữ số liệu lịch sử của lượt triển khai tương ứng.

CPU Windows ProcessExecutor và source provider phải được backend đăng ký; run_inference_once chỉ nhận TEST_ONLY trên vetra_test, chưa có native adapter mặc định. Source copy/attempt được dọn trước công bố. signals hiển thị Fusion đã lưu ở Chi tiết kỹ thuật;008 phân biệt JOB_COMMIT với RSS và nguồn dựng với nguồn thực. Schema cũ trả503/SCHEMA_UPGRADE_REQUIRED; sau nâng local, route ready vẫn yêu cầu đăng nhập401 khi thiếu phiên. Hoàn thành backend/database không bật mô hình, agent, research hoặc upload riêng. Cấu hình HTTPS/chứng chỉ giữ nguyên; preview đã review tại https://localhost:5195/.

**010 US2** · [Kênh/Fusion/kết quả](../specs/backend/010-inference-integration/us2.md), [bằng chứng](../reports/backend-010-us2.md). T007/T008 có kiểm số/ánh xạ và API đọc signals cho owner; frontend tại Tùy chọn hồ sơ → Chi tiết kỹ thuật. US2 không thêm bảng/migration, dùng m13/72 bảng; US3 tiếp tục phần worker/snapshot m14 ở trên. T006 native transform/loader và T009 clip/gói thật còn BLOCKED. Không cài thư viện model hoặc mở nhận tệp riêng để chạy bộ kiểm dựng.

**010 US1 · m13** · [Cấu hình, registry và trạng thái frontend](../specs/backend/010-inference-integration/integration.md), [biên bản](../reports/backend-010-us1.md). Không thêm bảng; ghim hash/môi trường bất biến và ngân sách lease vào bảng hiện có. Sao lưu/kiểm TOC trước nâng m12→m13, hai database vẫn 72 bảng public. Không bật config suy luận bằng fixture để thay gói thật. Đăng ký gói chỉ kiểm metadata/artifact; bộ chạy mô hình và nhận video riêng vẫn đóng. Operator xem điều kiện tại **Vận hành → Sức khỏe dịch vụ**.

**009 T021–T024 · m11** · [Hợp đồng, hạn lưu và phục hồi](../specs/backend/009-backend-foundation/integration.md) · [Biên bản kiểm](../reports/backend-009-completion.md). m11 thêm `retention_policy_heads`, `recovery_state`, snapshot hạn và trạng thái biên nhận; tổng 70 bảng public gồm alembic_version. Sao lưu và kiểm TOC trước nâng, chạy backfill theo lô sau nâng. Hạn thử không phải phê duyệt nhận tệp cá nhân.

**Vite/API chạy riêng** · [Profile HTTPS local](DEV-HTTPS.md): Vite `https://localhost:5173`, API `https://localhost:8445`, dùng chứng chỉ sẵn có, không cài CA. Runner ghép bản build phía dưới tiếp tục dùng `backend.serve`.

## Quản trị tri thức 003 · m10

Mở [Quản trị tri thức](https://127.0.0.1:8443/#tri-thuc), dùng tài khoản STAFF/TOTP được cấp riêng qua backend.staff: editor cho nguồn/scan/sửa, reviewer khác người soạn cho riêng tư/test/duyệt, publisher cho build/publish/revoke/rollback; operator xem. Không có tài khoản mặc định. Danh sách sẽ rỗng nếu chưa đăng ký nguồn. Không seed tự động trên dev. [Thiết kế, quyền và giới hạn](../specs/backend/003-knowledge-release/workflow.md) · [Bằng chứng](../reports/knowledge-management-workflow.md).

Editor chọn connector `fixture-guidance-v1`, khai rights_ref/scope/hạn, quét rồi chờ COMPLETED. Reviewer xác nhận riêng tư, chạy ca dương FIRST,PRESS và ca loại trừ FIRST, sau đó duyệt. Publisher chọn thẻ đã duyệt → dựng → xem hash/xác nhận → phát hành. Sửa thẻ phải duyệt lại. Muốn quay lui chọn bản và xác nhận với head hiện hành. Revoke yêu cầu xác nhận, áp dụng cả alias/câu dẫn xuất và không bị rollback xóa. Khi xung đột 409 phải xem phiên bản mới trước gửi lại.

Phần tri thức m10 thêm năm bảng workflow; nền m11 hiện có tổng 70 bảng public. Sao lưu vetra bằng pg_dump --format=custom với mật khẩu từ cấu hình kín, lưu ngoài Git, kiểm pg_restore --list rồi nâng tuần tự hai database. Không chạy Alembic đồng thời với pytest DB. Migration forward-only; phục hồi qua dump đã kiểm vào môi trường cô lập và áp sổ độc lập trước mở lưu lượng. Không downgrade xóa bảng. Job 7 ngày, build 15 phút, event workflow 8 ngày được worker purge dọn; provenance/release không theo TTL này.

Chạy từ đúng worktree feature/knowledge-management-workflow sau npm run build. Một tiến trình API/worker trên 8443; kiểm listener và command line trước khi dừng bản cũ. Adapter hiện không tải URL hoặc gọi dịch vụ ngoài; mở nguồn thật là bước riêng chưa cấu hình.

## Giám sát 008

Mốc giám sát m08: thêm ba bảng đo/heartbeat và hai mốc claim trong job_leases; migration cộng thêm, không sửa bản chốt/P1. Sao lưu trước nâng bằng tài khoản migrate, giữ dump ngoài Git; nâng cả vetra và vetra_test bằng các lệnh phía dưới. Không chạy nhiều tiến trình Alembic đồng thời với test tạo schema.

[Vận hành](https://127.0.0.1:8443/#van-hanh) → **Sức khỏe dịch vụ**, cần operator đã cấp và TOTP. Không có tài khoản nhân viên mặc định. UI chọn ca mẫu; ca thật được lọc riêng. Các ca trước m08 thiếu ACCEPTED/received_at hiện partial, không backfill số đo giả. Chờ heartbeat tối đa một chu kỳ 10 giây; quá 30 giây không còn tươi. API và worker cục bộ cùng tiến trình.

Kiểm `Accept: application/vnd.vetra.ops-v2+json` cho dữ liệu có n/missing/missing_sources. JSON mặc định giữ đúng schema v4.4. Không đưa cookie/bearer/TOTP vào log hoặc lệnh chia sẻ. [Hợp đồng và mẫu số](../specs/backend/008-system-monitoring/integration.md) · [Báo cáo](../reports/backend-008.md).

Tái lập kiểm hồi quy từ gốc bằng `VETRA_BROWSER_TEST=1` và pytest backend/tests tests/contracts. Chạy riêng `backend/tests/test_monitoring_performance.py` để ghi artifacts/008-one-worker.json. Đây là một worker CPU fixture, chưa phải A20 đầy đủ hoặc đo model thật; 001 T009 và 010 IN07 còn mở.

**Giao diện Vee mới** · [Mở bản HTTPS](https://127.0.0.1:8443/) với tài khoản và lịch sử chung. Video mẫu mở sau khi kiểm đúng manifest và SHA-256. [Mô tả tích hợp](../specs/frontend/001-frontend-experience/integration.md).

Bản phát triển cục bộ trên Windows, Python 3.12, PostgreSQL 15.14. [Thiết kế](../specs/backend/README.md) · [Mô hình](../specs/backend/009-backend-foundation/data-model.md) · [Bằng chứng](../reports/backend-009-004.md).

## Khởi động từ gốc repo

Dùng PowerShell 7 và uv. Không cần dừng PostgreSQL của hệ thống. Script khởi tạo cụm riêng chỉ trên 127.0.0.1 cổng 55439. Khởi động lại sau khi tắt máy bằng cùng lệnh start. Nếu dùng vị trí PostgreSQL khác, cấu hình VETRA_PG_BIN trỏ tới thư mục có initdb, pg_ctl và pg_dump.

```powershell
uv sync --directory backend --python 3.12 --locked
$py = (Resolve-Path backend/.venv/Scripts/python.exe).Path
& $py backend/local_db.py start
& $py -m alembic -c backend/alembic.ini -x target=test upgrade head
& $py -m alembic -c backend/alembic.ini upgrade head
& $py -m alembic -c backend/alembic.ini current
Get-Command ffprobe, ffmpeg
npm --prefix frontend ci
npm --prefix frontend run build
& $py -m backend.serve
```

Chỉ chạy một tiến trình API trên cổng 8443. Nếu cổng đang được dùng, kiểm tra tiến trình trước. Bản chạy foreground dừng bằng Ctrl+C. Kiểm tra và dừng riêng cụm Vetra sau khi ngừng các tiến trình truy cập bằng `& $py backend/local_db.py status` và `& $py backend/local_db.py stop`. Không dùng lệnh xóa thư mục dữ liệu để hạ phiên bản.

API HTTPS cục bộ trả hợp đồng tại [openapi.json](https://127.0.0.1:8443/openapi.json). Chứng chỉ tự ký riêng cho loopback, không tự thay đổi kho tin cậy của hệ điều hành. Kiểm bằng chứng chỉ cục bộ trong cửa sổ PowerShell khác.

```powershell
$cert = Join-Path $env:LOCALAPPDATA 'VetraDeepfake/postgres/localhost.crt'
curl.exe --cacert $cert https://127.0.0.1:8443/openapi.json
```

## Kết nối và quyền

- Hai database độc lập `vetra` và `vetra_test`. Mỗi database dùng hậu tố vai trò `_migrate`, `_app`, `_worker`, `_purge`. Migration sở hữu bảng. Ứng dụng không có quyền ghi P1. Worker chỉ có quyền thêm kết quả. Tiến trình dọn xóa qua bản ghi cha và các khóa ngoại.
- Thư mục `%LOCALAPPDATA%\VetraDeepfake\postgres` giữ cụm, thông tin đăng nhập, khóa và chứng chỉ riêng của người dùng Windows. Không chia sẻ local.env, admin.pw, thư mục data hay khóa TLS. Kết nối từ công cụ SQL bằng host 127.0.0.1, port 55439, database vetra, tài khoản vetra_app và mật khẩu lấy cục bộ từ VETRA_APP_URL. Không đưa chuỗi kết nối vào ticket hay lệnh có lưu lịch sử.
- Tên biến ghi tại [.env.example](../.env.example). Khi có cấu hình riêng, truyền qua môi trường của tiến trình. Script không tự nạp .env ở gốc. Dùng khóa Fernet khác nhau giữa môi trường chạy và thử. Bản cục bộ có chung hồ sơ Windows, triển khai thật phải phân phối riêng bí mật theo vai trò.
- Không tạo sẵn tài khoản hoặc cấp quyền quản trị từ web. Khi cần tạo nhân viên thật trên cụm phát triển, quản trị viên chạy `& $py -m backend.staff operator` ở terminal riêng. Có thể thay operator bằng case_reviewer, editor, reviewer hoặc publisher. Công cụ hỏi mật khẩu và khóa TOTP đã đăng ký trong ứng dụng xác thực. Không truyền bí mật bằng đối số.

## Điều tra hồ sơ 006

Mở [Khu vực vận hành](https://127.0.0.1:8443/#van-hanh) từ trang máy chủ, dùng tài khoản nhân viên có vai trò `operator` và mã TOTP 6 chữ số. Nếu cụm phát triển chưa có tài khoản, quản trị viên đã thiết lập khóa trong ứng dụng xác thực có thể cấp tài khoản tại terminal riêng từ gốc dự án.

```powershell
& .\backend\.venv\Scripts\python.exe -m backend.staff operator
```

1. Tạo hồ sơ bằng trang kiểm tra mẫu, xác minh và chốt. Muốn kiểm tra nhiều lần chốt trên cùng hồ sơ, mở sửa, cập nhật một dữ kiện và chốt lần nữa.
2. Đăng nhập vận hành, chọn **Người dùng**. Bấm vào mã để xem các hồ sơ còn hiệu lực của người đó. Mã rút gọn chỉ để đọc, thao tác dùng mã đầy đủ. Có thể tìm theo phần đầu mã, thời điểm mở, tình huống, trạng thái, hướng dẫn hoặc quá thời gian. Mốc đầu tính cả thời điểm chọn, mốc cuối loại trừ. Giờ nhập theo thiết bị.
3. Chọn một hồ sơ, xem **Tổng quan**, **AI Trace**, sau đó dùng Escape để quay lại danh sách đã lọc. Điểm P1 có thể trống. Mục **Hướng dẫn** lấy từ chính sách hiện hành của hồ sơ. Video, âm thanh và hội thoại bị khóa với vai trò vận hành.
4. Bấm **Tải tóm tắt JSON** để lấy chín trường được phép của bản hiện tại. Tệp đã tải nằm ngoài quyền thu hồi của dịch vụ. Mỗi lần tải hoặc mở lại đều kiểm tra quyền. Chuyển tab sẽ ẩn thông tin, khi quay lại trình duyệt kiểm tra lại phiên. Kiểm tra định kỳ mỗi 30 giây khi trang đang hiển thị.

Danh sách **Hồ sơ** dùng Trang trước/Trang sau, mặc định 20 mục/trang, cùng tập ID có hạn 10 phút. Mở chi tiết rồi Escape giữ nguyên trang/bộ lọc. Focus/kiểm định kỳ đọc lại trang đang xem; **Làm mới** tạo tập mới để nhận ca phát sinh sau đó. Nếu tập hết hạn hoặc grant thay đổi, giao diện bỏ dữ liệu cũ và yêu cầu Làm mới. Danh sách **Người dùng** vẫn giới hạn 20 mục và báo khi cần thu hẹp lọc, chưa có cursor.

Tối đa 10.000 ca/tập, 32 tập còn hạn/operator và tổng 120.000 thành viên snapshot/operator. Quá lớn trả SEARCH_TOO_BROAD để lọc hẹp; quá số tập/ngân sách trả SEARCH_LIMIT với Retry-After. Khi gặp lỗi tìm kiếm, Làm mới thử lại đúng bộ lọc vừa yêu cầu; lỗi tải không được hiển thị như danh sách rỗng hợp lệ. Hồ sơ đang mở bị xóa chỉ đóng chi tiết và thông báo, vẫn giữ các ca còn quyền trong danh sách. Thu hồi/xóa/hết hạn/đổi chủ được kiểm lại trên mỗi trang và lần tải; tệp JSON đã lưu ở máy không thể thu hồi. [Thiết kế m12](../specs/backend/006-case-investigation/integration.md) · [API và giới hạn](../specs/backend/contracts-v2.md) · [Ca phân trang](tests/test_case_pagination.py) · [Kiểm thử Chromium](../frontend/tests/operator-pagination.mjs). Màn hình chuyên viên 007 dùng hàng chờ riêng và tự nhận nguyên tử. Nâng schema m12 sau sao lưu trước khi chạy mã 006 US2; không cần sửa quyền/điểm/bản chốt cũ.

## Kiểm tra video mẫu và quyền

Mở [ứng dụng cùng nguồn](https://127.0.0.1:8443/). Đăng ký bằng biệt danh thử và mật khẩu riêng từ 12 ký tự. Gửi mẫu “Nhờ chuyển tiền”, đợi kết quả, bật rồi tắt quyền xem video. Tải lại trang và chọn dòng lịch sử để kiểm biên nhận. Mẫu “Video thiếu tín hiệu” cho trạng thái COMPLETED với ABSTAIN và điểm rỗng. Đăng xuất, đăng nhập tài khoản khác để kiểm tra cách ly. Giao diện Vite chạy riêng giữ bản trải nghiệm trên thiết bị.

- API gốc dùng bearerAuth. Lớp cùng nguồn thêm /web trước U cho các thao tác phân tích, xác minh và phản hồi, dùng cookie phiên, Origin và X-CSRF-Token khi ghi. Máy chủ tự cấp bearer nội bộ 60 giây và kiểm lại phiên trong giao dịch. Gửi Idempotency-Key cho từng ý định ghi. Tài khoản và quyền dùng trực tiếp U như bảng bên dưới.
- GET U/health và U/ready cần user. POST U/analyze nhận multipart media và trả 202, Location cùng mã hồ sơ. GET hoặc DELETE U/jobs/{request_id} đọc hoặc yêu cầu xóa. GET U/assessments nhận limit từ 1 đến 100 và cursor có chữ ký. /openapi.json mô tả phần đã mở.
- Chỉ sáu MP4 khớp [danh sách SHA-256](app/analysis/fixtures.json) được xử lý. Media tối đa 30 MiB, 30 giây, 9.437.184 điểm ảnh. Phần bao multipart được thêm tối đa 64 KiB vào giới hạn byte toàn yêu cầu. 403 FIXTURE_ONLY chặn clip ngoài danh sách. Không lưu tệp tải lên sau lần tiếp nhận. Worker giải mã bản mẫu cục bộ, trả điểm minh họa tương ứng kịch bản. Không có video riêng để phát lại. Chọn quyền không phục hồi dữ liệu.
- Lệnh chạy cục bộ đăng ký gói mẫu bằng vai trò migrate nếu thiếu, giữ nguyên con trỏ đã có. Worker dùng vai trò worker và kiểm phiên bản đã ghim. Bộ dọn chạy mỗi phút và không xác nhận xóa đối tượng ngoài kho mẫu. Đường thật vẫn đóng. Khi thay frontend, build lại và khởi động lại backend để cập nhật HTML.

## Xem bằng chứng tại máy 005

Mở một tình huống trên HTTPS. Trình phát tự đối chiếu bản mẫu công khai với manifest hồ sơ trước khi ghép. Chọn **Xem đoạn** hoặc **Giọng nói** để nghe lại căn cứ. Mẫu 01, 03, 10 và 14 dùng giây 6–12, mẫu 02 dùng giây 0–6. Mẫu 08 thiếu tiếng và không có đoạn để tua.

Trong **Chọn video trên thiết bị**, có thể chọn lại bản khớp hồ sơ. Tệp khác bị từ chối kể cả khi đổi tên. Ghép tệp không gửi video hoặc gia hạn tài sản. Tắt, ẩn trang hoặc đổi hồ sơ sẽ giải phóng URL phát. Khi quay lại có thể mở lại video mẫu sau khi kiểm quyền. Hồ sơ cũ thiếu đoạn khớp vẫn giữ tóm tắt và không tự thêm mốc.

API cho chủ hồ sơ là GET /api/v1/deepfake/assessments/{request_id}/evidence với Bearer hoặc đường dẫn cùng nguồn có tiền tố /web với cookie và X-CSRF-Token. Phản hồi private, no-store có phiên bản, R, hạn hồ sơ, digest nguồn, thời lượng, trạng thái kênh, lý do thiếu và các đoạn. Đọc byte từ xa vẫn đóng theo phạm vi 005. Màn hình chuyên viên 007 chỉ dùng chat đã xác nhận.

## Xác minh và chốt hướng dẫn 002

1. Mở trang HTTPS, đăng ký bằng biệt danh và mật khẩu thử từ 12 ký tự. Chọn **Tình huống mẫu**, mở **Nhờ chuyển tiền**. Máy chủ lưu hồ sơ và Vee hiện câu hỏi đang chờ. Không tự phát video.
2. Trả lời Có, Không, Chưa rõ, hoặc nhập một câu ngắn. Lời nhập đi qua bước đề xuất trước khi bạn xác nhận. **Bỏ qua câu này** và **Dừng hỏi** là hai thao tác riêng.
3. Ở bước xác nhận, có thể rút dữ kiện, chọn/tắt giải thích và đồng ý góp mã nếu có dữ kiện đủ điều kiện. Chọn **Xem kết quả** để chốt trên máy chủ. Câu hỏi, mã phiên và quyết định lấy từ backend, không lấy từ luật mô phỏng trong tab.
4. Chọn **Sửa ngữ cảnh**, rút một dữ kiện rồi chốt lại. Tải trang và mở từ **Lịch sử** để kiểm tra cùng hồ sơ. P1 vẫn giữ nguyên. Điểm, quyền, các lần chốt, phản hồi và bản rút gọn nằm trong **Tùy chọn hồ sơ**.
5. Với mẫu **Yêu cầu mã OTP**, cảnh báo **Không chia sẻ mã OTP** xuất hiện ngay và không có câu hỏi chủ động. Vẫn cho tự bổ sung và xác nhận. Chọn xem kết quả sẽ thấy hướng dẫn Tạm dừng. Đóng tab hoặc đổi người dùng không làm mất hồ sơ đã lưu trong database.

## Frontend 007 · Bật thử phiên Vee trên hồ sơ mẫu

Backend cần migration m15. Đặt biến ở phiên shell chạy backend, rồi khởi động bằng quy trình HTTPS hiện có. Với Vite local, dùng terminal đã đặt biến để chạy `backend.dev`.

```powershell
$env:VETRA_VEE_V2_SAMPLES = '1'
$env:VETRA_VEE_V2_SAMPLE_KB = '1'
$env:VETRA_WEB_ORIGIN = 'https://localhost:8443'
python -m backend.serve
```

Mở **Tình huống mẫu**, gửi một video mẫu rồi bấm **Bắt đầu cùng Vee**. Hồ sơ đã dùng phiên xác minh cũ tiếp tục ở giao thức cũ. Khi bỏ hoặc đặt biến bằng 0 rồi khởi động lại, hồ sơ đã mở Vee v2 còn xem được phần kỹ thuật và dữ liệu phiên vẫn lưu. [Hành vi và ca nghiệm thu](../specs/frontend/007-vee-v2-session/spec.md).

Kho `TEST_R8` là chế độ mô phỏng riêng. Chỉ phiên V2 mới của video mẫu trong danh sách cho phép mới ghim kho khi đặt cả hai cờ. Demo local hiển thị lời hướng dẫn Vetra tự biên soạn và link gốc để đối chiếu. Không cần nhập chứng từ quyền nguồn hay kích hoạt bản phát hành. Phiên cũ giữ cấu hình lúc mở. Tắt `VETRA_VEE_V2_SAMPLE_KB` rồi khởi động lại để ẩn thẻ và giữ nguyên hướng dẫn. Thu hồi là thao tác riêng theo tổ chức dành cho publisher, không gỡ bằng cách khởi động lại hoặc bật lại cờ. [Hợp đồng và cách kiểm](../specs/agent/005-agent-knowledge-base/sample-integration.md).

## Hợp đồng 004 đang hoạt động

U = `/api/v1/deepfake`, A = `/api/v1/admin`. Đăng nhập và quyền dùng lớp web cùng nguồn. Mọi POST/PUT cần Origin khớp VETRA_WEB_ORIGIN, mặc định của backend.serve là https://127.0.0.1:8443, và Idempotency-Key mới cho ý định mới. Đăng nhập xác thực lại, không phát lại cookie từ bộ nhớ đệm. Với PUT và logout, gửi cookie đúng miền và X-CSRF-Token nhận khi đăng nhập hoặc từ GET me.

| Phương thức | Đường dẫn | Dữ liệu |
|---|---|---|
| POST | U/auth/register | handle dài 3–60 ký tự, display_name dài 1–100, password dài 12–256. Chỉ tạo user. |
| POST | U/auth/login hoặc A/auth/login | handle, password và otp đối với nhân viên. Cookie Secure, HttpOnly, SameSite Strict. |
| GET | U/auth/me hoặc A/auth/me | Hồ sơ, khả năng hiện hành, hạn và csrf_token. |
| POST | U/auth/logout hoặc A/auth/logout | Hủy phiên ở server, trả 204. |
| GET | U/assessments/{request_id}/consents | Phiên bản chung, 4 phạm vi mặc định tắt và tối đa 50 biên nhận gần nhất. |
| PUT | U/assessments/{request_id}/consents/{scope} | enabled, expected_version, notice_version lấy từ GET. Scope thuộc media, chat, training, share_codes. Khi 409 hãy đọc lại trước khi xác nhận tiếp. |

Phát lại cùng khóa trả biên nhận gốc. Muốn biết quyền hiện hành luôn đọc GET. Không dùng biên nhận làm vé truy cập. Phiên user có hạn 8 giờ, nhân viên 1 giờ. Tối đa 12 lần xác thực mỗi tên và 60 lần mỗi IP trong cửa sổ một phút. Các giá trị này là cấu hình thử. Quyền training chỉ là cờ đồng ý.

## Migration và kiểm tra

| Mốc | Phạm vi |
|---|---|
| m01 | Tổ chức, danh tính, gói mô hình, phát hành, ghim, hồ sơ, biên nhận và outbox |
| m02 | Lease, kênh, tài sản, P1, căn cứ, trace và sổ xóa |
| m03 | Lượt, đề xuất chuẩn hóa, dữ kiện phụ thuộc, quyết định, chốt, quyền và góp mã |
| m04 | Nguồn, duyệt, thu hồi, review và chỗ dành cho ngân sách diễn giải |
| m05 | Hạn chế quyền ghi, chặn quan hệ sai chủ, chặn sự kiện cũ và phụ thuộc vòng |
| m06 | Kiểm hạn tài sản, trạng thái hồ sơ, nguồn đồng ý và chỉ mục |
| m07 | Chỉ mục hàng chờ review và lịch sử theo hồ sơ; giữ dữ liệu và thời hạn cũ |

Dùng migration mới khi thay schema. Sao lưu và thử nâng cấp trên bản sao trước. Migration chỉ tiến, giữ đường đọc tương thích để quay lui. Phục hồi ngoại tuyến cần đối chiếu sổ xóa độc lập và quyết định thu hồi mới hơn bản sao trước khi mở truy cập. Không đưa bản sao chứa dữ liệu cá nhân vào test.

```powershell
& $py -m pytest -q backend/tests tests/contracts
& $py -m ruff check backend tests/contracts
# Có Playwright Chromium và frontend/dist. Nếu dùng Chromium có sẵn, đặt CHROMIUM_PATH tới file thực thi.
$env:VETRA_BROWSER_TEST = '1'
& $py -m pytest -q backend/tests/test_browser.py
npm --prefix frontend test
```

Chạy từng tiến trình pytest lần lượt vì các migration cùng thao tác quyền trên schema public. Bộ tích hợp tạo và dọn schema ngẫu nhiên trong vetra_test. Dùng tài khoản dựng không có quyền ra mạng provider. Kiểm thử trình duyệt dùng HTTPS loopback cổng ngẫu nhiên. Chính sách fixture-v1 chỉ dùng mẫu. Xác minh 002 dùng dữ liệu mẫu. Chưa mở review của chuyên viên hoặc suy luận thật.

## Chuyên viên hồ sơ 007

Nâng cả database phát triển và kiểm thử tới head bằng lệnh Alembic ở đầu tài liệu trước khi khởi động lại API. m07 chỉ thêm chỉ mục. Build lại frontend và khởi động lại backend khi thay giao diện.

1. Đăng nhập user, mở một hồ sơ, xác nhận ít nhất một dữ kiện và chốt hướng dẫn.
2. Mở **Tùy chọn hồ sơ**, bật **Cho chuyên viên đọc câu hỏi và câu trả lời đã xác nhận**, rồi **Gửi yêu cầu chuyên viên**. Media/training đơn thuần không đủ điều kiện.
3. Mở **Chuyên viên** tại #chuyen-vien trong phiên riêng, đăng nhập tài khoản STAFF được quản trị dữ liệu cấp sẵn case_reviewer và TOTP. Không có API tự cấp vai trò và không tạo tài khoản mặc định. Operator và reviewer tri thức không thay thế vai trò này.
4. **Nhận yêu cầu**, đọc dữ kiện và chọn **Nhận định**, **Lý do**, rồi **Gửi ý kiến chuyên viên**. Chủ cập nhật yêu cầu để thấy ý kiến theo đúng bản. Không thay kết quả tự động.
5. Thử rút chat khi đang nhận, mở sửa, hủy, chốt lại hoặc đổi phiên. Nội dung cũ phải đóng. Giao diện kiểm lại mỗi 15 giây và khi quay lại trang; từng API kiểm quyền ngay. Sweep xử lý các yêu cầu hết hạn và phân công đã mất vai trò.

[Hợp đồng, idempotency và giới hạn](../specs/backend/007-human-review/integration.md). Kiểm bằng schema tạm với `VETRA_BROWSER_TEST=1` và pytest backend/tests cùng tests/contracts. Kịch bản chuyên viên riêng: `pytest -q backend/tests/test_browser.py::test_human_review_website`. Ảnh 360/768/1440 px ở artifacts/review-007/. Không chạy hai tiến trình pytest nâng schema song song.

## Bộ hướng dẫn thủ công 003

Mốc US3 m09 thêm manual_release_manifests và manual_release_heads, không tự nạp nội dung hoặc đổi bản hiện hành. m10 ở đầu tài liệu mở thêm quy trình trực tuyến, tổng hiện tại 68 bảng public. Nâng cả vetra/vetra_test sau sao lưu; không chạy Alembic đồng thời với schema thử.

[Tích hợp và lệnh CLI](../specs/backend/003-knowledge-release/integration.md) · [JSON Schema manifest](../specs/backend/003-knowledge-release/contracts/manual-manifest.schema.json) · [Bằng chứng](../reports/backend-003.md). Từ terminal quản trị riêng, chạy python -m backend.knowledge check <file>, rồi install <file> --initial hoặc --expected-current <UUID>. Các thao tác ghi hỏi publisher/password/TOTP qua lời nhắc. Manifest cần người soạn editor và người duyệt reviewer khác nhau, cùng tổ chức, có quyền hiện hành, cùng hồ sơ duyệt thủ công ngoài ứng dụng. Công cụ check không xác nhận phê duyệt hoặc quyền DB.

Import lặp trả release cũ, không tự quay pointer về bản đó. Dùng activate với expected-current nếu muốn quay lui. revoke CARD K05 hoặc SOURCE S01 chỉ tác động namespace tổ chức publisher và áp dụng trên cả hồ sơ cũ. Không hủy dữ kiện tự khai độc lập hoặc thay P1. Bộ chỉ dùng fixture, không mở quét nguồn hay nhận media thật.

Người dùng xem Nguồn hướng dẫn ở kết quả; operator xem Vận hành → Bộ hướng dẫn. Nếu database phát triển chưa có bộ được nhập, giao diện hiển thị bộ cơ bản/danh sách rỗng. Không tạo tài khoản nhân viên hoặc bộ được duyệt giả để lấp danh sách. Bằng chứng giao diện R1/R2 nằm trong schema thử đã dọn.

## 001 · Readiness và giới hạn tải mẫu

[Chi tiết/bằng chứng](../reports/backend-001-readiness-load.md). Cấu hình backend bằng `VETRA_ANALYSIS_MODE=fixture`, `VETRA_ANALYSIS_WORKERS=1|2|4` (mặc định1), `VETRA_ANALYSIS_QUEUE_CAPACITY=16` (1..1024), `VETRA_ANALYSIS_RETRY_AFTER_S=60` (1..3600). Đặt cùng giới hạn trên mọi API dùng chung queue; đây là số luồng giải mã trong một tiến trình, không phải replica. Khởi động lại backend để áp dụng. Bỏ override để trở lại mặc định.

`VETRA_ANALYSIS_PROBE_ROOT` mặc định dưới LOCALAPPDATA/VetraDeepfake/fixture-probes, ngoài frontend. Chỉ chứa tệp tổng hợp tạm thời, dọn ngay; không cấu hình thành kho upload hoặc static. Ready kiểm I/O mỗi lần, probe container cache sau thành công theo binary. Lỗi trả503 PRIVATE_STORAGE_UNAVAILABLE/DECODER_UNAVAILABLE/CONTAINER_PROBE_FAILED/MISSING_BUNDLE; không in đường dẫn riêng trong HTTP. Hàng đợi đầy429 có Retry-After. Lỗi DB503. Retry cùng intent giữ mã/hạn, không tạo job mới; frontend đếm thời gian trong hộp gửi mẫu và giữ mã khi polling mất kết nối.

`VETRA_ANALYSIS_MODE=real` cố ý trả503 REAL_INFERENCE_BLOCKED, không chạy worker mẫu; chỉ mở sau010 và bundle được duyệt. Giữ T008–T009 nghiệm thu thật BLOCKED. Chạy kiểm lần lượt: `python -m pytest backend/tests/test_analysis_lifecycle.py backend/tests/test_analysis_load.py -q -p no:cacheprovider`; kiểm frontend bằng `npm --prefix frontend run test:api-errors` và `npm --prefix frontend run build`. Không chạy migration pytest song song. Không cài thêm dependency, browser hoặc CA để chạy các bài này.

## Agent 005 · Phát hành nhóm thẻ có quyền

[Hợp đồng phát hành và ca kiểm](../specs/agent/005-agent-knowledge-base/authorized-release.md). Dùng migration m16 trên môi trường mục tiêu theo quy trình sao lưu và Alembic ở trên. Xác nhận nhóm K35/K39 có đủ biên nhận nguồn, reviewer đã duyệt và publisher đã kích hoạt release trong đúng tổ chức và môi trường. Đặt `VETRA_VEE_PUBLISHED_KB=1` khi khởi động phiên bản đã kiểm. Chế độ hồ sơ mẫu còn cần `VETRA_VEE_V2_SAMPLES=1`.

Thử trên hồ sơ mới để ghim release. Với fixture 01, kiểm Q15 Có hiện K35 và Q11 Đã thực hiện chuyển K39. Sau khi chốt phiên, dùng tài khoản publisher thu hồi trên môi trường thử rồi kiểm GET, replay và giao diện đang mở. Quyền có hiệu lực tới thời hạn ghi trong biên nhận. Tắt cờ rồi khởi động lại để dừng hiển thị thẻ đã phát hành. Giữ các thao tác thu hồi trong audit.

## Agent 001 và 006 · Thử EXPLAIN local

Preview diễn tập tại https://localhost:8446/#mau. Phiên này chạy SSL loopback và schema m17 riêng trong vetra_test. Preview 8443 dùng cho luồng trước. Cấu hình local dùng VETRA_VEE_V2_SAMPLES=1 và VETRA_VEE_EXPLAIN_SIMULATION=1. Các phép thử dùng duy nhất fixture 01 và snapshot trống EXPLAIN_PAY_V1 có trạng thái MISS rõ ràng.

Đăng ký tài khoản trên preview thử, gửi mẫu Nhờ chuyển tiền và chọn Thanh toán hoặc chuyển tiền. Trong Q10 chọn Đã liên hệ qua kênh quen thuộc và họ xác nhận. Bật Giải thích thêm khi chốt, chọn Thành công, Sai căn cứ hoặc Hết thời gian, rồi bấm Chốt hướng dẫn. Tạo hồ sơ mới cho mỗi ca. Với ca thành công, có thể chọn Rút căn cứ giải thích rồi tải lại để xem kết quả.

Các ảnh do Chromium ghi trong artifacts/vee-explain. Bộ kiểm UI chạy từ frontend bằng node tests/vee-explain.mjs https://localhost:8446. [Phiếu duyệt và các ca](../specs/agent/review-explain.md).
