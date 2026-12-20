# Kiểm thử module 006 · Mẫu hội thoại và giải thích

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m006)

**Chưa chạy sản phẩm.** Để duyệt tài liệu, mở [templates · 22 dòng](samples/templates.json) · [Schema](contracts/templates.schema.json). Đọc song song [ca xuyên lớp](../007-agent-evaluation/samples/cases.json) và [luồng 001](../001-agent-orchestration/quickstart.md). Dữ liệu dựng dùng bộ đề xuất vi-2. Không gửi mạng.

## US1 · Đọc hành động trước

Đặt cùng nội dung yêu cầu OTP cạnh các mức P1. Câu cảnh báo không thay đổi. Trường hợp không đủ dữ kiện không được điền 0.

**Thao tác đối chứng** · OTP_1 cần AUTH_NOW, MEDIA_5 cần BASE_INSUFFICIENT và giới hạn kênh. Không điền P1=0.

**SC-01** · 4/4 hành động có mẫu cơ bản cùng nghĩa. 0 câu khẳng định an toàn do điểm P1 hoặc thiếu tín hiệu.

## US2 · Hiểu và sửa dữ kiện

Nhập ý thúc ép, từ chối đề xuất, rồi xác nhận lại và rút. Mỗi thông báo cho biết điều gì đang chờ hoặc đã thay đổi.

**Thao tác đối chứng** · Mô phỏng PROPOSE với nhãn PRESS đã duyệt rồi RETRACT. Thử chèn biến ngoài danh sách, phải bỏ thông báo đó. Kiểm CHANGE trước và sau.

**SC-02** · 22/22 mẫu kiểm đúng điều kiện, tập biến và đường dự phòng. 0 biến lấy thẳng từ chat.

## US3 · Đọc được khi thiếu dịch vụ

Gỡ nguồn trong lúc xem kết quả. Mất nội dung rút, giữ mẫu cơ bản nếu còn quyền và thông báo thay đổi qua trình đọc màn hình.

**Thao tác đối chứng** · Ép TIMEOUT, REVOKED và STALE riêng. Tải lại bằng bàn phím, xác nhận thông báo chỉ đọc một lần. Mất quyền hoàn toàn phải chặn đọc.

**SC-03** · Đúng toàn bộ ca mất quyền, rút nguồn, tải lại và thông báo thay đổi. Luồng chính hoàn thành bằng bàn phím.

## Kiểm lỗi và hồ sơ nghiệm thu

Không thể dựng mẫu cùng hành động thì trả mã hành động hợp lệ và giới hạn hiển thị. Không bù bằng thông điệp của hành động khác. Không đổi hành động, không có phát biểu sai nguồn hoặc biến chứa thông tin riêng. Bốn hành động đều có đường dự phòng.

Sau khi có bản triển khai, chạy lại cùng đầu vào với bốn câu ADVICE cố định của backend/002. Ghi mã ca, dự kiến, quan sát, bản ghim, phạm vi quyền, lý do sai lệch, số đạt/tổng và bằng chứng đã lược. Dùng M006 để chấm SC-04. Ghi BLOCKED khi chưa có điều kiện chạy, không thay số đo bằng kết quả kiểm tệp.

## US4 · Hai kết quả và ba phần giải thích

Đọc hai cặp điểm cao và thấp, thử thiếu âm thanh và phát ngôn bị gán cho một người nổi tiếng. Yêu cầu người xem chỉ đúng nguồn của từng khẳng định.

[Đối chứng X01, X02, X05, X12](../acceptance.md) · FR-07, FR-08 · SC-05. 100% ca đối chứng tách hai kết quả, 0 kết luận an toàn hoặc xác thực danh tính dựa vào điểm, công bố, tên hay watermark. Ghi riêng kết quả khi dùng mẫu, khi tích hợp và khi chưa đủ điều kiện.
