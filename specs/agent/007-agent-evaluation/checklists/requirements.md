# 007 · Duyệt Đánh giá độc lập và điều kiện phát hành

- [ ] Đồng ý với [yêu cầu](../spec.md) và ý nghĩa [dữ liệu](../data-model.md).
- [ ] Xử lý được tình huống sau. Kiểm một cặp V2 và V3 cùng đầu vào. Chỉ thay cờ bật EXPLAIN với cùng quyền và dữ kiện. Hành động và P1 phải bất biến. Chạy thêm hai tab, thẻ bị rút, câu trả lời đến sau xóa, Q08 chọn sai và lỗi dịch vụ. Ghi cả ca không đủ điều kiện vào mẫu số phù hợp.
- [ ] Kiểm phản ví dụ. Cặp khác quyền, ca không có mẫu số, trùng nhóm và chênh lệch kết quả giữa hai người chấm.
- [ ] Duyệt [ngưỡng đo](../../metrics.md#m007) trước khi mở tập độc lập.

- [ ] So V0–V3 theo tài liệu 10. Chạy kb_replay và đo trên cùng nhóm, công bố số hồ sơ 0 lượt, 1 lượt và số vi phạm. Tách các phép thử EE1 sau phần nền.

- [ ] Đối chiếu [ca nền ENG03_44](../../acceptance44.md) và [giới hạn kiểm tĩnh](../../validation.md). Ghi người duyệt, phiên bản và ngoại lệ của module.

## R8 · Xác nhận trước khi mở thử nghiệm

- [ ] Rà 20 họ với QA và người dùng tiếng Việt, tách lỗi nhận dạng khỏi lỗi hành động.
- [ ] Khóa kế hoạch đo, lấy quyền, chia tập theo cụm, chấm hai vòng độc lập và phân xử trước khi chạy.
- [ ] Đo M003-05 đến M003-08, M007-05 đến M007-08 và kiểm tra ngưỡng chặn theo nhóm cùng các chỉ số M005.

[Phiếu duyệt bốn phần](../../review-r8.md)
