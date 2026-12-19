# 009 T021–T024 · Hợp đồng, hạn lưu và phục hồi

Nhánh `feature/backend-009-api-retention-recovery`, dựa trên profile local HTTPS `44a368c`. Phạm vi mẫu, không triển khai agent/training hoặc mở upload cá nhân. [Hợp đồng API](contracts/backend.openapi.json) · [Hợp đồng web](contracts/web.openapi.json) · [Bằng chứng](../../../reports/backend-009-completion.md).

## T021 · Hợp đồng máy đọc

Giữ nguyên `contracts/ENG03_OpenAPI_v4.4.json`. OpenAPI của ứng dụng bổ sung mô hình đóng cho đăng ký, phiên đăng nhập, quyền, context, stop/reopen, revisions và retention. Các phản hồi thành công có JSON đều có schema. Lỗi kiểm dữ liệu vào/ra không trả lại payload riêng. Bản web tách riêng tại `/web/openapi.json`, mô tả cookie theo realm, Origin, CSRF và khóa ghi. Các trường Vee của Assessment/context chỉ nằm trong schema web; biên nhận xóa giữ vee_state cũ để tương thích. Sinh lại hai hiện vật bằng `python -m scripts.export_backend_contracts`.

## T022 · Hạn lưu và biên nhận

| Thao tác | Chức năng |
|---|---|
| `GET U/retention` | Chính sách hiện hành, fingerprint, phiên bản thông báo và các TTL thử |
| `GET U/assessments/{request_id}/retention` | Chính sách đã ghim và hạn tuyệt đối của chính hồ sơ |
| `GET U/deletions` | Biên nhận của chủ hiện tại, phân trang cursor ký và giới hạn 1–100 |
| `GET U/deletions/{event_id}` | Tiến độ xóa dù hồ sơ đã biến mất; hết hạn hoặc khác chủ trả 404 |

U = `/api/v1/deepfake`; bốn GET có alias `/web` dùng cookie. `DELETE U/jobs/{request_id}` vẫn trả 202 Receipt gốc, khóa đọc ngay; frontend lấy trạng thái chi tiết bằng event_id. Mã biên nhận không thay thế đăng nhập.

Lớp web cần hai header `Retention-Policy` và `Retention-Notice` trước khi đọc multipart. Chính sách thiếu/thay đổi tại preflight trả 409, không đọc media. Bước ghi hồ sơ kiểm lại fingerprint để chặn chính sách đổi trong khi upload; giao dịch bị hủy và cần xác nhận mới. Client bearer v4.4 không có header vẫn chỉ dùng fixture. Header đã xác nhận tham gia ý định chống lặp; phát lại yêu cầu đã tiếp nhận giữ đúng chính sách/hạn cũ. Cùng khóa với ý định khác không tạo hồ sơ mới.

Vite HostedApp mở thông báo trước upload. Người xem có thể hủy; xác nhận lại nếu chính sách thay đổi. ServerCases cũng lấy chính sách từ API. Hai giao diện dùng chung phần mô tả hạn và biên nhận. HostedApp phục hồi biên nhận từ server sau tải lại/đăng nhập, không lưu token hoặc hồ sơ vào localStorage.

Fixture mặc định: media tối đa 1 giờ từ tiếp nhận, phiên 24 giờ từ lúc mở và không vượt hạn hồ sơ, hồ sơ 7 ngày, dọn trong 1 giờ từ yêu cầu xóa, hạn bản sao cuối 7 ngày và biên nhận 8 ngày. Đây là chính sách thử, không phải phê duyệt nhận tệp cá nhân. Retry, mở lại và cấp quyền không gia hạn. VERIFIED chỉ chứng minh dọn trực tuyến; UI hiển thị riêng hạn bản sao lưu.

