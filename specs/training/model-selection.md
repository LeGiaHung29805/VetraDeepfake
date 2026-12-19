# Chọn một M1 và một M2 cho Fusion

[Mục lục](README.md) · [Kế hoạch M1](models/M1/plan.md) · [Kế hoạch M2](models/M2/plan.md) · [Công việc 003](003-single-channel-training/tasks.md) · [Train lại M3 và M4](004-fusion-evaluation/plan.md)

**Quyết định cần đưa ra** · Với mỗi kênh, chọn một cấu hình cụ thể có thể nạp lại và tái tạo điểm từng clip. Chưa chốt cặp mới. V1/V2 dùng Xception M1C và AASIST-L M2B làm mốc đối chứng.

**Đơn vị xếp hạng** · Mỗi dòng là một cấu hình cụ thể, có mã nhóm và mã run. Một nhóm có thể có nhiều cấu hình. [Ma trận M1](m1-comparison.md) và [phép so M2](m2-comparison.md) giải thích chênh lệch giữa các nhóm. Chọn đúng một cấu hình cho mỗi kênh từ các lượt xác nhận đầy đủ.

## 1. Khóa phạm vi trước khi so sánh

| Kênh | Nhóm thử nghiệm | Clip LAV-DF có tín hiệu | Nhãn dương | Mẫu âm để tính FPR |
|---|---|---|---|---|
| M1 hình | M1A từ đầu, M1B chuyển giao, M1C đóng băng | B1 + B3 | Hình bị sửa, `y_v = 1` | Mọi `y_v = 0`, gồm cả clip chỉ sửa tiếng |
| M2 tiếng | M2A từ đầu, M2B đóng băng | B2 + B3 | Tiếng bị sửa, `y_a = 1` | Mọi `y_a = 0`, gồm cả clip chỉ sửa hình |
| M3 và M4 | Cùng một cặp M1 + M2 đã khóa | B3 | Ít nhất một kênh bị sửa | Chỉ V0A0, cả hai kênh đều thật |

M0 kiểm tra thiên lệch metadata riêng. M2A-VI có giao thức tiếng Việt riêng. Cả hai nằm ngoài phép chọn này. Không dùng danh tính, nguồn, tên file hay nhãn làm đặc trưng.

| Đối chiếu cache 2 FPS hiện có | Train | Validation | Calibration | Test tạm | Số âm validation | FP tối đa ở 2% |
|---|---:|---:|---:|---:|---:|---:|
| M1 | 7.397 | 3.946 | 1.228 | 1.239 | 2.622 | 52 |
| M2 | 7.981 | 4.134 | 1.307 | 1.335 | 2.720 | 54 |
| Fusion | 7.395 | 3.946 | 1.228 | 1.238 | 1.963 | 39 |

Nguồn là `artifacts/vetra-result-1/index.json` và [split phát triển](../../reports/data-split.md). Đếm lại trên manifest thực tế. Khóa trước danh sách ứng viên, clip, quy tắc xử lý thiếu kênh và chi phí đo. Kiểm hash manifest, cache, FPS, `pipeline_id`, nhãn, mã nhóm và trùng nguồn giữa các tập. Khi chưa xác minh tách danh tính, chỉ kết luận ở mức thử nghiệm.

## 2. Xếp hạng trên validation

