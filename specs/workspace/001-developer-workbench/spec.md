# workspace/001 · Khởi động workspace và đọc hồ sơ mẫu

**Trạng thái** Đã dựng nền tảng. **Nguồn đối chiếu** 01 PRD, 05 UI Workflow, example/clip.json.

## User story US1 · Ưu tiên P1

Thành viên vừa clone dự án có thể mở đúng kết quả mẫu và xác nhận phiên bản pipeline ngay trên trình duyệt.

## Điều kiện bắt đầu

Kho Git và bộ ENG03 v4.4. Bàn giao trước bước này: Bộ thiết kế ENG03 v4.4.

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Nhóm 42 tệp bàn giao theo vai trò; lưu tên gốc và SHA-256 vào docs/source-manifest.json. | SC-01 · python scripts/reference.py xác nhận mọi tệp; --assemble dựng lại đường dẫn mà Workbench sử dụng. |
| FR-02 | Tạo cấu hình công khai tối thiểu trong .env.example và cấu hình Vite đọc .env ở gốc. | SC-02 · git check-ignore .env thành công; .env.example nằm trong danh sách có thể commit. |
| FR-03 | Dựng frontend/src với trình chọn clip.json, hiển thị duration, pipeline_id và p1 có thể null. | SC-03 · Mở tests/fixtures/example/clip.json thấy 5 giây và chưa có điểm đã hiệu chuẩn; chọn JSON lỗi thấy thông báo. |
| FR-04 | Khóa dependency và chạy frontend/package.json trên máy sạch. | SC-04 · npm ci và npm run build tạo dist; tải trang bằng trình duyệt thành công. |

## Trường hợp biên

Tệp JSON sai schema hoặc P1 ngoài miền phải xóa kết quả cũ và báo lỗi. Không tải tệp lên mạng.

## Đầu ra để chuyển bước

### Module thực hiện

- [frontend/src/features/report-import](../../../frontend/src/features/report-import/README.md) — Đọc kết quả cục bộ.

### Điều kiện bàn giao

Trang React đọc tệp cục bộ, bundle demo và manifest nguồn. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
