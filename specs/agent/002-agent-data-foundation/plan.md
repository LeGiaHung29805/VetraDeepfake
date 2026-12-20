# Kế hoạch module 002 · Từ điển sự kiện và tiếng Việt

20/12/2026 · `feature/agent-single-vee` · Dự thảo trước triển khai

[Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m002)

## Summary

Người xem cần biết điều gì thực sự được yêu cầu, ai đưa ra yêu cầu và điều gì còn mơ hồ. Một cụm từ đơn lẻ có thể xuất hiện trong quảng cáo, lời cảnh báo hoặc yêu cầu thật. Đầu ra cần duyệt là bộ định nghĩa và ví dụ có phiên bản. Giữ mã ổn định theo bộ ghim. Từ điển mô tả khái niệm và ví dụ, bộ trích mới có trách nhiệm phân giải nghĩa. So khớp chuỗi đơn lẻ đã bỏ sót “chuyển khoản” và nhận nhầm “mã giảm giá” ở bộ mẫu.

## Technical Context

- Phạm vi đầu tiên là hồ sơ dựng tiếng Việt. Có thể dùng bản chép tay dựng để tách lỗi hiểu ngôn ngữ khỏi lỗi nhận dạng tiếng nói. Không huấn luyện bộ nhận dạng trong mốc này.
- Tài liệu dùng JSON Schema 2020-12 và JSON UTF-8. [events · 12 dòng](samples/events.json) · [Schema](contracts/events.schema.json) · [lexicon · 66 dòng](samples/lexicon.json) · [Schema](contracts/lexicon.schema.json). Tách mẫu đánh giá và bản dùng thật. Không tự nạp các tệp này vào hệ thống.

[Bổ sung 0.2 · observations · 12 dòng](samples/observations.json) · [Schema](contracts/observations.schema.json)
- Dự kiến dùng Python 3.11–3.13, pytest và lớp backend hiện có. Giữ giao dịch và quyền của 009. Không thêm dịch vụ hoặc kho dữ liệu độc lập.
- Phụ thuộc khi nối thật gồm 001 T003–T004 và backend/005. Định nghĩa đầu vào qua [mô hình](data-model.md), dùng dữ kiện dựng để kiểm riêng trước khi nối. Đo so với PATTERNS trên 574729c. [Căn cứ lựa chọn](research.md).

## Constitution Check

Đối chiếu [hiến chương](../../../.specify/memory/constitution.md) trước thiết kế và tại bước duyệt. Dùng nguồn có quyền, tách chủ hồ sơ, giữ P1 độc lập, ghim phiên bản, giữ hợp đồng công khai và nghiệm thu theo từng phần. Tất cả cặp quan trọng về bí mật, phủ định và ADVANCE_FEE_REQUIRED qua kiểm duyệt hai người. Không có SYNC do người dùng tự khai. Chưa có bằng chứng chạy thực tế. Không xin ngoại lệ.

## Project Structure

- Tài liệu tại `specs/agent/002-agent-data-foundation/`. `contracts/` quy định hình dạng, `samples/` chứa ví dụ. [Quickstart](quickstart.md) chỉ cách kiểm từng nhánh.
- Vị trí sau duyệt dự kiến ở `backend/app/content_events/`. Kiểm thử ở `backend/tests/`. Báo cáo đã lược tại `reports/agent/002.md`. Người phụ trách dự kiến là biên tập ngôn ngữ và người rà nhãn độc lập.

## Trình tự và phục hồi

1. US1 · Rà vai nói, phủ định và đường biên mệnh đề. 11/11 ý có cặp trực tiếp và phản ví dụ. Không gán AUTH cho mã ưu đãi hoặc ADVANCE_FEE_REQUIRED cho “lần đầu”.
2. US2 · Ánh xạ các loại nguồn sang sự kiện hoặc đề xuất chờ, chặn tự khai tín hiệu đo. 0 tự khai chưa xác nhận biến thành quan sát, 0 SYNC thiếu phép đo. Báo đúng cực tính trên từng nguồn thử.
3. US3 · So sánh bộ đọc FIRST cũ và ADVANCE_FEE_REQUIRED mới, kiểm ghim khi khôi phục. 100% hồ sơ cũ mở đúng nghĩa cũ. Ngăn mọi bộ ghim trộn FIRST cũ và ADVANCE_FEE_REQUIRED mới.
4. Đối chiếu M002, rà lỗi và ký nhận phạm vi. Nếu vi phạm điều kiện, cách ly phiên bản, giữ bằng chứng đã lược và kiểm lại bản trước còn quyền. Không đổi ghim lịch sử hoặc tự bỏ ca lỗi.

## US4 · Quan sát có nguồn và cùng yêu cầu

002 cung cấp bản ghi quan sát cho backend. Mỗi bản ghi gắn một mệnh đề với đoạn nguồn, vai nói và yêu cầu cụ thể. Dữ kiện tự khai đi đường xác nhận của 001.

Dùng trạng thái chất lượng có căn cứ. Điểm tin cậy số cần nghiên cứu hiệu chuẩn riêng. Vai nói chỉ có giá trị cục bộ, không suy danh tính thật. T005–T009, hợp đồng bằng chứng backend/005. Chốt trước khi nối 003.

Đối chiếu [mã nền và giới hạn](../integration.md#m002) trước khi nối. Kiểm [ca X03, X04, X07, X10](../acceptance.md) theo SC-05 trước khi bàn giao.

## Complexity Tracking

Câu kể lại có cả câu trích và lời yêu cầu mới cần tách mệnh đề. Mất âm thanh không được ghi nhận như một phủ định. Giữ ranh giới trên ở bản đầu. Mọi thay đổi trường công khai, quyền, chính sách hoặc nguồn thật cần đối chiếu hợp đồng và ca kiểm quay lui trước khi tích hợp.
