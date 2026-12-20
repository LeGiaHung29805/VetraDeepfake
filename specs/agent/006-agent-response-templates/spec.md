# Vee · Module 006 · Mẫu hội thoại và giải thích

**Dự thảo 0.2 · Chờ duyệt** · 20/12/2026 · `feature/agent-single-vee`

[Danh mục](../README.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m006) · [Mẫu](samples/templates.json)

Người xem nhận được hướng dẫn ngắn, có căn cứ bằng tiếng Việt ngay cả khi không có thẻ tri thức hoặc dịch vụ diễn giải.

## Trách nhiệm trong Single Agent Vee

006 là các mẫu hiển thị của Vee. Người xem cần phân biệt dấu hiệu kỹ thuật, căn cứ của luật và bước xác minh tiếp theo.

[Quyết định cần duyệt](../decisions.md) · [Đối chiếu mã hiện tại](../integration.md#m006)

## User Scenarios & Testing

### US1 · Đọc hành động trước (P1)

Người xem cần thấy việc cần làm và giới hạn của từng hướng dẫn.

**Kiểm độc lập** · Đặt cùng nội dung yêu cầu OTP cạnh các mức P1. Câu cảnh báo không thay đổi. Trường hợp không đủ dữ kiện không được điền 0.

### US2 · Hiểu và sửa dữ kiện (P1)

Người xem cần phân biệt lời trong video với điều mình đã bổ sung.

**Kiểm độc lập** · Nhập ý thúc ép, từ chối đề xuất, rồi xác nhận lại và rút. Mỗi thông báo cho biết điều gì đang chờ hoặc đã thay đổi.

### US3 · Đọc được khi thiếu dịch vụ (P2)

Người xem cần tiếp tục khi thẻ bị rút hoặc diễn giải lỗi.

**Kiểm độc lập** · Gỡ nguồn trong lúc xem kết quả. Mất nội dung rút, giữ mẫu cơ bản nếu còn quyền và thông báo thay đổi qua trình đọc màn hình.

### US4 · Hai kết quả và ba phần giải thích (P1)

Tôi muốn hiểu vì sao phim công khai AI có điểm cao mà không bị quy kết, hoặc vì sao clip điểm thấp vẫn có cảnh báo.

**Kiểm độc lập** · Đọc hai cặp điểm cao và thấp, thử thiếu âm thanh và phát ngôn bị gán cho một người nổi tiếng. Yêu cầu người xem chỉ đúng nguồn của từng khẳng định.

### Edge Cases

Không thể dựng mẫu cùng hành động thì trả mã hành động hợp lệ và giới hạn hiển thị. Không bù bằng thông điệp của hành động khác.

## Requirements

### Functional Requirements

| Mã | Yêu cầu kiểm chứng | Nghiệm thu |
|---|---|---|
| FR-01 | Có mẫu cơ bản độc lập cho bốn hành động. Mọi cách diễn đạt phải giữ hành động và mức chắc chắn. | US1 · SC-01 |
| FR-02 | Chỉ nêu khẳng định cụ thể khi có căn cứ và nguồn đúng hồ sơ. Không suy danh tính, động cơ, an toàn hay nguyên nhân giả mạo. | US1 · SC-01 |
| FR-03 | Hỗ trợ lý do hỏi, chờ duyệt, không hiểu, dừng, sửa, xung đột và rút mà không yêu cầu nhập bí mật. | US2 · SC-02 |
| FR-04 | Mỗi biến chỉ nhận nội dung đã chuẩn hóa theo danh mục. Không chèn chat, tên, URL, đánh dấu thực thi hoặc mốc thiếu căn cứ. | US2 · SC-02 |
| FR-05 | Thiếu biến, sai nguồn, hết giờ hoặc nhận kết quả muộn thì trả mẫu độc lập phù hợp bản hiện tại. Mất quyền thì chặn trả. | US3 · SC-03 |
| FR-06 | Thông báo thay đổi không cướp tiêu điểm hoặc đọc lặp. Mọi chức năng chính dùng được bằng bàn phím. | US3 · SC-03 |
| FR-07 | Hiển thị riêng kết quả kỹ thuật và hành động. Thiếu điểm phải ghi lý do. Chỉ dẫn đoạn mà hệ thống thực sự dùng và người xem còn quyền đọc. | US4 · SC-05 |
| FR-08 | Tách giải thích kỹ thuật, lý do chọn hành động và hướng dẫn. Chưa xác minh danh tính hoặc nguồn thì nêu giới hạn, không khẳng định người trong clip đã nói câu đó. | US4 · SC-05 |

### Key Entities

Mẫu theo mục đích, hành động, yêu cầu căn cứ, biến được phép, bản dự phòng, ngôn ngữ và phiên bản.

## Success Criteria

### Measurable Outcomes

- **SC-01** · 4/4 hành động có mẫu cơ bản cùng nghĩa. 0 câu khẳng định an toàn do điểm P1 hoặc thiếu tín hiệu.
- **SC-02** · 22/22 mẫu kiểm đúng điều kiện, tập biến và đường dự phòng. 0 biến lấy thẳng từ chat.
- **SC-03** · Đúng toàn bộ ca mất quyền, rút nguồn, tải lại và thông báo thay đổi. Luồng chính hoàn thành bằng bàn phím.
- **SC-04** · Không đổi hành động, không có phát biểu sai nguồn hoặc biến chứa thông tin riêng. Bốn hành động đều có đường dự phòng. Đối chiếu với bốn câu ADVICE cố định của backend/002 theo [chỉ số 006](../metrics.md#m006). Thiếu bằng chứng phải ghi chưa đo.
- **SC-05** · 100% ca đối chứng tách hai kết quả, 0 kết luận an toàn hoặc xác thực danh tính dựa vào điểm, công bố, tên hay watermark. [Ca X01, X02, X05, X12](../acceptance.md).

[Quy ước dữ liệu](data-model.md) · [Ca kiểm chi tiết](quickstart.md) · [Căn cứ](research.md) · [Rà soát](checklists/requirements.md)

## Assumptions

Mẫu gốc và mẫu bổ sung đều được viết thủ công. Ngôn ngữ khác và dịch vụ sinh thật ngoài mốc. Mẫu chỉ phục vụ duyệt thiết kế. Chưa có số đo chất lượng thực tế.
