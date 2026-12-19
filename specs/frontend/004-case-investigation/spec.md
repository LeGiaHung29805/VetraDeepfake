# frontend/004 · Điều tra hồ sơ

18/12/2026 · Đã kiểm tích hợp vận hành trên mẫu HTTPS · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P1

Người vận hành mở chi tiết mà không mất bộ lọc. Chuyên viên chỉ xem phần đã cấp quyền.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Tách Tổng quan, Video, Âm thanh, Hội thoại và AI Trace. Giữ mã, gói và phiên bản từng lần chốt. Xuất tóm tắt theo danh sách trường cho phép.
- FR-02 · Tách quyền theo chủ, mục đích, hồ sơ và lần chốt. Thiếu bằng chứng thì hiển thị lý do. Không suy ra điểm từ phần dữ liệu thiếu.

## Key Entities

Hồ sơ có mã riêng, liên kết chủ và phiên bản phân tích. Mỗi lần chốt tham chiếu bản phân tích bất biến. Giao diện không truyền tệp hoặc lời nhập vào nhật ký.

## Success Criteria

- SC-01 · Mở ca từ danh sách đã lọc, dùng Escape quay lại. Vai trò vận hành không có trình phát, lời thoại, câu trả lời hay URL media trong bản xuất.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Các lần chốt không làm thay đổi điểm kỹ thuật.

## Assumptions

Phụ thuộc backend/006. Thử bằng dữ liệu tổng hợp trước. Không dùng sự đồng ý cải thiện mô hình thay cho quyền xem xét thủ công.

## US2 · Nối phân trang backend/006

FR-03 · Giữ bộ lọc và trang khi mở/đóng chi tiết hoặc đọc lại quyền. Có Trang trước/Trang sau; Làm mới tạo tập tìm kiếm mới, đổi bộ lọc trở về trang đầu. Hiển thị mốc đọc và hạn của tập, phân biệt hết hạn với danh sách rỗng. Không lưu cursor qua tài khoản hoặc vào localStorage/URL. Giữ bộ lọc vừa yêu cầu khi tìm bị lỗi để Làm mới thử lại đúng ý định. Khi chi tiết trả 404 nhưng danh sách còn quyền, đóng chi tiết và giữ danh sách; 401/403 vẫn xóa dữ liệu cũ. Phân biệt lỗi tải với tìm hợp lệ không có kết quả.

SC-03 · Với 43 ca trùng thời điểm, chèn ca mới/xóa/đổi chủ sau trang đầu: đi đủ các trang còn quyền trong tập gốc, không ghép ca mới; Escape giữ trang 2. Cursor hết hạn phải bỏ dữ liệu cũ, cho tìm lại. Mất vai trò phải đóng chi tiết và danh sách. Kiểm 360/768/1440 px qua HTTPS theo [006 US2](../../backend/006-case-investigation/integration.md).
