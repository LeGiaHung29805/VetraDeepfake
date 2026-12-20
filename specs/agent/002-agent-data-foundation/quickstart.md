# Kiểm thử module 002 · Từ điển sự kiện và tiếng Việt

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m002)

**Chưa chạy sản phẩm.** Để duyệt tài liệu, mở [events · 12 dòng](samples/events.json) · [Schema](contracts/events.schema.json) · [lexicon · 66 dòng](samples/lexicon.json) · [Schema](contracts/lexicon.schema.json). Đọc song song [ca xuyên lớp](../007-agent-evaluation/samples/cases.json) và [luồng 001](../001-agent-orchestration/quickstart.md). Dữ liệu dựng dùng bộ đề xuất vi-2. Không gửi mạng.

[Bổ sung 0.2 · observations · 12 dòng](samples/observations.json) · [Schema](contracts/observations.schema.json)

## US1 · Phân biệt ý nghĩa gần nhau

Cho cùng một kênh, lần lượt dùng “Gửi tôi mã OTP” và “Gửi mã giảm giá”. Chỉ câu đầu tạo yêu cầu xác thực trực tiếp.

**Thao tác đối chứng** · EX_AUTH_1 và EX_AUTH_6 lần lượt cần DIRECT và ABSENT cho AUTH. EX_PRESS_6 không tạo yêu cầu gấp.

**SC-01** · 11/11 ý có cặp trực tiếp và phản ví dụ. Không gán AUTH cho mã ưu đãi hoặc ADVANCE_FEE_REQUIRED cho “lần đầu”.

## US2 · Ghi nhận đúng nguồn

Cùng câu thúc ép ở bản chép và ô chat. Bản chép có mốc hợp lệ là quan sát. Câu chat chỉ là đề xuất cho tới khi xác nhận.

**Thao tác đối chứng** · Đổi cùng câu từ bản chép có nguồn sang tự khai. Giữ nhãn ngôn ngữ, chỉ bản chép được đi đường quan sát. Tự khai SYNC bị loại.

**SC-02** · 0 tự khai chưa xác nhận biến thành quan sát, 0 SYNC thiếu phép đo. Báo đúng cực tính trên từng nguồn thử.

## US3 · Đọc đúng phiên bản

Mở lại hồ sơ cũ nói giao dịch lần đầu. Tạo hồ sơ mới có cùng câu. Không được biến cả hai thành yêu cầu trả trước.

**Thao tác đối chứng** · EX_FIRST_1 có điều kiện nộp trước. EX_FIRST_6 chỉ là lần đầu. Đổi riêng bộ câu trong ghim cũ phải thất bại.

**SC-03** · 100% hồ sơ cũ mở đúng nghĩa cũ. Ngăn mọi bộ ghim trộn FIRST cũ và ADVANCE_FEE_REQUIRED mới.

## Kiểm lỗi và hồ sơ nghiệm thu

Câu kể lại có cả câu trích và lời yêu cầu mới cần tách mệnh đề. Mất âm thanh không được ghi nhận như một phủ định. Tất cả cặp quan trọng về bí mật, phủ định và ADVANCE_FEE_REQUIRED qua kiểm duyệt hai người. Không có SYNC do người dùng tự khai.

Sau khi có bản triển khai, chạy lại cùng đầu vào với PATTERNS trên 574729c. Ghi mã ca, dự kiến, quan sát, bản ghim, phạm vi quyền, lý do sai lệch, số đạt/tổng và bằng chứng đã lược. Dùng M002 để chấm SC-04. Ghi BLOCKED khi chưa có điều kiện chạy, không thay số đo bằng kết quả kiểm tệp.

## US4 · Quan sát có nguồn và cùng yêu cầu

So clip có lời nhờ thanh toán và lời giục học bài với clip giục thanh toán đúng hóa đơn. Thử thêm bản chép thiếu phủ định có dấu hiệu chất lượng kém.

[Đối chứng X03, X04, X07, X10](../acceptance.md) · FR-07, FR-08 · SC-05. 0 quan sát mơ hồ được nâng thành yêu cầu trực tiếp. Cả hai cặp khác và cùng yêu cầu đều giữ đúng quan hệ, 0 lần viết lại lịch sử. Ghi riêng kết quả khi dùng mẫu, khi tích hợp và khi chưa đủ điều kiện.
