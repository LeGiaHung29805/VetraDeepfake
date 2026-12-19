# Hợp đồng dữ liệu nội bộ 010

Tái sử dụng [quan hệ 009](../009-backend-foundation/data-model.md). Các tên dưới đây mô tả dữ liệu bàn giao logic. Chưa yêu cầu tạo bảng hoặc thay migration. Trước khi triển khai, kiểm những trường m06 chưa lưu được và đề xuất migration tiến nếu cần.

| Trường | Ràng buộc |
|---|---|
| `Bundle.identity` | Mã bất biến, phiên bản schema, SHA-256 manifest chuẩn, pipeline_id, nguồn và quyền, tham chiếu phê duyệt đúng môi trường. Đối chiếu dấu kiểm ngoài gói. Cấm synthetic trên đường thật. |
| `Bundle.branches` | Đúng một M1 và một M2 cuối. Mỗi nhánh có mã, phiên bản, đích, hash trọng số, thứ tự lớp, quy tắc dấu, biến đổi và gộp theo thời gian. |
| `Bundle.fusion` | Một lựa chọn M3 hoặc M4 cho B3, đích OR, hệ số, phiên bản chất lượng, nhiệt độ hữu hạn dương và mã hiệu chuẩn. Ngưỡng đã khóa thuộc [0,1] nếu cho phép cảnh báo. Thiếu ngưỡng thì tắt cảnh báo. |
| `Job.pin` | request_id liên kết một bộ bundle_id, manifest_hash và môi trường bất biến. Mỗi lần claim có generation riêng. Nguồn media thuộc cùng hồ sơ và còn hạn. |
| `Measurement.channels` | Đúng hai trạng thái kênh. Logit hữu hạn và chất lượng trong [0,1] cho kênh dùng được. Kênh thiếu có lý do, không giả số. |
| `Measurement.technical` | Một kết quả theo [bảng chế độ](contracts/inference.md), P1 hữu hạn trong [0,1] hoặc null. Kết quả lỗi không tạo dòng P1. |
| `Measurement.evidence` | Tập tham chiếu có thể rỗng, mỗi mục thuộc cùng request_id, digest nguồn, phiên bản trích và thời gian hợp lệ theo 005. Thiếu căn cứ có lý do. |
| `Comparison.run` | Gói, tập ngoài train và hash, thiết bị, cấu hình, dung sai khóa trước, sai lệch từng đại lượng, số ca lệch trạng thái và kết luận. Báo cáo công khai chỉ chứa số tổng hợp và mã đã lược. |

Bundle đã được phê duyệt có thể được chọn hoặc rút khỏi phục vụ. Đổi con trỏ chỉ áp dụng hồ sơ mới. Nếu gói cũ bị cấm sử dụng, dừng xử lý và báo lỗi, không tự đổi gói. Vòng đời job và xóa theo 009.
