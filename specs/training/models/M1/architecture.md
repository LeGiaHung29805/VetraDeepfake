# M1 · Chọn kiến trúc trước khi mở rộng đặc trưng

[Kế hoạch](plan.md) · [Công việc](tasks.md) · [Dừng sớm](../../early-stopping.md) · [So trọng số](../../m1-comparison.md)

**Đã đo ngày 18/12/2026** · [Bốn cấu hình RGB và SHAP của ba lượt mới](../../../../reports/m1-architecture-44.md). SmallCNN dẫn đầu seed 44 ở LR 0,001. Còn vòng kiểm LR và nguồn trọng số.

## Vòng 1 · RGB và khởi tạo ngẫu nhiên

Khóa trước khi chạy ngày 18/12/2026. Mỗi mạng học toàn bộ tham số trên cache LAV-DF 2 FPS v1, 7.397 clip train và 3.946 clip validation có hình, nhãn `y_v`. Dùng cùng lịch mẫu seed 44, một khung mỗi clip train mỗi epoch. Khi chấm, lấy trung bình logit trên toàn bộ khung hợp lệ. Giữ nguyên calibration và test.

| Mã | Kiến trúc | Từ cùng ảnh RGB 256 × 256 | Điểm sửa hình |
|---|---|---|---|
| E01 | SmallCNN | RGB 128 theo đối chứng đã chạy | Một logit |
| E-A | EfficientNet-B0 | 224, chuẩn hóa ImageNet | Một logit |
| R-A | ResNet18 | 224, chuẩn hóa ImageNet | Một logit |
| X-A | Xception original | 256, chia 127,5 rồi trừ 1 | Logit lớp 1 trừ lớp 0 |

Đây là so sánh các cấu hình RGB thực tế. Kích thước, chuẩn hóa và head khác nhau có thể cùng ảnh hưởng kết quả. X-A dùng định nghĩa mạng đã ghim trong [assets.py](../../../../training/assets.py), không nạp checkpoint phát hiện Deepfake. Dùng BCE trên hiệu logit, tương đương cross-entropy hai lớp.

AdamW, LR ban đầu 0,001, weight decay 0,01, BCE, batch 2 tích lũy 4, không tăng cường dữ liệu. Giữ AP cao nhất, giảm LR và dừng độc lập theo giao thức chung 15–100 epoch, patience 10, delta 0,001. Dùng lại E01 vì cùng dữ liệu và lịch học, kiểm nguồn riêng của phiên cũ. Ghi lượt gián đoạn và tiếp tục từ trạng thái đã kiểm. Chỉ xếp các lượt đủ bằng chứng với ngưỡng khả thi. Xếp theo Recall tại FPR ≤ 2% rồi AP, độ trễ. Giới hạn 52 báo nhầm. Một LR và một seed chỉ cho kết quả sơ bộ.

## SHAP sau khi nạp checkpoint

Đo trên 16 clip validation cố định, 8 mỗi lớp, lấy theo thứ tự băm mã clip với seed 44, mỗi nhóm nguồn tối đa một clip. Dùng cùng mẫu giữa các mạng mới. Che bốn góc phần tư của khung RGB bằng nền xám 128, giữ cùng mặt nạ suốt clip. Tính chính xác giá trị Shapley từ cả 16 tổ hợp vùng. Đầu ra là logit trung bình của clip. Tổng bốn đóng góp cộng điểm nền phải bằng điểm ảnh đầy đủ. Đối chiếu điểm đầy đủ với logit đã lưu. Chỉ công bố số tổng hợp. Tham khảo [phương pháp liệt kê chính xác của SHAP](https://shap.readthedocs.io/en/latest/generated/shap.ExactExplainer.html). Dự án tự tính tổng có trọng số trên các tập con, kiểm chéo bằng 24 hoán vị.

Dấu dương đẩy điểm về lớp sửa hình so với nền. Trị tuyệt đối lớn cho biết mô hình nhạy với vùng đó dưới cách che đã chọn. Các vùng không đồng nhất với mắt, miệng hay nhóm tần số. Nền xám có thể tạo ảnh lạ. Không dùng SHAP để chọn epoch, xếp hạng hoặc loại FFT, DCT, Haar. Mạng chỉ nhận RGB chưa quan sát các nhánh này.

## Các vòng sau

1. Kiểm độ nhạy LR và nguồn trọng số trên RGB theo ma trận A/B/C. Không loại kiến trúc chỉ vì thiếu checkpoint ngoài. Giữ riêng lượt chưa đủ cặp.
2. Đưa tối đa ba kiến trúc dẫn đầu sang so từng nhánh bổ sung với RGB của chính mạng đó, giữ cố định cách học. Ưu tiên F2 và F5 trước khi mở rộng F3, F6, F4. Đo Δ Recall, Δ AP, chi phí, độ phủ và khoảng bootstrap theo nhóm. Xác nhận đóng góp bằng bỏ từng nhánh, kiểm ảnh hưởng của số tham số.
3. Thử optimizer, loss, cách gộp và các tổ hợp trên ứng viên dẫn đầu. Xác nhận ứng viên cuối và đối chứng với seed 44, 45, 46 theo [tiêu chí chung](../../model-selection.md) trước khi chọn một M1 cho Fusion.
