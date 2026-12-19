# Frontend VetraDeepfake

**Develop + 009** · Giữ luồng Vee/User/STAFF mới và thông báo hạn trước gửi. Với hồ sơ đã xử lý, mở **Tùy chọn hồ sơ → Thời hạn lưu của hồ sơ**; Lịch sử vẫn cho xem lại từng biên nhận. [Kiểm bản đã ghép](../reports/merge-backend-009-develop.md).

**Review 009** · Lịch sử → **Biên nhận xóa hồ sơ** cho chọn lại từng biên nhận, xem thêm qua cursor, giữ lựa chọn khi làm mới và đóng/mở bảng tiến độ. [Bản local và bằng chứng](../reports/backend-009-local-review.md).

**009 · Hạn lưu và xóa** · HostedApp và ServerCases lấy thông báo trước khi gửi mẫu, xác nhận policy hiện hành, hiển thị hạn hồ sơ/phiên/video và theo dõi biên nhận sau xóa. Biên nhận đọc lại từ backend sau tải trang; hiển thị riêng dọn trực tuyến và hạn bản sao lưu. [Luồng và giới hạn](../specs/backend/009-backend-foundation/integration.md) · [Kiểm thử](../reports/backend-009-completion.md).

**Vite nối API local** · Chạy `npm run dev:local`, mở [localhost:5173](https://localhost:5173/#tri-thuc); backend chạy riêng bằng `python -m backend.dev`. [Cấu hình HTTPS dùng chứng chỉ sẵn có](../backend/DEV-HTTPS.md). `npm run dev` tiếp tục dùng giao diện mẫu ngoại tuyến.

**003 · Quản trị tri thức** · `#tri-thuc` dùng KnowledgeDesk/knowledgeApi, STAFF cookie/CSRF, poll 15 giây, phân quyền editor/reviewer/publisher/operator và version conflict. [Luồng và giới hạn](../specs/backend/003-knowledge-release/workflow.md) · [Bằng chứng](../reports/knowledge-management-workflow.md).

**Hướng dẫn backend/003 US3** · Kết quả hiển thị nguồn bộ/thẻ đã ghim. Vận hành → Bộ hướng dẫn đọc danh sách máy chủ trong tổ chức; cập nhật khi nguồn bị thu hồi. [Phạm vi và giới hạn](../specs/backend/003-knowledge-release/integration.md). Không có thao tác publish trực tuyến ở bước này.

**Giám sát backend/008** · Vào [Vận hành](https://127.0.0.1:8443/#van-hanh), đăng nhập operator/TOTP rồi chọn **Sức khỏe dịch vụ**. Đã nối số liệu máy chủ, bộ lọc, missing/partial, tài nguyên và trace đã lược. [Phạm vi](../specs/backend/008-system-monitoring/integration.md) · [Kiểm thử](../reports/backend-008.md).

**007 trên HTTPS** · Tùy chọn hồ sơ → cấp quyền chat → Gửi yêu cầu chuyên viên. Khu vực #chuyen-vien dùng phiên STAFF có TOTP và case_reviewer; xem ý kiến theo bản chốt và thu hồi qua API. [Phạm vi](../specs/backend/007-human-review/integration.md). Luồng Vite mô phỏng bên dưới vẫn độc lập.

**Vee trực tuyến · 19/12/2026** · Mở [HTTPS cục bộ](https://127.0.0.1:8443/) để dùng khung Vee mới với tài khoản và lịch sử trong database. [Phạm vi tích hợp](../specs/frontend/001-frontend-experience/integration.md) · [Kiểm thử](../reports/vee-integration.md). Chạy npm run dev vẫn mở bản thử cục bộ dùng dữ liệu trong tab.

**Xác minh 002** · Đăng nhập, chọn mẫu để tự mở phiên cùng Vee. Trả lời, xác nhận dữ kiện rồi chọn **Xem kết quả**. Trong kết quả có **Sửa ngữ cảnh** và **Tùy chọn hồ sơ**. [Các bước thử](../backend/RUNBOOK.md) · [Giao diện](src/features/verification/Verification.tsx).

**Hồ sơ máy chủ** · [Chạy backend và build giao diện](../backend/RUNBOOK.md) rồi mở [HTTPS cục bộ](https://127.0.0.1:8443/). Đăng ký, gửi một trong sáu video mẫu, xem lịch sử và rút quyền. Kết quả mô phỏng. Tài khoản máy chủ tách biệt với bản mẫu Vite.

[Tài khoản và giám sát](../specs/frontend/001-frontend-experience/accounts-monitoring.md). Trên dev, mở #dang-ky hoặc #dang-nhap. Mở #admin và chọn Dùng phiên quản trị mẫu → Người dùng hoặc Giám sát hệ thống. Để xem cả ca vừa tạo, đổi phần sau dấu # trong cùng tab, tránh tải lại.

[Phân tích tám vùng mặt và bảy mục quản trị](../specs/frontend/001-frontend-experience/admin-evidence.md). Chạy npm run dev, mở #admin hoặc #phan-tich. Dùng cùng tab để thử phát hành và thu hồi.

[Vee · Thiết kế bốn bước](../specs/frontend/001-frontend-experience/context-chat.md). Mở Tình huống mẫu → Nhờ chuyển tiền → gõ “Họ giục chuyển ngay” → Xác nhận → Xem kết quả. Video trong public/samples chỉ minh họa kịch bản.

[Frontend 001 · Thiết kế và lộ trình](../specs/frontend/001-frontend-experience/spec.md) · [Công việc](../specs/frontend/001-frontend-experience/tasks.md)

## Thư mục chức năng

| Vị trí | Trách nhiệm | Mốc |
|---|---|---|
| [src/features/scenarios](src/features/scenarios/README.md) | Thư viện tình huống mẫu | frontend/002 |
| [src/features/preferences](src/features/preferences/README.md) | Tùy chọn hỗ trợ | backend/002 |
| [src/features/report-import](src/features/report-import/README.md) | Đọc kết quả cục bộ | workspace/001 |
| [src/features/submission](src/features/submission/README.md) | Gửi video | backend/001 |
| [src/features/job-status](src/features/job-status/README.md) | Theo dõi tác vụ | backend/001 |
| [src/features/results](src/features/results/README.md) | Trang kết quả | frontend/002 |
| [src/features/evidence](src/features/evidence/README.md) | Timeline hình và tiếng | frontend/002 |
| [src/features/history](src/features/history/README.md) | Danh sách và tiếp tục hồ sơ | frontend/002 |
| [src/features/verification](src/features/verification/README.md) | Hỏi và sửa dữ kiện | backend/002 |
| [src/features/feedback](src/features/feedback/README.md) | Gửi phản hồi | backend/002 |
| [src/features/admin/sources](src/features/admin/sources/README.md) | Quản lý nguồn | backend/003 |
| [src/features/admin/reviews](src/features/admin/reviews/README.md) | Duyệt đề xuất | backend/003 |
| [src/features/admin/releases](src/features/admin/releases/README.md) | Quản lý bản phát hành | backend/003 |
| [src/features/admin/feedback](src/features/admin/feedback/README.md) | Rà phản hồi người dùng | backend/003 |
| [src/features/admin/models](src/features/admin/models/README.md) | Quản lý mô hình | operations/001 |
| [src/features/admin/monitoring](src/features/admin/monitoring/README.md) | Dashboard và tra trace | operations/001 |

## Hướng dẫn phát triển

Chạy `npm ci` rồi `npm run dev` từ thư mục này. Vite đọc `../.env` và lắng nghe tại 127.0.0.1:5173. `npm run typecheck` rà kiểu dữ liệu. `npm run build` sinh `dist/`. `npm run preview` phục vụ bản build.

Điểm vào là [src/main.tsx](src/main.tsx). Khi chạy dev, mở [quản trị mô phỏng](http://127.0.0.1:5173/#admin) trong cùng tab để kiểm tra xuất bản, thu hồi và phản hồi. Chọn Báo cáo kỹ thuật để nhập tệp. Trang này không có dữ liệu quản trị thật và bị loại khỏi bản build người dùng. Màn hình nhận JSON eng03.clip.4.4 tối đa 16 MiB, kiểm các trường được hiển thị và phân biệt P1 bằng 0 với P1 rỗng. Giới hạn này áp dụng cho trình đọc báo cáo. Hạn mức video của pipeline là 30 MiB và 30 giây.

Dùng [kết quả mẫu](../tests/fixtures/example/clip.json) để thử. Ghép [probe.mp4](../tests/fixtures/example/probe.mp4) để thử các mốc. Lịch sử chỉ giữ trong bộ nhớ tab. Có thể mở 6 ca mẫu từ thanh điều hướng mà không cần tệp. Gửi video chưa kết nối dịch vụ. Nghiệm thu tích hợp nằm ở [bước frontend/002](../specs/frontend/002-evidence-ui/spec.md).

## Kiểm thử trình duyệt

Chạy `npx playwright install chromium` một lần hoặc đặt biến môi trường CHROMIUM_PATH trỏ đến tệp thực thi Chromium có sẵn. Sau đó chạy `npm test`. [Kịch bản](tests/frontend.mjs) tự mở và đóng máy chủ Vite riêng cho bài kiểm tra.

## Kiểm tra độc lập trong cùng tab

Chạy npm run dev. Mở #mau, chọn Nhờ chuyển tiền → Giọng nói → Nghe lại. Trả lời Vee và chốt. Ở Quyền riêng tư và kiểm tra lại, cấp quyền video hoặc hội thoại rồi nhấn Nhờ chuyên viên kiểm tra. Đổi phần sau dấu # thành admin trong cùng tab, chọn Dùng phiên quản trị mẫu → Kiểm tra hồ sơ → chọn ca → Tiếp nhận yêu cầu. Gửi nhận định và chọn Về Vệt. Giám sát hệ thống chỉ mở tóm tắt. Mở lại câu trả lời sẽ hủy yêu cầu đang xử lý. Tải lại sẽ đặt lại dữ liệu.

[Frontend 002–006](../specs/frontend/README.md) · [API đề xuất](../specs/backend/contracts-v2.md)
