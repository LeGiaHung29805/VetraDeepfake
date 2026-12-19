# Công việc · Tài khoản và quyền theo mục đích

18/12/2026 · [Bằng chứng PostgreSQL và kiểm thử](../../../reports/backend-009-004.md). [T003 đã kiểm qua HTTPS](../../../reports/acceptance.md) với backend/001 và frontend/005. Quyền media đã kiểm ở tầng cấp quyền. Kiểm luồng byte thật thuộc 005.

- [x] T001 [US1] FR-01, FR-02 · SC-01, SC-02 · Triển khai tại backend/app/access/auth.py, scope.py và consent.py. Tách phiên người dùng và nhân viên. Đăng ký chỉ cấp vai trò user. Chính chủ cấp hoặc rút media, chat, training bằng phiên bản kỳ vọng. Mặc định từ chối và lưu biên nhận. Không cấp quyền đọc từ training.
- [x] T002 [US1] FR-01, FR-02 · SC-01, SC-02 · Kiểm tại backend/tests/test_identity_consent.py và backend/tests/test_access_projections.py. A chỉ cấp media, chuyên viên được giao chỉ lấy được tham chiếu media. B không thể cấp thay. Rút quyền rồi thử xin lại tham chiếu tài sản phải bị chặn. Truyền byte do 005 kiểm riêng ở EV02. Đăng xuất vô hiệu phiên cũ.
- [x] T003 [US1] FR-02 · SC-02 · Nối backend/001 và frontend/005 và kiểm quyền sau thu hồi, thiếu dữ liệu và đổi chủ tại backend/tests/test_identity_consent.py. Ghi bằng chứng ở reports/acceptance.md.

Làm phần đăng nhập của T001 trước 001. Nối phần quyền khi có hồ sơ, sau đó T002 → T003. [Tiêu chí](spec.md) · [Kế hoạch](plan.md)

[Ma trận đối chiếu API](../contract-tests.md) · [Hợp đồng](../contracts-v2.md)

## US2 · Danh tính và quyền

- [x] T004 [US2] FR-03 · Trong backend/app/access/consent.py triển khai điều kiện của [US2](spec.md) theo [kế hoạch](plan.md). Quyền media, chat và training của màn hình riêng tư tách khỏi lựa chọn góp mã khi chốt. Mọi thay đổi có phiên bản thông báo và biên nhận.
- [x] T005 [US2] FR-04 · Trong backend/app/access/consent.py xử lý thay đổi trạng thái. Đổi tài khoản, đăng xuất hoặc thu hồi quyền nhân viên phải kết thúc truy cập cũ, kể cả liên kết mở sẵn.
- [x] T006 [US2] FR-03, FR-04 · Kiểm SC-03 và SC-04 tại backend/tests/test_consent_races.py với ID01–05, phần quyền DB07, CT01, CT06–07. Lưu kết quả đã lược trong reports/acceptance.md.

T001–T006 chỉ xác nhận quyền trên mẫu. Kiểm bắt buộc khi mở dịch vụ liên quan nằm ở [005 T006](../005-media-evidence/tasks.md) cho Range, [007 T006](../007-human-review/tasks.md) cho chuyên viên và [009 T021](../009-backend-foundation/tasks.md) cho OpenAPI.
