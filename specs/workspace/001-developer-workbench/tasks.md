# Công việc · Khởi động workspace và đọc hồ sơ mẫu

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Các hạng mục dưới đây thuộc lần dựng workspace đầu tiên.

- [x] T001 [US1] **FR-01.** Nhóm 42 tệp bàn giao theo vai trò; lưu tên gốc và SHA-256 vào docs/source-manifest.json.
  - Bằng chứng cần đối chiếu: python scripts/reference.py xác nhận mọi tệp; --assemble dựng lại đường dẫn mà Workbench sử dụng.
- [x] T002 [US1] **FR-02.** Tạo cấu hình công khai tối thiểu trong .env.example và cấu hình Vite đọc .env ở gốc.
  - Bằng chứng cần đối chiếu: git check-ignore .env thành công; .env.example nằm trong danh sách có thể commit.
- [x] T003 [US1] **FR-03.** Dựng frontend/src với trình chọn clip.json, hiển thị duration, pipeline_id và p1 có thể null.
  - Bằng chứng cần đối chiếu: Mở tests/fixtures/example/clip.json thấy 5 giây và chưa có điểm đã hiệu chuẩn; chọn JSON lỗi thấy thông báo.
- [x] T004 [US1] **FR-04.** Khóa dependency và chạy frontend/package.json trên máy sạch.
  - Bằng chứng cần đối chiếu: npm ci và npm run build tạo dist; tải trang bằng trình duyệt thành công.

**Bàn giao:** Trang React đọc tệp cục bộ, bundle demo và manifest nguồn.
