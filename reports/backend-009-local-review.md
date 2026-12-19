# Backend/009 · Review local hạn lưu và biên nhận

**Đã tích hợp develop** · [Báo cáo merge](merge-backend-009-develop.md) ghi bố cục/lifecycle đã ghép với Vee mới và preview hiện tại. Các PID và mô tả nhánh riêng bên dưới là trạng thái lần bàn giao trước merge.

19/12/2026 · Nhánh `fix/backend-009-local-retention-review`, từ `f6c5757`. Đã tái hiện và sửa việc không mở lại được biên nhận cũ, giữ lựa chọn khi làm mới, và lỗi callback đóng kết nối trên profile dev Windows. Chỉ dùng video mẫu và tài khoản thử riêng cho các thao tác ghi/xóa; không triển khai agent hoặc training.

## Kết quả review

| Vấn đề | Bản sửa và kiểm chứng |
|---|---|
| Backend giữ hai biên nhận nhưng HostedApp chỉ hiển thị mới nhất; đóng bảng tiến độ không có cách chọn lại biên nhận cũ | Lịch sử có mục **Biên nhận xóa hồ sơ**, mỗi hàng có trạng thái/thời gian và nút mở chi tiết. Phân trang 20 mục theo cursor backend; kiểm với 23 biên nhận trong schema thử |
| Làm mới thay biên nhận đang xem bằng biên nhận mới nhất | Giữ ID lựa chọn trong workspace; đọc chi tiết riêng nếu ở ngoài trang đầu. Đóng bảng giữ trạng thái đóng khi làm mới; mở lại bằng danh sách. Kiểm cả biên nhận nằm ngoài 20 mục đầu |
| Backend dev Windows ghi nhiều `ConnectionResetError` từ `_ProactorBasePipeTransport` khi Chromium đóng TLS keep-alive | `backend.dev` dùng Runner/Selector trên Windows. CLI và fixture split HTTPS chạy cùng hàm khởi động; kiểm log không có callback Proactor. Không che exception hoặc tắt kiểm TLS |

Luồng kiểm trực tiếp vào bản đang chạy: Hủy gửi và Escape không tạo POST analyze; xác nhận mới upload; đọc hạn tuyệt đối; xóa trả 202 và GET hồ sơ ngay sau đó 404; biên nhận còn sau reload; mở/đóng/chọn lại cả hai biên nhận; polling đến **VERIFIED** và vẫn hiển thị riêng hạn bản sao lưu. Không lỗi JavaScript hoặc tràn ngang ở 360/768/1440 px.

## Bằng chứng kiểm thử

- Bộ liên quan: **14/14 đạt, 162,21 giây**, gồm ba luồng HTTPS, retention HTTP/policy và identity/consent.
- Sau sửa vòng lặp dev: **15/15 đạt, 104,31 giây**, gồm cấu hình/bảo vệ phiên và hai luồng split HTTPS. Ca 23 biên nhận chạy đến VERIFIED, kiểm phân trang, lựa chọn ngoài trang đầu và log đóng kết nối. Hai nhóm có ca trùng, không cộng thành 29 ca riêng biệt.
- Luồng headless trên dịch vụ local 5180: cancelDoesNotUpload, receiptSurvivesReload, olderReceiptReachable, reopenAnyReceipt, onlinePurgeVerified đều true.
- Frontend typecheck/build, npm test (HAX/tài khoản/quyền ở 360/768/1440), Ruff, Prettier, diff --check và 42 tệp tham chiếu đều qua.
- Hiện vật local ở `artifacts/retention-review/`: before-fix.json, result.json, regression.xml, dev-regression.xml và ảnh notice/receipt theo kích thước. Không đưa credential, cookie hoặc dump vào Git. Một helper Node request ban đầu không dùng Windows trust; đã chuyển sang fetch trong browser có trust hiện hữu, thu hồi phiên thử lỗi và thêm kiểm logout/401 trong finally. Không thêm CA hay bỏ xác minh TLS.

## Dịch vụ để review

| Thành phần | Địa chỉ và trạng thái lúc bàn giao |
|---|---|
| Frontend Vite | [localhost:5180](https://localhost:5180/#mau), PID 19816, chỉ 127.0.0.1; HTML và module DeletionHistory trả 200 |
| Backend FastAPI | [OpenAPI API](https://localhost:8452/openapi.json), PID 33536, chỉ 127.0.0.1; API OpenAPI 58 đường dẫn, web OpenAPI 57 |
| Proxy khi chưa đăng nhập | GET auth/me trả 401 đúng dự kiến |
| Database | PostgreSQL local m11, 70 bảng public; lượt sửa này không cần migration mới |

Tab [giao diện](https://localhost:5180/#mau) đã được gửi mở bằng API Codex và ngữ cảnh tab xác nhận URL này. Công cụ điều khiển trực tiếp tab Codex không khả dụng trong chat, nên các luồng E2E được chạy headless trong context riêng trỏ cùng ứng dụng, không dùng phiên Chrome cá nhân. Các dịch vụ ở cổng cũ thuộc worktree khác; không coi chúng là bản sửa này. Chỉ API 8452 do lượt này tạo được khởi động lại sau sửa; không dừng dịch vụ khác.

Đăng nhập tại tab Codex, chọn mẫu → xem thông báo → Hủy hoặc xác nhận. Trong hồ sơ xem **Thời hạn lưu của hồ sơ**, rồi **Xóa hồ sơ** → **Xác nhận xóa**. Vào Lịch sử → **Biên nhận xóa hồ sơ** để chọn lại từng biên nhận. VERIFIED chỉ là dọn trực tuyến; hạn bản sao hiển thị riêng. Các thao tác kiểm tự động chỉ xóa hồ sơ thử do chính lượt kiểm tạo, phiên thử được logout sau kiểm.

## Tái lập

Đặt CHROMIUM_PATH tới Chromium đã có trên máy; dùng Python backend/dependencies hiện hữu. Không chạy nhiều lượt DDL test/Alembic đồng thời.

```powershell
$env:VETRA_DEV_BROWSER_TEST='1'
python -m pytest backend/tests/test_dev_profile.py backend/tests/test_dev_browser.py -q
cd frontend
node tests/retention.mjs https://localhost:5180
```

Đây là nghiệm thu trên dữ liệu tổng hợp. Nhánh được push để người dùng review; không merge develop/main.
