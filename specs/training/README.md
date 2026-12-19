# Huấn luyện ML và DL

[Tất cả đặc tả](../README.md)

[Runbook](../research-runbook.md) · [Nhánh và nhật ký](../../docs/next_turn/README.md)

**Đọc nhanh** · [Kế hoạch M1](models/M1/plan.md) · [Kế hoạch M2](models/M2/plan.md) · [Quy tắc dừng](early-stopping.md) · [Quy tắc chọn](model-selection.md) · [Train lại Fusion](004-fusion-evaluation/plan.md)

## Tra theo mô hình

M1 và M2 mỗi bên có một đặc tả, một kế hoạch và một checklist chung. Các mã có chữ cái là **nhóm thử nghiệm** trong từng mô hình. Mỗi nhóm có thể thử nhiều cấu hình.

| Mô hình | Nhiệm vụ | Kế hoạch | Công việc | Trạng thái 18/12/2026 |
|---|---|---|---|---|
| [M0](models/M0/spec.md) | Kiểm tra lệch nguồn bằng metadata | [Kế hoạch](models/M0/plan.md) | [Tasks](models/M0/tasks.md) | [V1 đã kiểm lại](../../reports/m0-metadata.md), AP test tạm 66,14% |
| [M1](models/M1/spec.md) | Chọn cấu hình phát hiện sửa hình | [Kế hoạch](models/M1/plan.md) | [Tasks](models/M1/tasks.md) | [SmallCNN dẫn đầu vòng RGB, seed 44](../../reports/m1-architecture-44.md), chưa chốt M1 |
| [M2](models/M2/spec.md) | Chọn cấu hình phát hiện sửa tiếng | [Kế hoạch](models/M2/plan.md) | [Tasks](models/M2/tasks.md) | Cần đối chiếu M2A và M2B trên cùng clip, M2A-VI mở rộng riêng |
| [M3](models/M3/spec.md) | Kết hợp tuyến tính điểm hình và tiếng | [Kế hoạch](models/M3/plan.md) | [Tasks](models/M3/tasks.md) | Được chọn ở V1 và V2 |
| [M4](models/M4/spec.md) | Kết hợp theo chất lượng hai kênh | [Kế hoạch](models/M4/plan.md) | [Tasks](models/M4/tasks.md) | Chưa vượt M3 về NLL validation ở V1 và V2 |

## Kiến trúc mục tiêu

| Bước | Thực hiện | Kết quả |
|---|---|---|
| 1. Chọn hình | So M1A, M1B, M1C trên cùng clip có hình | Một M1 cho điểm sửa hình `z_v` |
| 2. Chọn tiếng | So M2A, M2B trên cùng clip có tiếng | Một M2 cho điểm sửa tiếng `z_a` |
| 3. Tạo điểm train | Với nhánh tự học, mỗi nhóm clip được chấm bởi bản chưa học nhóm đó | Một cặp điểm trên mỗi clip đủ hai kênh |
| 4. Train lại M3 và M4 | M3 học từ hai điểm. M4 học thêm chất lượng hình và tiếng | Hai mô hình cùng dự đoán có sửa hình hoặc tiếng |
| 5. Chọn Fusion | So M3 và M4 trên validation, hiệu chuẩn và kiểm định | Một điểm kỹ thuật P1 cho bước đánh giá ngữ cảnh |

**Hiện trạng** · V1/V2 dùng cố định M1C + M2B và chọn M3. Chưa chốt cặp mới hoặc train lại Fusion. [Mốc 003](003-single-channel-training/tasks.md) chọn từng kênh theo Recall ở FPR ≤ 2%. [Mốc 004](004-fusion-evaluation/tasks.md) chọn Fusion theo NLL validation và kiểm riêng hiệu quả cảnh báo. M0 kiểm tra lệch dữ liệu độc lập. M2A-VI là hướng mở rộng riêng.

Bấm tên mô hình để đọc đặc tả. Các số đo LAV-DF thuộc [tập phát triển](../../reports/data-split.md). Test chính thức được giữ riêng. Việc tách danh tính giữa các tập còn chờ xác minh.

## Thử nghiệm trong từng mô hình

- **Hình** · [M1A](models/M1/experiments/M1A/plan.md) học từ đầu, [M1B](models/M1/experiments/M1B/plan.md) tinh chỉnh từ ImageNet, [M1C](models/M1/experiments/M1C/plan.md) dùng bộ phát hiện có sẵn. [Ma trận M1](m1-comparison.md) ghép các nhánh trên từng kiến trúc, cùng nhãn `y_v` và cùng clip đánh giá. M1C không cập nhật trọng số trên LAV-DF.
- **Tiếng** · [M2A](models/M2/experiments/M2A/plan.md) học từ đầu, [M2B](models/M2/experiments/M2B/plan.md) dùng AASIST-L đóng băng. [Ma trận M2](m2-comparison.md) so hai nhóm theo `y_a`. [M2A-VI](models/M2/experiments/M2A-VI/plan.md) đánh giá tiếng Việt riêng.
- **Fusion** · Cặp đóng băng V1/V2 có thể chạy sau 002 để đối chứng. Phiên bản mới đợi 003 khóa cả M1 và M2. M3 và M4 học độc lập trên cùng clip đủ đôi với nhãn `y_v OR y_a`.
- **Đối chứng** · [M0](models/M0/spec.md) dùng metadata và nhãn OR để kiểm tra lệch nguồn. Báo riêng với M1.

## Quy trình dùng chung

Chọn `specs/training/models/M1` hoặc `specs/training/models/M2` trong Spec Kit để theo dõi quyết định chung. Mở thư mục con `experiments/<mã nhóm>` để tra kế hoạch chi tiết và bằng chứng. Giữ nguyên mã nhóm khi chạy CLI và tra artifact.

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| 001 | [Kiểm kê dữ liệu và khóa split](001-data-protocol/spec.md) | [Plan](001-data-protocol/plan.md) | [Tasks](001-data-protocol/tasks.md) | Manifest, hash và báo cáo split |
| 002 | [Trích xuất hình và tiếng · M1C, M2B](002-media-branches/spec.md) | [Plan](002-media-branches/plan.md) | [Tasks](002-media-branches/tasks.md) | Cache, điểm đóng băng và độ phủ |
| 003 | [Train đơn kênh và chọn M1, M2](003-single-channel-training/spec.md) | [Plan](003-single-channel-training/plan.md) | [Tasks](003-single-channel-training/tasks.md) | M0 riêng, hai bảng so sánh và cặp đã khóa |
| 004 | [Train lại M3 và M4, hiệu chuẩn và kiểm định](004-fusion-evaluation/spec.md) | [Plan](004-fusion-evaluation/plan.md) | [Tasks](004-fusion-evaluation/tasks.md) | Điểm ngoài fold, báo cáo so sánh và gói Fusion đã khóa |
