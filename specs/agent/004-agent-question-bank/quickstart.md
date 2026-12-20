# Kiểm thử module 004 · Ngân hàng câu hỏi xác minh

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m004)

**Chưa chạy sản phẩm.** Để duyệt tài liệu, mở [questions · 8 dòng](samples/questions.json) · [Schema](contracts/questions.schema.json). Đọc song song [ca xuyên lớp](../007-agent-evaluation/samples/cases.json) và [luồng 001](../001-agent-orchestration/quickstart.md). Dữ liệu dựng dùng bộ đề xuất vi-2. Không gửi mạng.

[Bổ sung 0.2 · issuances · 5 dòng](samples/issuances.json) · [Schema](contracts/issuances.schema.json)

## US1 · Hỏi đúng lúc

Đã có PAY và có người nhận. Hỏi về áp lực trước, không hỏi lại có giao dịch hay không. Khi nguồn rõ và không còn ứng viên, không phát câu.

**Thao tác đối chứng** · TRANSFER_3 cần Q03, UNKNOWN mở Q04. Đổi prompt thành alternate không đổi thứ tự. OTP_1 không phát Q01.

**SC-01** · 8/8 ý chỉ mở khi đủ điều kiện. 16/16 cách viết gắn đúng ý. Q03 trước Q04 nếu cùng thỏa.

## US2 · Giữ quyền kiểm soát

Chọn Chưa rõ ở PRESS, còn MISMATCH hợp lệ. Bỏ qua MISMATCH rồi tải lại. Không lặp hai ý và không sinh câu trả lời phủ định.

**Thao tác đối chứng** · DEVICE_4 bỏ Q03, tải lại không hỏi PRESS. REVIEW_2 và REVIEW_6 không phát câu mới. Thử bốn ứng viên cùng hợp lệ.

**SC-02** · 0 câu thứ tư, 0 ý lặp, 0 lựa chọn Chưa rõ hoặc bỏ qua bị ghi thành Không.

## US3 · Xử lý phụ thuộc

Rút DUBBED đã xác nhận thì đóng các câu chỉ dựa vào DUBBED. Giữ quan sát công bố độc lập.

**Thao tác đối chứng** · Dựng SYNC + SOURCE_CHECK. YES ở Q06, Q07 mở Q08. Rút DUBBED đóng nhánh, DISCLOSE quan sát độc lập vẫn còn.

**SC-03** · 100% chuỗi rút cha đóng đúng nhánh. 0 dữ kiện độc lập bị mất trong ca sửa và thử đồng thời.

## Kiểm lỗi và hồ sơ nghiệm thu

Khi còn đề xuất chờ, không mở ý khác. Nếu chốt ngay với câu đang chờ, đóng câu như bỏ qua. Hết lượt không tự ghi người dùng đã dừng. Không có câu thứ tư, câu lặp ý hoặc câu mới khi đã PAUSE. Tất cả câu có lý do, ba lựa chọn trả lời và thao tác bỏ qua.

Sau khi có bản triển khai, chạy lại cùng đầu vào với SCRIPTS mặc định trên sáu ca dựng. Ghi mã ca, dự kiến, quan sát, bản ghim, phạm vi quyền, lý do sai lệch, số đạt/tổng và bằng chứng đã lược. Dùng M004 để chấm SC-04. Ghi BLOCKED khi chưa có điều kiện chạy, không thay số đo bằng kết quả kiểm tệp.

## US4 · Câu đã phát và câu được trả lời

Mở Q03 ở hai tab. Trả lời Chưa rõ ở tab A để mở Q04. Gửi Có cho Q03 từ tab B. Không được gán Có cho Q04.

[Đối chứng X04, X08, X11](../acceptance.md) · FR-07, FR-08 · SC-05. 0 câu trả lời gắn nhầm lần phát, 0 lần GET làm tăng lượt, 16/16 cách viết giữ nghĩa Có sau biên tập. Ghi riêng kết quả khi dùng mẫu, khi tích hợp và khi chưa đủ điều kiện.
