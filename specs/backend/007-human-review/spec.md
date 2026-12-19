# backend/007 · Tiếp nhận và phản hồi chuyên viên

19/12/2026 · TESTED_SYNTHETIC · Đã nối dịch vụ và frontend bằng chat đã xác nhận; chuyên viên dựng có TOTP. Media từ xa vẫn chờ 005. · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P3

Chủ hồ sơ xin đánh giá độc lập sau khi chốt và xem ý kiến theo đúng revision.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Tối đa một yêu cầu hoạt động cho mỗi lần chốt. Tiếp nhận nguyên tử. Chỉ chuyên viên được giao có quyền đọc theo từng phạm vi. Hoàn tất, hủy, mở lại hoặc rút hết quyền làm đóng truy cập.
- FR-02 · Tách quyền media và chat của chuyên viên theo bản chốt. Ý kiến phải có mã lý do, không thay đổi điểm hay phát hành tri thức.

## Key Entities

Lần chốt, quyền hiện hành, phân công và ý kiến có cấu trúc.

## Success Criteria

- SC-01 · Hai người nhận cùng lúc chỉ một người thắng. Gửi lại cùng khóa không sinh phản hồi thứ hai. Rút video vẫn cho đọc chat nếu còn quyền. Chốt lại không nhận nhầm ý kiến cũ. P1 không đổi.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Kết quả có mã lý do hợp lệ. Không đổi P1 hoặc phát hành tri thức.

## Điều kiện tích hợp

Dùng quyền 004, tài sản 005, chốt 002 và danh sách 006. Kiểm chung với frontend/006.

[Hợp đồng 004–008](../contracts-v2.md) · [Ca nghiệm thu](../contract-tests.md)

## US2 · Nhận ca khi chủ hồ sơ đang sửa (P3)

Chuyên viên cần biết chính xác bản nào đang được giao và dừng ngay khi chủ hồ sơ mở sửa hoặc rút quyền.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-03 | Chỉ nhận yêu cầu cho bản chốt hiện hành có ít nhất một phạm vi xem còn dùng được. Đóng rồi không nhận lại cùng bản. Sau hủy có thể gửi yêu cầu mới nếu còn điều kiện. | SC-03 · Hai người cùng nhận thì đúng một người thắng. Mất nguồn xem cuối cùng khiến yêu cầu đang mở bị hủy, kể cả khi training còn bật. |
| FR-04 | Chỉ người được giao mới được chốt nhận định có cấu trúc. Phản hồi tới đúng bản, thông báo một lần. | SC-04 · Đua resolve với reopen hoặc xóa cho một thứ tự hợp lệ duy nhất. Nếu resolve thắng, kết quả đóng nằm ở bản cũ. Nếu hủy thắng thì không có phản hồi muộn. |

Đối chiếu RV01–05, DB07, CT04 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).

[Phạm vi tích hợp và điểm mở rộng](integration.md) · [Bằng chứng kiểm thử](../../../reports/backend-007.md).
