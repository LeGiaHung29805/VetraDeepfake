# Kế hoạch module 005 · Nguồn và thẻ tri thức

20/12/2026 · `feature/agent-single-vee` · Dự thảo trước triển khai

[Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m005)

## Summary

Người xem cần biết một hướng dẫn dựa vào đâu và khi nào nó không còn áp dụng. Nhóm biên tập cần thay đổi nội dung mà không can thiệp kết quả kỹ thuật. Đầu ra cần duyệt là danh mục nguồn và thẻ dự thảo. Ưu tiên biên tập thủ công có phản ví dụ và đối chiếu nhiều loại nguồn. Chỉ mục theo mã đủ để đối chứng. Chưa cần tìm kiếm vector hay thu thập tự động.

## Technical Context

- Phạm vi đầu tiên là hồ sơ dựng tiếng Việt. Mẫu là bản biên tập ngoài luồng. Backend/003 sở hữu phát hành và kiểm quyền. Chưa tự động quét web.
- Tài liệu dùng JSON Schema 2020-12 và JSON UTF-8. [sources · 14 dòng](samples/sources.json) · [Schema](contracts/sources.schema.json) · [cards · 7 dòng](samples/cards.json) · [Schema](contracts/cards.schema.json) · [intake · 7 dòng](samples/intake.json) · [Schema](contracts/intake.schema.json). Tách mẫu đánh giá và bản dùng thật. Không tự nạp các tệp này vào hệ thống.
- Dự kiến dùng Python 3.11–3.13, pytest và lớp backend hiện có. Giữ giao dịch và quyền của 009. Không thêm dịch vụ hoặc kho dữ liệu độc lập.
- Phụ thuộc khi nối thật gồm 002, 004 và backend/003 US3. Định nghĩa đầu vào qua [mô hình](data-model.md), dùng dữ kiện dựng để kiểm riêng trước khi nối. Đo so với mẫu cố định và tra từ khóa trên cùng bộ ca đủ quyền. [Căn cứ lựa chọn](research.md).

## Constitution Check

Đối chiếu [hiến chương](../../../.specify/memory/constitution.md) trước thiết kế và tại bước duyệt. Dùng nguồn có quyền, tách chủ hồ sơ, giữ P1 độc lập, ghim phiên bản, giữ hợp đồng công khai và nghiệm thu theo từng phần. Không thẻ ngoài quyền, sai phiên bản hay đã rút xuất hiện. Mỗi thẻ đủ điều kiện phải trỏ được về đúng bản nguồn. Chưa có bằng chứng chạy thực tế. Không xin ngoại lệ.

## Project Structure

- Tài liệu tại `specs/agent/005-agent-knowledge-base/`. `contracts/` quy định hình dạng, `samples/` chứa ví dụ. [Quickstart](quickstart.md) chỉ cách kiểm từng nhánh.
- Vị trí sau duyệt dự kiến ở `backend/app/knowledge_releases/`. Kiểm thử ở `backend/tests/`. Báo cáo đã lược tại `reports/agent/005.md`. Người phụ trách dự kiến là biên tập viên, người duyệt độc lập và người phát hành.

## Trình tự và phục hồi

1. US1 · Kiểm sổ nguồn, từ chối quyền thiếu và tự duyệt. 14/14 nguồn tham khảo bị chặn khi thử xuất bản trực tiếp. Không chấp nhận tự duyệt.
2. US2 · Đối chiếu điều kiện khớp và trích dẫn với bản ghim. Đúng cả hai đối chứng trên mỗi thẻ. K02 chỉ khớp khi có đủ phép đo và xác nhận, K04 luôn bị loại khi rút.
3. US3 · Thử thu hồi cả thẻ, câu phụ thuộc, bí danh sau quay lui. Đúng toàn bộ ma trận R1/R2 và thu hồi. 0 gợi ý bị rút còn xuất hiện, 0 lỗi tra được ghi là MISS.
4. Đối chiếu M005, rà lỗi và ký nhận phạm vi. Nếu vi phạm điều kiện, cách ly phiên bản, giữ bằng chứng đã lược và kiểm lại bản trước còn quyền. Không đổi ghim lịch sử hoặc tự bỏ ca lỗi.

## US4 · Thẻ có nguồn và quyền hiện hành

005 mô tả quyền đọc của Vee. Quy trình biên tập và phát hành thuộc backend/003. Một thẻ có thể làm rõ lời khuyên nhưng không sửa quan sát hoặc hành động.

Tái sử dụng đường đọc nguồn sẵn có. Chỉ thêm hợp đồng có phiên bản cho dữ liệu còn thiếu. Không hiển thị thông tin nội bộ của người duyệt. T005–T009, backend/003 và 001 US3. Có thể duyệt phần cốt lõi với KB tắt.

Đối chiếu [mã nền và giới hạn](../integration.md#m005) trước khi nối. Kiểm [ca X06, X08, X09, X10](../acceptance.md) theo SC-05 trước khi bàn giao.

## Complexity Tracking

Hai nguồn mâu thuẫn thì cách ly nội dung tranh chấp, ghi nguyên nhân và yêu cầu biên tập viên rà lại. Không lấy số lượt lặp làm bằng chứng. Giữ ranh giới trên ở bản đầu. Mọi thay đổi trường công khai, quyền, chính sách hoặc nguồn thật cần đối chiếu hợp đồng và ca kiểm quay lui trước khi tích hợp.
