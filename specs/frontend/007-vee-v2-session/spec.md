# Frontend 007 · Phiên Vee trên trang hồ sơ

**Trạng thái · Đã duyệt phạm vi hồ sơ mẫu**

**Nhánh triển khai · `feature/frontend-007-vee-v2-session`**

[API phiên đã triển khai](../../agent/001-agent-orchestration/contracts/session-api.md) · [Luồng hồ sơ hiện hành](../001-frontend-experience/integration.md) · [Kế hoạch](plan.md) · [Việc triển khai](tasks.md)

## Phạm vi đề nghị

Trên trang chi tiết video, người xem có thể mở phiên xác minh Vee đã lưu, xem kết quả kỹ thuật riêng và trả lời câu hỏi có cấu trúc. Đề xuất triển khai thử trên luồng hồ sơ mẫu bằng chế độ cấu hình rõ ràng. Mở rộng cho video thật còn phụ thuộc hỗ trợ tiếp nhận, nguồn căn cứ và nghiệm thu tương ứng. Vee dùng lời hướng dẫn cục bộ trong mốc này.

## Luồng sử dụng và nghiệm thu

### US1 · Xem kết quả và bắt đầu xác minh

Là chủ hồ sơ, tôi muốn xem tình trạng phân tích và hướng dẫn xác minh riêng để biết bước tiếp theo.

