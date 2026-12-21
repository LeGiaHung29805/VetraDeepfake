# 004 · Duyệt Question Bank C

- [ ] Đồng ý với [yêu cầu](../spec.md) và ý nghĩa [dữ liệu](../data-model.md).
- [ ] Xử lý được tình huống sau. TRANSFER_3 trả UNKNOWN ở Q03 vẫn cho phép Q04. DEVICE_6 không hỏi trong hướng dẫn chung. MEDIA_2 không mở Q06. EXT_6 chọn DUB ở Q08 chỉ ghi lời công bố. Sau Q07 FILE không suy REPOST. Chọn NONE cùng AI_VOICE phải bị từ chối.
- [ ] Kiểm phản ví dụ. Chọn mã sai câu, chọn nhiều trái phép, tự mở sau PAUSE và thử lặp câu bằng diễn đạt khác.
- [ ] Duyệt [ngưỡng đo](../../metrics.md#m004) trước khi mở tập độc lập.


- [ ] Từng câu có khả năng thay đổi hành động, bước hỗ trợ hoặc giới hạn giải thích và chỉ hỏi điều người xem có thể biết.
- [ ] Không tự suy người xem là người nhận, không dùng một giao dịch để gắn cờ cho giao dịch khác.
- [ ] Không đẩy Q16, Q17, Q19 khi thẻ tương ứng không thể được chọn. Không đẩy Q15, Q18 nếu thiếu gợi ý hợp lệ.

- [ ] Dùng questions44 thay trọn ba dòng của bộ thử, tách cách đọc theo phiên bản. Kiểm im lặng khi đã đủ căn cứ, cả khi có HINT. Không gọi LLM khi hỏi.

- [ ] Đối chiếu [ca nền ENG03_44](../../acceptance44.md) và [giới hạn kiểm tĩnh](../../validation.md). Ghi người duyệt, phiên bản và ngoại lệ của module.
