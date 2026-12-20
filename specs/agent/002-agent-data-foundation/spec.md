# Vee · Module 002 · Từ điển sự kiện và tiếng Việt

**Dự thảo 0.2 · Chờ duyệt** · 20/12/2026 · `feature/agent-single-vee`

[Danh mục](../README.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m002) · [Mẫu](samples/events.json)

Người xem cần biết điều gì thực sự được yêu cầu, ai đưa ra yêu cầu và điều gì còn mơ hồ. Một cụm từ đơn lẻ có thể xuất hiện trong quảng cáo, lời cảnh báo hoặc yêu cầu thật.

## Trách nhiệm trong Single Agent Vee

002 cung cấp bản ghi quan sát cho backend. Mỗi bản ghi gắn một mệnh đề với đoạn nguồn, vai nói và yêu cầu cụ thể. Dữ kiện tự khai đi đường xác nhận của 001.

[Quyết định cần duyệt](../decisions.md) · [Đối chiếu mã hiện tại](../integration.md#m002)

## User Scenarios & Testing

### US1 · Phân biệt ý nghĩa gần nhau (P1)

Người xem muốn hệ thống hiểu từ “mã” đúng trong ngữ cảnh của câu.

**Kiểm độc lập** · Cho cùng một kênh, lần lượt dùng “Gửi tôi mã OTP” và “Gửi mã giảm giá”. Chỉ câu đầu tạo yêu cầu xác thực trực tiếp.

### US2 · Ghi nhận đúng nguồn (P1)

Người xem muốn sửa cách hiểu một câu tự khai trước khi hệ thống dùng nó.

**Kiểm độc lập** · Cùng câu thúc ép ở bản chép và ô chat. Bản chép có mốc hợp lệ là quan sát. Câu chat chỉ là đề xuất cho tới khi xác nhận.

### US3 · Đọc đúng phiên bản (P2)

Người kiểm tra muốn mở lại hồ sơ cũ mà ý nghĩa không đổi.

**Kiểm độc lập** · Mở lại hồ sơ cũ nói giao dịch lần đầu. Tạo hồ sơ mới có cùng câu. Không được biến cả hai thành yêu cầu trả trước.

### US4 · Quan sát có nguồn và cùng yêu cầu (P1)

Tôi cần xem được vì sao một câu được hiểu là yêu cầu trực tiếp, nhất là khi có nhiều người nói.

**Kiểm độc lập** · So clip có lời nhờ thanh toán và lời giục học bài với clip giục thanh toán đúng hóa đơn. Thử thêm bản chép thiếu phủ định có dấu hiệu chất lượng kém.

### Edge Cases

Câu kể lại có cả câu trích và lời yêu cầu mới cần tách mệnh đề. Mất âm thanh không được ghi nhận như một phủ định.

## Requirements

### Functional Requirements

| Mã | Yêu cầu kiểm chứng | Nghiệm thu |
|---|---|---|
| FR-01 | Dùng danh mục 11 ý và tín hiệu đo SYNC riêng. Mỗi ý có định nghĩa, điều kiện hợp lệ, trường hợp loại và nguồn. | US1 · SC-01 |
| FR-02 | Ghi riêng yêu cầu trực tiếp, phủ định, trích dẫn, chưa chắc. Câu vô hại có thể không sinh mã. Giữ nhiều ý cùng xuất hiện. | US1 · SC-01 |
| FR-03 | Phân biệt lời trong clip, chữ trên khung hình, bản chép tay và tự khai. Mất từ phủ định, không rõ vai hoặc hai nguồn trái nhau phải hạ mức chắc chắn hoặc đánh dấu xung đột. | US2 · SC-02 |
| FR-04 | Chỉ phép đo đã kiểm mới cấp SYNC. Cấm suy kỹ thuật từ giọng địa phương, chức danh hoặc lời tự nhận. | US2 · SC-02 |
| FR-05 | Tách FIRST cũ và ADVANCE_FEE_REQUIRED mới theo bộ ghim. Cấm dùng lẫn từ điển, câu hỏi và nhãn hiển thị giữa hai nghĩa. | US3 · SC-03 |
| FR-06 | Truy vết biến thể về nhóm gốc, quyền và cách tạo. Chỉ nhận ví dụ không chứa thông tin nhận diện. | US3 · SC-03 |
| FR-07 | Chỉ công nhận yêu cầu trực tiếp khi kiểm được nguồn, vai, đối tượng, phạm vi, mốc và hành vi lời nói. Đánh dấu thiếu hoặc xung đột nếu chưa đủ. | US4 · SC-05 |
| FR-08 | Giữ mã giao dịch lần đầu của hồ sơ cũ. Dùng mã trả phí trước riêng trên bộ mới và từ chối ghim không tương thích. | US4 · SC-05 |

### Key Entities

Mã sự kiện, câu minh họa, vai nói, đích, nguồn và cực tính. Bản từ điển là một phần của bộ ghim.

## Success Criteria

### Measurable Outcomes

- **SC-01** · 11/11 ý có cặp trực tiếp và phản ví dụ. Không gán AUTH cho mã ưu đãi hoặc ADVANCE_FEE_REQUIRED cho “lần đầu”.
- **SC-02** · 0 tự khai chưa xác nhận biến thành quan sát, 0 SYNC thiếu phép đo. Báo đúng cực tính trên từng nguồn thử.
- **SC-03** · 100% hồ sơ cũ mở đúng nghĩa cũ. Ngăn mọi bộ ghim trộn FIRST cũ và ADVANCE_FEE_REQUIRED mới.
- **SC-04** · Tất cả cặp quan trọng về bí mật, phủ định và ADVANCE_FEE_REQUIRED qua kiểm duyệt hai người. Không có SYNC do người dùng tự khai. Đối chiếu với PATTERNS trên 574729c theo [chỉ số 002](../metrics.md#m002). Thiếu bằng chứng phải ghi chưa đo.
- **SC-05** · 0 quan sát mơ hồ được nâng thành yêu cầu trực tiếp. Cả hai cặp khác và cùng yêu cầu đều giữ đúng quan hệ, 0 lần viết lại lịch sử. [Ca X03, X04, X07, X10](../acceptance.md).

[Quy ước dữ liệu](data-model.md) · [Ca kiểm chi tiết](quickstart.md) · [Căn cứ](research.md) · [Rà soát](checklists/requirements.md)

## Assumptions

Có thể dùng bản chép tay dựng để tách lỗi hiểu ngôn ngữ khỏi lỗi nhận dạng tiếng nói. Không huấn luyện bộ nhận dạng trong mốc này. Mẫu chỉ phục vụ duyệt thiết kế. Chưa có số đo chất lượng thực tế.
