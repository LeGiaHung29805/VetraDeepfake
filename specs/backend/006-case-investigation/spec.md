# backend/006 · Danh sách người dùng và điều tra ca

20/12/2026 · TESTED_SYNTHETIC · US1–US2, m12 và frontend. [Bằng chứng](../../../reports/backend-006-pagination.md). · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P2

Người vận hành tìm đúng hồ sơ, theo dõi các lần chốt và xuất tóm tắt không có dữ liệu riêng.

Kiểm độc lập với người vận hành của hai tổ chức A và B. Ca thuộc A, người vận hành của B không được mở. Mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Lọc theo thời điểm mở, mã giả danh, mã tình huống, rủi ro và lỗi. Chi tiết gắn trace, gói và bản phát hành. Không trả raw transcript, đường dẫn kho, nhận diện, thông tin đăng nhập hoặc câu trả lời.
- FR-02 · Tra cứu theo tổ chức và mục đích vận hành. Hiển thị bản ghim và từng lần chốt, giữ P1 rỗng khi không đủ điều kiện đo. Không tự cấp quyền chuyên viên.

## Key Entities

Chủ giả danh, tóm tắt hồ sơ, lần chốt và dấu vết đã lược.

## Success Criteria

- SC-01 · Hai ca cùng clip có hai mã độc lập. Danh sách chỉ trả ca còn quyền theo bộ lọc. Kiểm phân trang ở SC-03. Xuất trước và sau thu hồi đều không có URL media. Ca đã xóa không còn trong chỉ mục.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Thiếu phép đo trả P1 rỗng. Không mở quyền chuyên viên.

## Điều kiện tích hợp

Cần 001, 004 và bản chiếu chốt của 002 để có đầy đủ lịch sử. Có thể thử danh sách trước bằng hồ sơ dựng theo frontend/004.

[Hợp đồng 004–008](../contracts-v2.md) · [Ca nghiệm thu](../contract-tests.md)

## US2 · Lật trang và xuất tóm tắt có giới hạn (P2)

Người vận hành cần truy lại đúng ca khi nhiều người gửi cùng clip và nhiều ca mở cùng thời điểm.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-03 | Tìm trên mã giả danh trong tổ chức, lọc trước phân trang, phân biệt lần mở và lần chốt. Ca mới không làm xô lệch trang đang xem. | SC-03 · Mở hai trang trùng timestamp rồi thêm ca. Không lặp hay thiếu ca còn quyền trong tập ban đầu. Cursor đổi bộ lọc hoặc tổ chức bị từ chối. |
| FR-04 | Xuất tóm tắt dùng danh sách cho phép, loại mọi nội dung riêng dù vai trò khác đang được xem tệp. | SC-04 · Quét bản xuất trước và sau khi rút quyền, có 0 chuỗi đánh dấu trong tên tệp, chat, transcript và URL. Ca xóa biến mất cả khi lật trang cũ. |

Đối chiếu OP01–02, A21, CT05, CT09 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).
