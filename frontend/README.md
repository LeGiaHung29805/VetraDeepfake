# Frontend VetraDeepfake

## Thư mục chức năng

| Vị trí | Trách nhiệm | Mốc |
|---|---|---|
| [src/features/scenarios](src/features/scenarios/README.md) | Thư viện tình huống mẫu | 006 |
| [src/features/preferences](src/features/preferences/README.md) | Tùy chọn hỗ trợ | 007 |
| [src/features/report-import](src/features/report-import/README.md) | Đọc kết quả cục bộ | 001 |
| [src/features/submission](src/features/submission/README.md) | Gửi video | 005 |
| [src/features/job-status](src/features/job-status/README.md) | Theo dõi tác vụ | 005 |
| [src/features/results](src/features/results/README.md) | Trang kết quả | 006 |
| [src/features/evidence](src/features/evidence/README.md) | Timeline hình và tiếng | 006 |
| [src/features/history](src/features/history/README.md) | Danh sách và tiếp tục hồ sơ | 006 |
| [src/features/verification](src/features/verification/README.md) | Hỏi và sửa dữ kiện | 007 |
| [src/features/feedback](src/features/feedback/README.md) | Gửi phản hồi | 007 |
| [src/features/admin/sources](src/features/admin/sources/README.md) | Quản lý nguồn | 008 |
| [src/features/admin/reviews](src/features/admin/reviews/README.md) | Duyệt đề xuất | 008 |
| [src/features/admin/releases](src/features/admin/releases/README.md) | Quản lý bản phát hành | 008 |
| [src/features/admin/feedback](src/features/admin/feedback/README.md) | Rà phản hồi người dùng | 008 |
| [src/features/admin/models](src/features/admin/models/README.md) | Quản lý mô hình | 009 |
| [src/features/admin/monitoring](src/features/admin/monitoring/README.md) | Dashboard và tra trace | 009 |

## Hướng dẫn phát triển

Chạy `npm ci` rồi `npm run dev` từ thư mục này. Vite đọc `../.env` và lắng nghe tại 127.0.0.1:5173. `npm run typecheck` rà kiểu dữ liệu. `npm run build` sinh `dist/`. `npm run preview` phục vụ bản build.

Điểm vào là [src/main.tsx](src/main.tsx). Màn hình nhận JSON eng03.clip.4.4 tối đa 16 MiB, kiểm các trường được hiển thị và phân biệt P1 bằng 0 với P1 rỗng. Giới hạn này áp dụng cho trình đọc báo cáo. Hạn mức video của pipeline là 30 MiB và 30 giây.

Dùng [kết quả mẫu](../tests/fixtures/example/clip.json) để thử. Luồng timeline và kết nối backend nằm ở [bước 006](../specs/006-evidence-ui/spec.md).
