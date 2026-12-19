# Local: Vite và API chạy riêng qua HTTPS

**Review 009** · Bản [hạn lưu/biên nhận](../reports/backend-009-local-review.md) đang dùng frontend 5180/API 8452 để không trùng các worktree khác. Trên Windows, backend.dev và fixture split HTTPS dùng chung Runner/Selector để xử lý việc trình duyệt đóng TLS keep-alive; giữ kiểm chứng chỉ/hostname. Đổi mã Python phải khởi động lại đúng API của worktree đang review.

Mở hai terminal từ gốc repo, dùng Python backend và dependencies frontend hiện có:

```powershell
# Terminal 1
python -m backend.dev --check
python -m backend.dev

# Terminal 2
cd frontend
npm run dev:local
```

| Thành phần | Địa chỉ |
|---|---|
| Vite + HMR | [User](https://localhost:5173/) và [cổng STAFF](https://localhost:5173/staff/) |
| API + worker hiện có | `https://localhost:8445` |

Cả hai chỉ bind `127.0.0.1`. Mở bằng **localhost**, vì chứng chỉ trên máy review chỉ có SAN `localhost`. Không dùng URL `127.0.0.1` với chứng chỉ đó. Cổng phải khác nhau và còn trống; Vite không tự nhảy cổng. API cần PostgreSQL/schema theo [runbook](RUNBOOK.md); không tự tạo database, migrate hoặc seed tài khoản/tri thức. Frontend có HMR qua `wss`; đổi mã Python thì khởi động lại API.

## Cấu hình dùng chung

Mặc định đọc cặp tệp **có sẵn** `%LOCALAPPDATA%/VetraDeepfake/postgres/localhost.crt` và `localhost.key`. Phải còn hạn, khớp khóa và đúng hostname; trình duyệt cần có trust hợp lệ sẵn trên máy. Thiếu/sai thì dừng, không sinh chứng chỉ, import CA hay đổi trust store. Khóa ở ngoài Git.

| Biến server | Mặc định |
|---|---|
| `VETRA_DEV_WEB_ORIGIN` | `https://localhost:5173` |
| `VETRA_DEV_API_ORIGIN` | `https://localhost:8445` |
| `VETRA_DEV_CERT` | Tệp chứng chỉ nêu trên |
| `VETRA_DEV_KEY` | Tệp khóa nêu trên |

Cả hai đọc `.env`, `.env.local`, `.env.local-backend`, `.env.local-backend.local` ở gốc repo, tệp sau ưu tiên hơn; biến môi trường tiến trình ưu tiên cao nhất. Backend có cờ CLI `--api-origin`, `--frontend-origin`, `--cert`, `--key`; khi dùng phải cấu hình Vite tương ứng. Không dùng tiền tố `VITE_*` cho bí mật. Xem [.env.example](../.env.example).

Vite proxy `/api` và `/web/api` sang HTTPS API, tin cậy chính chứng chỉ có sẵn chỉ cho kết nối đó, vẫn kiểm chuỗi và hostname. Giữ Origin, cookie `__Host-*`/Secure/HttpOnly/Strict, CSRF, TOTP và quyền server. Dùng [HTTPS/proxy của Vite](https://vite.dev/config/server-options). Cache local tách theo cổng; hỗ trợ node_modules liên kết từ worktree khác.

`npm run dev` vẫn chạy mẫu ngoại tuyến. Build production và runner ghép `python -m backend.serve` giữ nguyên. Profile mới chỉ bật bằng `npm run dev:local`.

## Kiểm thử và review

- `python -m pytest backend/tests/test_dev_profile.py backend/tests/test_identity_consent.py backend/tests/test_consent_races.py -q`.
- Trong frontend: `npm run test:local-config`, `npm run build`, `npm test`. Test cấu hình cần Python backend trên PATH hoặc `VETRA_TEST_PYTHON` trỏ tới Python đó. Chứng chỉ do test tạo chỉ là fixture tạm, không cài vào máy.
- Bật `VETRA_DEV_BROWSER_TEST=1`, đặt `CHROMIUM_PATH` nếu cần, chạy `python -m pytest backend/tests/test_dev_browser.py -q`. Dùng chứng chỉ sẵn có, hai cổng tạm và schema riêng trong `vetra_test`, kiểm nguồn → quét → riêng tư → duyệt → phát hành → thu hồi → rollback.
- Với hai dịch vụ review đã chạy: `python -m scripts.review_dev_login --accounts <file-json-tài-khoản-local>`. JSON riêng gồm `accounts` có `role`, `handle`, `password`, `totp_secret`. Chỉ dùng tài khoản thử được cấp. Bí mật truyền qua stdin, không ghi report; kết quả/ảnh ở `artifacts/dev-vite-https/`. Script không sửa nguồn, thẻ hoặc bản phát hành.

Trong `/staff/#tri-thuc`, đăng nhập editor để đăng ký/quét/sửa, reviewer để kiểm riêng tư/test/duyệt, publisher để dựng/xác nhận/phát hành/thu hồi/quay lui. Đăng xuất trước khi đổi tài khoản. TOTP đã dùng không dùng lại trong cùng chu kỳ 30 giây. Không có mật khẩu mặc định trong Git. [Bằng chứng bàn giao](../reports/dev-vite-https.md).
