# Backend/010 T006–T009 · Kênh/Fusion/kết quả

**Review bổ sung21/12/2026:** đã nối được browser Codex, review trực tiếp trạng thái kênh/điểm và sửa lối mở chi tiết khi phiên xác minh chưa hỗ trợ. [Biên bản và hai lỗi UI](backend-010-signal-ui-review.md). Phần UI BLOCKED bên dưới là tình trạng tại lượt triển khai ban đầu; gói/loader và đối chiếu mô hình thật vẫn BLOCKED.

21/12/2026 · `feature/backend-010-channels-fusion-results` từ develop/a7eb0d4. [Thiết kế và biên tích hợp](../specs/backend/010-inference-integration/us2.md). Không sửa agent/training, không tự merge develop/main.

Đã triển khai phần tính số độc lập với model runtime, ràng buộc kết quả theo hồ sơ và đọc chi tiết qua frontend. **Chưa hoàn tất native transform/loader T006 hoặc đối chiếu gói thật T009:** reports/fusion-evaluation.md vẫn không có, chưa nhận gói cuối/quyền/tập tham chiếu. Không dùng checkpoint đang train, không cài thư viện mô hình, không fit/chọn lại tham số hoặc ngưỡng.

| Task | Mã và bằng chứng | Trạng thái |
|---|---|---|
| T006 | AdapterBinding gồm hash trọng số/transform/quality/aggregation/class/device/dtype/nguồn; chuẩn hóa dấu, gộp cửa sổ, q, lý do thiếu và phân loại lỗi. Callback thử nhận payload TEST_ONLY | TESTED_SYNTHETIC phần adapter/chuẩn hóa; **BLOCKED** native model/decoder/transform/thiết bị thật |
| T007 | M3/M4, nhiệt độ một lần sau hợp nhất, bốn chế độ, null cho một kênh, ngưỡng ≥ trước làm tròn, không sync/four-class | Hoàn tất phần thuật toán, TESTED_SYNTHETIC |
| T008 | Context ghim request/digest/duration/bundle/hash; resolve ID bằng chứng thật trong DB, compose/wire v4.4; API đọc và frontend | Hoàn tất phần ánh xạ/đọc; commit/worker thật thuộc T010 |
| T009 | IN03–05 dựng, Decimal tham chiếu 60 chữ số và ATOL=0,00001 khóa trước; quyền/P1 bất biến/giới hạn 002/005 | TESTED_SYNTHETIC; **BLOCKED** clip/gói/thiết bị thật |

T006 và T009 giữ checkbox mở cho phần thật. T003/T005 gói thật vẫn mở, T010–T013 chưa triển khai. Không tuyên bố hoàn tất toàn bộ mốc suy luận.

## Thay đổi chính

`channels.py` không có native adapter mặc định, không import mã từ manifest hoặc nạp checkpoint. Chỉ callback tin cậy có binding khớp gói mới chạy; kết quả gắn request/digest/thời lượng/bundle/hash. Thứ tự lớp/dấu/gộp lạ hoặc không hữu hạn bị chặn. Thiếu mặt/giọng khác lỗi thiết bị/bộ nhớ/timeout; lỗi không trả số hoặc ABSTAIN giả. Hai kiểu gộp v1 được khai báo rõ, không tự chọn FPS/crop/resample/quality policy chưa duyệt.

`fusion.py` áp dụng đúng M3 logistic và M4 cổng chất lượng; không huấn luyện. B3 cần T/calibration; B1/B2 DEGRADED với P1 null, NONE/ABSTAIN null. Chặn khóa tham số thừa/thiếu/sync, giá trị hỏng và phép tính không hữu hạn. Dấu ngưỡng nội bộ không chọn hành động 002, logit/ngưỡng không đi vào Technical. Category=null và sync_valid=false theo phạm vi được duyệt của spec.

`result.py` compose thuần, trả hai prediction và ánh xạ p1_row cho T010, không tự commit. Technical kiểm lại trước wire, giữ null đúng schema. `resolve_evidence` truy xuất theo đúng request_id/digest/duration/hạn/tài sản LIVE; ID của người khác cùng byte cũng bị chặn. Giới hạn 1.000 tham chiếu, 900 cửa sổ/kênh và hai kênh; không đọc iterator không giới hạn. Không tạo XAI giả: temporal evidence không tự thành heatmap/attribution.

Tái dùng **72 bảng/m13**: model_predictions, p1_assessments, evidence_items, ku_pins; **không có migration hoặc DML public**. Không dùng xai_json chứa metadata Fusion. Fusion/g chưa được worker ghi thì API báo NOT_RECORDED, không tính lại từ điểm cũ. Ghi nguyên tử/generation/heartbeat/dọn media và lưu Fusion metadata ở commit còn thuộc T010.

## HTTP và frontend

