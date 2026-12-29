# Agent 008 · Công việc sau duyệt

**Đã triển khai trên localhost.** [Biên bản theo SC-01–06 và ảnh](../../../reports/vee-monitoring.md). M01 đã được chủ dự án duyệt. Chưa ghi thời gian đọc riêng cho SC-01. [Yêu cầu](spec.md) · [Kế hoạch](plan.md) · [M01–M11](quickstart.md) · [Hợp đồng](contracts/monitoring.md). Chỉ đánh dấu khi có kết quả và bằng chứng. Các lần chạy trước duyệt chỉ xác nhận mốc hiện hành.

## 1. Chuẩn bị

- [x] T001 Khóa đầu vào và kỳ vọng M01 trong `backend/tests/test_vee_monitoring.py` theo phiếu đã duyệt. Một hồ sơ từ upload, đọc bổ sung, worker, chốt, replay đến hai GET operator. Giữ đối chứng v2 và xác nhận v3 thiếu trước khi làm.

## 2. Nền chung

- [x] T002 [P] Thêm kiểm hợp đồng v4.4/v2/v3 trong `tests/contracts/test_monitoring_schema.py`, cập nhật `specs/backend/008-system-monitoring/contracts/monitoring.openapi.json` và đối chiếu hai hợp đồng 009 theo [đề xuất](contracts/monitoring.md). Bao gồm web, q=0 và mã lỗi.
- [x] T003 [P] Tạo migration kế tiếp trong `backend/migrations/versions/` và kiểm cascade, TTL, khóa chống lặp, quyền ghi ở `backend/tests/test_vee_monitoring_storage.py`. Áp dụng [data-model.md](data-model.md) cho Step.id, Step.at, Step.version, Step.revision, Step.stage, Step.status, Step.reason, Step.duration_ms, Step.context.
- [x] T004 Tạo kiểu đóng và bộ ghi cô lập trong `backend/app/monitoring/models.py` và `backend/app/monitoring/vee_steps.py`. Kiểm mã lạ, loại trường cấm, lệnh rollback, lỗi đo và lô đến muộn. FR-09/10.

## 3. US1 · Dòng thời gian M01 (P1)

- [x] T005 [P] [US1] Trong `backend/app/vee/service.py`, `session.py` và `engine.py` thu mốc phiên, kỹ thuật, luật từng việc, mẫu, hành động thắng, câu phát hoặc im lặng và các lệnh. Dùng kết quả có sẵn. FR-01–03.
- [x] T006 [P] [US1] Trong `backend/app/vee/sample_knowledge.py`, `sample_catalog.py` và `published_knowledge.py` phân biệt nhánh kho tại điểm có bằng chứng. Giữ nguyên điều kiện quyền và thứ tự trả PAUSE. FR-04.
- [x] T007 [US1] Ghép đọc giới hạn theo khóa trong `backend/app/monitoring/vee_trace.py` và `ops_routes.py`. Nối GET bổ sung vào quan sát ở `backend/app/vee/service.py` và tình trạng tác vụ ở `risk_shadow.py`. Đọc m15/17/18 đã lược, không tính lại. FR-01–06, 09.
- [x] T008 [US1] Hiển thị trace hợp nhất, lý do, pin, thời lượng, cắt và thiếu đo trong `frontend/src/features/admin/monitoring/api.ts` và `VeeTrace.tsx`. Nối từ `Monitoring.tsx`. Kiểm M01, M03–06 bằng `backend/tests/test_vee_monitoring.py` và `frontend/tests/monitoring.mjs`. SC-01, 03, 04.

## 4. US2 · Tổng quan (P1)

- [x] T009 [P] [US2] Khóa lứa, chốt nhiều lần, mở lại, dữ liệu cũ, lỗi nguồn, phân vị và giới hạn bằng M02, M03, M06, M09 trong `backend/tests/test_vee_monitoring_counts.py`.
- [x] T010 [P] [US2] Triển khai các nhóm ở [từ điển](data-model.md) trong `backend/app/monitoring/vee_metrics.py`. Áp quyền trước truy vấn, tổng hợp theo từng nguồn và tách cấu hình tiến trình. FR-03–08.
- [x] T011 [US2] Ghép overview, bộ lọc liên kết và phiên bản mới trong `backend/app/monitoring/overview.py` và `ops_routes.py`. Kiểm 20/21 liên kết, chặn trộn lứa, quyền, mất nguồn. FR-07–09.
- [x] T012 [US2] Bổ sung `frontend/src/features/admin/monitoring/VeeOverview.tsx`, `Monitoring.tsx`, `api.ts` và `monitoring.css`. Gắn nhãn số cũ, mẫu số, giới hạn, chế độ và lối vào trace. Đối soát M01–03, M09–10 tại `frontend/tests/monitoring.mjs`. SC-02, 04.

## 5. US3 · Dự phòng và quyền (P1)

