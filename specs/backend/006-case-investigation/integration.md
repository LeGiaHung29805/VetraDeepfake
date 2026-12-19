# Backend/006 US2 · Tìm kiếm, phân trang và xuất tóm tắt

[Spec](spec.md) · [Plan](plan.md) · [Tasks](tasks.md) · [Báo cáo](../../../reports/backend-006-pagination.md)

## Tập hồ sơ và thay đổi quyền

GET `/api/v1/admin/cases` lọc theo tổ chức, chủ giả danh, tiền tố mã, khoảng mở nửa mở, tình huống, trạng thái, hướng dẫn và timeout trước khi chốt tập ID. Thứ tự giảm dần `(opened_at, request_id)`; ID nội bộ không đi vào các hàng phản hồi. Hai lượt gửi cùng clip vẫn là hai hồ sơ. `opened_count` đếm hồ sơ và `finalized_count` đếm riêng từng lần chốt ở danh sách người dùng.

Lần đọc đầu ghi tập ID, chủ và mốc mở vào PostgreSQL bằng một `INSERT … SELECT` có giới hạn. Tập thành viên này là ranh giới tiếp nhận: ca chèn sau, kể cả trùng timestamp hoặc backdate, không thể gia nhập tập cũ. Không giữ transaction hay kết nối database giữa hai yêu cầu. Snapshot dùng được qua nhiều tiến trình API cùng cấu hình, không phụ thuộc cache trong bộ nhớ.

Mỗi trang vẫn đọc lại quyền STAFF/operator, tổ chức, trạng thái chủ, chủ gốc của thành viên, trạng thái xóa/hết hạn và bộ lọc hiện hành. Snapshot không lưu kết quả kỹ thuật, hướng dẫn, quyền hoặc nội dung riêng. Ca mất điều kiện bị loại, không được khôi phục từ snapshot; quyền bị rút chặn cả chi tiết và tải xuống. Thay đổi quyết định hiển thị dữ liệu hiện hành, không sửa P1. Không công bố tổng số cố định vì quyền có thể thay đổi.

## Hợp đồng mở rộng

Giữ bốn đường đọc và chín trường của bản xuất cũ. Chỉ danh sách **cases** thêm `cursor` tùy chọn (20–2048 ký tự). Phản hồi gồm `items`, `truncated`, `page_cursor`, `next_cursor` nullable, `as_of` và `snapshot_expires_at`. `truncated` cho biết còn trang, không biểu thị một danh sách hoàn chỉnh đã bị cắt mất.

Cursor dùng HMAC và Fernet có sẵn của dự án, giữ kín ID nội bộ và ràng buộc phiên bản mục đích, snapshot/mốc đọc, ranh giới keyset, tài khoản, tổ chức, realm, tập vai trò/grant đang hiệu lực, bộ lọc đã chuẩn hóa và kích thước trang. Timestamp lọc chuẩn UTC, tiền tố mã viết thường. `page_cursor` cho phép đọc lại trang hiện tại mà không tạo tập mới; `next_cursor` đi tiếp trong cùng tập. Đổi bộ lọc hoặc cỡ trang phải bắt đầu lại không có cursor.

| Trường hợp | HTTP/code |
|---|---|
| Cursor bị sửa, sai phạm vi, mất grant hoặc snapshot hết hạn | 400 CURSOR, sau kiểm quyền hiện hành |
| Không có quyền operator | 403 ROLE_REQUIRED; phiên không hợp lệ trả 401 |
| Cursor/bộ lọc sai schema | 422 INVALID_BODY |
| Tập kết quả quá 10.000 ca | 422 SEARCH_TOO_BROAD; rollback toàn snapshot, yêu cầu thu hẹp lọc |
| Quá 32 snapshot còn hạn hoặc tổng 120.000 thành viên snapshot mỗi operator | 429 SEARCH_LIMIT, Retry-After tới hạn gần nhất |
| Chi tiết/bản xuất ngoài phạm vi, đã xóa hoặc hết hạn | 404 NOT_FOUND |

