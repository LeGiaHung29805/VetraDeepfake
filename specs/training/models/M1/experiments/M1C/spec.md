# M1 · Nhóm thử nghiệm M1C · Đối chứng bằng mô hình Deepfake đóng băng

[M1 · Tổng quan](../../spec.md) · [Mục lục training](../../../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Trọng số đóng băng** · [training/002](../../../../002-media-branches/spec.md)

M1C đo hiệu quả khi dùng trực tiếp một mô hình đã học phát hiện Deepfake. Mỗi phiên bản giữ nguyên trọng số, đầu phân loại và thống kê BatchNorm. Dùng `y_v` để đánh giá cùng [M1A](../M1A/spec.md) và [M1B](../M1B/spec.md). Không học trên train LAV-DF.

## US1 · Xception đang cung cấp điểm cho Fusion

Xception của pipeline hiện tại cung cấp logit hình `z_v` và chất lượng hình `q_v` cho [M3](../../../M3/spec.md) và [M4](../../../M4/spec.md). Ở phiên bản mới, M1C dự [vòng chọn M1](../../../../model-selection.md) cùng M1A và M1B.

Khung hình ở 2 FPS. Chỉ giữ khung có đúng một mặt, mở rộng vùng cắt 14% chiều rộng và đưa về RGB 256 × 256. Cần ít nhất hai ảnh mặt hợp lệ.

Giữ nguyên trọng số Xception. Tính logit lớp giả trừ lớp thật rồi lấy trung bình trên các ảnh. Tính `q_v` từ tỷ lệ khung hợp lệ và độ sắc nét.

## US2 · Đối chứng cùng kiến trúc

**FR-01** · Kiểm từng checkpoint Deepfake theo [ma trận M1](../../../../m1-comparison.md). Mỗi ô C phải giữ đúng biến thể và giao thức ảnh của cả hàng. Kiểm nguồn dữ liệu đã học, quyền, phiên bản và SHA-256.

**SC-01** · Hash trạng thái mạng trước và sau suy luận phải trùng. Lưu riêng logit theo clip cho B1 và B3. Việc chọn ngưỡng validation và hiệu chuẩn nhiệt độ ngoài mạng không cập nhật trọng số. Không có checkpoint phù hợp thì ghi N/A. Không thay điểm Fusion đang dùng.

## Đầu ra

`clip.json` lưu mốc thời gian, logit và chất lượng. `index.json` phân biệt B1/B3 có hình. Chỉ B3 đi vào `scores.csv` của Fusion. Phép so M1 cần tệp riêng có mã clip, nhóm, số ảnh, nhãn và điểm cho mọi clip có hình.

## Điều kiện nghiệm thu

Đối chiếu thời gian với video, đặc trưng 2.048 chiều và `q_v` trong [0, 1]. Ghi lý do thiếu hình khi không đủ ảnh mặt.

## Trạng thái ngày 18/12/2026

Có hình ở 13.810/14.760 clip, gồm 13.807 B3 và 3 B1. Trên 3.946 clip validation, AP theo `y_v` đạt 31,58%.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../../../docs/rut_kinh_nghiem/README.md)
