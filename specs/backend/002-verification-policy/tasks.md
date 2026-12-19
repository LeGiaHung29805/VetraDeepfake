# Công việc · Xác nhận dữ kiện và chốt hướng dẫn

18/12/2026 · [Hợp đồng triển khai](integration.md) · [Bằng chứng cục bộ](../../../reports/acceptance.md). Phạm vi xác minh bằng nguồn và câu hỏi dựng, chính sách cố định, diễn giải bằng mẫu. Chưa kiểm timeout của dịch vụ diễn giải tương lai.

T001–T006 là phạm vi TESTED_SYNTHETIC theo biên bản 58 ca. T007 đã kiểm trên mẫu trong [bộ 64 ca](../../../reports/acceptance.md). Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [x] T001 [US1] FR-01 · SC-01 · Trong backend/ phân loại yêu cầu theo nguồn ASR/OCR/MANUAL cùng polarity; chỉ dùng dữ kiện đã xác nhận để cập nhật theo giao thức.
  - Kiểm tra · Chạy ca 02 phim AI công bố nguồn và ca 03 clip thật xin mã; kết quả nội dung và P1 độc lập.
- [x] T002 [US1] FR-02 · SC-02 · Triển khai verify/start, answer, sessions và finalize; lưu phiên bản và sự kiện trong giao dịch.
  - Kiểm tra · Ca 01 thêm rồi gỡ thúc ép làm thay đổi revision và lý do; P1 và release_id ban đầu giữ nguyên.
- [x] T003 [US1] FR-03 · SC-03 · Trong frontend/src/ thêm xác nhận, sửa, chưa rõ, dừng hỏi và xem lịch sử; lưu feedback theo hợp đồng.
  - Kiểm tra · Tải lại nối đúng phiên; chốt lặp không nhân đôi lượt. Diễn giải mẫu có 0 cuộc gọi ngoài.

**Bàn giao US1** · Session có version, revision, dấu vết dữ kiện và lượt diễn giải.

## US2 · Xác minh

- [x] T004 [US2] FR-04 · Trong backend/app/verification/service.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Tách đề xuất khỏi xác nhận. Dừng khác bỏ qua. Chỉ loại dữ kiện bị rút và các câu cần dữ kiện đó. Giữ tối đa ba câu chủ động trong cả phiên.
- [x] T005 [US2] FR-05 · Trong backend/app/verification/service.py xử lý thay đổi trạng thái. Cho chốt, mở sửa và xem từng lần chốt theo bản hướng dẫn. Tách quyền góp mã khỏi quyền xem chat và khỏi ý kiến chuyên viên.
- [x] T006 [US2] FR-04, FR-05 · Kiểm trên mẫu SC-04 và SC-05 tại backend/tests/test_verification_history.py với A04–05, A07–08, A17–18, DB03–05, CT02–04, CT06–07. CT03 ở đây kiểm dừng, bỏ qua và giới hạn ba câu. Kiểm ngoại lệ AUTH ở T007. Lưu kết quả đã lược trong reports/acceptance.md.

## US3 · Cảnh báo và nguồn

- [x] T007 [US3] FR-06 · SC-06 · Sửa điều kiện cấp câu ở backend/app/verification/service.py và đường hiển thị cảnh báo. Kiểm start mặc định, tải lại, tự khai trái quan sát, reopen, phủ định và trích dẫn tại backend/tests/test_verification_history.py và frontend/tests/server.mjs. Kiểm cả số câu và PAUSE.
- [ ] T008 [US3] FR-07 · SC-07 · Sau 005 T004 và 010 T009, nối sự kiện thật khi có bộ trích được duyệt tại backend/app/content_events/ và backend/app/verification/service.py. Kiểm xuất xứ, thiếu nguồn, phản hồi SEGMENT, giữ P1 khi sửa và ghi kết quả riêng tại reports/acceptance.md.
