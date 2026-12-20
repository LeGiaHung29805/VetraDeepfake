# Kế hoạch module 006 · Mẫu hội thoại và giải thích

20/12/2026 · `feature/agent-single-vee` · Dự thảo trước triển khai

[Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m006)

## Summary

Người xem nhận được hướng dẫn ngắn, có căn cứ bằng tiếng Việt ngay cả khi không có thẻ tri thức hoặc dịch vụ diễn giải. Đầu ra cần duyệt là mẫu tiếng việt và danh mục biến. Giữ câu cơ bản luôn có sẵn ngay cả khi tắt diễn giải. Không đo chất lượng bằng độ dài hay mức độ người dùng tin tưởng. Cần kiểm khả năng hiểu và sửa.

## Technical Context

- Phạm vi đầu tiên là hồ sơ dựng tiếng Việt. Mẫu gốc và mẫu bổ sung đều được viết thủ công. Ngôn ngữ khác và dịch vụ sinh thật ngoài mốc.
- Tài liệu dùng JSON Schema 2020-12 và JSON UTF-8. [templates · 22 dòng](samples/templates.json) · [Schema](contracts/templates.schema.json). Tách mẫu đánh giá và bản dùng thật. Không tự nạp các tệp này vào hệ thống.
- Dự kiến dùng Python 3.11–3.13, pytest và lớp backend hiện có. Giữ giao dịch và quyền của 009. Không thêm dịch vụ hoặc kho dữ liệu độc lập. Giao diện React/TypeScript dùng dữ liệu máy chủ, kiểm trình duyệt và bàn phím.
- Phụ thuộc khi nối thật gồm 001, 003 và đầu ra hợp lệ của 005 khi có. Định nghĩa đầu vào qua [mô hình](data-model.md), dùng dữ kiện dựng để kiểm riêng trước khi nối. Đo so với bốn câu ADVICE cố định của backend/002. [Căn cứ lựa chọn](research.md).

## Constitution Check

Đối chiếu [hiến chương](../../../.specify/memory/constitution.md) trước thiết kế và tại bước duyệt. Dùng nguồn có quyền, tách chủ hồ sơ, giữ P1 độc lập, ghim phiên bản, giữ hợp đồng công khai và nghiệm thu theo từng phần. Không đổi hành động, không có phát biểu sai nguồn hoặc biến chứa thông tin riêng. Bốn hành động đều có đường dự phòng. Chưa có bằng chứng chạy thực tế. Không xin ngoại lệ.

## Project Structure

- Tài liệu tại `specs/agent/006-agent-response-templates/`. `contracts/` quy định hình dạng, `samples/` chứa ví dụ. [Quickstart](quickstart.md) chỉ cách kiểm từng nhánh.
- Vị trí sau duyệt dự kiến ở `backend/app/verification/`. Kiểm thử ở `backend/tests/`. Báo cáo đã lược tại `reports/agent/006.md`. Người phụ trách dự kiến là biên tập trải nghiệm và kiểm thử tiếp cận.

## Trình tự và phục hồi

1. US1 · Đối chiếu mẫu với bốn hành động và nguồn hiện hành. 4/4 hành động có mẫu cơ bản cùng nghĩa. 0 câu khẳng định an toàn do điểm P1 hoặc thiếu tín hiệu.
2. US2 · Khóa tập biến theo mẫu, kiểm không lộ chat và nhầm xuất xứ. 22/22 mẫu kiểm đúng điều kiện, tập biến và đường dự phòng. 0 biến lấy thẳng từ chat.
3. US3 · Thử fallback không vòng và bàn phím trên giao diện Vee. Đúng toàn bộ ca mất quyền, rút nguồn, tải lại và thông báo thay đổi. Luồng chính hoàn thành bằng bàn phím.
4. Đối chiếu M006, rà lỗi và ký nhận phạm vi. Nếu vi phạm điều kiện, cách ly phiên bản, giữ bằng chứng đã lược và kiểm lại bản trước còn quyền. Không đổi ghim lịch sử hoặc tự bỏ ca lỗi.

## US4 · Hai kết quả và ba phần giải thích

006 là các mẫu hiển thị của Vee. Người xem cần phân biệt dấu hiệu kỹ thuật, căn cứ của luật và bước xác minh tiếp theo.

Đo khả năng người xem phân biệt căn cứ qua bài đọc và thao tác. Không dùng độ trôi chảy thay thế độ đúng của giải thích. Sau khi khóa đầu ra 001 và 003. Tạo mẫu nền trước khi kiểm tích hợp KB ở T009.

Đối chiếu [mã nền và giới hạn](../integration.md#m006) trước khi nối. Kiểm [ca X01, X02, X05, X12](../acceptance.md) theo SC-05 trước khi bàn giao.

## Complexity Tracking

Không thể dựng mẫu cùng hành động thì trả mã hành động hợp lệ và giới hạn hiển thị. Không bù bằng thông điệp của hành động khác. Giữ ranh giới trên ở bản đầu. Mọi thay đổi trường công khai, quyền, chính sách hoặc nguồn thật cần đối chiếu hợp đồng và ca kiểm quay lui trước khi tích hợp.
