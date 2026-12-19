# Kế hoạch · Lập inventory và khóa tập dữ liệu

## Đầu vào và ranh giới

Môi trường bước workspace/001 và dữ liệu có quyền sử dụng. Đối chiếu 06 Data and ML, training/split.py. Nguồn có hai người nối bắc cầu phải cùng nhóm; nhãn chưa rõ phải loại khỏi tập có giám sát.

## Trình tự triển khai

### 1. Lập data/private/inventory.csv theo training/inventory.example.csv; ghi quyền và giới hạn lưu riêng theo source_id.

Kiểm tra trước khi tiếp tục: Đối chiếu từng clip_id với nguồn, người liên quan, y_v và y_a. Ghi lý do loại từng clip thiếu quyền hoặc nhãn.

### 2. Dùng training/split.py khi chia mới hoặc training/lavdf_dev.py khi giữ split công bố LAV-DF Balanced v1, với seed 44 để tạo train/validation/calibration/test; sinh biến thể sau khi chia.

Kiểm tra trước khi tiếp tục: Giao tập person_id, group_id và source_id giữa mọi cặp split đều rỗng; file trùng byte được phát hiện.

### 3. Khóa manifest và lập bảng hỗ trợ bốn nhóm V0A0, V1A0, V0A1, V1A1 trong reports/data-split.md.

Kiểm tra trước khi tiếp tục: Đếm lại từ manifest cho đúng tổng clip và số nhóm từng split; lưu hash và liệt kê nhóm thiếu lớp trước khi fit.

## Kiểm toán manifest trước khi trích xuất

Từ gốc repo, tạo inventory cạnh các đường dẫn media, cài NumPy vào venv rồi chạy `python training/split.py --inventory data/private/inventory.csv --out data/private/manifest.csv --seed 44`. Giữ bảng quyền theo source_id trong tệp riêng vì parser kiểm tra chính xác tên và thứ tự cột. Lưu SHA-256 bằng Get-FileHash và ghi số nhóm độc lập của từng split.

Đối chiếu A24, DL01 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Bàn giao

Manifest có hash, seed, số người/nguồn/nhãn theo split. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
