# Công việc 010 · Tích hợp suy luận

[Spec](spec.md) · [Plan](plan.md) · [IN01–07](quickstart.md) · [US1](integration.md) · [US2](us2.md) · [US3](us3.md) · Đường dẫn tính từ gốc repo. US1–US3 có mã và kiểm dựng; chưa nghiệm thu suy luận thật.

## 1. Chuẩn bị
- [x] T001 FR-01 · Kiểm biên bản training/004 T009 và quyền trong reports/fusion-evaluation.md. Ghi phạm vi và tình trạng thiếu gói vào reports/acceptance.md. **Đã audit: thiếu báo cáo/gói duyệt, BLOCKED kiểm thật; không xác nhận quyền từ dữ liệu dựng.**

## 2. Điều kiện chung
- [x] T002 FR-01, FR-06 · Tách cấu hình thử, kho và giới hạn tài nguyên ở backend/app/inference/config.py. Từ chối cấu hình thiếu hoặc lẫn fixture. **Đã kiểm cấu hình/I/O kho; thực thi hạn RAM/VRAM và probe thiết bị khi chạy mô hình thuộc T006/T010.**

## 3. US1 · Chỉ nhận đúng gói
- [ ] T003 [P] [US1] FR-01 · Kiểm đầu vào tại backend/app/inference/bundle.py theo [data-model.md](data-model.md) `Bundle.identity`, `Bundle.branches` và `Bundle.fusion`. Kiểm hash trước nạp và probe khi ready.
- [x] T004 [P] [US1] FR-02 · Ghim và lọc đúng môi trường tại backend/app/analysis/store.py và backend/app/jobs/leases.py theo [data-model.md](data-model.md) `Job.pin`. Giữ bản cũ qua đổi con trỏ. **TESTED_SYNTHETIC; chưa mở nhận hoặc chạy media thật.**
- [ ] T005 [US1] SC-01, SC-02 · Chạy IN01–02 tại backend/tests/test_inference_bundle.py, gồm gói sai và job khác môi trường.

T003 đã có schema/kiểm dữ liệu, hash artifact, dấu duyệt ngoài gói và probe kho/registry ở ready; không nạp mô hình. T005 đã có IN01–02 TESTED_SYNTHETIC, gồm A→B→A, revoke, tranh chấp bản ghim và cách ly môi trường. Giữ hai checkbox mở vì chưa có gói được duyệt để kiểm loader/probe ready thật. Không thay phần thật bằng fixture. [Bằng chứng và giới hạn](../../../reports/backend-010-us1.md).

## 4. US2 · Tái lập tín hiệu và P1
- [ ] T006 [P] [US2] FR-03 · Tái lập biến đổi và điểm từng kênh trong backend/app/inference/channels.py theo [data-model.md](data-model.md) `Measurement.channels`.
- [x] T007 [P] [US2] FR-03, FR-04 · Ánh xạ M3/M4, hiệu chuẩn và thiếu kênh trong backend/app/inference/fusion.py theo [data-model.md](data-model.md) `Measurement.technical`. Kiểm bằng logit định trước. **TESTED_SYNTHETIC; không fit/chọn lại tham số.**
- [x] T008 [US2] FR-05 · Liên kết kết quả và mã thiếu ở backend/app/inference/result.py theo [data-model.md](data-model.md) `Measurement.evidence` và hợp đồng 005. Kiểm schema v4.4 trước trả. **Đã có compose/resolve bằng chứng/API đọc/frontend; commit worker thuộc T010.**
- [ ] T009 [US2] SC-03, SC-04, SC-05 · So tham chiếu và quyền bằng IN03–05 ở backend/tests/test_inference_parity.py. Kiểm riêng phần đã nối của 002, 005.

T006 có adapter binding/chuẩn hóa/gộp/phân loại lỗi, nhưng thiếu native transform/loader thật để xác nhận FPS/PTS/crop/resample/thiết bị; không đánh dấu xong từ callback dựng. T009 có IN03–05 dựng, Decimal tham chiếu/tolerance khóa trước, kiểm quyền và bất biến P1; clip/gói thật còn BLOCKED. 002/005 với gói mới chưa hỗ trợ, đã kiểm và báo riêng. [Thiết kế US2](us2.md) · [Bằng chứng](../../../reports/backend-010-us2.md).

