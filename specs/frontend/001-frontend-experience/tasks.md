# Công việc frontend/001 · Frontend

**19/12/2026 · Vee ghép dịch vụ trên mẫu** · [Phạm vi và vị trí hiện hành](integration.md) · [Bằng chứng](../../../reports/vee-integration.md). T009–T010 giữ mở cho đường tiếp nhận tệp thật. T015, T025–T027 còn phần đối chiếu ngoài phạm vi dịch vụ đang có.

**17/12/2026 · Bổ sung FR01–07** · [Tài khoản, giám sát và rà soát hai giao diện](accounts-monitoring.md). T009–T011 và T025–T027 còn mở cho dịch vụ, quyền thật và kiểm thử ngoài trình duyệt tự động.

**17/12/2026 · US5** · [Bản mẫu theo Workbench](admin-evidence.md). T021–T024 dùng chung Knowledge.tsx, Admin.tsx, Models.tsx và shared/context.ts. Đã thử luồng cục bộ, các mục tích hợp quyền và dịch vụ vẫn mở.

**Cập nhật US3–US4** · [Video và chat Vee](context-chat.md) thay thứ tự công bố kết quả trước hội thoại trong bản mẫu. Giữ nhắc an toàn tức thời khi xin OTP. Chưa nghiệm thu dịch vụ thật.

[Rà 18 HAX trên bản mẫu](../../../reports/hax.md) · T026 mở đến khi hoàn tất SC06, bao gồm trình đọc màn hình. T016–T020 đã nối dịch vụ trên mẫu trong đợt 19/12. T023 còn một phần cục bộ.

[Spec](spec.md) · [UI](ui.md) · [Dữ liệu](data-model.md) · [API](contracts/api.md) · [Ca SC](quickstart.md)

Đường dẫn tính từ gốc repo. Các tệp mới dưới đây là đích triển khai. [P] cho phép làm song song sau khi đủ đầu vào.

[Bằng chứng bản cục bộ · 17/12/2026](../../../reports/acceptance.md). T015 còn chờ tích hợp frontend/002.

## 1 · Khởi tạo
- [x] T001 Gắn khung điều hướng vào frontend/src/main.tsx và frontend/src/app/App.tsx, giữ đường mở ReportImport.
- [x] T002 [P] Định nghĩa màu, chữ, lưới, focus và reduced motion trong frontend/src/styles.css theo UI 05.

## 2 · Nền tảng
- [x] T003 Tách nguồn local/demo/service, định danh lượt xem và dọn dữ liệu khi đổi hồ sơ trong frontend/src/shared/context.ts.
- [x] T004 [P] Dựng trạng thái lỗi, rỗng, bận và thông báo có nhãn trong frontend/src/shared/Status.tsx.
- [x] T005 Tạo client có phân quyền, hủy yêu cầu, xử lý lỗi và khóa chống lặp theo hợp đồng trong frontend/src/shared/api.ts. Chỉ bắt buộc cho tích hợp thật.

## 3 · US1 P1 · Mở trên máy
- [x] T006 [P] [US1] Giữ kiểm tra workspace/001, xuất thêm mốc, hash và XAI hợp lệ trong frontend/src/features/report-import/ReportImport.tsx.
- [x] T007 [P] [US1] Kiểm SHA-256, chặn ghép sai và giải phóng media trong frontend/src/features/evidence/LocalMedia.tsx.
- [x] T008 [US1] Nối hai phần ở frontend/src/app/App.tsx và ghi SC01 trong reports/acceptance.md.

## 4 · US2 P1 · Gửi và theo dõi
- [ ] T009 [P] [US2] Dựng chọn clip, tiền kiểm, TTL, đồng ý và gửi một lần trong frontend/src/features/submission/Submission.tsx.
- [ ] T010 [P] [US2] Xử lý trạng thái, hủy và phản hồi trễ trong frontend/src/features/job-status/JobStatus.tsx.
- [x] T011 [US2] Nối backend/001 qua frontend/src/app/App.tsx và đối chiếu SC02 trong reports/acceptance.md.

## 5 · US3 P1 · Đọc căn cứ
- [x] T012 [P] [US3] Dựng bộ lọc và các ca 01/02/03/10/14 trong frontend/src/features/scenarios/Scenarios.tsx theo Workbench.
- [x] T013 [P] [US3] Tách hướng dẫn, nguồn nội dung và kỹ thuật trong frontend/src/features/results/Results.tsx theo UI 02.
- [x] T014 [P] [US3] Đồng bộ player, danh sách đoạn, giới hạn XAI và focus trong frontend/src/features/evidence/Timeline.tsx.
- [ ] T015 [US3] Ghép local, mẫu và dữ liệu frontend/002 khi có trong frontend/src/app/App.tsx. Ghi riêng từng nguồn cho SC03 trong reports/acceptance.md.

## 6 · US4 P2 · Xác minh
- [x] T016 [P] [US4] Dựng xác nhận, sửa, rút, bỏ qua, dừng và xử lý xung đột trong frontend/src/features/verification/Verification.tsx. Áp dụng giới hạn Session.
- [x] T017 [P] [US4] Dựng hai lựa chọn, chốt và hiển thị hướng dẫn dự phòng trong frontend/src/features/verification/ServiceCase.tsx qua lựa chọn giải thích và góp mã.
- [x] T018 [P] [US4] Nối phân trang, tiếp tục và xóa trong frontend/src/app/HostedApp.tsx và frontend/src/shared/workspace.ts.
- [x] T019 [P] [US4] Xem trước bản xuất trong frontend/src/features/verification/ServiceCase.tsx và gửi phản hồi qua Verification.tsx.
- [x] T020 [US4] Nối backend/002 trong frontend/src/app/App.tsx và ghi SC04 trong reports/acceptance.md.

## 7 · US5 P3 · Quản trị
- [ ] T021 [P] [US5] Dựng đăng ký, quét, trùng và đề xuất trong frontend/src/features/admin/sources/Sources.tsx.
- [ ] T022 [P] [US5] Dựng kiểm thử, duyệt và hàng phản hồi trong frontend/src/features/admin/reviews/Reviews.tsx và frontend/src/features/admin/feedback/FeedbackReview.tsx.
- [ ] T023 [P] [US5] Dựng phát hành, thu hồi, quay lui trong frontend/src/features/admin/releases/Releases.tsx.
- [ ] T024 [P] [US5] Dựng thay gói và trace trong frontend/src/features/admin/models/Models.tsx và frontend/src/features/admin/monitoring/Monitoring.tsx.
- [ ] T025 [US5] Gắn điều hướng theo quyền backend/003 và operations/001 trong frontend/src/app/App.tsx và ghi SC05 trong reports/acceptance.md.

## 8 · Hồi quy
- [ ] T026 Kiểm SC06 và 18 HAX, lưu kết quả từng thiết bị trong reports/hax.md.
- [ ] T027 Chạy build theo frontend/package.json và rà UI01–08, quyền, 26 thao tác cùng nhóm backend trong reports/acceptance.md. Ghi rõ ca chưa chạy.

## Phụ thuộc và bản đầu

T001–T004 → US1 + US3 bằng mẫu là bản đầu. T006 và T007 có thể làm đồng thời, tương tự T009/T010, T012–T014, T016–T019, T021–T024. Ghép App.tsx lần lượt theo từng luồng. T005 và mốc backend tương ứng phải có trước nghiệm thu tích hợp. US4 dùng kết quả US3. US5 có thể dựng độc lập bằng mẫu, cần US4 khi kiểm xuyên suốt ca 10/14. T026–T027 tổng hợp sau từng đợt.
