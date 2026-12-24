# Tích hợp backend/008

Nhánh `feature/008-system-monitoring`, từ develop `742ca0d`, có snapshot phụ thuộc backend/007 chưa commit. Giữ nhánh để review. [Bằng chứng](../../../reports/backend-008.md) · [Hợp đồng máy đọc](contracts/monitoring.openapi.json).

## Agent 008 · Vee V2

T018–T023 bổ sung tóm tắt từ toàn bộ mốc còn quyền xem, thời điểm và phiên bản quyết định. Mở **Xem luật, cấu hình, mẫu số và thời lượng** để đối chiếu cấu hình hiện tại với chế độ từng quan sát, độ phủ nguồn và P50/P95 riêng của lần PAUSE đầu. Số đo phía máy chủ dừng khi chuyển phần thân phản hồi cho lớp HTTP. [Kiểm M01–M11](../../../reports/vee-monitoring.md).

Hai GET hỗ trợ thêm `Accept: application/vnd.vetra.ops-v3+json` trên bearer và web. [Hợp đồng](../../agent/008-vee-monitoring/contracts/monitoring.md) · [Mẫu số](../../agent/008-vee-monitoring/data-model.md) · [M01](../../../reports/vee-monitoring.md). Chọn **Sức khỏe dịch vụ → Ca mẫu → Vee V2 → Truy vết hồ sơ**. Luồng và trạng thái chỉ lọc 20 liên kết. Chốt, thẻ và EXPLAIN của 008 cũ vẫn có nhãn riêng. GET trace giới hạn 200 mốc, ưu tiên quyền hiện tại, không chạy lại Vee.

Dùng m19 sau m18 trong schema thử. Bộ ghi `VETRA_VEE_MONITORING` mặc định 1, tắt bằng 0. Lỗi đo không cản lệnh nghiệp vụ. Khi cần quay lui, dùng giao diện v2 tương thích, giữ dữ liệu theo thời hạn và không downgrade. Giao diện mới thử lại v2 khi nhận 406. Không tự bật Shadow, kho, EXPLAIN hoặc nhánh mô hình bằng công tắc đo.

## API và quyền

Hai GET giữ nguyên đường dẫn v4.4: `/api/v1/admin/monitoring/overview` và `/api/v1/admin/monitoring/traces/{trace_id}`. Mặc định `application/json` trả đúng Monitoring/Trace gốc; chọn `Accept: application/vnd.vetra.ops-v2+json` để nhận OpsOverview/OpsTrace. Phản hồi có Content-Type tương ứng, `Vary: Accept`, `Cache-Control: no-store`; kiểu không hỗ trợ hoặc q=0 cho mọi lựa chọn trả 406. Không đổi component đã khóa trong ENG03.

Đường gốc yêu cầu bearer STAFF, MFA và vai trò operator hiện còn hiệu lực. Lớp cùng nguồn `/web` dùng cookie STAFF HttpOnly của 004; không nhận Authorization. GET không yêu cầu CSRF; ghi đăng nhập/đăng xuất vẫn theo 004. Mỗi lần đọc kiểm lại phiên, vai trò và tổ chức, không nhận org_id từ client. Ngoài tổ chức, đã xóa hoặc hết hạn trả 404. USER, reviewer tri thức và case_reviewer không được đọc dashboard. Không tạo tài khoản STAFF mặc định.

## Cửa sổ và mẫu số

`from`/`before` là ISO 8601 có múi giờ, chuẩn hóa UTC; mặc định 24 giờ, tối đa 31 ngày, đầu tính cả/cuối loại trừ. `synthetic=false` mặc định; frontend chủ động chọn ca mẫu. Lọc tùy chọn `device=cpu|cuda|unknown`, model_id UUID, workers 1–64. Tham số lạ trả 422.

Chọn hồ sơ còn hạn trong tổ chức theo created_at thuộc [from,before). Sự kiện thuộc hồ sơ được chọn tính theo toàn bộ vòng đời còn lưu; từ chối trước cấp mã dùng observed_at trong cửa sổ và nhóm riêng. Đây là thống kê theo lứa hồ sơ. Bộ lọc không ghi P1, đổi gói hoặc thay KB.

| Trường | Định nghĩa |
|---|---|
| cases / completed | DISTINCT request_id / số hồ sơ có P1 COMPLETED trong tập chọn |
| finalizations / finalized_cases | COUNT bản chốt (request_id, revision) / DISTINCT request_id đã chốt; đếm SQL trước khi ghép nguồn |
| unfinalized_cases | Hồ sơ chọn trừ hồ sơ đã chốt |
| attempts | ACCEPTED + REJECTED trước cấp mã + DUPLICATE command; retry nội bộ không phải attempt mới |
| completion_events | Sự kiện COMPLETE đã khử lặp, tách khỏi completed lấy từ trạng thái hồ sơ |
| error_events / affected_cases | Số ERROR hoặc TIMEOUT / số ca riêng bị ảnh hưởng |
| timeout_events / timeout_cases | Số TIMEOUT / số ca riêng quá thời gian |
| retries / duplicate_commands | Claim lại lease đã từng chạy / yêu cầu gửi lặp được nhận diện |
| duplicate_deliveries | Tổng deliveries−1; không nhân lỗi hoặc mẫu độ trễ |
| kb_matches / revoked | Snapshot có thẻ KB / thu hồi liên quan nguồn/thẻ/release ghim trong tập ca; revoked lọc thêm thời điểm hiệu lực |
| explain_calls | 0 với bộ luật mẫu hiện dùng; nguồn thật null, NOT_INTEGRATED |