GET `/api/v1/deepfake/assessments/{request_id}/signals` và `/web` cùng nguồn, chỉ USER sở hữu hồ sơ đã hoàn tất/còn hạn/chưa xóa. Thiếu login401, người khác/xóa404, chưa hoàn tất409, không có POST chấm điểm. DTO inference-signals/v1 không có logit/ngưỡng/hash manifest/quyền/path. Tách ILLUSTRATIVE/TEST_ONLY/MODEL; không có row từng kênh thì NOT_RECORDED/q null. Dữ liệu lưu không khớp nguồn/phiên bản/mode hoặc trùng kênh bị từ chối.

Frontend tại **Tùy chọn hồ sơ → Chi tiết kỹ thuật**: đọc cùng API, ghi rõ điểm mẫu/dữ liệu dựng, hiển thị B1/B2/B3/NONE và lý do thiếu. Đọc lại không chấm lại hoặc thay P1. Hủy request/chặn phản hồi cũ theo tài khoản/CSRF/mã hồ sơ; formatter từ chối dữ liệu không hữu hạn/sai schema và không echo lý do lạ. Không đổi luật/câu hỏi/consent hoặc luồng agent.

OpenAPI backend61/web60 path đã export; thêm schema nội bộ adapter/observation/context/signals. Baseline ENG03 không sửa. JSON Schema mô tả cấu trúc; các quan hệ ngữ nghĩa được kiểm thêm bằng validator runtime và ca đối chiếu frozen v4.4.

## Kiểm thử

- TDD: import test mới FAIL trước khi có module; sau triển khai đã chạy các ca math/binding và thử lại sau bổ sung giới hạn/evidence.
- **112/112 backend/contracts đạt trong 117,53 giây**: parity, signals, bundle, readiness-review, lifecycle, context-store, evidence-boundaries và toàn bộ contracts. Có đối chiếu cả Technical và Assessment v4.4, hai chủ cùng byte, ID bằng chứng bị tráo, expiry, sai class/sign/weights-binding, bốn chế độ, null/calibration/threshold và memory/device/timeout.
- Lượt trước108/108 trong94,03s; kiểm tăng dần29/29 trong13,30s và5/5 phần signals/evidence trong15,02s. Các lượt có trùng, không cộng thành tổng mới.
- Frontend: signals4/4, trạng thái4/4, API errors8/8; build/typecheck đạt. Kiểm Ruff/Prettier, diff và 42 checksum baseline trước bàn giao. Không chạy model/training hoặc dùng số đo này để đánh giá chất lượng cảnh báo.

002 với inference-test vẫn UNSUPPORTED_PIN; 005 vẫn NO_MANIFEST cho media chưa tích hợp. Hai ca chặn được kiểm riêng, không che giấu bằng script mẫu. Luồng 002 đang nối với fixture đã kiểm mở sửa/chốt lại giữ nguyên P1. IN03 thật và phần gói mới của IN05 vẫn BLOCKED, không thay bằng thành công của numeric oracle hoặc fixture.

## Chạy local

[Preview user](https://localhost:5194/) qua API8466, độc lập preview5193 cũ. Schema UUID thử riêng trong vetra_test/m13, kho/candidate TEST_ONLY riêng, chứng chỉ/trust có sẵn, không CA mới. Owner `review-010-us2` / `only-a-test-password`; tài khoản khác/operator/TOTP/schema/case IDs chỉ trong `artifacts/010-us2/private-*.json` ignored.

**25 bước HTTPS thực qua Vite đạt**, system trust/hostname verification: HTML và module UI phục vụ được, auth, gửi01/retry cùng mã, 08 ABSTAIN/null, hai chủ cùng byte khác mã và đọc chéo404, xóa404/logout401, client score bị400 và POST signals405. P1 của GETsignals bằng điểm đã lưu; không có số đo kênh thì null, không giả chất lượng. Đây là đọc/kết quả fixture **không phải chạy mô hình thật trên video**.

API helper `artifacts/010-us2/serve_review.py`, PID26284/exec93015; Vite PID25536/exec13674, kiểm PID/listener thực ở lượt sau. Giữ preview để review. Không đổi hoặc dừng preview cũ.

**UI trực quan BLOCKED:** open_in_codex trả queued; sau kernel reset, getBrowser(iab) vẫn Local browser access is unavailable for this chat. Chưa đọc DOM/ảnh hoặc thao tác modal mới trong browser. Không mở Chrome cá nhân/runner UI thay thế, không coi 25 request HTTP là review UI.

## Tiếp theo

Nhận reports/fusion-evaluation.md/gói cuối/quyền/tham chiếu và implement native adapter tương ứng để đóng phần thật T006/T009. Khóa decoder/transform/quality/device, kiểm probe/parity trên clip ngoài train được phép; không đổi ngưỡng khi đo. Khi làm T010, kiểm lại Measurement.context với lease rồi resolve_evidence và ghi toàn bộ kết quả trong một transaction, bổ sung metadata Fusion ghi một lần, heartbeat và dọn tệp. Tích hợp 002/005 cho gói mới cần bước riêng, không mở agent/training từ nhánh này.
