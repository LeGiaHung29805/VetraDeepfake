# Frontend 007 · Kế hoạch nối phiên Vee

[Đặc tả chờ duyệt](spec.md) · [Công việc](tasks.md) · [Hợp đồng Vee v2](../../agent/001-agent-orchestration/contracts/session-api.md)

1. Sau khi duyệt, đọc luồng [ServiceCase](../../../frontend/src/features/verification/ServiceCase.tsx). Tách adapter phiên V2 dùng web API cùng origin. Dùng GET để khôi phục phiên và chỉ POST sau thao tác bắt đầu. Chuẩn bị cấu hình thử V2 và ca kiểm giao thức cũ.
2. Nối trạng thái job, cảnh báo, chủ đề ban đầu, câu hỏi và các thao tác phiên. Giữ phần kỹ thuật độc lập để lỗi Vee vẫn cho phép xem kết quả video. Khi phiên cũ bị xung đột, đồng bộ trước khi cho người dùng gửi lại.
3. Kiểm phiên thật trên dữ liệu mẫu, hai tab, lỗi quyền, màn hình 360px và desktop. Chạy test và build frontend. Lưu bằng chứng theo SC-01 đến SC-05 và ghi rõ cấu hình bật thử.

API cần migration m15 ở môi trường thử. Các đầu việc về ASR/OCR thật, quyền tri thức, diễn giải bên ngoài và phát hành mô hình dùng các specs riêng.
