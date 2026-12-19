# M1 · Nhóm thử nghiệm M1A · Huấn luyện từ đầu

[M1 · Tổng quan](../../spec.md) · [Mục lục training](../../../../README.md) · **Đặc tả** · [Kế hoạch](plan.md) · [Công việc](tasks.md)

**Train từ đầu** · [training/003](../../../../003-single-channel-training/spec.md)

M1A ước lượng khả năng phần hình của clip bị chỉnh sửa (`y_v`). Thí nghiệm tiếp theo tìm tổ hợp **đặc trưng, thuật toán tối ưu, hàm mất mát và cách gộp khung hình** phát hiện được nhiều clip sửa hình nhất khi tỷ lệ báo nhầm trên validation không quá 2%.

M1A khởi tạo ngẫu nhiên và học toàn bộ mạng trên LAV-DF Balanced v1. SmallCNN là kiến trúc đã chạy. [Phép so M1](../../../../m1-comparison.md) mở rộng sang cùng kiến trúc với [M1B](../M1B/spec.md) và [M1C](../M1C/spec.md). Cấu hình được [chọn làm M1](../../../../model-selection.md) sẽ cung cấp logit hình cho phiên bản Fusion mới.

## US1 · Mốc đối chứng RGB đã chạy

Các clip B1 hoặc B3 có ảnh mặt RGB. Thu nhỏ về 128 × 128, chuẩn hóa về [−1, 1]. Clip chỉ sửa âm thanh có `y_v = 0`.

SmallCNN gồm bốn khối tích chập 32, 64, 128, 256 kênh. Global average pooling tạo vector 256 chiều trước dropout và lớp phân loại. Khi train, lấy ngẫu nhiên một ảnh mỗi clip. Khi chấm, lấy trung bình logit các ảnh rồi hiệu chuẩn nhiệt độ.

## US2 · Chọn cấu hình M1A trong phạm vi đã thử

Người nghiên cứu cần biết đặc trưng nào có ích khi giữ nguyên cách học, cách học nào phù hợp với từng đầu vào và chi phí để tái lập kết quả. [Kế hoạch](plan.md) quy định các tổ hợp và thứ tự sàng lọc. [Đợt đầu](../../../../../../reports/m1a-screen01.md) đã thử RGB và RGB + FFT trên validation với ba cách gộp.

| Mã | Yêu cầu | Bằng chứng nghiệm thu |
|---|---|---|
| FR-01 | Khóa dữ liệu và đối chứng trước khi tìm cấu hình. | SC-01 · Kiểm hash, nhóm nguồn, số clip từng lớp và điểm V1. Chế độ tìm kiếm chạy được khi chặn truy cập mẫu và nhãn calibration, test tạm và test chính thức. |
| FR-02 | Tách sáu nhóm F1–F6 gồm RGB, tần số, hình học, thời gian, nhiễu và vùng mặt. | SC-02 · Có kết quả từng nhóm so với RGB cùng FPS, ghi số clip thiếu đặc trưng và lý do. Có phép bỏ từng nhóm khỏi tổ hợp cuối nếu chọn nhiều nhóm bổ sung. |
| FR-03 | Đo tác động riêng và tác động kết hợp của đặc trưng với cách huấn luyện. | SC-03 · Bảng so sánh chéo có đối chứng RGB, cấu hình học V1 và cùng ngân sách cho từng ô. Mỗi lần chạy truy được cấu hình, seed, checkpoint, điểm validation và chi phí. |
| FR-04 | Chọn cấu hình theo quy tắc định trước trên validation. | SC-04 · Tái tính được thứ hạng từ điểm từng clip qua ba seed. Báo cả trường hợp không có cấu hình vượt đối chứng hoặc không có ngưỡng khả thi. |
| FR-05 | Khóa cấu hình, hiệu chuẩn và kiểm chứng độc lập. | SC-05 · Nạp lại đúng checkpoint, kiểm hash sai, tái lập điểm và ngưỡng. Ghi kết quả test riêng từng phiên bản dữ liệu. |

## US3 · Đối chứng khởi tạo ngẫu nhiên trong cùng kiến trúc

**FR-06** · Với từng hàng Xception, EfficientNet-B0, ResNet18, tạo bản A không nạp trọng số đã học. Dùng cùng ảnh RGB, head, lịch huấn luyện và seed với bản B. Tách các phép thử đặc trưng ở US2 khỏi phép so chính.

**SC-06** · Ghi cấu hình khởi tạo, kiểm không tự tải trọng số, đối chiếu hash của head ban đầu và lịch chọn ảnh với B. Xuất điểm theo clip để ghép với B và C. Nếu thiếu một nhánh thì ghi rõ cặp nào đánh giá được.

## Đầu ra

`best.pt`, `train_report.json` và kết quả nạp lại. Vòng mới bổ sung bảng xếp hạng, bảng đóng góp của từng nhóm và cấu hình đã khóa. Điểm theo clip không xác định được chính xác đoạn bị sửa. Một đặc trưng theo vùng cũng chưa đủ để kết luận vùng đó đã bị sửa.

## Điều kiện nghiệm thu

AP validation phải tái lập được với cùng checkpoint. Báo Recall và FPR ở ngưỡng cảnh báo khóa trên validation, tách riêng macro-F1 tại 0,5. Với M1A, mẫu số FPR gồm tất cả clip `y_v = 0`, kể cả clip chỉ sửa tiếng. Mức 2% là tiêu chí so sánh đề xuất cho M1A, tách biệt với nghiệm thu Fusion trên V0A0.

Nghiệm thu nghiên cứu dựa trên khả năng tái lập và báo cáo đầy đủ. Nếu kết quả chưa thuyết phục, giữ V1 và ghi rõ giới hạn. Chưa xác minh tách danh tính giữa các tập, nên các kết luận hiện tại chỉ có tính thăm dò.

## Trạng thái ngày 18/12/2026

V1 và V2 hoàn tất, tốt nhất ở epoch 24/25. AP validation lần lượt 59,52% và 39,99%. V1 phát hiện 93/1.324 clip sửa hình và báo nhầm 50/2.622 trên validation. Với cùng ngưỡng 0,804228 (làm tròn), V1 phát hiện 29/421 clip sửa hình và báo nhầm 10/818 trên test tạm. Chưa đủ để cảnh báo thực tế.

[Xem các bước và bằng chứng](plan.md) · [Nhật ký thực nghiệm](../../../../../../docs/rut_kinh_nghiem/README.md)
