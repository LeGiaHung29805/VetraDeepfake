# Kế hoạch Agent 002 · Từ điển sự kiện và tiếng Việt

19/12/2026 · `feature/002-agent-specs` · Dự thảo trước triển khai

[Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m002)

## Summary

Người xem cần biết điều gì thực sự được yêu cầu, ai đưa ra yêu cầu và điều gì còn mơ hồ. Một cụm từ đơn lẻ có thể xuất hiện trong quảng cáo, lời cảnh báo hoặc yêu cầu thật. Đầu ra cần duyệt là bộ định nghĩa và ví dụ có phiên bản. Giữ mã ổn định theo bộ ghim. Từ điển mô tả khái niệm và ví dụ, bộ trích mới có trách nhiệm phân giải nghĩa. So khớp chuỗi đơn lẻ đã bỏ sót “chuyển khoản” và nhận nhầm “mã giảm giá” ở bộ mẫu.

## Technical Context

- Phạm vi đầu tiên là hồ sơ dựng tiếng Việt. Có thể dùng bản chép tay dựng để tách lỗi hiểu ngôn ngữ khỏi lỗi nhận dạng tiếng nói. Không huấn luyện bộ nhận dạng trong mốc này.
- Tài liệu dùng JSON Schema 2020-12 và JSON UTF-8. [events · 12 dòng](samples/events.json) · [Schema](contracts/events.schema.json) · [lexicon · 66 dòng](samples/lexicon.json) · [Schema](contracts/lexicon.schema.json). Tách mẫu đánh giá và bản dùng thật. Không tự nạp các tệp này vào hệ thống.
- Dự kiến dùng Python 3.11–3.13, pytest và lớp backend hiện có. Giữ giao dịch và quyền của 009. Không thêm dịch vụ hoặc kho dữ liệu độc lập.
- Phụ thuộc khi nối thật gồm 001 T003–T004 và backend/005. Định nghĩa đầu vào qua [mô hình](data-model.md), dùng dữ kiện dựng để kiểm riêng trước khi nối. Đo so với PATTERNS trên 742ca0d. [Căn cứ lựa chọn](research.md).

## Constitution Check

Đối chiếu [hiến chương](../../../.specify/memory/constitution.md) trước thiết kế và tại bước duyệt. Dùng nguồn có quyền, tách chủ hồ sơ, giữ P1 độc lập, ghim phiên bản, giữ hợp đồng công khai và nghiệm thu theo từng phần. Tất cả cặp quan trọng về bí mật, phủ định và FIRST qua kiểm duyệt hai người. Không có SYNC do người dùng tự khai. Chưa có bằng chứng chạy thực tế. Không xin ngoại lệ.

## Project Structure

- Tài liệu tại `specs/agent/002-agent-data-foundation/`. `contracts/` quy định hình dạng, `samples/` chứa ví dụ. [Quickstart](quickstart.md) chỉ cách kiểm từng nhánh.
- Vị trí sau duyệt dự kiến ở `backend/app/content_events/`. Kiểm thử ở `backend/tests/`. Báo cáo đã lược tại `reports/agent/002.md`. Người phụ trách dự kiến là biên tập ngôn ngữ và người rà nhãn độc lập.

## Trình tự và phục hồi

1. US1 · Rà vai nói, phủ định và đường biên mệnh đề. 11/11 ý có cặp trực tiếp và phản ví dụ. Không gán AUTH cho mã ưu đãi hoặc FIRST cho “lần đầu”.
2. US2 · Ánh xạ các loại nguồn sang sự kiện hoặc đề xuất chờ, chặn tự khai tín hiệu đo. 0 tự khai chưa xác nhận biến thành quan sát, 0 SYNC thiếu phép đo. Báo đúng cực tính trên từng nguồn thử.
3. US3 · So sánh bộ đọc FIRST cũ và mới, kiểm ghim khi khôi phục. 100% hồ sơ cũ mở đúng nghĩa cũ. Ngăn mọi bộ ghim trộn hai nghĩa FIRST.
4. Đối chiếu M002, rà lỗi và ký nhận phạm vi. Nếu vi phạm điều kiện, cách ly phiên bản, giữ bằng chứng đã lược và kiểm lại bản trước còn quyền. Không đổi ghim lịch sử hoặc tự bỏ ca lỗi.

## Complexity Tracking

Câu kể lại có cả câu trích và lời yêu cầu mới cần tách mệnh đề. Mất âm thanh không được ghi nhận như một phủ định. Giữ ranh giới trên ở bản đầu. Mọi thay đổi trường công khai, quyền, chính sách hoặc nguồn thật cần đối chiếu hợp đồng và ca kiểm quay lui trước khi tích hợp.
