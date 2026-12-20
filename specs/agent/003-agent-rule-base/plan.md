# Kế hoạch module 003 · Luật khuyến nghị và điều kiện dừng

20/12/2026 · `feature/agent-single-vee` · Dự thảo trước triển khai

[Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m003)

## Summary

Người xem cần cảnh báo ngay khi có đủ căn cứ, được hỏi khi dữ kiện còn thiếu và được biết giới hạn khi chưa thể kết luận. Bốn hành động của policy-4.4 là mốc đối chiếu. Đầu ra cần duyệt là bảng luật và ca đối chiếu. Cố định luật có thể giải trình. Đặt sự linh hoạt ở nhận diện nguồn và câu hỏi. Điểm tổng hợp P2 hoặc cộng từ khóa sẽ làm mất khả năng giải thích tác động của từng lớp.

## Technical Context

- Phạm vi đầu tiên là hồ sơ dựng tiếng Việt. Giữ policy-4.4 cho hành động. Cơ chế dừng mới thuộc 001. Mọi thay đổi ngưỡng nghiệp vụ cần phiên bản riêng và phép thử ghép cặp.
- Tài liệu dùng JSON Schema 2020-12 và JSON UTF-8. [rules · 14 dòng](samples/rules.json) · [Schema](contracts/rules.schema.json). Tách mẫu đánh giá và bản dùng thật. Không tự nạp các tệp này vào hệ thống.
- Dự kiến dùng Python 3.11–3.13, pytest và lớp backend hiện có. Giữ giao dịch và quyền của 009. Không thêm dịch vụ hoặc kho dữ liệu độc lập.
- Phụ thuộc khi nối thật gồm 002 và backend/002. Định nghĩa đầu vào qua [mô hình](data-model.md), dùng dữ kiện dựng để kiểm riêng trước khi nối. Đo so với policy-4.4 trên cùng tập mã đã chuẩn hóa. [Căn cứ lựa chọn](research.md).

## Constitution Check

Đối chiếu [hiến chương](../../../.specify/memory/constitution.md) trước thiết kế và tại bước duyệt. Dùng nguồn có quyền, tách chủ hồ sơ, giữ P1 độc lập, ghim phiên bản, giữ hợp đồng công khai và nghiệm thu theo từng phần. Mọi hàng của bảng quyết định chuẩn và phản ví dụ bắt buộc đều khớp. Không đổi hành động theo P1 hoặc câu chữ của mẫu. Chưa có bằng chứng chạy thực tế. Không xin ngoại lệ.

## Project Structure

- Tài liệu tại `specs/agent/003-agent-rule-base/`. `contracts/` quy định hình dạng, `samples/` chứa ví dụ. [Quickstart](quickstart.md) chỉ cách kiểm từng nhánh.
- Vị trí sau duyệt dự kiến ở `backend/app/decision_policy/`. Kiểm thử ở `backend/tests/`. Báo cáo đã lược tại `reports/agent/003.md`. Người phụ trách dự kiến là chủ chính sách và qa độc lập.

## Trình tự và phục hồi

1. US1 · So bảng ưu tiên với hàm decide và lý do độc lập. Đúng 5/5 hàng PAUSE và các phản ví dụ tương ứng. AUTH kèm phủ nhận vẫn PAUSE và có CONFLICT.
2. US2 · Kiểm nhánh dữ kiện thiếu, xung đột và chuỗi rút xác nhận. Đúng 4/4 hành động và ba bước VERIFY → PAUSE → VERIFY khi bổ sung rồi rút PRESS.
3. US3 · Tách quyết định và dừng hỏi, chạy đối chứng rộng và hẹp ngoài luồng thật. Đủ kết quả của cả ba chính sách trên cùng mã. Tách bỏ sót, báo nhầm và mất cơ hội hỏi. 0 câu mới sau PAUSE ở ứng viên.
4. Đối chiếu M003, rà lỗi và ký nhận phạm vi. Nếu vi phạm điều kiện, cách ly phiên bản, giữ bằng chứng đã lược và kiểm lại bản trước còn quyền. Không đổi ghim lịch sử hoặc tự bỏ ca lỗi.

## US4 · Quyết định theo từng yêu cầu

003 đặc tả hàm quyết định của backend. Mỗi luật kết hợp cần bằng chứng về cùng yêu cầu. Vee chỉ đọc hành động và lý do đã tính.

Giữ 14 hàng làm mốc so sánh. Tách lỗi liên kết và lỗi quyết định. Bổ sung mã phạm vi thay vì điều chỉnh số lượng cảnh báo bằng ngưỡng P1. Sau khi chốt 002 và trước khi nối 001, 004. Đối chiếu T005–T009.

Đối chiếu [mã nền và giới hạn](../integration.md#m003) trước khi nối. Kiểm [ca X01, X02, X04, X11](../acceptance.md) theo SC-05 trước khi bàn giao.

## Complexity Tracking

Có nhiều luật đúng thì chọn theo thứ tự đã chốt. Nếu mất bộ luật tương thích, dừng ghi và nêu lỗi. Không tự trả Chưa khớp. Giữ ranh giới trên ở bản đầu. Mọi thay đổi trường công khai, quyền, chính sách hoặc nguồn thật cần đối chiếu hợp đồng và ca kiểm quay lui trước khi tích hợp.