1. Khi video đang chạy, trang hiển thị trạng thái chờ. Nếu có căn cứ khẩn, ưu tiên hiển thị PAUSE. Khi [API báo knowledge_deferred](../../agent/001-agent-orchestration/contracts/session-api.md#cảnh-báo-pause-trước-khi-đọc-thẻ), hiển thị ngay cảnh báo rồi đọc thẻ ở nền. Lỗi tra thẻ không được gỡ cảnh báo. Lệnh mới hủy đọc nền và mất quyền thì ẩn toàn bộ hồ sơ.
2. Khi P1 sẵn sàng, giao diện hiện kết quả và phiên bản mô hình theo phản hồi server. Với kết quả thiếu kênh hoặc ABSTAIN, trường điểm còn thiếu hiển thị giải thích theo dữ kiện sẵn có.
3. Trước khi tạo phiên, người xem có thể chọn chủ đề mã xác thực, thanh toán, cài ứng dụng, yêu cầu chia sẻ màn hình trong tình huống hỗ trợ chưa xác minh, hoặc tiếp tục với dữ kiện hiện có. Chọn chủ đề chỉ mở câu nếu đủ điều kiện. Tải lại một phiên đã tạo sẽ mở phiên đó.

### US2 · Trả lời và xem lại hướng dẫn

Là người xem, tôi muốn hiểu vì sao Vee hỏi và thấy rõ điều gì thay đổi sau khi trả lời.

1. Vee hiện hướng dẫn trước câu hỏi. Câu hỏi có lý do, phạm vi việc và các lựa chọn server cấp. Một thời điểm hiển thị tối đa một câu. Khi chọn Có ở Q15 trong ca mẫu, phần hướng dẫn chuyển sang VERIFY.
2. Người xem có thể bỏ qua, dừng, chốt, mở lại để rút câu trả lời. Sau khi mở lại, Vee giữ trạng thái đã dừng hỏi. Thao tác đọc lại giữ số câu đã phát.
3. Khi hai tab gửi gần nhau hoặc mạng gián đoạn, phục hồi phiên từ server. Nếu người xem tải lại sau khi gửi thành công, giữ một bản ghi câu trả lời và hiển thị bản hướng dẫn còn hiệu lực.

### US3 · Giữ quyền riêng tư khi hồ sơ mất hiệu lực

Là người xem, tôi muốn nội dung phiên biến mất khi tôi đăng xuất hoặc hồ sơ không còn quyền truy cập.

1. Khi mất quyền, hết hạn hoặc hồ sơ bị xóa, trang bỏ nội dung phiên đang hiển thị và xử lý theo trạng thái truy cập. Luồng quay lại trang trước cũng phải tra quyền lại.
2. Khi Vee tạm lỗi và hồ sơ vẫn còn quyền, vùng kỹ thuật vẫn đọc được từ API hồ sơ. Thông báo lỗi cho phép tải lại hoặc quay về trang hồ sơ.

## Yêu cầu chức năng

| Mã | Yêu cầu |
|---|---|
| FR-01 | Dùng cùng trang hồ sơ và tài khoản chủ hồ sơ. Chỉ tạo phiên sau thao tác bắt đầu rõ ràng. Một hồ sơ chỉ dùng một giao thức xác minh trong chế độ triển khai đã chọn. |
| FR-02 | Khu kết quả kỹ thuật đọc P1 và trạng thái job từ backend. Khu xác minh đọc hành động, lý do và câu hỏi Vee. Giá trị thiếu giữ nguyên nghĩa. |
| FR-03 | Khi nhận PAUSE, hiện cảnh báo trước và đóng tương tác câu cũ. Giữ khác biệt giữa VERIFY, INSUFFICIENT và NO_MATCH ở phần kết quả. |
| FR-04 | Trả lời có cấu trúc theo mã câu và lần phát đang có hiệu lực. Hỗ trợ điều khiển bằng bàn phím, focus sau phản hồi và hiển thị ở màn hình nhỏ. Dùng đúng số lựa chọn được API cho phép. |
| FR-05 | Giữ định danh một lần gửi qua retry. Với xung đột phiên bản, tải trạng thái hiện tại và chỉ nhận câu trả lời mới nếu còn câu phù hợp. |
| FR-06 | Nội dung riêng của phiên ở bộ nhớ của trang. Khi đăng xuất hoặc mất quyền, xóa nội dung đã nạp, hủy yêu cầu đang chờ và điều hướng phù hợp. |
| FR-07 | V2 được bật rõ ràng cho môi trường thử. Luồng xác minh hiện có tiếp tục phục vụ hồ sơ chạy qua giao thức cũ trong giai đoạn thử nghiệm. Quay lui bằng cách tắt V2 và giữ dữ liệu phiên đã ghi. |

## Tiêu chí nghiệm thu

| Mã | Cách đo | Mức chấp nhận đề xuất |
|---|---|---|
| SC-01 | Đối chiếu trường kỹ thuật trước/sau trả lời, dừng, chốt và rút trong các ca PENDING, B2, B3 và ABSTAIN. | P1 khớp số liệu backend ở mọi ca. Điểm thiếu giữ trạng thái thiếu. |
| SC-02 | Kiểm số lần phát và số câu cùng hiển thị trong ca bình thường, PAUSE, dừng và hết ngân sách. | Tối đa 3 lần hỏi chủ động mỗi hồ sơ, tối đa 1 câu đang mở, 0 câu hỏi khi PAUSE. |
| SC-03 | Mô phỏng gửi trùng, hai tab, tải lại sau khi mất phản hồi và lỗi quyền. | 0 bản ghi câu trả lời trùng, 0 nội dung còn hiển thị sau khi mất quyền. |
| SC-04 | Chạy luồng nhập chủ đề, chọn đáp án, bỏ qua và chốt bằng bàn phím trên chiều rộng 360px và desktop. | Hoàn tất từng ca với focus nhìn thấy và thao tác đọc được. |
| SC-05 | Khi Vee trả lỗi hoặc V2 tắt, chạy hồi quy luồng xem video và kết quả kỹ thuật của hồ sơ đang còn quyền. | Cả hai tình huống vẫn đọc được phần kết quả kỹ thuật. |

## Phạm vi đã duyệt

- Cho người xem chủ động bắt đầu Vee từ trang hồ sơ và chọn tối đa một chủ đề trước khi mở phiên.
- Bật thử V2 cho luồng hồ sơ mẫu. Tiêu chí ở trên dùng để quyết định mở rộng.
- Dùng trang Vee hiện tại làm nền giao diện. Giữ lời hướng dẫn cục bộ và nút mở lại để rút dữ kiện đã xác nhận.
