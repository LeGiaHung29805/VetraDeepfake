# Nghiệm thu 010

US1 đã có bộ kiểm dựng tại backend/tests/test_inference_bundle.py, xem [tích hợp](integration.md) và [biên bản](../../../reports/backend-010-us1.md). Dùng [môi trường thử riêng](../../../backend/RUNBOOK.md), kho tạm riêng và gói có phê duyệt nghiên cứu. Không dùng bộ test chính thức để điều chỉnh dung sai. Thiếu gói hoặc quyền thì báo BLOCKED cho kiểm thật. Kiểm bằng dữ liệu dựng ghi TESTED_SYNTHETIC riêng. IN03–07 chưa triển khai; không chạy lệnh đầy đủ cuối trang trước khi có các module tương ứng.

| Ca | Thao tác | Kết quả bắt buộc |
|---|---|---|
| IN01 · SC-01 | Kiểm bản hợp lệ, rồi lần lượt tráo checkpoint, sửa hash, bỏ calibration B3, đổi transform, thiếu quyền, đặt synthetic, trộn job mẫu | Chỉ bản hợp lệ sẵn sàng. Không nhận hay claim nhầm job. Không nạp trọng số sai. |
| IN02 · SC-02 | Nhận hồ sơ khi dùng A, đổi sang B trước claim, thử lại hồ sơ đầu và tạo mới, quay về A | Bản ghim lần lượt A, B, A. Nếu A bị rút quyền khi đang chạy thì lỗi và không chuyển sang B. |
| IN03 · SC-03 | Khóa danh sách clip và kết quả tham chiếu ngoài train. Chạy lại sau khởi động trên từng thiết bị, so cả hai phía và đúng tại ngưỡng bằng ca biên riêng | Sai số tuyệt đối từng logit, q, g nếu có và P1 ≤ 0,00001 trên cùng thiết bị và kiểu số. Đây là dung sai đề xuất cho lần kiểm đầu. Cấu hình khác phải khóa dung sai riêng trước đo. 0 sai khác rời rạc. |
| IN04 · SC-04 | Kiểm B3, mất giọng, mất mặt, mất cả hai, sai thứ tự lớp và lỗi thiết bị | Đúng [bảng chế độ](contracts/inference.md), phát hiện sai dấu trong đối chiếu, lỗi thiết bị không tạo P1. Kiểm A03, DL02–04. |
| IN05 · SC-05 | Hai chủ cùng byte, tráo căn cứ, thiếu XAI, kiểm bất biến bằng lượt dựng của 009. Kiểm thêm mở sửa và chốt lại khi 002 hỗ trợ gói | Không ghép sai, thiếu có lý do, P1 bất biến. Đối chiếu Assessment v4.4. Ghi BLOCKED riêng cho phần tích hợp 002 nếu chưa nối. Không chặn phép đối chiếu P1 độc lập. |
| IN06 · SC-06 | Ngắt worker, đợi lease hết hạn, cho hai worker hoàn tất, lặp với xóa, timeout và hết bộ nhớ | Một hoặc không kết quả theo trạng thái, không hồi sinh. Kiểm kê kho sau dọn. Đối chiếu A19, DB02 và DB08. |
| IN07 · SC-07 | Đối chiếu kết quả theo gói và thiết bị, tổng hợp thời gian chờ, xử lý, P95 đầu cuối, lỗi và RAM/VRAM đỉnh | Báo riêng dữ liệu dựng, clip đo thật và giới hạn thiết bị. Không suy ra đạt A20 từ một worker. |

Sau khi có các bộ kiểm trong [tasks](tasks.md), chạy từ gốc bằng `backend/.venv/Scripts/python.exe -m pytest -q backend/tests/test_inference_bundle.py backend/tests/test_inference_parity.py backend/tests/test_inference_worker.py tests/contracts`. Báo từng ca theo [ma trận chung](../contract-tests.md) và [ENG03](../../../tests/README.md). Ghi riêng FPR, Recall, độ phủ và quyết định từ training/004. Không chọn lại ngưỡng hoặc công nhận khả năng cảnh báo từ phép so tái lập.
