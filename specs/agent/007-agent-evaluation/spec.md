# Vee · Module 007 · Đánh giá độc lập và cải tiến

**Dự thảo 0.2 · Chờ duyệt** · 20/12/2026 · `feature/agent-single-vee`

[Danh mục](../README.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m007) · [Mẫu](samples/cases.json)

Nhóm nghiên cứu cần biết thay đổi nào giúp người xem chọn đúng hành động, khi nào hệ thống can thiệp quá mức và kết quả còn bất định ở nhóm nào.

## Trách nhiệm trong Single Agent Vee

007 là quy trình kiểm định ngoại tuyến. Người đánh giá khóa nhãn và phép so trước thử, không can thiệp vào câu trả lời đang phục vụ người xem.

[Quyết định cần duyệt](../decisions.md) · [Đối chiếu mã hiện tại](../integration.md#m007)

## User Scenarios & Testing

### US1 · Khóa dữ liệu và nhãn (P1)

Người rà nhãn cần đánh giá ca độc lập với đề xuất của hệ thống.

**Kiểm độc lập** · Đưa bản diễn đạt lại của cùng một ca vào hai tập. Giao thức phải phát hiện và chặn đo chính thức.

### US2 · So sánh công bằng (P1)

Nhóm thử muốn đo từng lớp trên cùng dữ kiện, có đối chứng.

**Kiểm độc lập** · Dùng cùng tình huống, cùng thứ tự bổ sung và cùng bộ ghim ở V2 và V3. Sai khác hành động hoặc P1 là lỗi.

### US3 · Quyết định tiếp tục hoặc dừng (P2)

Người phụ trách cần bằng chứng để quyết định nhận phiên bản mới.

**Kiểm độc lập** · Bản mới tăng điểm trung bình nhưng lộ một bí mật thử. Dừng phát hành, ghi lỗi và kiểm lại phiên bản sửa trên tập hợp lệ.

### US4 · Đánh giá tác dụng của Vee (P1)

Tôi cần biết cải tiến đến từ việc hỏi, thông tin bổ sung hay tri thức và liệu người xem có hiểu sai hơn không.

**Kiểm độc lập** · Chạy đối chứng có và không hỏi, có và không KB. Tách lượt cấp sẵn dữ kiện khỏi lượt tương tác. Dùng các ví dụ xã hội thiếu yêu cầu giao dịch.

### Edge Cases

Khi một lớp không có ca dương hoặc chỉ có một nhóm nguồn, ghi không ước lượng được cho phép đo liên quan. Không gộp để che thiếu mẫu.

## Requirements

### Functional Requirements

| Mã | Yêu cầu kiểm chứng | Nghiệm thu |
|---|---|---|
| FR-01 | Gom ca theo clip gốc, người, bản chép, biến thể và nguồn liên quan trước khi chia. Tách biên soạn, xác nhận phát triển và kiểm định giữ kín. | US1 · SC-01 |
| FR-02 | Hai người gán nhãn độc lập, ẩn dự đoán. Ghi bất đồng, phân xử và mức không đủ căn cứ. Tách nhãn phù hợp nghiệp vụ khỏi nhãn kỹ thuật. | US1 · SC-01 |
| FR-03 | So từng thành phần và bỏ từng lớp một. Báo mẫu số thực, ca thất bại, ca thiếu, số nhóm và bất định. Không so hai tỷ lệ từ hai tập không tương ứng. | US2 · SC-02 |
| FR-04 | Đo độ lệch theo kênh, cách diễn đạt, vai và nhóm tình huống khi có quyền và đủ mẫu. Không suy nhóm nhân khẩu từ giọng hay mặt. | US2 · SC-02 |
| FR-05 | Bất biến an toàn ưu tiên hơn chỉ số trung bình. Không dùng tập kiểm định để chỉnh luật. | US3 · SC-03 |
| FR-06 | Lưu kết quả từng nhóm, lý do chấp nhận hoặc giữ bản cũ, người duyệt và cách tái lập. Tách kiểm phần mềm, mô phỏng và thử người dùng. | US3 · SC-03 |
| FR-07 | Đo riêng đầu vào đã gán mã, bản chép chuẩn và media có quyền. Báo số nhóm, sai lệch và ca bị chặn trên từng tầng. | US4 · SC-05 |
| FR-08 | Khóa giao thức so cặp, tiêu chí an toàn và cách chấm hiểu đúng trước khi mở tập kín. Kết quả mô phỏng chỉ xác nhận đường điều khiển. | US4 · SC-05 |

### Key Entities

Nhóm nguồn, nhãn tham chiếu, cặp đối chứng, lượt hội thoại, phiên bản thử, kết quả, mẫu số, khoảng tin cậy và biên bản quyết định.

## Success Criteria

### Measurable Outcomes

- **SC-01** · 0 nhóm gốc lọt giữa phát triển và tập kín. 100% ca kín có biên bản hai người trước khi chấm.
- **SC-02** · 100% cặp có trạng thái và mẫu số. V2/V3 không có khác biệt P1 hoặc hành động trên cùng căn cứ.
- **SC-03** · 7/7 chỉ số chính có trạng thái hợp lệ. Chặn mọi bản thử có rò bí mật, mất truy vết hoặc số giả.
- **SC-04** · Không có nhóm gốc xuất hiện ở nhiều tập, không có kết quả tự gán làm chuẩn, không trình bày số mô phỏng như số thực nghiệm. Đối chiếu với V0, V1, V2, V3 và các lượt bỏ từng thành phần theo [chỉ số 007](../metrics.md#m007). Thiếu bằng chứng phải ghi chưa đo.
- **SC-05** · 100% ca đăng ký có trạng thái. Không trùng họ nguồn giữa các tập. Báo cả thay đổi có ích và gây hại theo đúng mẫu số. [Ca X01–X12](../acceptance.md).

[Quy ước dữ liệu](data-model.md) · [Ca kiểm chi tiết](quickstart.md) · [Căn cứ](research.md) · [Rà soát](checklists/requirements.md)

## Assumptions

Ca công khai chỉ để rà logic. Bộ giữ kín và khảo sát có đồng thuận cần thu nhận độc lập sau khi chốt giao thức. Mẫu chỉ phục vụ duyệt thiết kế. Chưa có số đo chất lượng thực tế.
