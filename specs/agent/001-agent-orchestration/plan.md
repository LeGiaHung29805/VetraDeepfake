# Kế hoạch module 001 · Điều phối Vee

Nhánh `feature/agent-single-vee` · 20/12/2026 · [Đặc tả](spec.md) · [Công việc](tasks.md)

## Summary

Tích hợp một bộ chọn câu theo luật vào phiên xác minh hiện có. Backend giữ quyền ghi. Vee nhận dữ liệu đã lọc và đề xuất cách hỗ trợ. Bản đầu chạy không cần mạng sinh văn bản. [Các quyết định](research.md) giải thích khác biệt giữa hồ sơ mẫu và ENG03.

| Bước | Phụ trách | Kết quả chuyển tiếp |
|---|---|---|
| Gate 1 | Backend 001, 005, 010 | Kết quả cuối B1 hình, B2 tiếng, B3 cả hai hoặc ABSTAIN kèm lý do. Có thể thiếu điểm nếu chưa hiệu chuẩn. |
| Xác định hành động | Backend 002 | Policy đọc sự kiện và tự khai hiệu lực, trả hành động và lý do. Không dùng điểm P1 để xếp hành vi. |
| Gate 2 | module 001 | ASK, EXPLAIN_ONLY hoặc SKIP và lý do. Đề nghị tối đa một câu. Backend kiểm lại và ghi trong giao dịch phiên. |
| Người xem xác nhận hoặc rút | Vee và backend 002, 009 | Kiểm phiên bản, tính lại hành động theo căn cứ còn hiệu lực, kiểm lại Gate 2. |
| Người xem chốt | Backend 002, 003 và module 001 | Tra lại bộ ghim, lọc thu hồi, ưu tiên mẫu. Chỉ thử diễn giải khi thỏa [hợp đồng](contracts/orchestration.md). |

## Technical Context

- Giữ [backend Python 3.11–3.13, FastAPI, SQLAlchemy, psycopg](../../../backend/pyproject.toml), PostgreSQL và giao diện React/TypeScript. Chạy thử cục bộ qua HTTPS theo [runbook](../../../backend/RUNBOOK.md). Dùng pytest, kiểm hợp đồng và trình duyệt hiện có.
- Quy mô đầu tiên là sáu tình huống, biến thể đối chứng và hai chủ hồ sơ thử. Dùng bộ câu tiếng Việt hữu hạn, kết quả xác định với cùng dữ kiện và phiên bản. Đo P95 riêng cho chọn câu và chốt, gồm mẫu số lỗi, không lấy chỉ tiêu độ trễ P1 làm chỉ tiêu hội thoại.
- Không thêm dịch vụ độc lập, cơ sở dữ liệu vector, trình duyệt tự động của Agent hay nhà cung cấp bên ngoài. Dừng bộ chọn câu khi lỗi, giữ thao tác thủ công và hướng dẫn cơ bản nếu còn quyền.

## Constitution Check

Đối chiếu trước và sau thiết kế với [năm nguyên tắc](../../../.specify/memory/constitution.md). Không đề xuất ngoại lệ. Các điều kiện dưới đây cần bằng chứng khi triển khai.

| Nguyên tắc | Kiểm soát trong thiết kế | Kiểm lại |
|---|---|---|
| Quyền dữ liệu | Mẫu có nguồn, tách chủ và mục đích, lọc trước đọc và trả | AG08–09 |
| P1 độc lập | Bộ chọn câu không nhận điểm, không ghi kết quả kỹ thuật | AG01–07 |
| Tái lập | Ghim bộ câu, từ điển, chính sách, nguồn và thứ tự sự kiện | AG10–11, AG15 |
| Hợp đồng và quyền | Giữ giao diện công khai v4.4, kiểm trường cấm và ngân sách | AG08–14 |
| Nghiệm thu từng bước | Đối chiếu [ma trận](quickstart.md) theo US, tách mô phỏng và thực đo | AG15–16 |

## Project Structure

- `backend/app/verification/` sở hữu chuyển trạng thái và bộ chọn câu dự kiến trong `gate.py`. `content_events/` chuẩn hóa lời tự do. `decision_policy/` giữ luật và lớp kiểm diễn giải. `knowledge_releases/` của 003 kiểm nguồn và thu hồi. [Mô hình dữ liệu](data-model.md) dùng lại 009.
- `frontend/src/features/verification/` hiển thị Vee theo trạng thái máy chủ, lý do, lựa chọn và thay đổi sau xác nhận. Không tính hành động bằng luật demo. Giữ đường demo cục bộ tách khỏi hồ sơ máy chủ.
- `backend/tests/`, `tests/contracts/` và `frontend/tests/` lưu ca kiểm. `reports/` chỉ nhận kết quả đã lược. Xem [luồng kiểm thử](quickstart.md).

