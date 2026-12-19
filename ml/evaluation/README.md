# So sánh trên tập khóa

Mốc [training/004-fusion-evaluation](../../specs/training/004-fusion-evaluation/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Report đã khóa và test có group_id.
- **Xử lý:** Chạy sáu phương án trên cùng các clip đủ kênh. Tính macro-F1, Brier, coverage từng ô nhãn và bootstrap theo nhóm.
- **Bàn giao:** paired_test.json và bảng sai số.
- **Nghiệm thu:** Khôi phục được mẫu số từng nhóm; ghi lý do khi không đủ nhóm để báo khoảng tin cậy.