- [x] T013 [P] [US3] Trong `backend/tests/test_vee_monitoring_access.py` kiểm M07–08 với các vai trò, chéo tổ chức, mất quyền, xóa và purge. So trước/sau 10 GET cả dữ liệu lẫn số lệnh. SC-05, 06.
- [x] T014 [P] [US3] Gắn lý do đủ điều kiện, từ chối, đặt, giao, trả, rút và lỗi đúng nhánh trong `backend/app/vee/explain.py` và `service.py`. Đối chiếu với m17, phân biệt mô phỏng và gọi thật. FR-06, 10.
- [x] T015 [US3] Hoàn tất trình bày mốc EXPLAIN ở `frontend/src/features/admin/monitoring/VeeTrace.tsx` và `VeeOverview.tsx`. Kiểm chuyển v2, đăng xuất, phản hồi muộn và bàn phím qua `frontend/tests/monitoring.mjs`. M07–10, SC-03, 06.

## 6. Hồi quy và bàn giao

- [x] T016 Chạy M11 và M001-04 bằng `backend/tests/test_vee_risk_benchmark.py` và `backend/tests/test_vee_early_pause.py`. Đo theo cặp từng cấu hình. Kiểm giao dịch, quay lui, lỗi đo, 008 hiện tại và hợp đồng web. Lưu kết quả từng nhóm trong `reports/vee-monitoring.md`.
- [x] T017 Ghi biên bản SC-01–06, ảnh mẫu đã lược ở ba kích thước, giới hạn và phần chưa chạy trong `reports/vee-monitoring.md`. Cập nhật `specs/backend/008-system-monitoring/integration.md`, `docs/next_turn/README.md` và `docs/rut_kinh_nghiem/README.md`. Xin duyệt trước mở rộng.

## 7. Hoàn thiện Agent 008 sau duyệt

[Đối chiếu M01–M11](../../../reports/vee-monitoring.md). Đã đo lại cả bốn cấu hình. Hai phép kết nối mới vượt ngưỡng ở lần đầu và đạt khi chạy lại riêng. [Sau tối ưu đạt 12/12 phép so tuần tự](../../../reports/vee-pause-stability.md). Chưa có số đo tải đồng thời hoặc kết quả 7/7 của người duyệt.

- [x] T018 [US1] Tính tóm tắt ở vee_trace.py trước giới hạn 200 sự kiện, hiển thị thời điểm và phiên bản quyết định trong VeeTrace.tsx. Kiểm M01, M09.
- [x] T019 [US1, US3] Diễn giải tiếng Việt R01–R14, trạng thái chờ đọc, kết quả kho và EXPLAIN quá hạn. Kiểm M04, M05, M07, quyền M08.
- [x] T020 [US2] Tách cấu hình hiện tại và chế độ đã quan sát, độ phủ mỗi nhóm, chi phí và token chưa đo. Kiểm M02, M03, M06, M10 và hợp đồng ops-v3.
- [x] T021 [US2] Đo riêng lần trả PAUSE đầu, giữ phân vị từng bước, mẫu thiếu và lý do. Kiểm M01, M04, M11.
- [x] T022 Chạy lại M01–M11 trên localhost, kiểm mất kết nối DB, biên PostgreSQL 5.001 hồ sơ và 50.001 hàng, giao diện HTTPS ở ba kích thước.
- [x] T023 Đo lại P95 bốn cấu hình M001-04 và đối chiếu SC-01–06, lưu bằng chứng và phần chưa đo trong reports/vee-monitoring.md. [Kiểm lại P95 sau tối ưu](../../../reports/vee-pause-stability.md).

## Kiểm lại PAUSE sau thay đổi 001

- [x] LT1 Gộp kiểm giao thức và schema dưới khóa, kiểm số lượt đọc bằng chứng và kiểm lại khi mở lần sau. [Thiết kế](../001-agent-orchestration/context-v2/latency.md) · [Số đo từng vòng](../../../reports/vee-latency.md). Tách lượt có gắn bộ đếm SQL khỏi M11.
- [x] LT1b Dời đăng ký ghi và việc cấp mã lô ra khỏi đường trả PAUSE. Năm ca kiểm giao phản hồi qua, bản A đạt 17/18, bản B đạt 18/18. Ghi riêng sai số giữa các vòng và hai lượt vượt trước thay đổi.

## Phụ thuộc và cách chia việc

T001 → T002 và T003 → T004. Sau nền, ưu tiên T005 và T006 song song rồi T007 → T008 để duyệt M01. Đây là phần nhỏ nhất có thể trình diễn. T009 và T010 có thể làm song song theo dữ liệu cố định trước T011 → T012. T013 và T014 có thể làm song song trước T015, tránh sửa cùng tệp với T005/T007. T016 và T017 sau cả ba nhóm. Không chạy đồng thời các bộ tạo schema PostgreSQL.


## Nối tra cứu Gemini theo hồ sơ thử

- [x] T024 [RG04] Tách sự kiện RAG khỏi thẻ hướng dẫn và EXPLAIN. Đối chiếu số lượt gửi, token, phí, độ trễ, từ chối, lý do và hiệu lực cấu hình tại tổng quan lẫn trace.
- [x] T025 [RG05] Kiểm quyền, dữ liệu mẫu, thiếu nguồn đo, không lộ văn bản và không nhân đôi khi đọc lại trên dashboard 008.

[Đối chiếu hồ sơ và biên nhận](../../../reports/vee-001-rag-pipeline.md) · 36 lượt Gemini gắn với 18 hồ sơ. Tách 18 lượt lập chỉ mục. Đã kiểm số liệu gốc khi đọc lại, tổng hợp nguyên nhân từ chối và trường hợp biên nhận đến sau phản hồi.
