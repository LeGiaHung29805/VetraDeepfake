# 005 · Duyệt Tri thức, thu thập và phát hành

- [ ] Đồng ý với [yêu cầu](../spec.md) và ý nghĩa [dữ liệu](../data-model.md).
- [ ] Xử lý được tình huống sau. Tra RECOVER + FIRST ở TEST_R3, R4 và R5. Chỉ R4 cho K05. Thu hồi K05 sau khi đã hiển thị phải xóa câu diễn giải liên quan kể cả lịch sử. Rút phản hồi không làm mất quan sát độc lập. Tài liệu chứa lệnh thay đổi điểm phải vào khu cách ly.
- [ ] Kiểm phản ví dụ. Nguồn mới, trùng, đổi, từ chối, gián đoạn, thu hồi, nội dung có chỉ thị và phản hồi rút đồng ý.
- [ ] Duyệt [ngưỡng đo](../../metrics.md#m005) trước khi mở tập độc lập.

- [ ] Kiểm bản nhập thủ công, đồng ý chia sẻ chủ đề, nguồn độc lập và thu hồi trên bản ghim. Mô phỏng K21 trước và sau phát hành. Để tự động hóa thu thập sau thí điểm.

- [ ] Đối chiếu [ca nền ENG03_44](../../acceptance44.md) và [giới hạn kiểm tĩnh](../../validation.md). Ghi người duyệt, phiên bản và ngoại lệ của module.

## R8 · Xác nhận trước khi mở thử nghiệm

- [ ] Đối chiếu từng khẳng định, họ nguồn, phiên bản và quyền. Chặn xuất bản khi còn một bước chưa ký.
- [ ] Đối chiếu 162 điều kiện và 20 cặp trên môi trường thử. Kiểm cache và thu hồi chéo phiên bản.
- [ ] Thử rút đồng ý, xóa dữ liệu dẫn xuất, đóng hàng chờ dưới ngưỡng và đo M005-06 đến M005-13.

[Phiếu duyệt bốn phần](../../review-r8.md)
