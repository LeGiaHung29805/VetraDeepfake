# 003 · Duyệt Luật hành động và dừng hỏi

- [ ] Đồng ý với [yêu cầu](../spec.md) và ý nghĩa [dữ liệu](../data-model.md).
- [ ] Xử lý được tình huống sau. Giữ PAY, đổi Q04 của ENG03 từ UNKNOWN sang YES. Kỳ vọng R06 chuyển R03. Rút Q04 trở về R06. Nếu còn PRESS trực tiếp thì R02 vẫn ưu tiên. Kiểm riêng nguồn PAY khác giao dịch.
- [ ] Kiểm phản ví dụ. Tách yêu cầu chung khỏi yêu cầu cá nhân, đối chiếu các tổ hợp chồng luật và thiếu dữ liệu.
- [ ] Duyệt [ngưỡng đo](../../metrics.md#m003) trước khi mở tập độc lập.

- [ ] Chạy 10 tình huống protocol44, tách hai thao tác APP và kiểm MISMATCH. Giữ cùng hành động khi thay thẻ hoặc bật EXPLAIN.

- [ ] Đối chiếu [ca nền ENG03_44](../../acceptance44.md) và [giới hạn kiểm tĩnh](../../validation.md). Ghi người duyệt, phiên bản và ngoại lệ của module.
