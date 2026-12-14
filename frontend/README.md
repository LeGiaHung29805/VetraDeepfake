# Frontend VetraDeepfake

Chạy `npm ci` rồi `npm run dev` từ thư mục này. Vite đọc `../.env` và lắng nghe tại 127.0.0.1:5173. `npm run typecheck` rà kiểu dữ liệu. `npm run build` sinh `dist/`. `npm run preview` phục vụ bản build.

Điểm vào là [src/main.tsx](src/main.tsx). Màn hình nhận JSON eng03.clip.4.4 tối đa 16 MiB, kiểm các trường được hiển thị và phân biệt P1 bằng 0 với P1 rỗng. Giới hạn này áp dụng cho trình đọc báo cáo. Hạn mức video của pipeline là 30 MiB và 30 giây.

Dùng [kết quả mẫu](../tests/fixtures/example/clip.json) để thử. Luồng timeline và kết nối backend nằm ở [bước 006](../specs/006-evidence-ui/spec.md).
