# Kế hoạch · Kiểm tra M0 và chọn cấu hình M1, M2

[Mục lục training](../README.md) · [M0](../models/M0/plan.md) · [M1](../models/M1/plan.md) · [M2](../models/M2/plan.md)

## Đầu vào và ranh giới

Đối chiếu [002 T003](../002-media-branches/tasks.md), hash manifest training/001 và điểm đóng băng riêng từng kênh trước khi so sánh. Kiểm mã trong training/media.py, train.py, predict.py. Ghi rõ lý do thiếu tín hiệu cho clip im tiếng, nhiều mặt hoặc không tìm được mặt. Không thay điểm thiếu bằng 0.

## Trình tự triển khai

### 1. Fit M0 và chọn checkpoint các CNN

Kiểm seed, nhãn và báo cáo mỗi lần chạy. [M0 đã được kiểm lại](../../../reports/m0-metadata.md) bằng tham số JSON. Với CNN, chọn checkpoint theo AP validation và kiểm digest.

Trước khi so các cấu hình, thực hiện FR-08 theo [giao thức dừng sớm](../early-stopping.md). Mỗi nhóm dùng chung quy tắc, số epoch chạy thực tế có thể khác. Kiểm đủ lịch sử validation, trạng thái tiếp tục và khả năng nạp bản tốt nhất trước khi đưa vào bảng so sánh.

### 2. Nạp lại tham số M0 hoặc checkpoint CNN trên clip ngoài train

Kiểm hash báo cáo M0 trước khi nạp. Với CNN, thử từ chối bản sao checkpoint sai hash. Dữ liệu demo giữ cờ synthetic và không sinh điểm nghiên cứu.

### 3. M1 · So sánh ba nhóm thử nghiệm hình

Theo [kế hoạch M1](../models/M1/plan.md), sàng lọc đặc trưng và cách học. Với [ma trận M1](../m1-comparison.md), ghép cặp A/B với lịch học chung và đối chiếu C từ training/002. Điều kiện nhận một hàng vào bảng tổng hợp gồm cùng kiến trúc, cùng tập clip, có điểm theo clip và nguồn trọng số đã kiểm. Khi thiếu C chỉ báo so sánh A/B.

### 4. M2 · So sánh các nhóm thử nghiệm tiếng

Theo [kế hoạch M2](../models/M2/plan.md) và [phép so trên cùng clip](../m2-comparison.md), bổ sung điểm M2B cho B2, đối chiếu M2A trên cùng validation B2/B3 và báo riêng B3.

### 5. Khóa một cặp cho Fusion

Áp dụng [quy tắc chọn M1 và M2](../model-selection.md) cho từng kênh. Ưu tiên Recall ở FPR ≤ 2% trên validation, sau đó AP và độ trễ. Kiểm nạp lại và ghi `selection.json`. Chuyển sang [004](../004-fusion-evaluation/plan.md) sau khi xác minh cả hai bản.

### Mở rộng tiếng Việt

Giữ M2A gốc làm đối chứng. Theo [kế hoạch M2A-VI](../models/M2/experiments/M2A-VI/plan.md) để chuẩn bị dữ liệu tiếng Việt, huấn luyện riêng và chuyển sang đánh giá RADAR VI sau khi khóa cấu hình.

## Đối chiếu

Dùng cùng hash manifest và cache của [training/002](../002-media-branches/tasks.md). Giữ riêng kết quả từng nhánh. Cấm dùng dự đoán trên chính nhóm đã học để train Fusion.

Đối chiếu A03, DL02, DL03 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Bàn giao

Theo [danh sách task](tasks.md), lưu bằng chứng từng lần chạy, bảng xếp hạng hai kênh và bản khóa cặp.
