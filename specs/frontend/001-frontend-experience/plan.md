# Kế hoạch frontend/001 · Frontend Vệt

17/12/2026 · [Đặc tả](spec.md) · [Thiết kế](ui.md) · [Nhiệm vụ](tasks.md)

## Bối cảnh và cấu trúc

Giữ React 19, TypeScript 5.9, Vite 7, CSS, Node theo [package.json](../../../frontend/package.json). Dự kiến đặt điều hướng và khung trang ở frontend/src/app, thành phần dùng chung ở shared, nghiệp vụ trong 16 module features hiện có. Dùng điều hướng hash cho bản mẫu trên Vite, không đưa dữ kiện vào URL. Không lưu bí mật trong VITE_*.

## Thứ tự

1. Dùng [nghiên cứu](research.md) và [quy chuẩn UI](ui.md) dựng khung, trạng thái trống, quyền, focus, responsive và chế độ giảm chuyển động.
2. Tách bộ đọc local, dữ liệu mẫu và dịch vụ. Kiểm dữ liệu ở biên theo [mô hình](data-model.md). Bản đầu chạy US1 và US3 với fixture, không cần GPU, API hay checkpoint. Cô lập dữ liệu mẫu khỏi lịch sử thật.
3. Ghép US2 với backend/001, US3 với frontend/002 và US4 với backend/002 theo [26 thao tác](contracts/api.md). Mỗi lần chỉ một poll đang chờ cho hồ sơ, hủy khi rời trang. Không bật phần còn thiếu dữ liệu đầu vào.
4. Ghép US5 với backend/003 và operations/001. Kiểm quyền ở dịch vụ và trạng thái thu hồi. Chạy [hướng dẫn kiểm thử](quickstart.md) trước khi ghi bằng chứng.

## Đối chiếu hiến chương trước và sau thiết kế

| Nguyên tắc | Điểm kiểm khi triển khai |
|---|---|
| Quyền dữ liệu | Chỉ fixture có sẵn hoặc tổng hợp. Không gửi khi mở trên máy. |
| P1 độc lập | Tách kết quả kỹ thuật và revision. So trước/sau ca 01. |
| Tái lập | Ghi hash, build, phiên bản, môi trường và cờ mẫu. |
| Hợp đồng và quyền | Kiểm 26 thao tác, hai chủ và từng vai. Phần thiếu ghi rõ trong hợp đồng UI. |
| Nghiệm thu | Gắn task với SC và kết quả quan sát. Tách kiểm UI khỏi đo model. |

Thiết kế không yêu cầu ngoại lệ. Chưa xác nhận hành vi runtime.
