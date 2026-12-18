# M2 · Nhóm thử nghiệm M2A-VI · Kế hoạch huấn luyện và đánh giá

[M2 · Tổng quan](../../plan.md) · [Mục lục training](../../../../README.md) · [Đặc tả](spec.md) · **Kế hoạch** · [Công việc](tasks.md)

**Nhánh Git** `003-sea-spoof-vi` · [Quy trình training/003](../../../../003-single-channel-training/plan.md)

**Điểm xuất phát** · Chờ quyền và bộ đọc audio rời. [Điều kiện dữ liệu](../../../../../../data/DATASETS.md)

## Trình tự

1. Kiểm trạng thái yêu cầu hiện có theo [sổ dữ liệu](../../../../../../data/DATASETS.md). Xác nhận quyền lưu và môi trường chạy trước khi tải dữ liệu.
2. Viết bộ đọc audio rời cho train và suy luận. Kiểm tần số mẫu, số kênh, nhãn và dữ liệu thiếu. Chia theo người và nguồn, giữ test riêng và ghi hash manifest.
3. Khóa M2A gốc. Ghi cách khởi tạo, tỷ lệ nguồn dữ liệu và seed của run tiếng Việt. Áp dụng [quy tắc dừng sớm](../../../../early-stopping.md) trên validation tiếng Việt riêng rồi nạp checkpoint tốt nhất, hiệu chuẩn và lưu bộ trọng số riêng.
4. Trên nhánh đánh giá `004-radar-vi`, kiểm trùng nguồn trước khi chấm cả hai bản trên cùng phần hợp lệ của 13.438 câu eval. Báo số bị loại, AP, EER và Recall tại ngưỡng đã khóa.

## Bằng chứng đối chiếu

Kế hoạch trong [sổ dữ liệu](../../../../../../data/DATASETS.md) và [bàn giao](../../../../../../docs/next_turn/README.md). Chưa có kết quả train.

[Kiểm tra công việc của M2A-VI](tasks.md) · [Tiêu chí đo](../../../../../../docs/next_turn/metrics.md)
