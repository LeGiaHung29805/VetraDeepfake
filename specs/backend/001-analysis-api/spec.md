# backend/001 · Nhận video và quản lý vòng đời tác vụ

**Trạng thái** Đã kiểm cục bộ với worker mô phỏng. [T003](tasks.md) chờ gói đã kiểm. **Nguồn đối chiếu** 03 Protocol, 04 Architecture, ENG03_OpenAPI_v4.4.json.

## User story US1 · Ưu tiên P0

Người gửi clip nhận mã theo dõi, biết trạng thái phân tích và có thể yêu cầu xóa đúng hồ sơ của mình.

## Điều kiện bắt đầu

Dùng nền 009 cùng danh tính thử của 004 để kiểm hợp đồng. Chỉ nối inference thật khi có [gói đã kiểm từ training/004](../../training/004-fusion-evaluation/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Trong backend/ triển khai health/ready, xác thực theo security của OpenAPI và lưu quyền sở hữu request_id. | SC-01 · Thiếu gói của môi trường đang kiểm thì ready trả 503; người dùng thứ hai không thể đọc, xóa hoặc liệt kê hồ sơ của người thứ nhất. |
| FR-02 | Nhận Media, kiểm kích thước 30 MiB, định dạng, thời lượng 30 giây và giới hạn điểm ảnh; tạo job và trả Accepted 202. | SC-02 · Gửi fixture hợp lệ nhận request_id; tệp bị từ chối không vào hàng đợi. |
| FR-03 | Nối worker với bộ suy luận [010](../010-inference-integration/plan.md); lưu kết quả và snapshot phiên bản trong một giao dịch; xử lý hủy và thu hồi tệp. | SC-03 · Poll job thấy trạng thái cuối; retry sau sự cố không nhân bản kết quả; DELETE 202 không cho worker hồi sinh hồ sơ. |
| FR-04 | Đưa danh sách lịch sử phân trang và ánh xạ lỗi vào tests/contracts/. | SC-04 · Response khớp Assessment/Page/Error và phân biệt trạng thái job với technical.status. |

## Trường hợp biên

Upload quá lớn trả 413, không hỗ trợ trả 415; worker khởi động lại không tạo hai kết quả cuối.

## Đầu ra để chuyển bước

### Module thực hiện

- [backend/app/access](../../../backend/app/access/README.md) — Phân quyền.
- [backend/app/health](../../../backend/app/health/README.md) — Health và readiness.
- [backend/app/analysis](../../../backend/app/analysis/README.md) — Tiếp nhận video.
- [backend/app/jobs](../../../backend/app/jobs/README.md) — Tiến trình và hủy job.
- [backend/app/inference](../../../backend/app/inference/README.md) — Worker suy luận.
- [backend/app/history](../../../backend/app/history/README.md) — Lịch sử hồ sơ.
- [frontend/src/features/submission](../../../frontend/src/features/submission/README.md) — Gửi video.
- [frontend/src/features/job-status](../../../frontend/src/features/job-status/README.md) — Theo dõi tác vụ.

### Điều kiện bàn giao

Dịch vụ /analyze, /jobs, /assessments, /health và /ready có contract test. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.

## US2 · Gửi lại và mở kết quả khi tệp đã hết hạn (P0)

Người gửi muốn xử lý đúng một lần khi mạng chập chờn và nhận thông báo có thể hành động khi máy chủ quá tải.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-05 | Phân biệt yêu cầu bị từ chối trước tiếp nhận, lỗi trong lúc xử lý và kết quả thiếu tín hiệu. Giữ mã khi gửi lại cùng ý định. | SC-05 · Đúng 30 MiB và 30 giây được nhận nếu hợp lệ trong phạm vi cho phép. Ngoài danh sách mẫu trả 403 sau kiểm kích thước và chữ ký hợp lệ. Vượt 1 byte trả 413, vượt 1 ms hoặc diện tích trả 422, sai container trả 415. Hàng đầy trả 429. Lặp yêu cầu đã nhận vẫn trả đúng mã. |
| FR-06 | Cho phép mở lại kết quả sau khi video hết hạn. Xóa làm mất truy cập ngay cả khi worker cũ đang chạy. | SC-06 · Đọc tóm tắt khi tệp hết hạn vẫn thấy lý do thiếu. Xóa rồi phát lại job không tạo kết quả hoặc thông báo mới. B gửi cùng tệp vẫn thấy hồ sơ riêng. |

Đối chiếu A01–A03, A19, DB01–02, DB08, DB11 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).

## US3 · Nhận việc với gói thật trong môi trường nghiên cứu (P0)

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-07 | Tách môi trường và quyền truy cập kho theo hồ sơ. Chỉ nhận sau khi có quyền, thời hạn và gói hợp lệ. | SC-07 · Thiếu gói hoặc kho trả 503 trước cấp mã. Thử MP4, MOV, WebM có quyền trong môi trường cô lập. Không dùng điểm mẫu khi hỏng engine. |
| FR-08 | Đo thời gian từ tiếp nhận đến trạng thái cuối trên cùng tập clip theo A20. | SC-08 · Đo 1/2/4 worker, có P95 gồm chờ, lỗi và số mẫu. Hàng đầy trả 429, mất DB trả 503. Thiếu cấu hình ghi BLOCKED, không kết luận đạt toàn bộ. |
