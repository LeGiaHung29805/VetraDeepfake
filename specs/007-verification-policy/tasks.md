# Công việc · Xác nhận dữ kiện và chốt hướng dẫn

Thực hiện theo thứ tự từ trên xuống. Mỗi task ánh xạ tới một yêu cầu của [spec](spec.md). Chỉ đánh dấu hoàn tất khi đã có bằng chứng của bước này.

- [ ] T001 [US1] **FR-01.** Trong backend/ phân loại yêu cầu theo nguồn ASR/OCR/MANUAL cùng polarity; chỉ dùng dữ kiện đã xác nhận để cập nhật theo giao thức.
  - Bằng chứng cần đối chiếu: Chạy ca 02 phim AI công bố nguồn và ca 03 clip thật xin mã; kết quả nội dung và P1 độc lập.
- [ ] T002 [US1] **FR-02.** Triển khai verify/start, answer, sessions và finalize; lưu phiên bản và sự kiện trong giao dịch.
  - Bằng chứng cần đối chiếu: Ca 01 thêm rồi gỡ thúc ép làm thay đổi revision và lý do; P1 và release_id ban đầu giữ nguyên.
- [ ] T003 [US1] **FR-03.** Trong frontend/src/ thêm xác nhận, sửa, chưa rõ, dừng hỏi và xem lịch sử; lưu feedback theo hợp đồng.
  - Bằng chứng cần đối chiếu: Tải lại nối đúng phiên; chốt lặp không nhân đôi lượt. Khi diễn giải timeout, hướng dẫn theo luật vẫn đọc được.

**Bàn giao:** Session có version, revision, dấu vết dữ kiện và lượt diễn giải.
