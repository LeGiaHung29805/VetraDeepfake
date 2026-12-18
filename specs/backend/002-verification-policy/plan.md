# Kế hoạch · Xác nhận dữ kiện và chốt hướng dẫn

## Đầu vào và ranh giới

Cần P1 cuối của 001 và ngân hàng câu hỏi đã ghim. Bản mẫu dùng chuỗi dựng 009. Khi nối thật cần 005 và 010. [Giao diện bằng chứng](../../frontend/002-evidence-ui/tasks.md) dùng để đối chiếu khi tích hợp. Đối chiếu 03 Protocol, 08 Agent, 10 AgentOps. Hai tab gửi cùng expected_version chỉ được một ghi mới; gửi lại client_event_id phải nhận kết quả nhất quán.

## Trình tự triển khai

### 1. Trong backend/ phân loại yêu cầu theo nguồn ASR/OCR/MANUAL cùng polarity; chỉ dùng dữ kiện đã xác nhận để cập nhật theo giao thức.

Kiểm tra trước khi tiếp tục: Chạy ca 02 phim AI công bố nguồn và ca 03 clip thật xin mã; kết quả nội dung và P1 độc lập.

### 2. Triển khai verify/start, answer, sessions và finalize; lưu phiên bản và sự kiện trong giao dịch.

Kiểm tra trước khi tiếp tục: Ca 01 thêm rồi gỡ thúc ép làm thay đổi revision và lý do; P1 và release_id ban đầu giữ nguyên.

### 3. Trong frontend/src/ thêm xác nhận, sửa, chưa rõ, dừng hỏi và xem lịch sử; lưu feedback theo hợp đồng.

Kiểm tra trước khi tiếp tục: Tải lại nối đúng phiên; chốt lặp không nhân đôi lượt. Diễn giải mẫu có 0 cuộc gọi ngoài.

## Chống ghi đè khi người dùng sửa câu trả lời

Kiểm (session_id, client_event_id) cùng digest payload trước khi áp dụng expected_version. Cùng event và cùng nội dung trả receipt cũ. Với yêu cầu mới, ghi fact, decision revision và idempotency record trong cùng giao dịch. Chốt lặp đọc lại kết quả. Chỉ khi mở mốc diễn giải sau này mới dành một lượt nếu đủ điều kiện. Timeout vẫn tính lượt đã thử.

Đối chiếu A04, A05, A07, A08, A17, A18, UI01 trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Bàn giao

Session có version, revision, dấu vết dữ kiện và lượt diễn giải. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.

## Tích hợp US2 với nền lưu trữ

- [Lượt và cách khôi phục](../009-backend-foundation/contracts/context.md) là hợp đồng lưu trữ. Trong giai đoạn này chỉ kiểm dữ liệu có cấu trúc và đề xuất dựng. Chưa làm agent, chọn câu tự động hoặc diễn giải mạng. Ca timeout của OneCall ở kế hoạch cũ thuộc kiểm tích hợp tương lai.
- policy-4.4 ưu tiên PAUSE nếu AUTH, hoặc PAY kèm PRESS hay MISMATCH, hoặc APP/FIRST kèm PRESS. Nếu chưa PAUSE, chọn VERIFY khi có PAY, FIRST, APP, PRESS, MISMATCH, nguồn đáng ngờ hoặc xung đột. Khi không có nội dung dùng được chọn INSUFFICIENT, còn lại NO_MATCH. Không gọi kết quả nào là bảo đảm an toàn.
- Chỉ xét DIRECT đủ căn cứ hoặc YES đã xác nhận. NEGATED, QUOTED, UNCERTAIN và UNKNOWN không làm bằng chứng dương. Khi tự khai trái quan sát, giữ cả xuất xứ và cờ xung đột. Không hạ PAUSE của AUTH trực tiếp. DUBBED chỉ bổ sung giới hạn, SYNC phải có phép đo. Phản hồi SEGMENT phải có evidence_id cùng hồ sơ.

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Nghiệm thu độc lập tại `backend/tests/test_verification_history.py` với A04–05, A07–08, A17–18, DB03–05, CT02–04, CT06–07. Ghi riêng phần chưa thể chạy.

## US3 · Hai phần nghiệm thu độc lập

- Áp dụng [quy tắc AUTH](../009-backend-foundation/contracts/context.md) trước cấp câu đầu tiên và mỗi lần xét cấp câu tiếp. Tách phát cảnh báo sớm khỏi mở phiên. Không buộc người dùng chọn MANUAL_ONLY. Nếu phát hiện muộn, đóng câu đang chờ, giữ số câu đã phát. Giữ quyền sửa thủ công và bản ghi P1. Kiểm thêm ca PAY + PRESS vẫn theo chính sách thông thường.
- Dùng [timeline chuẩn 005](../005-media-evidence/plan.md) cho dữ liệu dựng. Khi có bộ trích thật, chỉ nhận quan sát cùng R và bản ghim, đánh dấu giới hạn khi không đo được. Không đọc tên kịch bản để chọn luật cho đường thật. A15 về timeout OneCall để mốc diễn giải riêng.
