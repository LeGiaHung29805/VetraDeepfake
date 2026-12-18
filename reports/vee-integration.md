# Ghép Vee với backend

19/12/2026 · Nhánh 001-vee-integration · [Phạm vi](../specs/frontend/001-frontend-experience/integration.md).

Đã đưa khung Vee bốn bước vào bản HTTPS. Tài khoản và lịch sử dùng backend 004/001, hỏi và chốt dùng 002, bằng chứng dùng 005, vận hành giữ 006. Câu hỏi, ID và quyết định được lấy từ máy chủ. Không thay luật backend hoặc triển khai agent và training.

| Kiểm tra | Quan sát |
|---|---|
| Đăng nhập và đổi chủ | Cùng một phiên trên trang chủ, tài khoản và lịch sử. B không mở được hồ sơ A. Đăng xuất ở một tab đóng hồ sơ tại tab khác |
| Bốn bước | Không công bố action khi đang hỏi. Kết quả hiện sau khi chốt. Có thể mở sửa, rút dữ kiện và chốt lại |
| Nhập tự do | API propose trước, confirm sau. Dữ kiện chưa xác nhận không trở thành tự khai |
| Câu hỏi | Gửi đúng question_id và version. AUTH trực tiếp có 0 câu chủ động, cảnh báo OTP xuất hiện ngay |
| Quyền và phản hồi | Bật, rút quyền qua API. Phản hồi SEGMENT dùng ID trong manifest. Có biên nhận |
| Giải thích và xuất | Có thể tắt include_explanation. Bản rút gọn có bảy trường cố định, không có văn bản tự do |
| Video | Cả sáu mẫu. Tua mẫu 01 đến giây 6. Mẫu 08 thiếu tiếng không có đoạn giả. Tệp sai digest bị chặn, không POST khi ghép tại máy |
| Tải lại | Đọc lại phiên và kết quả đã chốt từ database. Mã hồ sơ không thay đổi |
| Giao diện | Đã xem ảnh 360, 768 và 1440 px. Giữ video và chat theo bố cục mới, không cuộn ngang toàn trang |

Hai bài Chromium HTTPS trên PostgreSQL vetra_test đạt trong 123,79 giây. Bài người dùng thử sáu mẫu, tài khoản, chốt và mở sửa, quyền, phản hồi và bản rút gọn. Bài vận hành kiểm lọc, trace, tải JSON, mất quyền và ba độ rộng. Ảnh nằm tại artifacts/vee-integration/. Các mẫu và tài khoản trong schema kiểm thử được dọn khi kết thúc.

Đã mở thêm một tài khoản xem thử cục bộ và hồ sơ mẫu 01 trên cụm phát triển để người dùng xem giao diện trong trình duyệt. Thông tin đăng nhập chỉ lưu tại thư mục riêng của cụm, ngoài Git.

Mã ứng dụng đang dùng dữ liệu tổng hợp. Suy luận trên video thật và các dịch vụ còn hoãn giữ nguyên phạm vi. Đã push nhánh 001-vee-integration tại 1e36535 và merge vào develop tại 0a8fc41 theo yêu cầu người dùng. main giữ nguyên 165d326. Các nhánh mới dùng feature/ hoặc fix/ theo Agent.md và skill vetra-feature-branch.

Đã kiểm thêm lịch sử 13 hồ sơ qua hai trang 12+1 và mở lại hồ sơ cũ sau tải trang. npm test qua tại 360/768/1440 px, build TypeScript/Vite, Ruff, Prettier và git diff --check đều đạt. Không có thay đổi trong backend/app, training hoặc specs/agent.