## 5. US3 · Hoàn tất và phục hồi
- [x] T010 [P] [US3] FR-05, FR-06 · Nối worker tại backend/app/jobs/runner.py và backend/app/jobs/leases.py, kiểm heartbeat, giao dịch ghi một lần và dọn tệp. Đồng triển khai với 001 T003. **TESTED_SYNTHETIC: executor Windows CPU float32, một worker, runtime do backend đăng ký; không có native model mặc định. m14 ghi snapshot bất biến. Research/GPU/upload thật vẫn đóng.**
- [x] T011 [P] [US3] FR-07 · Tạo bộ đối chiếu ở backend/tests/inference_comparison.py theo [data-model.md](data-model.md) `Comparison.run`. Khóa dung sai trước đo. **Đã kiểm khóa protocol/tham chiếu/thiết bị/dtype, số và phía ngưỡng; không thay đối chứng mô hình thật hoặc quyết định triển khai.**
- [ ] T012 [US3] SC-05, SC-06, SC-07 · Chạy lại IN05 đầu cuối, IN06–07 và kiểm API 001 tại backend/tests/test_inference_worker.py. Đối chiếu lỗi với số đo 008.

T012 có IN05–07 TESTED_SYNTHETIC: rollback nguyên tử, generation cũ, hai chủ cùng byte, rút gói/xóa đang chạy, heartbeat, timeout/hết RAM, supervisor crash/reaper/retry và số đo008. Kiểm HTTPS Vite→API trên sáu hồ sơ worker dựng: đủ bốn mode, M3/M4 đối chiếu Decimal60, đọc chéo404 và P1 không đổi. [Review trực tiếp trong Codex](../../../reports/backend-010-worker-ui-review.md) đã kiểm thêm hai ca phục hồi/NONE, sửa dữ liệu hồ sơ cũ khi chuyển route và cách đếm kênh NONE; sáu snapshot cũ không đổi. Giữ checkbox mở vì chưa có native transform/loader/gói và clip tham chiếu được duyệt; 002/005 với gói mới vẫn BLOCKED riêng. [Bằng chứng US3 gốc](../../../reports/backend-010-us3.md).

## 6. Bàn giao
- [x] T013 FR-07 · Ghi IN01–07, ca còn chặn và quyết định vào reports/acceptance.md. Kiểm điều kiện [mở từng phạm vi](../README.md). **Đã chốt báo cáo bàn giao backend, gồm trạng thái chờ giai đoạn mô hình và phạm vi chưa mở. Không xác nhận nghiệm thu suy luận thật.**

[Báo cáo bàn giao backend](../../../reports/backend-010-backend-handoff.md) hoàn thành đầu ra báo cáo của T013: IN01–07, môi trường, bằng chứng, ca chờ và quyết định từng phạm vi. Theo phạm vi người dùng đã làm rõ, chưa triển khai agent/mô hình; T003/T005/T006/T009/T012 giữ mở cho giai đoạn tích hợp mô hình. Hoàn thành báo cáo không mở research/upload/promote.

## Phụ thuộc và cách chia việc

T001 → T002 → US1 → US2 → US3 → T013. Trong mỗi nhóm có thể làm song song T003/T004, T006/T007 và T010/T011. Bắt đầu với US1 trong kho thử. T008 cần hợp đồng mốc thời gian và nguồn của 005 T001, T004. T008 không chờ 005 T008 kiểm bằng chứng thật. Có thể chuẩn bị ca hợp lệ và ca từ chối trước khi nhận gói. Chỉ đánh dấu phần thật sau đối chiếu trên gói thật. T009 kiểm độc lập đầu ra của bộ suy luận, T012 mới kiểm đường worker. 001 T003 nhận bằng chứng T012, không phải điều kiện để bắt đầu 010.

Đầu ra báo cáo T013 có thể chốt cho phạm vi backend đã kiểm, kèm các task chờ giai đoạn sau. Các ca tích hợp T012 và quyết định mở từng phạm vi tiếp tục có điều kiện nghiệm thu riêng.
