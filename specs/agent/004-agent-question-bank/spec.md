# Vee · Module 004 · Ngân hàng câu hỏi xác minh

**Dự thảo 0.2 · Chờ duyệt** · 20/12/2026 · `feature/agent-single-vee`

[Danh mục](../README.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m004) · [Mẫu](samples/questions.json)

Vee chỉ hỏi điều còn thiếu có khả năng đổi khuyến nghị hoặc làm rõ một giới hạn cụ thể. Người xem luôn có thể xem lý do, bỏ qua và dừng.

## Trách nhiệm trong Single Agent Vee

004 là ngân hàng tĩnh và quy tắc chọn câu của Vee. Backend xác định câu nào đang mở và ghi lần phát. Các biến thể phải cùng nghĩa khi người dùng chọn Có.

[Quyết định cần duyệt](../decisions.md) · [Đối chiếu mã hiện tại](../integration.md#m004)

## User Scenarios & Testing

### US1 · Hỏi đúng lúc (P1)

Người xem muốn một câu ngắn, liên quan đến điều vừa thấy.

**Kiểm độc lập** · Đã có PAY và có người nhận. Hỏi về áp lực trước, không hỏi lại có giao dịch hay không. Khi nguồn rõ và không còn ứng viên, không phát câu.

### US2 · Giữ quyền kiểm soát (P1)

Người xem muốn bỏ một câu hoặc dừng hẳn mà không bị suy diễn câu trả lời.

**Kiểm độc lập** · Chọn Chưa rõ ở PRESS, còn MISMATCH hợp lệ. Bỏ qua MISMATCH rồi tải lại. Không lặp hai ý và không sinh câu trả lời phủ định.

### US3 · Xử lý phụ thuộc (P2)

Người xem muốn biết điều gì mất hiệu lực khi thu hồi thông tin.

**Kiểm độc lập** · Rút DUBBED đã xác nhận thì đóng các câu chỉ dựa vào DUBBED. Giữ quan sát công bố độc lập.

### US4 · Câu đã phát và câu được trả lời (P1)

Tôi muốn câu trả lời sau khi tải lại vẫn áp dụng đúng việc đã hỏi, kể cả khi mở hai tab.

**Kiểm độc lập** · Mở Q03 ở hai tab. Trả lời Chưa rõ ở tab A để mở Q04. Gửi Có cho Q03 từ tab B. Không được gán Có cho Q04.

### Edge Cases

Khi còn đề xuất chờ, không mở ý khác. Nếu chốt ngay với câu đang chờ, đóng câu như bỏ qua. Hết lượt không tự ghi người dùng đã dừng.

## Requirements

### Functional Requirements

| Mã | Yêu cầu kiểm chứng | Nghiệm thu |
|---|---|---|
| FR-01 | Chọn đúng một ý đủ điều kiện. Lọc nguồn, ngân hàng, lịch sử và dữ kiện trước khi xếp thứ tự. | US1 · SC-01 |
| FR-02 | Mỗi câu có lý do, lời trung tính, biến thể và ánh xạ Có, Không, Chưa rõ. Không hỏi giá trị mã hay tên thật. | US1 · SC-01 |
| FR-03 | Giới hạn ba lần phát trên cả phiên. Dừng, PAUSE, hết quyền hoặc mất điều kiện phải ngăn phát thêm. Xem lý do không tính lượt. | US2 · SC-02 |
| FR-04 | Xác nhận nhanh gắn đúng câu. Chữ tự do chờ xác nhận. Bỏ qua không ghi dữ kiện, dừng vẫn cho tự bổ sung. | US2 · SC-02 |
| FR-05 | Kiểm quan hệ cha con không có vòng, chỉ vô hiệu hóa nhánh phụ thuộc. Không cấp lại ý đã hỏi bằng mã câu khác. | US3 · SC-03 |
| FR-06 | Kiểm lại nguồn của câu trước khi hiển thị và ghi trả lời. Ghi lý do không hỏi nếu không còn ứng viên. | US3 · SC-03 |
| FR-07 | Ràng buộc lần phát với phiên, yêu cầu, ý, câu chữ đã duyệt, lý do và phiên bản. Chặn câu đã đóng hoặc hết quyền. | US4 · SC-05 |
| FR-08 | Giữ thứ tự hiện tại làm mốc so sánh. Không hỏi lại cùng ý trong phiên. Nếu có nhiều yêu cầu mà câu không chỉ rõ đối tượng, cho người dùng chọn phạm vi trước khi ghi. | US4 · SC-05 |

### Key Entities

Câu hỏi, ý định, điều kiện mở, lựa chọn, lý do, quan hệ phụ thuộc và thứ tự. Hai lời diễn đạt cùng ý dùng chung lịch sử đã hỏi.

## Success Criteria

### Measurable Outcomes

- **SC-01** · 8/8 ý chỉ mở khi đủ điều kiện. 16/16 cách viết gắn đúng ý. Q03 trước Q04 nếu cùng thỏa.
- **SC-02** · 0 câu thứ tư, 0 ý lặp, 0 lựa chọn Chưa rõ hoặc bỏ qua bị ghi thành Không.
- **SC-03** · 100% chuỗi rút cha đóng đúng nhánh. 0 dữ kiện độc lập bị mất trong ca sửa và thử đồng thời.
- **SC-04** · Không có câu thứ tư, câu lặp ý hoặc câu mới khi đã PAUSE. Tất cả câu có lý do, ba lựa chọn trả lời và thao tác bỏ qua. Đối chiếu với SCRIPTS mặc định trên sáu ca dựng theo [chỉ số 004](../metrics.md#m004). Thiếu bằng chứng phải ghi chưa đo.
- **SC-05** · 0 câu trả lời gắn nhầm lần phát, 0 lần GET làm tăng lượt, 16/16 cách viết giữ nghĩa Có sau biên tập. [Ca X04, X08, X11](../acceptance.md).

[Quy ước dữ liệu](data-model.md) · [Ca kiểm chi tiết](quickstart.md) · [Căn cứ](research.md) · [Rà soát](checklists/requirements.md)

## Assumptions

Ngân hàng dựng dùng được cho kiểm bộ chọn. Chỉ dùng ngân hàng đã duyệt và ghim khi tích hợp thật. Mẫu chỉ phục vụ duyệt thiết kế. Chưa có số đo chất lượng thực tế.