Khử lặp bằng event_id trước tổng hợp. Cùng ID và hash payload chuẩn hóa UTC chỉ tăng deliveries; cùng ID khác nội dung bị từ chối 409. Finalization đếm từ bảng nghiệp vụ, không suy từ TURN. Nguồn thiếu trả null cho trường bị ảnh hưởng trong ops-v2. Schema gốc bắt buộc số nguyên nên adapter cũ giữ số 0 và partial=true; UI mới luôn đọc ops-v2 cùng missing_sources.

## Độ trễ, độ phủ và nguồn thiếu

Đo received_at từ đầu middleware HTTP; wait từ nhận đến lần claim đầu, process từ claim thành công gần nhất đến COMPLETE, total từ nhận đến COMPLETE. Retry có thể làm wait+process khác total; không cộng các phân vị. Chỉ COMPLETE tham gia mẫu thành công. Hạng phân vị ceil(p×n); 100/200/600/null cho P50=200, P95=600, n=3, missing=1. Không có mẫu hợp lệ trả null, n=0 và lý do. Bản cũ chưa ghi received_at tiếp tục thiếu đo.

Mỗi nhóm giữ environment, device, workers và model_id. RAM là đỉnh RSS của tiến trình cha API/worker kể từ khi chạy, không phải bộ nhớ riêng từng job và không gồm ffmpeg con. Chưa có GPU thì VRAM=null/CPU_ONLY. Coverage = usable/observed, báo riêng unobserved; không suy usable=false từ bản ghi không quan sát. Mẫu 08 ABSTAIN/NONE chưa có quan sát kênh riêng; sync hiện chưa tích hợp.

Heartbeat ghi mỗi 10 giây, tươi trong 30 giây, giữ tối đa một ngày; trạng thái ALIVE/STALE/UNKNOWN và số instance sống/kỳ vọng. Bản cục bộ API và worker cùng tiến trình nên hai heartbeat chưa chứng minh worker từ xa độc lập. `generated_at` là lúc tạo báo cáo; `as_of` là mốc heartbeat cuối thấp nhất của các nguồn có quan sát, null nếu không có. Luôn đọc kèm partial/missing_sources.

Giới hạn 5.000 hồ sơ, 50.000 sự kiện, 200 sự kiện/trace, 20 liên kết ca trên dashboard. Lấy dư một dòng để báo truncated. Khi vượt giới hạn, các tổng/phân vị liên quan null, groups rỗng và có nguồn thiếu. Denominators mô tả phần đã lấy, không phải tổng khi truncated=true. Các truy vấn một lần đọc dùng REPEATABLE READ. Có thể bổ sung rollup theo lứa/cursor hoặc kho đo riêng sau này, giữ cách tính và giới hạn quyền.

## Trace và lưu trữ

Chỉ trả mã ca giả danh, trace_id, thời điểm, loại sự kiện trong danh sách và pin model/calibration/policy/release. Không trả owner, tên, số điện thoại, tên tệp, object_ref, hash nguồn, transcript, dữ kiện hoặc lời nhập. Từ chối trước tiếp nhận có trace nhưng case_ref/pins=null. Thứ tự observed_at,event_id, có truncated. Trace bị đóng theo quyền/TTL của hồ sơ.

Migration [m08](../../../backend/migrations/versions/m08_monitoring.py) thêm monitoring_events, monitoring_channels, service_heartbeats và hai mốc claim của job_leases. Sự kiện giữ tối đa hạn hồ sơ; từ chối không có hồ sơ giữ bảy ngày trong chế độ thử. Channels theo FK CASCADE của hồ sơ. Heartbeat và sự kiện hết hạn do purge dọn. UPDATE sự kiện chỉ cho deliveries; heartbeat chỉ sửa observed_at/expires_at. Không thêm quyền sửa P1, kéo dài retention hoặc trường chứa nội dung tự do. Lỗi ghi telemetry được cô lập bằng savepoint. Đọc nguồn lỗi hạ partial; DB chung mất hoàn toàn vẫn có thể trả 503.

## Frontend và bước sau

[Vận hành HTTPS](https://127.0.0.1:8443/#van-hanh) → **Sức khỏe dịch vụ**: bộ đếm, bộ lọc, dịch vụ, P50/P95, n/missing, coverage, tài nguyên, gói hiện tại và trace. Poll 15 giây/khi quay lại tab; AbortController và epoch bỏ phản hồi cũ. Mất phiên/quyền xóa dữ liệu đang xem; không lưu bí mật hoặc trace trong localStorage.

008 T001–T008 kiểm trên nguồn tổng hợp; A20 chỉ đo một worker CPU fixture. 001 T009 còn mở cho 2/4 worker và mất DB dưới tải; 010 IN07 chờ suy luận thật; operations/001 còn nghiệm thu đầy đủ, promote/rollback. Candidate chưa cấu hình trả null/NOT_CONFIGURED. Không tự promote gói, không sửa agent hoặc training.
