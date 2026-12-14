# Kế hoạch · Xác nhận dữ kiện và chốt hướng dẫn

## Đầu vào và ranh giới

Hồ sơ có căn cứ của bước 006 và policy-4.4. Đối chiếu 03 Protocol, 08 Agent, 10 AgentOps. Hai tab gửi cùng expected_version chỉ được một ghi mới; gửi lại client_event_id phải nhận kết quả nhất quán.

## Trình tự triển khai

### 1. Trong backend/ phân loại yêu cầu theo nguồn ASR/OCR/MANUAL cùng polarity; chỉ dùng dữ kiện đã xác nhận để cập nhật theo giao thức.

Kiểm tra trước khi tiếp tục: Chạy ca 02 phim AI công bố nguồn và ca 03 clip thật xin mã; kết quả nội dung và P1 độc lập.

### 2. Triển khai verify/start, answer, sessions và finalize; lưu phiên bản và sự kiện trong giao dịch.

Kiểm tra trước khi tiếp tục: Ca 01 thêm rồi gỡ thúc ép làm thay đổi revision và lý do; P1 và release_id ban đầu giữ nguyên.

### 3. Trong frontend/src/ thêm xác nhận, sửa, chưa rõ, dừng hỏi và xem lịch sử; lưu feedback theo hợp đồng.

Kiểm tra trước khi tiếp tục: Tải lại nối đúng phiên; chốt lặp không nhân đôi lượt. Khi diễn giải timeout, hướng dẫn theo luật vẫn đọc được.

## Chống ghi đè khi người dùng sửa câu trả lời

Kiểm (session_id, client_event_id) cùng digest payload trước khi áp dụng expected_version. Cùng event và cùng nội dung trả receipt cũ. Với yêu cầu mới, ghi fact, decision revision và idempotency record trong cùng giao dịch. Chốt lặp đọc lại kết quả. Chỉ dành một lượt diễn giải khi đủ điều kiện; timeout vẫn tính lượt đã thử.

Đối chiếu A04, A05, A07, A08, A15, A17, A18, UI01 trong [ma trận nghiệm thu ENG03](../../tests/README.md).

## Bàn giao

Session có version, revision, dấu vết dữ kiện và lượt diễn giải. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
