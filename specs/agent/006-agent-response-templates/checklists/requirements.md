# 006 · Duyệt Câu trả lời cục bộ, LLM và mẫu dự phòng

- [ ] Đồng ý với [yêu cầu](../spec.md) và ý nghĩa [dữ liệu](../data-model.md).
- [ ] Xử lý được tình huống sau. Chạy SIM_ONE cho VERIFY + MISS rồi sửa “Bạn cho biết” thành “Vetra xác nhận người gửi giả mạo” nhưng giữ refs. Phải loại phần sinh. Ở hồ sơ MATCH riêng, kiểm K10 dùng 0 lượt và loại cả dẫn xuất khi thu hồi. Khi Q11 DONE, kiểm lời hướng dẫn không yêu cầu dừng thao tác đã hoàn tất.
- [ ] Kiểm phản ví dụ. Thay ý mà giữ trích dẫn, thêm URL, tự đổi hành động, lặp lời khuyên, xóa hồ sơ trong lúc chờ.
- [ ] Duyệt [ngưỡng đo](../../metrics.md#m006) trước khi mở tập độc lập.

- [ ] Kiểm 21 nhánh phản hồi. MATCH có trích dẫn và 0 lượt mới. VERIFY + MISS trả mẫu khi tắt EXPLAIN. Timeout hoặc sai căn cứ mất lượt. Mất quyền thì từ chối.

- [ ] Đối chiếu [ca nền ENG03_44](../../acceptance44.md) và [giới hạn kiểm tĩnh](../../validation.md). Ghi người duyệt, phiên bản và ngoại lệ của module.
