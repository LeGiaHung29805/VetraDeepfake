# Kế hoạch · Khởi động workspace và đọc hồ sơ mẫu

## Đầu vào và ranh giới

Kho Git và bộ ENG03 v4.4. Đối chiếu 01 PRD, 05 UI Workflow, example/clip.json. Tệp JSON sai schema hoặc P1 ngoài miền phải xóa kết quả cũ và báo lỗi. Không tải tệp lên mạng.

## Trình tự triển khai

### 1. Nhóm 42 tệp bàn giao theo vai trò; lưu tên gốc và SHA-256 vào docs/source-manifest.json.

Kiểm tra trước khi tiếp tục: python scripts/reference.py xác nhận mọi tệp; --assemble dựng lại đường dẫn mà Workbench sử dụng.

### 2. Tạo cấu hình công khai tối thiểu trong .env.example và cấu hình Vite đọc .env ở gốc.

Kiểm tra trước khi tiếp tục: git check-ignore .env thành công; .env.example nằm trong danh sách có thể commit.

### 3. Dựng frontend/src với trình chọn clip.json, hiển thị duration, pipeline_id và p1 có thể null.

Kiểm tra trước khi tiếp tục: Mở tests/fixtures/example/clip.json thấy 5 giây và chưa có điểm đã hiệu chuẩn; chọn JSON lỗi thấy thông báo.

### 4. Khóa dependency và chạy frontend/package.json trên máy sạch.

Kiểm tra trước khi tiếp tục: npm ci và npm run build tạo dist; tải trang bằng trình duyệt thành công.

## Khởi động trên máy mới

Chạy npm ci trong frontend/ rồi npm run build. Chọn tests/fixtures/example/clip.json từ giao diện, sau đó chọn một JSON hỏng trên cùng màn hình. Phần kết quả phải được xóa khi lần đọc thứ hai thất bại.

Thử trực tiếp bước workspace/001 theo README tại gốc repo.

## Bàn giao

Trang React đọc tệp cục bộ, bundle demo và manifest nguồn. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
