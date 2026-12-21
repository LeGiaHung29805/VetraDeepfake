# 010 US2 · Kênh, hợp nhất và kết quả

[Tasks](tasks.md) · [Hợp đồng worker](contracts/inference.md) · [Biên bản](../../../reports/backend-010-us2.md)

T006 có lớp adapter/chuẩn hóa đã kiểm dựng, **chưa có native transform hoặc loader thật**. T007 và phần ánh xạ/đọc kết quả T008 đã triển khai. T009 có IN03–05 dựng; kiểm thật còn BLOCKED vì thiếu báo cáo/gói duyệt. Phần tiếp nối [US3](us3.md) đã thêm worker TEST_ONLY, snapshot m14 và bộ đối chiếu; [biên bản](../../../reports/backend-010-us3.md). Không mở upload riêng hoặc coi callback dựng là suy luận mô hình thật.

## Biên xử lý kênh

`channels.DecodedClip` nhận dữ liệu đã giải mã từ worker: request_id, SHA-256, thời lượng, synthetic và payload nội bộ không xuất JSON/repr. Worker kiểm lease/quyền/hash byte thực, FPS/PTS, giới hạn giải mã và tài nguyên. Không nhận đường dẫn hoặc chọn model qua HTTP.

`NativeAdapter.extract_and_score` được mã ứng dụng tin cậy đăng ký, không import từ manifest; không có adapter mặc định. [Binding](contracts/adapter.schema.json) phải khớp nhánh/model_version/**hash trọng số**, phiên bản/hash biến đổi, gộp/chất lượng, thứ tự lớp, thiết bị/dtype và synthetic. Thiếu/sai thì dừng trước callback. Không tải/cài model hoặc tự đổi CPU/GPU. Native adapter tương lai phải tái lập đúng decoder/lấy mẫu/crop/chuẩn hóa/resample/cửa sổ được duyệt; tên phiên bản không chứng minh đã chạy đúng transform.

[Observation](contracts/observation.schema.json) có tối đa 900 cửa sổ/kênh, thời gian duy nhất/tăng dần trong [0,30.000] ms. Callback cung cấp q toàn clip theo quality_version; backend không tự chọn ngưỡng chất lượng. Thiếu kênh cần NO_FACE/NO_FRAMES hoặc NO_TRACK/NO_VOICE, không có logit/q. Kênh dùng được có logit hữu hạn/q∈[0,1]. LOW_QUALITY là degraded có số đo. Lỗi RAM/timeout/thiết bị/đầu ra hỏng ném lỗi, không biến thành thiếu tín hiệu. Native adapter phải dịch lỗi riêng của framework sang loại lỗi tương ứng; chưa kiểm framework/CUDA thực tế.

Margin `z = fake_logit_sign * (logits[1] - logits[0])`; dấu phải +1 cho REAL,FAKE, −1 cho FAKE,REAL; thứ tự output phải khớp gói. Hỗ trợ `mean-logit/v1` và `duration-weighted-logit/v1`; phiên bản khác bị chặn, không tự chọn. Adapter gộp các crop cùng cửa sổ theo quy trình đã khóa trước khi trả observation v1.

Kết quả kênh gắn request_id, digest, thời lượng và bundle_id/hash. Không dùng lại kết quả hồ sơ khác chỉ vì byte giống nhau. [Context](contracts/context.schema.json) khớp bộ ghim và còn hạn trước compose; worker T010 kiểm DB/generation/xóa/hạn trước commit như [US3](us3.md).

## Hợp nhất không huấn luyện

`fusion.py` chỉ áp dụng tham số khóa trước, không fit/chọn ngưỡng:

- M3: `z = bias + visual*z_v + audio*z_a`, đúng ba khóa này.
- M4: `g = sigmoid(gate_bias + gate_visual*q_v + gate_audio*q_a)`; `z = g*z_v + (1-g)*z_a + bias`, đúng bốn khóa này.
- B3: `P1 = sigmoid(z / temperature)`, T hữu hạn dương/calibration_version bắt buộc. Sigmoid ổn định số; tràn hoặc không hữu hạn bị từ chối. Nhiệt độ áp dụng một lần sau hợp nhất.
- Một kênh: B1/M1 hoặc B2/M2, DEGRADED, P1/calibration/threshold-side null. Không tái dùng nhiệt độ B3.
- Không có: NONE/ABSTAIN, P1/strategy null; là kết quả hoàn tất khi worker hỗ trợ.

`above_threshold` chỉ là số đo nội bộ khi B3 có ngưỡng duyệt: so P1 chưa làm tròn bằng ≥. Không đưa logit/ngưỡng vào Technical hoặc chọn hành động 002. Không có đồng bộ trong v1; tham số sync bị chặn. M3=LOGISTIC/g null, M4=GATED/g∈[0,1], sync_valid=false; category luôn null, không suy bốn lớp.

## Ánh xạ và lưu trữ

`result.compose` trả Measurement bất biến gồm TechnicalWire, hai prediction, context, evidence IDs và mã thiếu; không ghi DB. `TechnicalWire.wire()` kiểm lại rồi bỏ trường tùy chọn, giữ p1/category và quality/reason null theo schema. Test đối chiếu Technical và Assessment với ENG03 v4.4 gốc.

`resolve_evidence` đọc ID thật từ evidence_items dưới đúng request_id/digest/thời lượng, kiểm xóa/hạn/tài sản LIVE; không tin metadata gán lại cho ID của hồ sơ khác. Compose kiểm interval/extractor_version/trùng ID/hạn; tối đa 1.000 tham chiếu. Tham chiếu thời gian không chứng minh XAI: ghi XAI_NOT_AVAILABLE, không sinh heatmap/sóng âm giả.

US2 tái dùng model_predictions, p1_assessments, evidence_items và ku_pins m13. `prediction_rows()` không tạo điểm kênh đã hiệu chuẩn; `p1_row()` cung cấp ánh xạ cho worker. US3 tiếp tục với snapshot inference_results m14, kiểm Measurement.context và ghi predictions/P1/snapshot/tham chiếu/trạng thái/outbox cùng giao dịch. Metadata Fusion/g được lưu một lần trong snapshot; không suy g từ P1 hoặc dùng xai_json sai mục đích.

## API đọc và frontend

GET `/api/v1/deepfake/assessments/{request_id}/signals` và lớp `/web`, chỉ USER là chủ/còn hạn/chưa xóa. Chưa hoàn tất 409; người khác/xóa/hết hạn 404; thiếu đăng nhập 401. Không có POST hoặc chọn điểm/gói. [SignalSummary](contracts/signals.schema.json) không trả logit/ngưỡng/hash manifest/quyền/đường kho. OpenAPI additive 009 được export lại; 26 thao tác ENG03 giữ nguyên.

Tách ILLUSTRATIVE cho fixture, TEST_ONLY cho inference-test, MODEL cho research không synthetic. Không có model_predictions thì NOT_RECORDED/q null; không nội suy từ P1/nhãn mẫu. Nhiều phiên bản/nguồn/mode không khớp thì lỗi có kiểm soát. B3 có snapshot m14 trả AVAILABLE/Fusion đã lưu; ca cũ thiếu metadata giữ NOT_RECORDED, không tính lại. API đọc không ghi P1.

Frontend tại **Tùy chọn hồ sơ → Chi tiết kỹ thuật**: ghi rõ nguồn mẫu/dựng, giới hạn B1/B2/NONE; không hiện số giả. Có đọc lại, hủy request và chặn phản hồi cũ theo tài khoản/CSRF/request_id. Formatter kiểm schema/số hữu hạn và không echo mã lạ. Kiểm trực quan còn cần browser Codex hoạt động.

002 vẫn UNSUPPORTED_PIN cho inference-test; manifest 005 vẫn NO_MANIFEST với media chưa nối. Giữ hai tích hợp này BLOCKED riêng, không thay câu hỏi/luật hoặc cho nguồn thật nhận dữ liệu mẫu.
