# frontend/002 · Hiển thị căn cứ theo đoạn và kết quả kỹ thuật

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 05 UI Workflow, 07 XAI, example/gradcam.png.

## User story US1 · Ưu tiên P1

Người xem có thể chọn một căn cứ, quay đến đoạn liên quan và hiểu giới hạn của tín hiệu.

## Điều kiện bắt đầu

Assessment của bước backend/001, clip.json và video có SHA-256 tương ứng. Bàn giao trước bước này: [Nhận video và quản lý vòng đời tác vụ](../../backend/001-analysis-api/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Trong backend/ ánh xạ frame Grad-CAM, lớp đích và che âm 200 ms sang Evidence, giữ start_ms/end_ms và quality. | SC-01 · Mỗi đoạn có thứ tự thời gian hợp lệ trong clip; căn cứ không có dữ liệu mang trạng thái thiếu. |
| FR-02 | Trong frontend/src/ nối lịch sử, trang kết quả và trình phát; đối chiếu SHA-256 trước khi ghép video. | SC-02 · Với probe.mp4 chọn căn cứ hình hoặc tiếng đưa con trỏ tới đúng đoạn. Video khác bị từ chối. |
| FR-03 | Tách điểm kỹ thuật, tín hiệu nội dung và hướng dẫn; cung cấp nhãn chữ, focus bàn phím và lý do ABSTAIN. | SC-03 · Rà 18 HAX trong 05 UI Workflow, ghi từng kết quả ở reports/hax.md; clip P1 null hiển thị trạng thái chờ hiệu chuẩn. |

## Trường hợp biên

Media sai hash phải chặn ghép; sự kiện MANUAL thiếu timestamp dùng dòng lời khai.

## Đầu ra để chuyển bước

### Module thực hiện

- [frontend/src/features/scenarios](../../../frontend/src/features/scenarios/README.md) — Thư viện tình huống mẫu.

- [dl/explainability](../../../dl/explainability/README.md) — Trích XAI theo đoạn.
- [backend/app/evidence](../../../backend/app/evidence/README.md) — Chuẩn hóa căn cứ.
- [frontend/src/features/results](../../../frontend/src/features/results/README.md) — Trang kết quả.
- [frontend/src/features/evidence](../../../frontend/src/features/evidence/README.md) — Timeline hình và tiếng.
- [frontend/src/features/history](../../../frontend/src/features/history/README.md) — Danh sách và tiếp tục hồ sơ.

### Điều kiện bàn giao

Trang kết quả có timeline, căn cứ có nguồn và đường xem khi thiếu kênh. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.

## US2 · Đối chiếu ngay trong hồ sơ mẫu

FR-04 · Bốn mục Hình ảnh, Giọng nói, Nội dung và Đồng bộ dùng chung trình phát. Chọn mốc hoặc kéo thanh âm thanh để tua. Nút báo đoạn gửi mã kênh và khoảng, không gửi video. Các ca hoạt họa không được ghép ảnh mặt của probe.mp4.

SC-04 · 01, 03, 10, 14 có trích đoạn [6,12) giây. Ca 02 dùng [0,6). Ca 08 giữ thiếu kênh. Người dùng chỉ thấy kết luận sau khi chốt. Xem [âm thanh](../003-audio-speech/spec.md) và [quyền](../005-privacy-consent/spec.md).
