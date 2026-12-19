# Vite và backend local qua HTTPS

19/12/2026 · Nhánh `feature/backend-vite-https-dev`, nền develop `5e65888`. Chưa merge develop/main. [Cách chạy](../backend/DEV-HTTPS.md).

Frontend [localhost:5173](https://localhost:5173/#tri-thuc), API `https://localhost:8445`, chỉ bind `127.0.0.1`. Runner API-only giữ worker; Vite bật HostedApp và proxy hai namespace qua TLS có kiểm chứng. Không sửa business/auth, migration, production runner, agent hoặc training. Không cài package/CA, không đổi Windows trust store.

Dùng cặp tệp localhost có sẵn trong hồ sơ local, hạn 03/08/2030, thumbprint công khai `606F3E4011D857E805859848E9C07469B4D18DD7`. Chromium/Python xác minh qua trust hiện có; proxy Node tin cậy chứng chỉ riêng cho API, vẫn kiểm hostname. Các phép kiểm profile mới không dùng ngoại lệ chứng chỉ.

| Kiểm tra | Bằng chứng |
|---|---|
| Profile + identity/consent + consent races | 23 kiểm thử backend đạt |
| Cấu hình Node | 4 kiểm thử đạt, gồm từ chối chứng chỉ không tin cậy/hostname sai |
| Workflow qua hai server HTTPS | 1 bài đạt; schema `vetra_test` riêng: nguồn → quét → riêng tư → duyệt → phát hành R1/R2 → thu hồi → rollback. Lượt cuối chung 24 bài/57,68 giây |
| Ba tài khoản local | editor/reviewer/publisher: login 200, workspace 200, quyền đúng vai trò |
| Phiên qua proxy thật | Cookie Secure/HttpOnly/Strict; thiếu CSRF hoặc sai Origin trả 403; logout và phát lại phiên trả 401 |
| Giao diện | Build/typecheck, npm test; login 360/768/1440 px; không lỗi JS/tài sản; HMR `wss` |
| TLS | Chromium `ignoreHTTPSErrors:false`, Python default SSL context |
| Kiểm mã | Ruff, Prettier, whitespace, 42 tệp tham chiếu đều đạt |

Kết quả login đã lược tại `artifacts/dev-vite-https/login.json`, ảnh cùng thư mục. Workflow dùng nguồn tổng hợp/schema tạm đã dọn, không phát hành vào database `vetra`. Không suy ra chất lượng model từ fixture. Hash hai Windows Root store trước/sau không đổi; chứng cứ giữ ngoài Git trong hồ sơ local.

Đã gặp khác biệt trust giữa Chromium/Windows và APIRequestContext của Playwright/Node: browser đăng nhập được, công cụ Node báo self-signed. Sửa test dùng fetch trong browser và request Node tin cậy tệp chứng chỉ riêng, giữ kiểm tra TLS. Phiên editor từ lần lỗi đã thu hồi. Test lỗi cũng thu hồi phiên của chính nó; không in password/TOTP/cookie.

Giữ dịch vụ cũ 8443/8444, profile mới dùng cổng trống. Không dừng tiến trình ngoài phạm vi. Người dùng review tại URL mới trước khi yêu cầu tích hợp.

Đã gửi mở URL mới qua open_in_codex, trạng thái queued. Truy cập UI qua Computer Use không khả dụng/timeout nên chưa xác nhận tab hiển thị trong cửa sổ người dùng. Lệnh shell gộp cập nhật URL dashboard riêng và mở browser bị bộ duyệt tự động chặn (`blocked by policy`); không chạy lại qua cơ chế khác. Dashboard tài khoản giữ nguyên, người dùng mở URL 5173 trong tài liệu này để review.
