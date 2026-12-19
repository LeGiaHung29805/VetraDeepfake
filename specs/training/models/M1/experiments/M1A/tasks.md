# M1 · Nhóm thử nghiệm M1A · Công việc và bằng chứng

[M1 · Tổng quan](../../tasks.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · [Kế hoạch](plan.md) · **Công việc**

Đối chiếu [training/003 T003–T004](../../../../003-single-channel-training/tasks.md). Mã bên dưới chỉ áp dụng cho nhóm M1A.

## US1 · Kiểm chứng V1 và V2

- [x] T001 [US1] Đối chiếu SHA-256 của hai checkpoint, báo cáo train và trạng thái OK của hai probe.
- [x] T002 [US1] Đối chiếu AP và số đếm cảnh báo của V1 với điểm từng clip trong `m1a_scores.json`.
- [x] T003 [US1] Kiểm riêng trường hợp M1A từ chối bản sao checkpoint sai hash và lưu kết quả.

## US2 · Thử đặc trưng và cách học

T004 là công việc tổng hợp đã có trong kế hoạch M1A. Thực hiện T005–T017 theo [các vòng thử nghiệm](plan.md) trước khi đóng T004. Các mã FR và SC dưới đây thuộc [đặc tả M1A](spec.md).

- [ ] T004 [US2] So sánh các phương pháp trên cùng validation, ghi chi phí và độ ổn định qua các seed. Đính kèm báo cáo và quyết định giữ hoặc thay V1.

### Vòng 0 · Dữ liệu và đối chứng · FR-01 / SC-01

- [x] T005 [US2] Kiểm hash, mã clip, nhóm nguồn, bốn ô V/A và số lượng hai lớp sau lọc. Đối chiếu điểm validation E01 với V1 đã lưu. Lập danh sách cấu hình và ngân sách GPU trước khi chạy.
- [x] T006 [US2] Tách chế độ tìm cấu hình khỏi hiệu chuẩn và test trong `training/train.py`. Kiểm bằng bộ đọc báo lỗi khi truy cập mẫu hoặc nhãn bị giữ riêng. Lưu logit từng ảnh, mã clip, cấu hình và tài nguyên mỗi lần chạy.

### Vòng 1 · Đặc trưng · FR-02 / SC-02

- [x] T007 [US2] Tạo đối chứng F1 cùng ngân sách sàng lọc. Kiểm riêng FFT, DCT và wavelet của F2, bộ lọc SRM của F5. Lưu kích thước đầu ra, thống kê chuẩn hóa trên train và kiểm thử ảnh mẫu. [Screen01–02 và BatchNorm](../../../../../../reports/m1-comparison.md) đã kiểm kỹ thuật, phần xếp hạng T010 còn mở.
- [ ] T008 [US2] Khóa phiên bản và quyền dùng bộ trích mốc mặt. Kiểm F3 với EAR, MAR và F6 với vùng miệng, mắt, mũi, viền mặt. Báo tỷ lệ thiếu mốc theo lớp và kiểm đường dự đoán RGB khi thiếu.
- [ ] T009 [US2] Tạo cache có mốc thời gian cho F4. Kiểm cặp ảnh sai thứ tự, thiếu khung, đổi mặt và ảnh tĩnh. So hiệu ảnh với optical flow trên cùng cặp, có RGB đối chứng cùng FPS.
- [ ] T010 [US2] Chạy E01–E07 và các biến thể hợp lệ theo ngân sách. Lưu chênh lệch Recall, AP, độ phủ và chi phí từng nhóm so với RGB. Ghi hai nhóm được chọn cho E08 và lý do. [Đã đo E01, E02, E03, E03-W và E04 ở seed 44](../../../../../../reports/m1-frequency-44.md). Còn E05–E07 và quyết định cho E08.

### Vòng 2–3 · Thuật toán và tổ hợp · FR-03 / SC-03

- [ ] T011 [US2] Thử A01–A05 theo từng learning rate, sau đó B01–B05 trên cấu hình đối chứng. Kiểm B02 chỉ dùng số đếm train. Ghi rõ từng tham số và ngân sách.
- [ ] T012 [US2] So P01–P03 từ cùng logit. Kiểm Top-K trên clip ngắn. Với P04, so attention và trung bình trên cùng chuỗi MIL, kiểm mặt nạ và loss theo clip.
- [ ] T013 [US2] Khóa R0–R2 rồi chạy ma trận kết hợp. So E08 với từng nhóm riêng, kiểm đối chứng cùng số tham số và ghi mọi ô bỏ qua. Truy ngược mỗi ô về mã lần chạy.

### Vòng 4 · Lựa chọn và đánh giá · FR-04–FR-05 / SC-04–SC-05

- [ ] T014 [US2] Kiểm chọn ngưỡng với điểm trùng, 52 và 53 FP trên 2.622 âm, trường hợp không có ngưỡng khả thi. Tái tạo bảng xếp hạng validation và chọn hai ứng viên.
- [ ] T015 [US2] Chạy hoặc xác minh kết quả cho từng cặp ứng viên và RGB ở seed 44, 45, 46. Ghi trung bình, độ lệch chuẩn và số lần thắng. Áp dụng quy tắc giữ V1 nếu chưa đủ bằng chứng.
- [ ] T016 [US2] Khóa cấu hình và checkpoint seed 44, học nhiệt độ, xác nhận ngưỡng quy đổi giữ nguyên số đếm. Kiểm nạp lại trên clip ngoài train, từ chối hash sai và cấu hình trích xuất không khớp.
- [ ] T017 [US2] Chấm test tạm đúng một lần cho cấu hình đã khóa. Hoàn thiện `reports/m1a-experiments.md`, ghi cả trường hợp không đạt và trạng thái test chính thức. Đánh giá chính thức theo đợt riêng sau khi khóa quy trình.

## US3 · Huấn luyện từ đầu trên các kiến trúc chung · FR-06 / SC-06

- [ ] T018 [US3] Đối chiếu [ma trận M1](../../../../m1-comparison.md). Tạo X-A, E-A, R-A cho những hàng đủ điều kiện. Kiểm khởi tạo ngẫu nhiên và so hash head với M1B cùng seed. [Đã chạy ba mạng từ đầu ở LR 0,001](../../../../../../reports/m1-architecture-44.md). Chưa đủ cặp với B.
- [ ] T019 [US3] Xác minh ảnh, cách chuẩn hóa và thứ tự mẫu giống B. Chạy sàng lọc hai LR rồi xác nhận với seed 44, 45, 46 theo ngân sách chung.
- [ ] T020 [US3] Xuất điểm validation từng clip, ghi chênh lệch với B và C trên từng hàng, khóa bản seed 44 trước khi chấm các tập giữ riêng.

- [ ] T021 [US3] [Chọn M1 cho Fusion](../../../../model-selection.md) · Đưa SmallCNN và các cấu hình đã xác nhận đầy đủ vào vòng chọn M1. Giữ riêng kết quả sàng lọc ngắn.

## Căn cứ

T001–T002 có bằng chứng trong `artifacts/vetra-result-1/{V1,V2}/M1A/` và `artifacts/m1a-measured/`. T003, T005 và T006 có [báo cáo thử nghiệm](../../../../../../reports/m1a-screen01.md) và [kiểm thử cục bộ](../../../../../../training/test_m1a_screen.py). T007 đã kiểm kích thước và thống kê BatchNorm trong `artifacts/m1-experiments/screen-checked.json`. T012 còn thiếu P04. T010 đã đối chiếu đủ 357 epoch của năm cấu hình bằng [mã kiểm](../../../../../../training/m1_frequency.py). Kết quả chi tiết ở `artifacts/ap-runs/frequency44/verified.json`, chỉ có seed 44.

[Trạng thái và tiêu chí nghiệm thu](spec.md) · [Nhật ký](../../../../../../docs/rut_kinh_nghiem/README.md)
