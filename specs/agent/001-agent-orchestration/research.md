# Căn cứ và những điểm cần thống nhất

[Đặc tả](spec.md) · [Bản thiết kế ENG03 v4.4](../../../docs/README.md) · Đối chiếu ngày 20/12/2026. Các lựa chọn dưới đây là đề xuất để duyệt.

## Phạm vi theo tài liệu gốc

| Căn cứ | Quyết định và lý do | Phương án đã cân nhắc |
|---|---|---|
| [01 PRD](../../../docs/design/ENG03_01_PRD_v4.4.docx) FR-06, 07, 16, 18 và K05 · [02 PID](../../../docs/design/ENG03_02_PID_v4.4.docx) phần cắt giảm | Giữ chat theo luật và dẫn chứng. Có thể nghiệm thu riêng phần này khi dịch vụ sinh tắt. | Chat mở làm khó kiểm căn cứ và vượt phạm vi thí nghiệm. |
| [03 Protocol](../../../docs/design/ENG03_03_Core_Features_and_Protocol_v4.4.docx) CTX_R01–07 · [08 Agent](../../../docs/design/ENG03_08_Agent_and_Orchestrator_v4.4.docx) hai cổng, ba tầng và OneCall | Chọn câu từ mã còn thiếu sau khi policy quyết định. Ghim thứ tự và kiểm lại sau mỗi thay đổi. | Phát chuỗi cố định theo mã video có thể hỏi thừa khi đã đủ căn cứ. Xếp hạng học từ dữ liệu để sau khóa luận. |
| [12 Knowledge](../../../docs/design/ENG03_12_Knowledge_Update_v4.4.docx) K02 và K05 · [003](../../backend/003-knowledge-release/spec.md) | Dùng bộ thủ công có nguồn và phản ví dụ. Bản ghim giữ tính tái lập, thu hồi có ưu tiên cao hơn. | Dùng bản mới nhất cho mọi hồ sơ làm đổi nghĩa lịch sử. Tra trên chat cũ vượt quyền. |
| [10 AgentOps](../../../docs/design/ENG03_10_AgentOps_and_Evaluation_v4.4.docx) V0–V3 · [11 Testing](../../../docs/design/ENG03_11_Testing_and_Acceptance_v4.4.docx) A04–A18, UI01–04 | Giữ nguyên clip và thứ tự cung cấp dữ kiện, đo ưu nhược riêng của hội thoại, tri thức và diễn giải. | Số lượt chat không cho biết người xem chọn đúng hành động hay không. |

## Chênh lệch giữa bản mẫu và mục tiêu

1. [Luật hiện có](../../../backend/app/decision_policy/rules.py) quyết định hành động. [Backend/002 T007](../../backend/002-verification-policy/tasks.md) đã kiểm trên mẫu ở [biên bản 64 ca](../../../reports/acceptance.md). AUTH quan sát trực tiếp ngay đầu có 0 câu. Nếu đến muộn thì giữ số đã phát và đóng câu. Quy tắc mới đề nghị dừng ở mọi PAUSE. [Kiểm thử A07 hiện tại](../../../backend/tests/test_verification_history.py) vẫn kỳ vọng câu thứ hai sau xác nhận PRESS với PAY. Giữ kiểm thử lịch sử theo bộ cũ, thêm ca theo bộ mới dừng tại một câu. Chưa có kết quả chạy mới.
2. [Bộ nhận dạng](../../../backend/app/content_events/rules.py) và [giao diện](../../../frontend/src/features/verification/Verification.tsx) hiểu FIRST là giao dịch lần đầu. ENG03 phần 03 và 12 dùng FIRST cho trả trước. Chọn mã mới ADVANCE_FEE_REQUIRED cho ý trả phí trước. Giữ nhãn cũ với bộ cũ, ghim **đồng bộ** từ điển, câu, nghĩa mã, policy tương thích và cách hiển thị mới. Cấm tự chuyển đổi lịch sử. Bản Vee chỉ chọn câu trả trước trên bộ mới. Câu “người nhận mới” là phản ví dụ bắt buộc.
3. [Nguồn dựng](../../../backend/app/content_events/fixtures.py) ca 14 đã có “Đặt phí để khôi phục tài khoản”, dễ sinh PAY. Dùng riêng cặp RECOVER và cụm “đặt phí giữ lượt” để kiểm R1/R2. Biệt danh trong bộ thủ công chỉ tạo HINT khi đủ điều kiện. Đo riêng gợi ý, xác nhận ADVANCE_FEE_REQUIRED và MATCH K05, kể cả khi hành động không đổi. Xem [module 005](../005-agent-knowledge-base/data-model.md) và [nguồn](../sources.md). Ca 10 chỉ có “Đoạn phỏng vấn”, cần mẫu SYNC được đánh dấu dựng và đối chứng thiếu phép đo. Mốc 0–1 giây của 002 chưa đủ để nghiệm thu tua đoạn thật theo [005](../../backend/005-media-evidence/plan.md).
4. [Giao diện Vee](../../frontend/001-frontend-experience/context-chat.md) mô tả ba câu mỗi lượt và chốt mới mở kết quả. Áp giới hạn ba câu toàn phiên theo [009](../../backend/009-backend-foundation/contracts/context.md). Cảnh báo PAUSE tách khỏi thao tác mở báo cáo. Theo hợp đồng triển khai, skip bỏ một câu, stop dừng chủ động.
5. [Frontend](../../../frontend/src/features/verification/Verification.tsx) gửi `include_explanation=true` để lấy mẫu. Giữ nghĩa này. Bản thử V3 dùng cờ cho phép riêng trong bộ thử, không suy quyền từ cờ hiện tại. [Migration m04](../../../backend/migrations/versions/m04_release_review.py) đã có khóa ngân sách. Kiểm quyền ghi, trạng thái và xóa trước khi dùng. Không tạo sổ thứ hai.

Mọi điểm khác biệt trên là đầu vào lập kế hoạch. Bản đặc tả không sửa mã, mẫu, hợp đồng chuẩn hoặc lịch sử.

## Quyết định sau phản biện · 0.2

Chốt chuyển trạng thái bằng sự kiện do máy chủ xác nhận. Cờ trình bày trên giao diện không cấp quyền hay tạo quyết định. [Đối chiếu hiện trạng](../integration.md#m001). [Phạm vi tiếp thu](../decisions.md).
