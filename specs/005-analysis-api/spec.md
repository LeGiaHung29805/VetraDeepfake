# 005 · Nhận video và quản lý vòng đời tác vụ

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 03 Protocol, 04 Architecture, ENG03_OpenAPI_v4.4.json.

## User story US1 · Ưu tiên P1

Người gửi clip nhận mã theo dõi, biết trạng thái phân tích và có thể yêu cầu xóa đúng hồ sơ của mình.

## Điều kiện bắt đầu

Hợp đồng v4.4 và gói inference đã định danh ở bước 004. Bàn giao trước bước này: [Hiệu chuẩn Fusion và kiểm định theo nhóm](../004-fusion-evaluation/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Trong backend/ triển khai health/ready, xác thực theo security của OpenAPI và lưu quyền sở hữu request_id. | SC-01 · Kiểm thử ready khi model thiếu; người dùng thứ hai không thể đọc, xóa hoặc liệt kê hồ sơ của người thứ nhất. |
| FR-02 | Nhận Media, kiểm kích thước 30 MiB, định dạng, thời lượng 30 giây và giới hạn điểm ảnh; tạo job và trả Accepted 202. | SC-02 · Gửi fixture hợp lệ nhận request_id; tệp bị từ chối không vào hàng đợi. |
| FR-03 | Nối worker với engine bước 004; lưu kết quả và snapshot phiên bản trong một giao dịch; xử lý hủy và thu hồi tệp. | SC-03 · Poll job thấy trạng thái cuối; retry sau sự cố không nhân bản kết quả; DELETE 202 không cho worker hồi sinh hồ sơ. |
| FR-04 | Đưa danh sách lịch sử phân trang và ánh xạ lỗi vào tests/contracts/. | SC-04 · Response khớp Assessment/Page/Error và phân biệt trạng thái job với technical.status. |

## Trường hợp biên

Upload quá lớn trả 413, không hỗ trợ trả 415; worker khởi động lại không tạo hai kết quả cuối.

## Đầu ra để chuyển bước

### Module thực hiện

- [backend/app/access](../../backend/app/access/README.md) — Phân quyền.
- [backend/app/health](../../backend/app/health/README.md) — Health và readiness.
- [backend/app/analysis](../../backend/app/analysis/README.md) — Tiếp nhận video.
- [backend/app/jobs](../../backend/app/jobs/README.md) — Tiến trình và hủy job.
- [backend/app/inference](../../backend/app/inference/README.md) — Worker suy luận.
- [backend/app/history](../../backend/app/history/README.md) — Lịch sử hồ sơ.
- [frontend/src/features/submission](../../frontend/src/features/submission/README.md) — Gửi video.
- [frontend/src/features/job-status](../../frontend/src/features/job-status/README.md) — Theo dõi tác vụ.

### Điều kiện bàn giao

Dịch vụ /analyze, /jobs, /assessments, /health và /ready có contract test. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
