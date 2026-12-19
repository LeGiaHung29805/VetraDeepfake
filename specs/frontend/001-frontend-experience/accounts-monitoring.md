# Tài khoản và giám sát · frontend/001 · 17/12/2026

Đối chiếu [Workbench](../../../docs/prototypes/ENG03_Workbench_v4.4.html), [UI Workflow](../../../docs/prototypes/ENG03_05_UI_Workflow_v4.4.html), [tài liệu đối chiếu FIN-19](../../../docs/design/DOI_CHIEU_ENG02_FIN19.md), [spec](spec.md) và [HAX](../../../reports/hax.md). Đăng ký và giám sát theo người dùng mở rộng phạm vi prototype theo yêu cầu mới.

## Cách thử trong một tab

1. Mở #dang-ky, tạo biệt danh, tên đăng nhập và mật khẩu thử. Hoặc chọn Thử với Minh Anh tại #dang-nhap. Không dùng thông tin thật. Tải lại hoặc đóng tab đặt lại toàn bộ dữ liệu.
2. Từ #tai-khoan mở tình huống, trả lời Vee và chọn Xem kết quả. Trước khi chốt có thể đồng ý góp mã chủ đề vào thống kê. Có thể rút mã sau khi chốt.
3. Tại #admin trên Vite dev, chọn Dùng phiên quản trị mẫu. Người dùng → tìm tên → chọn dòng → mở một hồ sơ. Đối chiếu bốn bước tiếp nhận, phân tích, hội thoại và quyết định. Về Vệt để trở lại. Đăng xuất quản trị đóng phiên Admin. Đổi người xem cũng đóng phiên Admin.
4. Giám sát hệ thống → Sức khỏe dịch vụ. Lọc khoảng thời gian, xem ca hết thời gian diễn giải, thử mất tín hiệu giám sát và dừng bộ xử lý. Các sự cố trên màn hình này chỉ dùng để diễn tập.
5. Đăng xuất người dùng rồi thử mở lại mã hồ sơ cũ. Đăng nhập đúng tài khoản để tiếp tục. Xóa dữ liệu của tôi chỉ xóa hồ sơ, phản hồi và tùy chọn của người xem đó.

## Rà soát các luồng

| Phạm vi | Đã có trong giao diện thử | Giới hạn |
| --- | --- | --- |
| FR01–02 | Xem tệp riêng trên máy, phân biệt với mẫu. Cuối thư viện mẫu có luồng chờ, xử lý, hủy, lỗi, chạy lại và hoàn thành | Không gửi video riêng, không mô phỏng kết luận từ tệp riêng. Chờ backend/001 và thời hạn lưu thực |
| FR03 | Tách rủi ro làm theo yêu cầu và dấu hiệu video. Bản đồ khung đỉnh, chuỗi hình và tiếng xem ở Phân tích | Không suy diễn vùng giả. Chưa xác nhận khả năng hiểu với người dùng |
| FR04–05 | Sửa, bỏ qua, rút, xem lịch sử quyết định, lọc hồ sơ, xem trước bản tải, góp mã tùy chọn và phản hồi | Phiên trong bộ nhớ. Chưa có đồng bộ nhiều thiết bị |
| FR06 | Đăng nhập quản trị thử, các vai trò, đăng ký và quét nguồn, duyệt, phát hành kèm lý do, thu hồi, quay lui, phản hồi, mô hình, AgentOps và nhật ký | Chỉ S03 có nội dung quét mẫu mới. Không có quyền hay phát hành thật |
| FR07 | Điều hướng bàn phím, Escape, giảm chuyển động, giao diện nhỏ, nhãn và kiểm tra tự động | Cần thử trình đọc màn hình, thiết bị thật và người dùng |
| operations/001 | Người dùng, tóm tắt từng ca, mốc thời gian, gói, bản tri thức, lịch sử chốt, số lần gọi và lỗi, P95, độ phủ từng kênh, thử lại, trùng | Không có dịch vụ thu số liệu, replay máy chủ, calibration hoặc so sánh hiệu quả model ngoài mẫu |

## Quy ước dữ liệu

- 5 người dùng, 18 hồ sơ dựng sẵn. Khách có vùng dữ liệu riêng. Đăng ký chỉ tạo người dùng thường. Tài khoản thử giữ giá trị dẫn xuất PBKDF2 với salt riêng trong bộ nhớ. Cổng Admin và lựa chọn vai trò đều để diễn tập, không dùng làm xác thực thực tế.
- Tóm tắt ca chỉ hiển thị biệt danh, mã, chủ đề mẫu, mốc mở, điểm mẫu, số lần trả lời, gói và quyết định. Không phát lại tệp riêng, lời người dùng gõ hoặc mật khẩu. Góp mã chủ đề chỉ tính một lần cho mỗi hồ sơ đã chốt còn đồng ý. Xóa hồ sơ loại bỏ đóng góp.
- Khoảng quan sát theo lúc mở hồ sơ, có thể chọn toàn phiên hoặc 1, 6, 24 giờ. Số ca lỗi tính theo hồ sơ có ít nhất một lần hết thời gian. Số lần hết thời gian tính trên mọi lần chốt. P95 theo thứ hạng làm tròn lên, chỉ từ sự kiện giả lập gắn với hồ sơ dựng sẵn. Các ca mới không được tự gán độ trễ. Số liệu này không dùng để đánh giá chất lượng hệ thống.
