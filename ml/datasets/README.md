# Lập inventory và chia nhóm

Mốc [training/001-data-protocol](../../specs/training/001-data-protocol/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Clip có quyền, source_id, person_ids và hai nhãn y_v/y_a.
- **Xử lý:** Kiểm tên cột, ID duy nhất, nhãn và đường dẫn. Nối nhóm bắc cầu theo người hoặc nguồn trước khi gọi split.py với seed 44.
- **Bàn giao:** manifest.csv, hash và thống kê theo split.
- **Nghiệm thu:** Giao người và nguồn giữa bốn tập rỗng; biến thể của một clip ở cùng split.
