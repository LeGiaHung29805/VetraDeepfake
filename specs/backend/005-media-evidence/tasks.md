# Công việc 005 · Bằng chứng

[Spec](spec.md) · [Plan](plan.md) · [EV01–04](../contract-tests.md) · [Bằng chứng kiểm thử](../../../reports/acceptance.md). Ghi riêng kết quả mẫu, đo thật và đọc từ xa trong reports/acceptance.md.

## P0 · Chủ hồ sơ và trình phát tại máy

- [x] T001 [US1] FR-01, FR-02 · Xây manifest tại backend/app/evidence/media.py. Kiểm chủ, R, digest nguồn và dẫn xuất, hạn, trạng thái kênh. Ánh xạ Grad-CAM và cửa sổ che âm khi có.
- [x] T002 [US1] FR-01, FR-02 · SC-01, SC-02 · Kiểm metadata chéo chủ, mất quyền, probe 2000 ms, thiếu tiếng và 6000 ms trên clip 5000 ms tại backend/tests/test_media_evidence.py. Chạy phần metadata EV01, EV03.
- [x] T003 [US1] FR-02 · SC-02 · Nối 004 và frontend/002–003 tại frontend/src/features/evidence/CaseEvidence.tsx. Kiểm đổi chủ, thu hồi, mở lại và chọn tệp tại máy. Không yêu cầu kho byte từ xa.
- [x] T004 [US2] FR-03 · SC-03 · Chuẩn hóa nguồn và khoảng tại backend/app/evidence/media.py. Kiểm biên thời lượng, đảo mốc, vượt 1 ms, thiếu target_class, sync và MANUAL tại backend/tests/test_evidence_boundaries.py.

## Hoãn · Truyền byte

- [ ] T005 [US2] FR-04 · Khi được phép, triển khai Range và hủy luồng tại backend/app/evidence/media.py. Kiểm quyền trước tiết lộ kích thước.
- [ ] T006 [US2] FR-02, FR-04 · SC-02, SC-04 · Chạy EV01–04, DB07, DB09 tại backend/tests/test_evidence_boundaries.py. Kiểm 206/416, 404/410, rút media giữa hai Range và hủy luồng đang mở. Ghi phần này riêng với 004 T002.

## P0 · Nối theo nguồn

- [x] T007 [US3] FR-05 · SC-05 · Đồng bộ manifest tại backend/app/content_events/fixtures.py và frontend/src/features/evidence/CaseEvidence.tsx. Kiểm cả sáu ca, A06, tua và SEGMENT trong backend/tests/test_media_evidence.py và frontend/tests/server.mjs.
- [ ] T008 [US3] FR-06 · SC-06 · Sau 010 T008, kiểm tài sản thật và trường hợp thiếu tại backend/app/evidence/media.py và backend/tests/test_media_evidence.py. Không thay mốc thực bằng mốc mẫu.

Thứ tự Làm T001 rồi T004. Sau đó kiểm T002 và T007 trước T003. T008 theo gói đo thật. T005–T006 độc lập với nghiệm thu tại máy.
