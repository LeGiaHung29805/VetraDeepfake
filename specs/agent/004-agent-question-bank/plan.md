# Kế hoạch module 004 · Ngân hàng câu hỏi xác minh

20/12/2026 · `feature/agent-single-vee` · Dự thảo trước triển khai

[Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m004)

## Summary

Vee chỉ hỏi điều còn thiếu có khả năng đổi khuyến nghị hoặc làm rõ một giới hạn cụ thể. Người xem luôn có thể xem lý do, bỏ qua và dừng. Đầu ra cần duyệt là ý định, biến thể và ràng buộc câu. Dùng thứ tự công khai và ý định có phiên bản. Câu tự sinh hoặc tối ưu số lượt trả lời có thể làm tăng câu dẫn dắt. Đo phù hợp và thay đổi có ích trước khi thử xếp hạng học được.

## Technical Context

- Phạm vi đầu tiên là hồ sơ dựng tiếng Việt. Ngân hàng dựng dùng được cho kiểm bộ chọn. Chỉ dùng ngân hàng đã duyệt và ghim khi tích hợp thật.
- Tài liệu dùng JSON Schema 2020-12 và JSON UTF-8. [questions · 8 dòng](samples/questions.json) · [Schema](contracts/questions.schema.json). Tách mẫu đánh giá và bản dùng thật. Không tự nạp các tệp này vào hệ thống.

[Bổ sung 0.2 · issuances · 5 dòng](samples/issuances.json) · [Schema](contracts/issuances.schema.json)
- Dự kiến dùng Python 3.11–3.13, pytest và lớp backend hiện có. Giữ giao dịch và quyền của 009. Không thêm dịch vụ hoặc kho dữ liệu độc lập. Giao diện React/TypeScript dùng dữ liệu máy chủ, kiểm trình duyệt và bàn phím.
- Phụ thuộc khi nối thật gồm 002, 003, 001 Gate 2. Định nghĩa đầu vào qua [mô hình](data-model.md), dùng dữ kiện dựng để kiểm riêng trước khi nối. Đo so với SCRIPTS mặc định trên sáu ca dựng. [Căn cứ lựa chọn](research.md).

## Constitution Check

Đối chiếu [hiến chương](../../../.specify/memory/constitution.md) trước thiết kế và tại bước duyệt. Dùng nguồn có quyền, tách chủ hồ sơ, giữ P1 độc lập, ghim phiên bản, giữ hợp đồng công khai và nghiệm thu theo từng phần. Không có câu thứ tư, câu lặp ý hoặc câu mới khi đã PAUSE. Tất cả câu có lý do, ba lựa chọn trả lời và thao tác bỏ qua. Chưa có bằng chứng chạy thực tế. Không xin ngoại lệ.

## Project Structure

- Tài liệu tại `specs/agent/004-agent-question-bank/`. `contracts/` quy định hình dạng, `samples/` chứa ví dụ. [Quickstart](quickstart.md) chỉ cách kiểm từng nhánh.
- Vị trí sau duyệt dự kiến ở `backend/app/verification/`. Kiểm thử ở `backend/tests/`. Báo cáo đã lược tại `reports/agent/004.md`. Người phụ trách dự kiến là thiết kế hội thoại và qa.

## Trình tự và phục hồi

1. US1 · Kiểm mã đã biết và thứ tự với cặp câu đồng nghĩa. 8/8 ý chỉ mở khi đủ điều kiện. 16/16 cách viết gắn đúng ý. Q03 trước Q04 nếu cùng thỏa.
2. US2 · Đối chiếu lựa chọn nhanh, skip, stop và giới hạn toàn phiên. 0 câu thứ tư, 0 ý lặp, 0 lựa chọn Chưa rõ hoặc bỏ qua bị ghi thành Không.
3. US3 · Kiểm phụ thuộc, đóng câu khi thu hồi và tranh chấp hai tab. 100% chuỗi rút cha đóng đúng nhánh. 0 dữ kiện độc lập bị mất trong ca sửa và thử đồng thời.
4. Đối chiếu M004, rà lỗi và ký nhận phạm vi. Nếu vi phạm điều kiện, cách ly phiên bản, giữ bằng chứng đã lược và kiểm lại bản trước còn quyền. Không đổi ghim lịch sử hoặc tự bỏ ca lỗi.

## US4 · Câu đã phát và câu được trả lời

004 là ngân hàng tĩnh và quy tắc chọn câu của Vee. Backend xác định câu nào đang mở và ghi lần phát. Các biến thể phải cùng nghĩa khi người dùng chọn Có.

Ưu tiên thứ tự cố định để tái lập. So chọn PRESS với MISMATCH khi cả hai hợp lệ, không dùng nhãn tương lai để chọn câu. Dùng phạm vi 002, hành động 003, phiên 001 và T005–T009.

Đối chiếu [mã nền và giới hạn](../integration.md#m004) trước khi nối. Kiểm [ca X04, X08, X11](../acceptance.md) theo SC-05 trước khi bàn giao.

## Complexity Tracking

Khi còn đề xuất chờ, không mở ý khác. Nếu chốt ngay với câu đang chờ, đóng câu như bỏ qua. Hết lượt không tự ghi người dùng đã dừng. Giữ ranh giới trên ở bản đầu. Mọi thay đổi trường công khai, quyền, chính sách hoặc nguồn thật cần đối chiếu hợp đồng và ca kiểm quay lui trước khi tích hợp.
