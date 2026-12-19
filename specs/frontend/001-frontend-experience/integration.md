# Ghép giao diện Vee với dịch vụ

19/12/2026 · Nhánh 001-vee-integration · Dữ liệu mẫu · [Bằng chứng](../../../reports/vee-integration.md).

## Luồng đang chạy

Mở HTTPS cùng nguồn tại https://127.0.0.1:8443/. App chọn HostedApp khi máy chủ gắn meta vetra-web. Tài khoản, lịch sử và hồ sơ dùng một workspace. Đường dang-nhap, dang-ky, tai-khoan, mau, lich-su và ho-so/{request_id} đều dùng cùng phiên cookie của 004. Bookmark may-chu mở lịch sử. Các lối vào vận hành, chuyên viên và quản trị tri thức nằm ở `/staff/`. Backend yêu cầu phiên STAFF, TOTP và vai trò phù hợp. User có trợ giúp, tùy chọn câu hỏi cho hồ sơ mới và tùy chọn hoạt họa.

Bản Vite cục bộ giữ DemoApp phục vụ thử ngoại tuyến. Trên HTTPS không khởi tạo kho tài khoản hoặc hồ sơ của DemoApp. Video riêng ở mục xem trên máy vẫn chỉ phát cục bộ theo phạm vi đã duyệt.

## Ánh xạ giao diện

| Thành phần | Nguồn dữ liệu và trách nhiệm |
|---|---|
| shared/api.ts | Cookie cùng nguồn, CSRF, Idempotency-Key, timeout, AbortSignal và lỗi an toàn |
| shared/workspace.ts | Phiên, danh sách phân trang, hồ sơ đang chọn, poll tuần tự, hủy đọc khi đổi trang và đóng dữ liệu cũ khi mất quyền |
| HostedAccount | Đăng ký, đăng nhập qua 004, yêu cầu mật khẩu tối thiểu 12 ký tự |
| HostedApp | Điều hướng và khung Vệt, thư viện mẫu, lịch sử cùng tài khoản |
| Verification | Điều phối phiên có version, idempotency và tải lại khi 409. Cấp dữ liệu cho ServiceCase qua render prop |
| ServiceCase | Bốn bước, Vee, nhập tự do, xác nhận, rút dữ kiện, chốt, mở sửa, lựa chọn diễn giải và góp mã |
| ServicePlayer | Ghép đúng nguồn từ manifest 005, các kênh bằng chứng và vòng đời URL blob |

## Câu hỏi và kết quả

Vee hiển thị nguyên câu hỏi do Session trả, gửi question_id trong Context khi trả lời nhanh. Không ánh xạ dữ kiện theo thứ tự của flow.ts. Ví dụ câu thứ ba mẫu 01 giữ ý nghĩa FIRST của backend. Bộ luật mẫu cục bộ không quyết định kết quả trực tuyến.

Khi chưa chốt, giao diện cho bổ sung và xác nhận, không hiện action thành kết luận. Mọi lần chốt dùng expected_version, client_event_id và lựa chọn include_explanation. Kết quả hiển thị action và lý do từ backend. Cảnh báo xin OTP hiện ngay, không chờ chốt. Khi AUTH trực tiếp, không tạo nút câu hỏi chủ động.

Điểm P1 được giữ trong chi tiết kỹ thuật của Tùy chọn hồ sơ. Lịch sử phân biệt bản đang bổ sung với bản đã chốt. Bản rút gọn chỉ có request_id, simulated, model_version, p1, revision, action và reason_codes. Không có lời nhập, tên tệp hoặc byte video.

## Video và quyền

Bản hiện hành chỉ nhận sáu MP4 tổng hợp đã ghim. Có thể tự mở bản mẫu công khai tương ứng sau khi kiểm SHA-256, R, phiên bản, ID đoạn và thời lượng qua 005. Chọn tệp khác sẽ bị từ chối trước khi tạo URL phát. Chọn lại tệp không tải dữ liệu lên hoặc gia hạn tài sản. Đổi hồ sơ, ẩn trang và unmount giải phóng blob. Trước mỗi lần ghép kiểm lại quyền và manifest.

Ba phạm vi video, chat và training cùng lịch sử quyền lấy từ 004. Góp mã khi chốt tách biệt với các phạm vi này, có kiểm phiên bản và thông báo. Không mở truyền byte từ xa, quyền chuyên viên, agent hay huấn luyện.

## Nghiệm thu

Frontend/001 T005, T011, T016–T020 được nối trên đường mẫu. T009 và T010 đã có luồng gửi mẫu, chờ, poll và xóa, còn tiếp nhận tệp thật theo điều kiện 010. T015 và T027 tiếp tục đối chiếu phần probe, toàn bộ hợp đồng và các dịch vụ chưa mở. Không đánh dấu toàn bộ giao diện đã nghiệm thu trên video thật. T026 còn kiểm trình đọc màn hình và người dùng thật.

Hai bài Chromium HTTPS hiện kiểm khung mới và vận hành. Bộ frontend ngoại tuyến tiếp tục kiểm bản Vite. Xem hướng dẫn trong backend/RUNBOOK.md và frontend/README.md.
