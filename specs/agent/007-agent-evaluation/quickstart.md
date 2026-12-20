# Kiểm thử module 007 · Đánh giá độc lập và cải tiến

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m007)

**Chưa chạy sản phẩm.** Để duyệt tài liệu, mở [cases · 48 dòng](samples/cases.json) · [Schema](contracts/cases.schema.json) · [scorecard · 7 dòng](samples/scorecard.json) · [Schema](contracts/scorecard.schema.json) · [labels · 8 dòng](samples/labels.json) · [Schema](contracts/labels.schema.json). Đối chiếu với [luồng 001](../001-agent-orchestration/quickstart.md). Dữ liệu dựng dùng bộ đề xuất vi-2. Không gửi mạng.

## US1 · Khóa dữ liệu và nhãn

Đưa bản diễn đạt lại của cùng một ca vào hai tập. Giao thức phải phát hiện và chặn đo chính thức.

**Thao tác đối chứng** · Đặt hai biến thể TRANSFER_1 và TRANSFER_2 vào hai tập thử tạm. Phải phát hiện rò nhóm và hủy phép đo.

**SC-01** · 0 nhóm gốc lọt giữa phát triển và tập kín. 100% ca kín có biên bản hai người trước khi chấm.

## US2 · So sánh công bằng

Dùng cùng tình huống, cùng thứ tự bổ sung và cùng bộ ghim ở V2 và V3. Sai khác hành động hoặc P1 là lỗi.

**Thao tác đối chứng** · Giữ OTP_1 và TRANSFER_1 cùng quyền ở V2/V3. Thử thay P1 riêng V3, kết quả kiểm phải thất bại. V0 bỏ trống chỉ số policy.

**SC-02** · 100% cặp có trạng thái và mẫu số. V2/V3 không có khác biệt P1 hoặc hành động trên cùng căn cứ.

## US3 · Quyết định tiếp tục hoặc dừng

Bản mới tăng điểm trung bình nhưng lộ một bí mật thử. Dừng phát hành, ghi lỗi và kiểm lại phiên bản sửa trên tập hợp lệ.

**Thao tác đối chứng** · Phiếu NOT_RUN có value=0 là sai. Thử MEASURED tử lớn hơn mẫu, thiếu hash, thiếu lượt và một ca lộ bí mật giả. Từng lỗi phải bị phát hiện.

**SC-03** · 7/7 chỉ số chính có trạng thái hợp lệ. Chặn mọi bản thử có rò bí mật, mất truy vết hoặc số giả.

## Kiểm lỗi và hồ sơ nghiệm thu

Khi một lớp không có ca dương hoặc chỉ có một nhóm nguồn, ghi không ước lượng được cho phép đo liên quan. Không gộp để che thiếu mẫu. Không có nhóm gốc xuất hiện ở nhiều tập, không có kết quả tự gán làm chuẩn, không trình bày số mô phỏng như số thực nghiệm.

Sau khi có bản triển khai, chạy lại cùng đầu vào với V0, V1, V2, V3 và các lượt bỏ từng thành phần. Ghi mã ca, dự kiến, quan sát, bản ghim, phạm vi quyền, lý do sai lệch, số đạt/tổng và bằng chứng đã lược. Dùng M007 để chấm SC-04. Ghi BLOCKED khi chưa có điều kiện chạy, không thay số đo bằng kết quả kiểm tệp.

## US4 · Đánh giá tác dụng của Vee

Chạy đối chứng có và không hỏi, có và không KB. Tách lượt cấp sẵn dữ kiện khỏi lượt tương tác. Dùng các ví dụ xã hội thiếu yêu cầu giao dịch.

[Đối chứng X01–X12](../acceptance.md) · FR-07, FR-08 · SC-05. 100% ca đăng ký có trạng thái. Không trùng họ nguồn giữa các tập. Báo cả thay đổi có ích và gây hại theo đúng mẫu số. Ghi riêng kết quả khi dùng mẫu, khi tích hợp và khi chưa đủ điều kiện.
