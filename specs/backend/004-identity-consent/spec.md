# backend/004 · Tài khoản và quyền theo mục đích

18/12/2026 · [Trạng thái triển khai](../../../reports/backend-009-004.md) · Đã kiểm cục bộ trên dữ liệu dựng. [Cách chạy](../../../backend/RUNBOOK.md).

18/12/2026 · Quyền theo hồ sơ · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P0

Người dùng đăng ký, đăng nhập, xem quyền đang cấp và rút quyền riêng từng hồ sơ.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền phải chặn lần đọc tiếp theo. Kiểm đóng màn hình chuyên viên cùng 007.

## Requirements

- FR-01 · Tách phiên người dùng và nhân viên. Đăng ký chỉ cấp vai trò user. Chính chủ cấp hoặc rút media, chat, training bằng phiên bản kỳ vọng. Góp mã khi chốt có biên nhận riêng theo US2. Mặc định từ chối và lưu biên nhận. Không cấp quyền đọc từ training.
- FR-02 · Kiểm chủ và phiên đăng nhập trước khi đọc cả lịch sử quyền. Sau đăng xuất, thao tác phát lại phải xác thực lại và kiểm quyền hiện tại.

## Key Entities

Danh tính, phiên đăng nhập, phạm vi quyền và biên nhận theo hồ sơ.

## Success Criteria

- SC-01 · A chỉ cấp media, chuyên viên được giao chỉ lấy được tham chiếu media. B không thể cấp thay. Rút quyền rồi thử xin lại tham chiếu tài sản phải bị chặn. Truyền byte do 005 kiểm riêng ở EV02. Đăng xuất vô hiệu phiên cũ.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Các lần chốt không làm thay đổi điểm kỹ thuật.

## Điều kiện tích hợp

Bắt đầu xác thực với 009 trước 001. Nối quyền vào R sau khi có đường nhận hồ sơ của 001. Đối chiếu frontend/005.

[Hợp đồng 004–008](../contracts-v2.md) · [Ca nghiệm thu](../contract-tests.md)

## US2 · Rút quyền sau khi chốt (P0)

Chủ hồ sơ muốn biết lần cấp quyền nào còn hiệu lực và có thể rút riêng việc góp mã sau khi đã xem kết quả.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-03 | Quyền media, chat và training của màn hình riêng tư tách khỏi lựa chọn góp mã khi chốt. Mọi thay đổi có phiên bản thông báo và biên nhận. | SC-03 · Cấp và rút mỗi mục đích độc lập. Bật training không mở nội dung. Rút góp mã còn 0 đóng góp dù gửi lại thao tác chốt trước đó. |
| FR-04 | Đổi tài khoản, đăng xuất hoặc thu hồi quyền nhân viên phải kết thúc truy cập cũ, kể cả liên kết mở sẵn. | SC-04 · Phiên user không vào cổng nhân viên. Thử một lần mất vai trò giữa hai yêu cầu và truy vấn chéo tổ chức đều bị chặn. |

Đối chiếu ID01–05, DB07, CT01, CT06–07 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).