1. **Chuẩn hóa phép đo.** Mỗi ứng viên dùng cùng danh sách clip của kênh, một logit mỗi clip, giá trị cao hơn nghĩa là có nhiều dấu hiệu bị sửa hơn. Kiểm nạp lại, dấu logit, giá trị hữu hạn, hash trọng số, tiền xử lý và cách gộp theo thời gian. Báo độ phủ theo lớp và lý do thiếu. So phụ trên giao chung đã khóa nếu có thiếu. Muốn bàn giao phải giải quyết các điểm thiếu trên tập đủ tín hiệu hoặc lập lại giao thức chung trước lần chạy mới.
2. **Chọn checkpoint.** Áp dụng [quy tắc dừng theo AP validation](early-stopping.md) cho từng lượt tự học. Khôi phục epoch có AP cao nhất, hòa lấy epoch sớm. Xác nhận các cấu hình cuối với seed 44, 45, 46. Trọng số đóng băng đo một lần. Loại demo, lượt kiểm kỹ thuật, lượt gián đoạn và checkpoint thiếu bằng chứng. Không loại cấu hình chỉ vì học chậm trong 5 epoch đầu.
3. **Chọn ngưỡng từng run.** Quét ngưỡng trên validation để tối đa Recall với FPR ≤ 2%, lấy ngưỡng cao nhất khi hòa. Giữ các điểm bằng nhau cùng phía. Ghi TP, FP, TN, FN, Recall, FPR, FDR, AP, ROC-AUC và độ trễ trung vị trên cùng thiết bị. Ghi thất bại nếu Recall bằng 0 ở mọi ngưỡng hợp lệ. Không bỏ seed thất bại khi tổng hợp.
4. **Chọn cấu hình.** Yêu cầu đủ các lượt đo và ngưỡng khả thi. Xếp theo Recall trung bình giảm dần, rồi AP trung bình giảm dần, rồi độ trễ tăng dần. So với điểm cố định của nhánh đóng băng. Báo độ phân tán và số lần thắng từng đối thủ. Chỉ kết luận dẫn đầu ổn định khi thắng Recall ít nhất 2/3 lần đối chiếu với từng đối thủ. Nếu thứ hạng thiếu ổn định, ghi lựa chọn thử nghiệm và giữ đối thủ gần nhất để kiểm tra độ nhạy. Nếu hòa mọi tiêu chí hoặc thiếu ứng viên đại diện cho một hướng chính, ghi chưa phân định và bổ sung phép đo trước khi khóa cặp.
5. **Khóa bản bàn giao.** Chọn seed 44 đã định trước cho cấu hình tự học, cùng ngưỡng riêng của run này. Với mô hình đóng băng dùng đúng bản đã đo. Kiểm lại điểm từ checkpoint. Nếu một kênh chưa có bản hợp lệ thì dừng trước bước train Fusion mới. Không tự thay bằng cặp cũ.

Validation phục vụ lựa chọn, nên các chỉ số trên đó mang tính phát triển. Chỉ dùng calibration để học nhiệt độ sau khi khóa cấu hình. Giữ riêng test tạm đã từng xem, 3.452 clip test chính thức và dữ liệu ngoài. Không dùng các tập này để chọn mô hình, ngưỡng, seed hoặc cặp đầu vào.

## 3. Bàn giao từ 003 sang 004

- Xuất bảng ứng viên vào `reports/m1-comparison.md` và `reports/m2-comparison.md`. Tách bảng so phương pháp cùng kiến trúc với bảng chọn cấu hình thực tế. Một SmallCNN đủ điều kiện vẫn có thể được chọn dù không có bản Deepfake đóng băng cùng kiến trúc.
- Dự kiến lưu `selection.json` trong thư mục run mới ngoài Git. Mỗi kênh có mã mô hình (M1 hoặc M2), nhóm thử nghiệm, mã run, kiến trúc, đặc trưng, quy trình tiền xử lý và gộp điểm, phiên bản mã, seed, cấu hình train, quy tắc dừng, epoch tốt nhất, lịch LR tới epoch đó, epoch dừng và lý do, nguồn và SHA-256 trọng số, hash danh sách clip, ngưỡng, bảng đo và lý do chọn. Ghi chung hash manifest, cache và phiên bản giao thức.
- Bàn giao cả cách huấn luyện lại để [tạo điểm ngoài fold](004-fusion-evaluation/plan.md). Đầu vào Fusion là logit thô theo clip trước hiệu chuẩn, kèm chất lượng đo từ media. AP, xác suất đã cắt ngưỡng và nhãn dự đoán chỉ phục vụ báo cáo. Thay bất kỳ thành phần nào của cặp đã khóa phải tạo phiên bản mới và kiểm lại toàn bộ bước 004.
