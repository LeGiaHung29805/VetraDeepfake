# Agent 008 · Theo dõi từng bước của Vee V2 trên dashboard Backend 008

**Bản bổ sung để review** · [MON-01–03, REG-01–03, COST-01–03 · Trace, sổ quyết định và hạn mức](activation-review.md). Chưa triển khai các đề xuất mới.

**Đã duyệt M01 và Agent 008** · 24/12/2026 · Bản duyệt `3830450`. Triển khai trên `feature/agent-008-vee-ops` từ `develop@05e4d62`. [Biên bản localhost](../../../reports/vee-monitoring.md).

**[Đọc hồ sơ mẫu trước](quickstart.md)** · [Đối chiếu FIN19](research.md) · [Mô hình và cách đếm](data-model.md) · [Hợp đồng](contracts/monitoring.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md)

Người vận hành cần giải thích được một cảnh báo chỉ từ trang **Sức khỏe dịch vụ**. Với hồ sơ đã thử, Vee đã chốt và trả thẻ. Ở mốc đối chứng, trang báo chưa chốt và không có thẻ. Đề xuất giữ một dashboard, bổ sung dòng thời gian Vee và các chỉ số có thể kiểm lại trên cùng lứa hồ sơ.

## User Scenarios & Testing

### US1 · Đọc một hồ sơ từ tiếp nhận đến chốt (P1)

Khi nhận phản ánh “Vee hỏi rồi đột ngột bảo dừng”, operator mở trace từ danh sách ca. Ưu tiên việc này trước thống kê vì chỉ một hồ sơ đã cho thấy sai lệch.

1. Với ca M01, khi mở trace sau chốt, thấy ban đầu thiếu dữ kiện, lý do phát Q01, mốc câu trả lời được nhận, R01 đưa ra PAUSE khi P1 chờ, lý do không hỏi tiếp, kết quả tra thẻ sau cảnh báo, tình trạng Shadow, P1 về sau và đúng một lần chốt.
2. Nếu chưa tải thẻ, hiện “Chờ đọc bổ sung”. Khi kho lỗi hay bị thu hồi, giữ cảnh báo, nêu nguyên nhân và che thẻ theo quyền. Không suy ra người xem đã đọc thẻ.
3. Nếu hai việc cùng có mặt, hiển thị riêng luật cho từng việc và đánh dấu việc quyết định hành động chung. Nếu không có đo thời gian, hiện “Chưa đo”.

### US2 · Kiểm tra số liệu vận hành (P1)

Người trực cần phân biệt trường hợp người dùng chưa chốt với trường hợp bộ đếm bỏ sót Vee. Kiểm độc lập bằng lứa có một hồ sơ cũ, một hồ sơ Vee chốt hai lần và một hồ sơ Vee chưa chốt.

1. Chọn lứa trên, thấy 3 hồ sơ, 2 phiên Vee, 1 hồ sơ Vee từng chốt, 2 lượt chốt Vee. Chốt của luồng cũ nằm ở dòng riêng. Mở lại, sửa và gửi lại cùng lệnh có cách tính riêng.
2. Khi chọn nguồn mẫu, xem được số câu phát, trả lời, dừng, tra kho, bản Shadow và các mốc EXPLAIN. Chuyển sang nguồn thật không mang theo số liệu mẫu.
3. Khi mất nguồn Shadow, các phần đủ dữ liệu vẫn đọc được. Ô bị ảnh hưởng nêu nguồn thiếu. Khi nguồn đầy đủ và không có lượt thì hiện 0.

### US3 · Điều tra dự phòng mà không tác động người dùng (P1)

Operator cần biết vì sao lời giải thích không xuất hiện. Kiểm riêng trên phiên giả lập có đặt chỗ và chưa giao.

1. Mở lại trang nhiều lần vẫn thấy 1 đặt chỗ, 0 lần giao, 0 lần gọi ngoài nếu đã xác nhận môi trường giả lập. Phiên không đổi. Khi nguồn xác nhận hết hạn xử lý, hiện lý do dự phòng.
2. Khi người xem rút quyền, hồ sơ hết hạn hoặc nhân viên mất vai trò, lần đọc tiếp theo loại dữ liệu không còn quyền. Phản hồi đến trễ không khôi phục nội dung cũ.

### Edge Cases

- Từ chối trước cấp hồ sơ, phiên cũ thiếu lịch sử, chốt khi P1 chưa về, mất worker, lỗi ghi quan sát, sự kiện trùng hoặc đến muộn.
- Người dùng bỏ qua, tự mở câu, sửa, rút, dừng, mở lại, chốt lại. Câu đã phát có thể bị ẩn do PAUSE hoặc mất quyền với thẻ.
- Kho tắt, không ghim được bản, chưa đọc, thiếu dữ kiện, thiếu thẻ, cách ly, hết hạn, thu hồi và lỗi đọc có ý nghĩa khác nhau.

## Requirements

### Functional Requirements

