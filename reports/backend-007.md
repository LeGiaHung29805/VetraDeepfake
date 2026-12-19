# Backend/007 và frontend/006

19/12/2026 · Nhánh feature/007-human-review từ develop 742ca0d · Kiểm bằng dữ liệu tổng hợp trên Windows, Python 3.12, PostgreSQL 15.14 và Chromium HTTPS cục bộ. [Phạm vi và thiết kế](../specs/backend/007-human-review/integration.md).

## Kết quả

**TESTED_SYNTHETIC · 100 ca riêng biệt đã được kiểm thành công.** Bộ hồi quy 99 ca ban đầu có 84 qua, 15 cần sửa. Đã kiểm lại cả 14 ca ảnh hưởng SQL trong 133,45 giây; kiểm riêng toàn bộ 4 ca hợp đồng qua trong 11,22 giây, gồm ca kiểm kê đường dẫn còn lại và một ca chống trùng schema mới. Không cộng lần chạy lại thành ca mới. Log cục bộ tại artifacts/backend-007-pytest.txt và backend-007-recheck.txt.

Nhóm Chromium mới đã qua cả trong lượt kiểm lại, cùng hai luồng HTTPS Vee và vận hành ở hồi quy. Frontend build, npm test tại 360/768/1440 px, Ruff, Prettier và 42 checksum gốc đều qua. Hai database vetra và vetra_test đã nâng m07; có bản sao vetra ngoài Git tại thư mục hồ sơ người dùng. Bản HTTPS cục bộ đã khởi động lại; kiểm tệp build, OpenAPI mới, schema Review gốc và từ chối hàng chờ ẩn danh.

| Mã | Quan sát và bằng chứng |
|---|---|
| RV01, SC-01, SC-03 | Hai lệnh tạo cùng revision cho một yêu cầu; hai chuyên viên cùng nhận cho đúng một người thắng. Gửi lại cùng khóa không tạo thêm yêu cầu hoặc thay người nhận. [Kiểm API](../backend/tests/test_human_review.py), [đua](../backend/tests/test_review_races.py) |
| RV02, SC-02 | Chủ B, operator, reviewer tri thức, chuyên viên khác và tổ chức khác bị chặn. Hàng chờ chỉ có năm trường tối thiểu. Chat không có lời nhập, bản nháp, transcript hoặc khóa kho. Không nhận role, tổ chức, người xử lý hoặc nhận xét tự do từ client |
| RV03, SC-04 | Hai resolve cùng khóa cho một outcome, một REVIEW_CLOSED và cùng kết quả. Chỉ nhận outcome/reason trong danh sách. Sau CLOSED không đọc chat. P1 vẫn 0,79, không sửa snapshot hoặc phát hành tri thức |
| RV04, CT04 | Đua resolve với reopen hoặc xóa cho một thứ tự hợp lệ: resolve trước thì CLOSED thuộc bản cũ; hủy trước thì không có outcome muộn. Hồ sơ xóa không đọc lại được |
| RV05, DB07 | Rút media giữ chat có dữ kiện. Với adapter media dựng, rút chat giữ phân công khi media còn dùng được; rút nguồn cuối hủy cả khi training còn bật. Đây là kiểm trạng thái và quyền trên nguồn dựng, chưa chứng minh đọc byte từ xa |
| Hết hạn và mất vai trò | Quyền đọc bị chặn trên từng API. Lịch sử/hàng chờ và sweep ghi CANCELLED cho phân công mất vai trò hoặc phiên hết hạn. Sau hủy có thể xin lại bằng ID mới khi đủ nguồn; CLOSED không xin lại cùng bản |
| Hợp đồng | Schema mới dùng HumanReview*, giữ nguyên toàn bộ component ENG03 và kiểm đúng sáu đường dẫn/bảy thao tác bổ sung. [Kiểm schema](../tests/contracts/test_human_review_schema.py), [kiểm kê](../tests/contracts/test_backend_compatibility.py) |
| Nâng schema | Tạo review tại m06, nâng head hai lần, đối chiếu nguyên lịch sử và kiểm nhận ca. m07 bổ sung chỉ mục, không sửa bản chốt, quyền hoặc thời hạn |
| Frontend/006 T003 | [Chromium](../frontend/tests/human-review.mjs) dùng phiên chủ và STAFF/TOTP riêng: xin, nhận, rút quyền, gửi lại, nhận định có cấu trúc, tải lại, chốt mới và chặn phản hồi cũ. Kiểm giữ lựa chọn sau tải lại quyền. Đã xem ảnh 360/768/1440 px, không cuộn ngang |

Ảnh cục bộ tại artifacts/review-007/: reviewer-{360,768,1440}.png và owner-{360,768,1440}.png. Tài khoản TOTP và mọi hồ sơ kiểm thử nằm trong schema tạm và được dọn sau kiểm. Không tạo tài khoản nhân viên mặc định trên cụm phát triển.

## Giới hạn

Nguồn triển khai hiện tại là chat đã xác nhận. Media tại máy không phải nguồn chuyên viên từ xa. Chỉ mở adapter đọc byte khi backend/005, chính sách lưu và EV01–04 đủ điều kiện; EV02 và EV04 qua HTTP chưa được nghiệm thu ở đây. Không nhận video thật hoặc đánh giá chất lượng chuyên viên/mô hình. Chưa gửi thông báo ra ngoài; outbox chỉ chứa tham chiếu, giao diện đọc trạng thái mỗi 15 giây và khi quay lại. Hàng chờ có limit/truncated, chưa có cursor.

Agent và training giữ nguyên. Nhánh để người dùng review, chưa commit, push hoặc merge.
