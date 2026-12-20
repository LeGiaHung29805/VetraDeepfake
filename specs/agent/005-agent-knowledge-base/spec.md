# Vee · Module 005 · Nguồn và thẻ tri thức

**Dự thảo 0.2 · Chờ duyệt** · 20/12/2026 · `feature/agent-single-vee`

[Danh mục](../README.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m005) · [Mẫu](samples/cards.json)

Người xem cần biết một hướng dẫn dựa vào đâu và khi nào nó không còn áp dụng. Nhóm biên tập cần thay đổi nội dung mà không can thiệp kết quả kỹ thuật.

## Trách nhiệm trong Single Agent Vee

005 mô tả quyền đọc của Vee. Quy trình biên tập và phát hành thuộc backend/003. Một thẻ có thể làm rõ lời khuyên nhưng không sửa quan sát hoặc hành động.

[Quyết định cần duyệt](../decisions.md) · [Đối chiếu mã hiện tại](../integration.md#m005)

## User Scenarios & Testing

### US1 · Sàng lọc nguồn (P1)

Người biên tập cần giữ liên kết tài liệu và giới hạn trích dẫn.

**Kiểm độc lập** · Nhận URL công khai chưa rõ quyền. Chỉ lưu tham chiếu. Không cho xuất bản hoặc chuyển nội dung đến dịch vụ khác.

### US2 · Áp dụng thẻ đúng tình huống (P1)

Người xem cần nguồn và lý do phù hợp, kể cả khi không tìm được hướng dẫn.

**Kiểm độc lập** · K02 chỉ gợi ý khi có phép đo hợp lệ, đủ hai kênh và còn thiếu DUBBED. Xác nhận Có mới được khớp. Thiếu tiếng thì loại.

### US3 · Giữ lịch sử và thu hồi (P2)

Người vận hành cần ngừng hướng dẫn lỗi ở cả hồ sơ cũ và mới.

**Kiểm độc lập** · Ghim A ở R1, phát hành K05 trong R2, tạo B. Rút K05 và quay lui. B không dùng lại thẻ hoặc gợi ý dẫn xuất.

### US4 · Thẻ có nguồn và quyền hiện hành (P1)

Tôi cần phân biệt lời khuyên đã xem trước đây với hướng dẫn còn hiệu lực sau khi rút nguồn.

**Kiểm độc lập** · Mở hồ sơ R2 đang khớp K05, rút thẻ, quay lui và đọc lại ở hai tab. So với trường hợp nguồn còn quyền nhưng sai phiên bản quyết định.

### Edge Cases

Hai nguồn mâu thuẫn thì cách ly nội dung tranh chấp, ghi nguyên nhân và yêu cầu biên tập viên rà lại. Không lấy số lượt lặp làm bằng chứng.

## Requirements

### Functional Requirements

| Mã | Yêu cầu kiểm chứng | Nghiệm thu |
|---|---|---|
| FR-01 | Theo dõi chủ quản, phạm vi, phiên bản và hạn nguồn. Loại nhận diện và lệnh nhúng. Tách hai luồng tài liệu và phản hồi. Chỉ nhận chủ đề khi có quyền góp mã, xóa khi rút. Phải có nguồn độc lập trước khi dùng. | US1 · SC-01 |
| FR-02 | Có ca dương, ca loại trừ và người duyệt khác người soạn. Khi sửa thẻ phải rà lại. Đã duyệt vẫn cần phát hành. | US1 · SC-01 |
| FR-03 | Lọc theo quyền, ngôn ngữ, thời hạn, nguồn, bản ghim, phủ định và loại trừ trước xếp hạng. Từ khóa đơn độc không tạo dữ kiện. | US2 · SC-02 |
| FR-04 | Phân biệt khớp, gợi ý, không khớp, thu hồi và lỗi dịch vụ. Chỉ dẫn nguồn đúng thẻ. Không tạo khẳng định khi vắng căn cứ. | US2 · SC-02 |
| FR-05 | Ghim đồng bộ thẻ, bộ câu và chỉ mục. Thu hồi chặn cả câu và bí danh phụ thuộc nhưng giữ xác nhận có nguồn độc lập. | US3 · SC-03 |
| FR-06 | Khi lỗi tra cứu, dùng mẫu độc lập còn quyền. Không dùng lỗi làm điều kiện mở lượt sinh. | US3 · SC-03 |
| FR-07 | Chỉ ghép thẻ khi cùng hồ sơ, bản hướng dẫn, bản phát hành và đủ quyền hiện hành. Nếu không chứng minh được liên kết, hiển thị mẫu độc lập còn quyền. | US4 · SC-05 |
| FR-08 | Bảo tồn mã kiểm toán khi được phép. Chặn nội dung đã rút và các dẫn xuất phụ thuộc trong lịch sử, bộ nhớ đệm và phản hồi đến muộn. | US4 · SC-05 |

### Key Entities

Sổ nguồn, phiên bản tài liệu, quyền, thẻ, điều kiện cần và loại trừ, mã câu, chỉ mục, phê duyệt và thu hồi.

## Success Criteria

### Measurable Outcomes

- **SC-01** · 14/14 nguồn tham khảo bị chặn khi thử xuất bản trực tiếp. 7/7 tình huống tiếp nhận đúng quyền. Không chấp nhận tự duyệt.
- **SC-02** · Đúng cả hai đối chứng trên mỗi thẻ. K02 chỉ khớp khi có đủ phép đo và xác nhận, K04 luôn bị loại khi rút.
- **SC-03** · Đúng toàn bộ ma trận R1/R2 và thu hồi. 0 gợi ý bị rút còn xuất hiện, 0 lỗi tra được ghi là MISS.
- **SC-04** · Không thẻ ngoài quyền, sai phiên bản hay đã rút xuất hiện. Mỗi thẻ đủ điều kiện phải trỏ được về đúng bản nguồn. Đối chiếu với mẫu cố định và tra từ khóa trên cùng bộ ca đủ quyền theo [chỉ số 005](../metrics.md#m005). Thiếu bằng chứng phải ghi chưa đo.
- **SC-05** · 0 thẻ sai bản hoặc đã rút được phục vụ. 100% trường hợp không kiểm chứng được nguồn đi đường dự phòng phù hợp quyền. [Ca X06, X08, X09, X10](../acceptance.md).

[Quy ước dữ liệu](data-model.md) · [Ca kiểm chi tiết](quickstart.md) · [Căn cứ](research.md) · [Rà soát](checklists/requirements.md)

## Assumptions

Mẫu là bản biên tập ngoài luồng. Backend/003 sở hữu phát hành và kiểm quyền. Chưa tự động quét web. Mẫu chỉ phục vụ duyệt thiết kế. Chưa có số đo chất lượng thực tế.