| Mã | Operator cần thấy hoặc được bảo đảm | Kiểm |
|---|---|---|
| FR-01 | Một dòng thời gian chung, có nguồn, thứ tự, phiên bản, trạng thái, lý do tiếng Việt kèm mã và thời lượng khi có đo. Giữ sự kiện tiếp nhận, worker, lỗi và retry. | SC-01, 04 |
| FR-02 | Tách trạng thái kỹ thuật P1 khỏi hướng dẫn, luật, mẫu lời dẫn, việc quyết định và thời điểm cảnh báo. PAUSE vẫn trả ngay cả khi P1 đang chờ. | SC-01, 05 |
| FR-03 | Cho biết lý do phát hoặc im lặng, lượt chủ động trên trần 3, lượt tự mở, trả lời, bỏ qua, sửa, rút và lý do dừng. Phân biệt dừng hỏi với chốt. | SC-01, 02 |
| FR-04 | Chỉ rõ bản kho ghim, mục đích tra, kết quả và lý do chọn thẻ chính hoặc không trả thẻ. Đọc bổ sung không đổi số câu, lần chốt hay phiên bản. | SC-01, 03 |
| FR-05 | Theo dõi Shadow theo phiên bản dữ kiện và từng việc. Phân biệt bật cấu hình, có hiệu lực, có bản ghi và có kết quả định lượng. Điểm cụ thể vẫn nội bộ. | SC-01, 04 |
| FR-06 | Tách đủ điều kiện, đặt, giao giả lập, gọi ngoài, kết quả, lần trả và dự phòng EXPLAIN. Ghi lý do bỏ qua khi biết. Tối đa một chỗ suốt hồ sơ. | SC-03, 05 |
| FR-07 | Hiển thị trạng thái hiện tại, từng chốt và số lần chốt theo từng luồng. Giữ nguyên số liệu cũ, ghi rõ phạm vi. Không nhân số khi tải lại hay ghép nhiều nguồn. | SC-02 |
| FR-08 | Dùng chung bộ lọc 008, nhãn mẫu, mốc cập nhật, mẫu số, độ phủ, lý do thiếu và cờ giới hạn. Từ tổng quan mở được ca tương ứng. | SC-02, 04 |
| FR-09 | Chỉ operator đủ quyền trong tổ chức xem được mã đã lược. Không lưu thêm nội dung cá nhân, điểm Shadow hoặc lời giải thích vào trace. Giữ hạn lưu của hồ sơ. | SC-06 |
| FR-10 | Xem giám sát không tạo tác vụ hay sửa trạng thái. Thiếu quan sát không đổi hướng dẫn, quyền, P1, ngân sách hoặc kết quả chốt. | SC-05, 06 |

### Key Entities

Hồ sơ có một mã trace và tối đa một phiên Vee V2. Mỗi phiên có các phiên bản, mỗi lần phát câu có danh tính riêng. Một lần đổi dữ kiện có thể có nhiều kết quả Shadow theo việc và thao tác. Một lần chốt đóng phiên cho tới khi mở lại. Lượt EXPLAIN thuộc cả hồ sơ. Quan sát từng bước chỉ mô tả những gì hệ thống đã làm.

## Success Criteria

### Measurable Outcomes

- **SC-01** · Trên M01, người duyệt trả lời đúng 7/7 câu ở [phiếu mẫu](quickstart.md) trong tối đa 2 phút từ lúc mở trace, không cần đọc cơ sở dữ liệu. Đây là mục tiêu đề xuất.
- **SC-02** · Hai lứa M01 và US2 đối soát đúng từng số đếm. Gửi lại lệnh, hai tab hoặc tải lại 10 lần làm tăng 0 lượt nghiệp vụ.
- **SC-03** · Phân biệt đúng mọi nhánh kho và EXPLAIN trong [ma trận](quickstart.md). Không tăng ngân sách khi mở lại. 0 cuộc gọi ra ngoài trong thử nghiệm.
- **SC-04** · Mọi ô thiếu đo có lý do. 0 trường hợp hiển thị số 0 thay cho thiếu dữ liệu. Không gán thời gian cả hồ sơ cho bước con hoặc trộn lứa.
- **SC-05** · 0 sai khác nghiệp vụ khi bật/tắt đo và khi mất nguồn đo. PAUSE xuất hiện trước khi nhả kho chậm. Giữ mức tăng P95 không quá 10% theo M001-04 cho từng cấu hình.
- **SC-06** · 0 lần đọc trái quyền, 0 trường cấm, 0 thay đổi nghiệp vụ sau 10 lần đọc dashboard và trace. Tất cả ca xóa, hết hạn và thu hồi đều qua.

## Assumptions

Dùng [Backend 008](../../backend/008-system-monitoring/integration.md), [phiên V2](../001-agent-orchestration/contracts/session-api.md), [quyền 004](../../backend/004-identity-consent/spec.md) và [vòng đời 009](../../backend/009-backend-foundation/lifecycle.md). Chỉ nghiệm thu localhost với dữ kiện dựng đã có. Agent 008 là mốc đo sau 007, Vee vẫn là một trợ lý.

Chưa đổi Rule 003, kho, ngưỡng hay cách hỏi. Chưa bật AUTO_MISS, FLEX_V1, nhà cung cấp, điểm hiển thị, ML/DL, ASR/OCR, tải 2/4 worker hoặc phát hành. [Đánh giá độc lập 007](../007-agent-evaluation/tasks.md) và [nghiệm thu vận hành](../../operations/001-operations-acceptance/tasks.md) vẫn mở.

## Bổ sung đã duyệt T018–T023

US1 cần đọc được quyết định có thời điểm và phiên bản, tình trạng kho, Shadow và EXPLAIN kể cả sau dòng 200. US2 cần phân biệt cấu hình hiện tại với các chế độ đã quan sát trong lứa, xem độ phủ theo nguồn và P50/P95 trả PAUSE đầu. US3 cần thông báo rõ khi quá hạn nhưng chưa có kết quả. Tất cả mã luật có lời giải thích tiếng Việt. Giữ phạm vi localhost, dữ kiện mẫu và các tiêu chí SC-01–06 ở trên.