Snapshot hết hạn sau 10 phút. Lật trang/đọc lại không gia hạn. Advisory lock theo operator giữ cả giới hạn số tập và ngân sách thành viên khi nhiều yêu cầu tạo tập đồng thời. Tối đa 32 tập nhỏ nhưng tổng không quá 120.000 thành viên, giữ nguyên mức lưu tối đa cũ 12 × 10.000. Vượt ngân sách rollback nguyên tử; Retry-After chờ đủ số tập cũ hết hạn để lần tìm mới vừa ngân sách. Sweep xóa snapshot hết hạn và cascade thành viên; lần tìm mới cũng dọn snapshot hết hạn của chính operator. GET `/users` giữ `{items,truncated}`, mặc định 20, tối đa 100 và yêu cầu lọc hẹp khi còn kết quả; không tuyên bố đã có phân trang người dùng.

## Migration m12 và tóm tắt

`investigation_snapshots` giữ phạm vi, MAC bộ lọc/grant, cỡ trang và hạn không quá 10 phút theo CHECK; `investigation_snapshot_items` giữ snapshot, request, chủ và mốc mở, UNIQUE(snapshot_id,request_id) chống lặp thành viên. FK xóa dây chuyền theo snapshot, hồ sơ và chủ. Có chỉ mục hạn, chủ snapshot, request/thành viên; dùng lại `org_history` của m01 cho `(org_id,created_at DESC,request_id DESC)` của hồ sơ sống, không tạo trùng. App được tạo/đọc snapshot và xóa header để dọn hết hạn, không được UPDATE; worker không có quyền hai bảng mới. Purge được đọc/xóa. Không đổi dữ liệu P1, consent, bản chốt hoặc agent/training. Schema có thêm hai bảng; tổng public khi nâng từ m11 là 72 bảng, gồm `alembic_version`.

Bộ chọn trường tại `backend/app/history/summary.py` dành cho tái sử dụng giữa các đường xuất; kiểm quyền vẫn thuộc từng đường đọc, không tự mở thêm endpoint/quyền cho chủ. Truy vấn và model phản hồi cùng dùng danh sách chín trường cho phép. Không chọn tên tệp, mã người dùng, transcript, chat, URL, đường dẫn kho hoặc thông tin đăng nhập, kể cả operator đồng thời có quyền chuyên viên. Quyền xem xét thủ công không mở rộng bản xuất vận hành. Tệp đã tải ra máy nằm ngoài quyền thu hồi của server.

Model OpenAPI dùng tên riêng `CaseExportSummary`, tránh trùng `Summary` lịch sử của ENG03. Kiểm hợp đồng đối chiếu cả tập trường/schema và JSON thực trả về; không đổi schema baseline để giải quyết xung đột tên.

## Frontend và nghiệm thu

Operator giữ bộ lọc, trang và cursor trong tab; có Trang trước/Trang sau, mốc đọc/hạn và Làm mới để lấy ca mới. Escape đóng chi tiết mà không đổi trang. Kiểm định kỳ/focus đọc lại đúng trang; đổi chủ đóng chi tiết cũ. Cursor hết hạn hoặc lỗi quyền xóa dữ liệu cũ trên UI trước khi yêu cầu tìm lại. Đổi tài khoản, ẩn trang hoặc logout xóa trạng thái xem. Không lưu cursor vào localStorage hoặc URL.

OP01–02/SC03–04/A21/CT05/CT09 được đối chiếu tại `backend/tests/test_case_pagination.py`, `test_case_pagination_browser.py`, `test_case_investigation.py`, `tests/contracts/test_case_search_schema.py` và Chromium `frontend/tests/operator-pagination.mjs`. Dữ liệu tổng hợp, không suy ra chất lượng mô hình hoặc tải sản xuất. Kết quả thực tế ghi trong báo cáo trước khi đóng T004–T006.
