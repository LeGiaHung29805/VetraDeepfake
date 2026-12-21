# Backend 010 · Suy luận trên video bằng gói mô hình đã kiểm

18/12/2026 · P0 · IN_PROGRESS: backend đã bàn giao TEST_ONLY, chờ giai đoạn tích hợp mô hình · [Mục lục](../README.md) · [Kế hoạch](plan.md) · [Task](tasks.md) · [Bàn giao backend](../../../reports/backend-010-backend-handoff.md) · [Tích hợp](integration.md) · [US2](us2.md) · [US3](us3.md)

## User Scenarios & Testing

### US1 · Kiểm đúng gói trước khi sử dụng (P0)

Nhóm nghiên cứu cần chứng minh dịch vụ đang dùng đúng phiên bản đã đánh giá. Kiểm độc lập trên gói được bàn giao, một bản tráo trọng số và một gói minh họa. Chỉ gói có quyền sử dụng, đúng phiên bản và đúng phạm vi phê duyệt được nhận.

### US2 · Đọc đúng kết quả theo tín hiệu có sẵn (P0)

Người xem cần biết kết quả kỹ thuật P1 nói về hình, tiếng hay cả hai. Kiểm bốn trường hợp đủ đôi, chỉ hình, chỉ tiếng và không có tín hiệu dùng được. Đối chiếu với kết quả tham chiếu trên chính các clip đó. Đổi câu trả lời ở 002 phải giữ nguyên P1.

### US3 · Hoàn tất an toàn khi có sự cố (P0)

Chủ hồ sơ có thể xóa trong lúc xử lý. Người vận hành có thể đổi gói cho lần kiểm tra mới. Thử đổi gói giữa lúc nhận và lúc trả kết quả, làm gián đoạn xử lý rồi gửi lại, sau đó thử xóa trước khi hoàn tất.

### Edge Cases

Tệp có luồng âm thanh nhưng thiếu giọng dùng được, ảnh thiếu mặt, thiếu hiệu chuẩn đơn kênh, sai dấu điểm, mất thiết bị, quá hạn và tác vụ cũ trả muộn. Lỗi xử lý phải phân biệt được với thiếu tín hiệu.

## Requirements

### Functional Requirements

| Mã | Điều cần bảo đảm | Kiểm |
|---|---|---|
| FR-01 | Chỉ nhận gói có nguồn, quyền và bằng chứng kiểm định khớp. Tách hoàn toàn điểm minh họa. | SC-01 |
| FR-02 | Ghim gói khi nhận hồ sơ. Mỗi lần xử lý lại dùng cùng phiên bản kể cả sau đổi gói hoặc quay lui. | SC-02 |
| FR-03 | Tái lập quy trình chấm của hai nhánh và phép hợp nhất đã chọn trên cùng đầu vào. | SC-03 |
| FR-04 | Chỉ công bố điểm theo kênh có căn cứ và hiệu chuẩn hợp lệ. Nêu lý do khi thiếu. | SC-04 |
| FR-05 | Lưu phiên bản, xuất xứ bằng chứng và kết quả bất biến cùng hồ sơ trước xác minh. | SC-05 |
| FR-06 | Giới hạn thời gian, tài nguyên và lần thử. Mất quyền xử lý hoặc xóa phải chặn kết quả muộn. | SC-06 |
| FR-07 | Chứng minh khả năng tái lập và tách quyết định cho phép thí điểm khỏi kết quả tích hợp kỹ thuật. | SC-07 |

### Key Entities

Mỗi hồ sơ ghim một gói gồm hai nhánh cuối và một phương án hợp nhất được chọn. Mỗi kênh có trạng thái và căn cứ riêng. Hồ sơ có tối đa một kết quả P1. Biên bản đối chiếu gắn gói, tập kiểm, thiết bị và sai lệch.

## Success Criteria

### Measurable Outcomes

| Mã | Điều kiện đạt |
|---|---|
| SC-01 | Mọi bản thiếu quyền, sai dấu kiểm, tráo thành phần hoặc giả lập trên đường thật đều bị chặn trước nhận việc. |
| SC-02 | Đổi A → B → A cho ba hồ sơ mới cho đúng ba bản ghim A, B, A. Hồ sơ đầu xử lý lại vẫn dùng A. |
| SC-03 | Trên toàn bộ tập đối chiếu đã khóa, từng điểm có thể đo nằm trong dung sai công bố trước khi chạy. Không lệch lựa chọn mô hình, trạng thái, kênh hoặc phía của ngưỡng. |
| SC-04 | Đúng cả bốn trường hợp kênh. Không có điểm giả khi thiếu hiệu chuẩn, không hợp nhất một kênh. Lỗi thiết bị không được tính thành thiếu tín hiệu. |
| SC-05 | Không có liên kết chéo giữa hai chủ gửi cùng clip. Sửa bối cảnh và chốt lại làm thay đổi 0 trường của P1. Thiếu bằng chứng có lý do. |
| SC-06 | Sau tranh chấp chỉ một kết quả cuối hợp lệ. Sau khi nhận xóa có 0 lần công bố mới, còn 0 tệp tạm sau dọn. Mọi lỗi tài nguyên có kết cục và lý do. |
| SC-07 | Báo đủ từng môi trường dự kiến, số ca, độ trễ gồm chờ, bộ nhớ đỉnh, lỗi và quyết định cho từng phạm vi. Thiếu đối chứng thật thì trạng thái vẫn là chưa nghiệm thu thật. |

## Assumptions

[Training/004](../../training/004-fusion-evaluation/tasks.md) chịu trách nhiệm chọn và đánh giá gói. 010 kiểm tích hợp trên clip ngoài train có quyền sử dụng trong môi trường cô lập. Mở upload cá nhân phụ thuộc [điều kiện riêng](../README.md). Không huấn luyện lại, tự đổi ngưỡng, suy danh tính, chấm ý định lừa đảo hay tự phát hành mô hình trong mốc này.
