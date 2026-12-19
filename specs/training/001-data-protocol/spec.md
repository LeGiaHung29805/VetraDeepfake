# training/001 · Lập inventory và khóa tập dữ liệu

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 06 Data and ML, training/split.py.

## User story US1 · Ưu tiên P1

Người quản lý dữ liệu có thể truy từ mỗi clip tới nguồn, quyền sử dụng và nhóm chia để phát hiện rò rỉ trước khi train.

## Điều kiện bắt đầu

Môi trường bước workspace/001 và dữ liệu có quyền sử dụng. Bàn giao trước bước này: [Khởi động workspace và đọc hồ sơ mẫu](../../workspace/001-developer-workbench/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Lập data/private/inventory.csv theo training/inventory.example.csv; ghi quyền và giới hạn lưu riêng theo source_id. | SC-01 · Đối chiếu từng clip_id với nguồn, người liên quan, y_v và y_a. Ghi lý do loại từng clip thiếu quyền hoặc nhãn. |
| FR-02 | Dùng training/split.py khi chia mới hoặc training/lavdf_dev.py khi giữ split công bố LAV-DF Balanced v1, với seed 44 để tạo train/validation/calibration/test; sinh biến thể sau khi chia. | SC-02 · Giao tập person_id, group_id và source_id giữa mọi cặp split đều rỗng; file trùng byte được phát hiện. |
| FR-03 | Khóa manifest và lập bảng hỗ trợ bốn nhóm V0A0, V1A0, V0A1, V1A1 trong reports/data-split.md. | SC-03 · Đếm lại từ manifest cho đúng tổng clip và số nhóm từng split; lưu hash và liệt kê nhóm thiếu lớp trước khi fit. |

## Trường hợp biên

Nguồn có hai người nối bắc cầu phải cùng nhóm; nhãn chưa rõ phải loại khỏi tập có giám sát.

## Đầu ra để chuyển bước

### Module thực hiện

- [ml/datasets](../../../ml/datasets/README.md) — Lập inventory và chia nhóm.

### Điều kiện bàn giao

Manifest có hash, seed, số người/nguồn/nhãn theo split. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