Sau [review local](../../../reports/backend-009-local-review.md), Lịch sử có danh sách biên nhận 20 mục/trang, tải thêm bằng cursor API. Đóng bảng tiến độ không làm mất cách mở lại; giữ lựa chọn khi làm mới, kể cả ID nằm ngoài trang đầu. Mở biên nhận luôn đọc lại từ server; 404 loại mục hết hạn và thông báo rõ. Lựa chọn chỉ ở bộ nhớ, không lưu credential hay hồ sơ trong localStorage.

## T023 · Migration và phục hồi cô lập

**Khi ghép vào develop** · Luồng Vee mới đặt chi tiết hạn của hồ sơ đã xử lý trong **Tùy chọn hồ sơ**, giữ nút chốt trong viewport nhỏ; thông báo trước gửi giữ nguyên. [Bằng chứng tích hợp](../../../reports/merge-backend-009-develop.md) kiểm cả StrictMode, metadata refresh trong khi chốt và danh sách biên nhận.

Migration cộng thêm m11, không sửa migrations m01–m10. Hai bảng mới `retention_policy_heads` và `recovery_state`; mở rộng policy, snapshot hồ sơ và metadata biên nhận. Bản cũ vẫn ghi được yêu cầu xóa qua mặc định tương thích. Backfill snapshot theo lô nhỏ, có thể dừng/chạy lại; thiếu chủ thì dừng để xử lý, không suy đoán quyền sở hữu. P1 và bản ghim không đổi.

`storage.recovery.export_ledger` lấy snapshot nhất quán của sổ xóa/thu hồi, ký bằng khóa đã có ngoài database. Sổ không chứa mật khẩu, mã TOTP, transcript hoặc media. Nó gắn instance_id của bộ dữ liệu và mốc chụp; giữ độc lập với backup được phục hồi. Thiếu/sai chữ ký, khác instance, sổ cũ hơn backup hoặc backup ngoài cửa sổ thử thì chặn.

`reconcile` chỉ nhận namespace test riêng `t_<uuid>`/`restore_<uuid>` trong `vetra_test`, từ chối public/live. Gate LOCKED chặn API và worker, vô hiệu lease cũ. Áp lại xóa, quyền, role và thu hồi KB; hủy phiên đăng nhập phục hồi, giữ counter TOTP mới hơn, khóa danh tính có thông tin xác thực đã thay đổi. Dọn hết hạn và kiểm tệp mồ côi/worker ghi muộn. Chỉ READY sau đối soát. Không phục hồi trực tiếp lên database đang phục vụ.

`PrivateObjects` là adapter filesystem riêng cho diễn tập, dùng namespace UUID ngoài web root. Nó kiểm biên đường dẫn, chặn symlink và ghi sau xóa, kiểm số tệp còn lại; marker hết hạn theo chính sách hữu hạn. Không mở endpoint truyền byte/Range hoặc kho S3. Bài `test_recovery.py` dùng pg_dump toàn schema thử, restore sang schema khác, sổ mới hơn và tệp thật trong thư mục tạm. Tài sản tạm không thuộc backup vận hành; tệp đặt lại trong bài thử mô phỏng bản sao sai chỗ/tệp muộn cần dọn.

## T024 · Hồi quy HTTP

Plugin `backend.tests.contract_probe` so payload thực với schema và đếm theo đúng 26 cặp method/path của ENG03. Report chỉ có template, vai trò, HTTP status và số lần; không có body/header/ID. Kiểm riêng CT01–09, gồm nguồn, quyền, phiên, cursor, rút đồng ý và thương lượng ops-v2.

`POST A/models/promote` có ranh giới hợp đồng và xác thực operator, trả 503 `MODEL_PROMOTION_NOT_ENABLED`; đánh dấu `x-availability: BLOCKED_OPERATIONS_APPROVAL`. Không lấy approved_by từ body làm phê duyệt server, không đổi gói hoặc điểm. Hồi quy ghi thao tác này là bị chặn, không coi là phát hành model thành công hay hoàn tất operations/001. Các kết quả thật, Range, tải A20 và quyết định thí điểm thuộc mốc sở hữu riêng.