## Trình tự và điều kiện chuyển bước

1. **Đối chiếu nền**. Kiểm lại bằng chứng dựng của [backend/002 T007](../../backend/002-verification-policy/tasks.md) trước nghiệm thu US1. Bộ thử riêng khóa nghĩa ADVANCE_FEE_REQUIRED và nguồn SYNC. Không sửa bộ cũ tại chỗ.
2. **US1, US2 và US5**. Thử chọn câu độc lập trước, sau đó nối giao dịch, Vee, khôi phục và xóa. Bản tối thiểu dừng tại đây sau hồi quy. Mọi lượt sinh bằng 0.
3. **US3**. Thử bộ dựng trước. Đối chiếu bằng chứng thủ công đã có ở [003 T007–T008](../../backend/003-knowledge-release/tasks.md). Đã có kiểm biên ở [005 T004](../../backend/005-media-evidence/tasks.md). Nguồn thật còn cần [010 T009](../../backend/010-inference-integration/tasks.md), 002 T008 và bộ trích đã duyệt. Tách điều kiện nguồn tri thức và nguồn media.
4. **US4 tùy chọn**. Chỉ mô phỏng sau khi kiểm được MISS thật sự của bộ thử. Đóng kết nối ngoài. Bật thử nghiệm trong bộ kiểm riêng, kiểm xung đột, mất quyền và khôi phục. Không mở dịch vụ thật bằng cấu hình này.
5. **Bàn giao**. So V0–V3 theo phần đã có, báo phần thiếu cho [operations/001](../../operations/001-operations-acceptance/spec.md). Nếu vi phạm bất biến, dừng phiên bản mới, tắt khả năng liên quan, giữ mẫu hợp lệ và bộ đọc bản cũ. Không đặt lại ngân sách, phát lại nội dung đã thu hồi hay đổi ghim để khắc phục.

## Hợp đồng giữa các mốc

- Khóa nghĩa và tập thử với module 002 và 007 trước. Dùng bảng 003 đối chiếu policy của backend/002. Nối 004 và 006 trên hồ sơ dựng, sau đó mới kiểm thêm 005. Tên mốc backend và Agent là hai dãy riêng.
- Bộ ghim ứng viên `vi-2` gồm từ điển, phiên bản trích, policy tương thích, điều kiện dừng, ngân hàng câu, thẻ, chỉ mục, nhãn và mẫu. Không thay thế riêng một thành phần trong phiên đang mở. Khi tắt bộ chọn vẫn giữ hướng dẫn cơ bản và quyền tự sửa.
- [Bảng M001](../metrics.md#m001) chấm theo toàn chuỗi. [Phiên 7 bước](samples/session.json) đối chiếu với [schema riêng](contracts/session.schema.json). Trong [AG01–AG16](quickstart.md), chỉ ghi nhận ca đã chạy và có bằng chứng khi tích hợp.

## US5 · Điều phối một phiên Vee

Vee là tác nhân hội thoại duy nhất. Backend sở hữu quyền, phiên và quyết định. Vee đọc ngữ cảnh đã lọc, chọn cách hỗ trợ và đề xuất tối đa một câu cho mỗi lần đánh giá. Các module cùng dùng một hồ sơ và một lịch sử hỏi.

Chốt chuyển trạng thái bằng sự kiện do máy chủ xác nhận. Cờ trình bày trên giao diện không cấp quyền hay tạo quyết định. Phụ thuộc T003, T007–T008 và module 004. Kiểm cùng AG01, AG05, AG08 và AG14 trước T022.

Đối chiếu [mã nền và giới hạn](../integration.md#m001) trước khi nối. Kiểm [ca X01, X02, X08, X09](../acceptance.md) theo SC-08 trước khi bàn giao.

## Complexity Tracking

Chỉ xem xét migration bổ sung nếu kiểm tra cho thấy thiếu quyền tối thiểu hoặc thiếu thông tin tái hiện. Phải có kiểm nâng cấp, quay lui và xóa. Không đổi cấu trúc phản hồi công khai trong đề xuất này.
