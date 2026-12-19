# Agent 003 · Luật khuyến nghị và điều kiện dừng

**Dự thảo 0.1 · Chờ duyệt** · 19/12/2026 · `feature/002-agent-specs`

[Danh mục](../README.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m003) · [Mẫu](samples/rules.json)

Người xem cần cảnh báo ngay khi có đủ căn cứ, được hỏi khi dữ kiện còn thiếu và được biết giới hạn khi chưa thể kết luận. Bốn hành động của policy-4.4 là mốc đối chiếu.

## User Scenarios & Testing

### US1 · Ngăn hành động nhạy cảm (P1)

Người xem nhận lời yêu cầu bí mật cần cảnh báo trước màn hình chốt.

**Kiểm độc lập** · Cùng yêu cầu trực tiếp đọc OTP ở điểm cao và thấp đều Tạm dừng. Đổi thành câu cảnh báo không đọc OTP thì không tự kích hoạt.

### US2 · Giữ khoảng cho xác minh (P1)

Người xem muốn làm rõ việc chuyển tiền thông thường trước khi kết luận.

**Kiểm độc lập** · Chỉ có PAY thì Xác minh. Xác nhận bị giục thì Tạm dừng. Rút ý đó khi không có căn cứ khác thì về Xác minh.

### US3 · Kiểm mức can thiệp (P2)

Nhóm đánh giá cần phát hiện lúc luật lấn át lớp hỏi hoặc bỏ lọt cảnh báo.

**Kiểm độc lập** · So cùng ca bằng luật chuẩn và hai đối chứng thiên về cảnh báo hoặc bỏ qua rủi ro. Ghi biến động cả báo nhầm lẫn bỏ sót.

### Edge Cases

Có nhiều luật đúng thì chọn theo thứ tự đã chốt. Nếu mất bộ luật tương thích, dừng ghi và nêu lỗi. Không tự trả Chưa khớp.

## Requirements

### Functional Requirements

| Mã | Yêu cầu kiểm chứng | Nghiệm thu |
|---|---|---|
| FR-01 | Ưu tiên AUTH, PAY kèm PRESS hoặc MISMATCH, APP hoặc FIRST kèm PRESS. Không coi điểm kỹ thuật là đầu vào quyết định. | US1 · SC-01 |
| FR-02 | Giữ mọi căn cứ độc lập. Không xóa yêu cầu trực tiếp khi tự khai phủ nhận. Trả đủ lý do, kể cả xung đột. | US1 · SC-01 |
| FR-03 | Tách Xác minh, Chưa đủ dữ kiện và Chưa khớp quy tắc. Thiếu kênh không tự bảo đảm an toàn. | US2 · SC-02 |
| FR-04 | Chỉ dùng quan sát đủ tin cậy và YES có hiệu lực. Từ khóa, đề xuất, câu hỏi và thẻ chưa đủ điều kiện không được tạo tín hiệu dương. | US2 · SC-02 |
| FR-05 | Sau PAUSE không phát câu mới. Đếm đúng số đã dùng khi bằng chứng đến muộn. Cho phép sửa thủ công. | US3 · SC-03 |
| FR-06 | Đánh giá riêng kết quả ban đầu, sau xác nhận và sau sửa. Giữ nguyên hành động nếu chỉ đổi cách diễn đạt. | US3 · SC-03 |

### Key Entities

Luật có thứ tự, tập căn cứ dương, xung đột, nội dung dùng được, hành động và mã lý do. Căn cứ dương cần có nguồn được phép.

## Success Criteria

### Measurable Outcomes

- **SC-01** · Đúng 5/5 hàng PAUSE và các phản ví dụ tương ứng. AUTH kèm phủ nhận vẫn PAUSE và có CONFLICT.
- **SC-02** · Đúng 4/4 hành động và ba bước VERIFY → PAUSE → VERIFY khi bổ sung rồi rút PRESS.
- **SC-03** · Đủ kết quả của cả ba chính sách trên cùng mã. Tách bỏ sót, báo nhầm và mất cơ hội hỏi. 0 câu mới sau PAUSE ở ứng viên.
- **SC-04** · Mọi hàng của bảng quyết định chuẩn và phản ví dụ bắt buộc đều khớp. Không đổi hành động theo P1 hoặc câu chữ của mẫu. Đối chiếu với policy-4.4 trên cùng tập mã đã chuẩn hóa theo [chỉ số 003](../metrics.md#m003). Thiếu bằng chứng phải ghi chưa đo.

[Quy ước dữ liệu](data-model.md) · [Ca kiểm chi tiết](quickstart.md) · [Căn cứ](research.md) · [Rà soát](checklists/requirements.md)

## Assumptions

Giữ policy-4.4 cho hành động. Cơ chế dừng mới thuộc 001. Mọi thay đổi ngưỡng nghiệp vụ cần phiên bản riêng và phép thử ghép cặp. Mẫu chỉ phục vụ duyệt thiết kế. Chưa có số đo chất lượng thực tế.
