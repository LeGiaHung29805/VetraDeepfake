# Kiểm thử module 003 · Luật khuyến nghị và điều kiện dừng

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m003)

**Chưa chạy sản phẩm.** Để duyệt tài liệu, mở [rules · 14 dòng](samples/rules.json) · [Schema](contracts/rules.schema.json). Đọc song song [ca xuyên lớp](../007-agent-evaluation/samples/cases.json) và [luồng 001](../001-agent-orchestration/quickstart.md). Dữ liệu dựng dùng bộ đề xuất vi-2. Không gửi mạng.

## US1 · Ngăn hành động nhạy cảm

Cùng yêu cầu trực tiếp đọc OTP ở điểm cao và thấp đều Tạm dừng. Đổi thành câu cảnh báo không đọc OTP thì không tự kích hoạt.

**Thao tác đối chứng** · OTP_1 khớp R01. OTP_2 không khớp R01. REVIEW_1 giữ R01 và CONFLICT. Thử thêm PAY+MISMATCH, APP+PRESS và ADVANCE_FEE_REQUIRED+PRESS.

**SC-01** · Đúng 5/5 hàng PAUSE và các phản ví dụ tương ứng. AUTH kèm phủ nhận vẫn PAUSE và có CONFLICT.

## US2 · Giữ khoảng cho xác minh

Chỉ có PAY thì Xác minh. Xác nhận bị giục thì Tạm dừng. Rút ý đó khi không có căn cứ khác thì về Xác minh.

**Thao tác đối chứng** · TRANSFER_1 mở R06 rồi R02. Rút PRESS còn R06. MEDIA_5 mở R13, MEDIA_1 mở R14.

**SC-02** · Đúng 4/4 hành động và ba bước VERIFY → PAUSE → VERIFY khi bổ sung rồi rút PRESS.

## US3 · Kiểm mức can thiệp

So cùng ca bằng luật chuẩn và hai đối chứng thiên về cảnh báo hoặc bỏ qua rủi ro. Ghi biến động cả báo nhầm lẫn bỏ sót.

**Thao tác đối chứng** · Với PAY đơn lẻ, A và C trả VERIFY, B trả PAUSE. Thêm PRESS thì A và B trả PAUSE, C trả VERIFY. Giữ riêng số câu đã phát.

**SC-03** · Đủ kết quả của cả ba chính sách trên cùng mã. Tách bỏ sót, báo nhầm và mất cơ hội hỏi. 0 câu mới sau PAUSE ở ứng viên.

## Kiểm lỗi và hồ sơ nghiệm thu

Có nhiều luật đúng thì chọn theo thứ tự đã chốt. Nếu mất bộ luật tương thích, dừng ghi và nêu lỗi. Không tự trả Chưa khớp. Mọi hàng của bảng quyết định chuẩn và phản ví dụ bắt buộc đều khớp. Không đổi hành động theo P1 hoặc câu chữ của mẫu.

Sau khi có bản triển khai, chạy lại cùng đầu vào với policy-4.4 trên cùng tập mã đã chuẩn hóa. Ghi mã ca, dự kiến, quan sát, bản ghim, phạm vi quyền, lý do sai lệch, số đạt/tổng và bằng chứng đã lược. Dùng M003 để chấm SC-04. Ghi BLOCKED khi chưa có điều kiện chạy, không thay số đo bằng kết quả kiểm tệp.

## US4 · Quyết định theo từng yêu cầu

Hai người nói về hai việc khác nhau tạo PAY và PRESS. Kết quả phải là VERIFY. Liên kết cả hai vào cùng yêu cầu thanh toán thì PAUSE.

[Đối chứng X01, X02, X04, X11](../acceptance.md) · FR-07, FR-08 · SC-05. 0 lần PAUSE do ghép khác yêu cầu trên ca bắt buộc. Cùng yêu cầu phải kích hoạt đúng R02–R05. Tái lập được luật thắng. Ghi riêng kết quả khi dùng mẫu, khi tích hợp và khi chưa đủ điều kiện.
