# Hợp đồng dữ liệu nội bộ 010

Tái sử dụng [quan hệ 009](../009-backend-foundation/data-model.md). Các tên dưới đây mô tả dữ liệu bàn giao logic. US1 mở rộng m12 bằng [m13](../../../backend/migrations/versions/m13_inference_pins.py), không thêm bảng: hash bất biến/khóa ngoại ghép tại ku_pins, chỉ mục môi trường, guard bản ghim/model/nguồn và ba trường ngân sách lease. [Hợp đồng sidecar và tích hợp](integration.md) ghi cách chuẩn hóa hash và ranh giới tin cậy của bản duyệt ngoài gói.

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

US2 ánh xạ Measurement.channels thành hai Channel trong Measurement.predictions, có request/digest/duration/bundle/hash khi đo; context phải khớp trước compose. model_predictions lưu hàng kênh, p1_assessments lưu P1; evidence_items được resolve bằng khóa cùng hồ sơ. Không thêm bảng/migration. SignalSummary chỉ đọc các trường đã lưu, NOT_RECORDED khi thiếu; metadata Fusion/g chưa lưu thuộc bước commit T010. [Biên adapter và dữ liệu US2](us2.md).

## US3 · m14

[Worker/snapshot](us3.md) thêm inference_results (một hàng cho một P1), khóa ngoại ghép tới ku_pins và nguồn của analysis_requests; chứa Technical JSON đóng, thiếu căn cứ, ID bằng chứng, generation, duration, thiết bị/kiểu số khi biết, phía ngưỡng nội bộ, thời gian/hạn và loại/đỉnh memory. model_predictions thêm inference_generation; trigger chỉ cho đúng generation còn chạy, cùng model/version/channel đã ghim trên đường non-fixture. Snapshot không cập nhật; hai predictions/P1/snapshot/state/outbox cùng transaction, cascade khi xóa hồ sơ. Tổng schema m14 là73 bảng; không tạo điểm/metadata cho hàng cũ. Device/dtype/memory thiếu giữ null/NOT_MEASURED.

signals/v1 thêm AVAILABLE/fusion; Assessment đọc đúng snapshot v4.4. Không tính lại P1/g từ dữ liệu cũ. Bảng monitoring_events và service_heartbeats nhận môi trường inference-test/research riêng với fixture/production; memory_kind phân biệt JOB_COMMIT với PROCESS_HIGH_WATER, không đổi nghĩa RSS cũ. Lượt US3 đầu chỉ nâng schema thử; sau review đã nâng hai public database local lên m14/73 và kiểm dữ liệu cũ không đổi. [Bằng chứng nâng local](../../../reports/backend-010-backend-handoff.md).
