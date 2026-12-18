# Kế hoạch · Hiển thị căn cứ theo đoạn và kết quả kỹ thuật

## Đầu vào và ranh giới

Assessment của bước backend/001, clip.json và video có SHA-256 tương ứng. Đối chiếu 05 UI Workflow, 07 XAI, example/gradcam.png. Media sai hash phải chặn ghép; sự kiện MANUAL thiếu timestamp dùng dòng lời khai.

## Trình tự triển khai

### 1. Trong backend/ ánh xạ frame Grad-CAM, lớp đích và che âm 200 ms sang Evidence, giữ start_ms/end_ms và quality.

Kiểm tra trước khi tiếp tục: Mỗi đoạn có thứ tự thời gian hợp lệ trong clip; căn cứ không có dữ liệu mang trạng thái thiếu.

### 2. Trong frontend/src/ nối lịch sử, trang kết quả và trình phát; đối chiếu SHA-256 trước khi ghép video.

Kiểm tra trước khi tiếp tục: Với probe.mp4 chọn căn cứ hình hoặc tiếng đưa con trỏ tới đúng đoạn. Video khác bị từ chối.

### 3. Tách điểm kỹ thuật, tín hiệu nội dung và hướng dẫn; cung cấp nhãn chữ, focus bàn phím và lý do ABSTAIN.

Kiểm tra trước khi tiếp tục: Rà 18 HAX trong 05 UI Workflow, ghi từng kết quả ở reports/hax.md; clip P1 null hiển thị trạng thái chờ hiệu chuẩn.

## Theo dõi từ giao diện tới căn cứ

Ánh xạ id của Evidence sang khoảng nửa mở [start_ms, end_ms). Khi người xem chọn đoạn, đổi mili giây sang giây cho trình phát rồi đưa focus tới mô tả nguồn. Grad-CAM ghi lớp đích và liên kết frame; che âm ghi thay đổi điểm theo cửa sổ. Nếu thiếu thời gian hoặc sync_valid=false, chỉ hiển thị thông tin có thể truy nguyên.

Đối chiếu A06, A23, UI05, UI06, UI08, DL05 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Bàn giao

Trang kết quả có timeline, căn cứ có nguồn và đường xem khi thiếu kênh. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.

## US2 · Bản mẫu

Dùng CaseEvidence.tsx chung với Investigation.tsx. frontend/scripts/voice.py tạo năm tệp có giọng tổng hợp tiếng Việt bằng eSpeak NG và FFmpeg. Dạng sóng có 180 khoảng từ PCM 18 giây. Không gán xác suất giả giọng hay kết quả đồng bộ môi cho giọng đọc.
