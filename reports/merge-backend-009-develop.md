# Merge backend/009 local review vào develop

20/12/2026 · Theo yêu cầu người dùng, ghép `fix/backend-009-local-retention-review` tại `7df9840` vào develop đang ở `3a06f67`. Nhánh nguồn bao gồm nền T021–T024 tại `f6c5757`. Thực hiện trong worktree `backend-009-develop-merge`, không chuyển nhánh hoặc bỏ thay đổi ở cây làm việc E của người dùng.

## Giải quyết tích hợp

- Hợp nhất nội dung hai nhật ký bàn giao/kinh nghiệm của cả hai phía.
- HostedApp giữ vỏ User/STAFF, skip link, trợ giúp và tùy chọn Vee của develop; bổ sung hộp thông báo hạn lưu, tiến độ và danh sách biên nhận của nhánh nguồn.
- Kiểm HTTPS phát hiện một hàng hạn lưu mới làm nút chốt bị đẩy khỏi viewport 320×640. Với hồ sơ đã xử lý, chi tiết hạn được đưa vào **Tùy chọn hồ sơ → Thời hạn lưu của hồ sơ**; thông báo trước gửi và hạn ở màn hình đang xử lý vẫn có. Khôi phục bố cục ba hàng của luồng Vee mà không ẩn chức năng hạn lưu. Bài retention được cập nhật để kiểm đúng lối vào này.
- Kiểm StrictMode và đọc lại hồ sơ đồng thời phát hiện phản hồi mở phiên/chốt bị bỏ qua. Việc tự mở phiên chuyển về cùng lifecycle với bộ đọc Verification; dùng khóa chống lặp sẵn có khi hiệu ứng dev chạy hai lần. Đổi object profile hoặc metadata initial không hủy lệnh đang xử lý khi ID/CSRF vẫn giữ nguyên. Focus không xóa kết quả của lệnh đang chạy. Bài HTTPS chặn tạm request finalize, ép refresh profile rồi cho lệnh tiếp tục để kiểm chính tình huống này. Không đổi chính sách quyết định hoặc cách tính P1.
- Không có thay đổi training hoặc specs/agent so với develop trước merge; giữ các commit M1 đang có trên develop. Không sửa các migrations cũ; m11 đến cùng nhánh nguồn. Không chạy migration public trong lượt merge.

## Kiểm tra

Lượt tích hợp ban đầu **32 passed, 1 failed trong 268,37 giây**. Ca thất bại là test_website phát hiện nút Xem kết quả nằm ngoài màn hình nhỏ. Sau xử lý bố cục và lifecycle, hai luồng bị ảnh hưởng kiểm lại **2/2 đạt trong 268,34 giây**, gồm năm viewport của luồng Vee đầy đủ, refresh trong khi finalize và 23 biên nhận qua split HTTPS/StrictMode đến VERIFIED. Tổng **33 ca riêng biệt đã đạt qua các lượt**, không cộng trùng ca retention hoặc coi lượt đầu là toàn xanh. Các lượt chẩn đoán lỗi UI trước bản sửa cuối không dùng để ghi đạt.

Một lượt kiểm lại bị lỗi setup do PostgreSQL 55439 đã dừng sau ngắt tiến trình. Log ghi đóng đột ngột; dùng pg_ctl khởi động đúng data directory có sẵn, giữ cấu hình loopback/cổng và để PostgreSQL tự phục hồi WAL. Hai DB trở lại READY, không initdb, restore backup, đổi mật khẩu hoặc chạy migration public. Sau đó mới chạy lượt xác nhận cuối.

Frontend typecheck/build sau chỉnh bố cục đạt; npm test ở 360/768/1440 và bốn bài cấu hình HTTPS đều đạt. Ruff và 42 tệp tham chiếu gốc đạt. Kiểm Prettier dùng end-of-line auto để tương thích checkout CRLF trên Windows theo .gitattributes, không đổi cấu hình Git chung hoặc định dạng lại các tệp ngoài phạm vi.

Hiện vật PostgreSQL/Chromium thuộc schema thử riêng và `artifacts/merge-009/`. Kiểm trực tiếp cây merge, không lấy kết quả chạy ở nhánh fix làm bằng chứng tích hợp. [Báo cáo nền](backend-009-completion.md) · [Báo cáo sửa local](backend-009-local-review.md).

## Bàn giao Git và dịch vụ

Chỉ push develop; giữ nhánh fix để tra cứu. Main trước merge là `165d326a87ac73559f683b6b20a22e61f5e72878`, không merge/push main. Sau push xác minh SHA remote và detached HEAD để nhả develop theo Agent.md.

Sau lần ngắt tiến trình, các preview cũ cũng đã dừng. Đã khôi phục cặp [frontend 5180](https://localhost:5180/#mau)/API 8452 từ chính worktree merge để tiếp tục review mã develop; chỉ bind loopback và dùng chứng chỉ có sẵn. Kiểm ghi/xóa vẫn dùng headless/schema cô lập; không dùng Chrome cá nhân. Các địa chỉ/PID trong báo cáo nhánh fix là lịch sử, cần kiểm listener hiện tại trước khi thao tác.
