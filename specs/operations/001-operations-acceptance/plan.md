# Kế hoạch · Diễn tập vận hành và nghiệm thu thí điểm

## Đầu vào và ranh giới

Tích hợp người dùng và quản trị qua bước backend/003, bộ model và release đã ghim. Đối chiếu 02 PID, 09 MLOps, 10 AgentOps, 11 Testing. Khi mất telemetry đánh dấu partial và as_of; khi KB/LLM lỗi vẫn trả kết quả theo luật.

## Trình tự triển khai

### 1. Trong backend/ triển khai monitoring/overview, traces và models/promote; ghi model, calibration, policy, release cùng điểm chuyển trạng thái.

Kiểm tra trước khi tiếp tục: Replay cùng snapshot cho cùng quyết định. Trace không ghi nguyên clip, transcript hoặc dữ kiện riêng tư.

### 2. Tính độ trễ, coverage theo kênh, attempts, explain_calls, lỗi và trùng; ghi mẫu số, cửa sổ quan sát và thiết bị.

Kiểm tra trước khi tiếp tục: Mô phỏng timeout, worker chết, retry và đổi model lỗi. Đối chiếu số liệu với sự kiện và diễn tập rollback.

### 3. Trong tests/ chạy contract test cho toàn bộ 26 thao tác, luồng 01/02/03/10/14, thiếu kênh, xóa dữ liệu và quyền quản trị.

Kiểm tra trước khi tiếp tục: Ghi expected/actual, phiên bản, dữ liệu, bằng chứng và trạng thái từng ca vào reports/acceptance.md.

### 4. Đối chiếu G2/G5 với tài liệu 06/11, tách đo thực nghiệm trên dữ liệu độc lập khỏi demo tổng hợp.

Kiểm tra trước khi tiếp tục: Biên bản ghi đạt/chưa đạt theo tiêu chí gốc, giới hạn GPU/Kaggle và quyết định thí điểm của người phụ trách.

## Ký biên bản theo từng loại bằng chứng

Mỗi dòng ghi test_id, build, fixture_hash, môi trường, vai, thời gian, observed, expected, status, evidence_ref, severity và người phụ trách. Phân biệt TESTED_UI, TESTED_SYNTHETIC và NOT_RUN_REAL. Dừng phát hành nếu sai quyền, lộ dữ liệu, ghi đè P1, dùng lại thẻ đã rút hoặc vượt ngân sách diễn giải.

Đối chiếu A20–A23, UI07 và toàn bộ ca hồi quy trong [ma trận nghiệm thu ENG03](../../../tests/README.md).

## Bàn giao

Biên bản nghiệm thu, báo cáo hồi quy và quy trình rollback. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.

## Bổ sung D10

[CI-01 đến CI-06](vee-ci.md) · Khóa phạm vi và kiểm được môi trường thử trước khi dùng runner. Chạy từng nhóm với ca đúng và ca cố ý sai. Sau khi có biên bản đầy đủ mới ghép bằng chứng từ máy đo. Giữ nguyên thứ tự T001–T004 cho nghiệm thu vận hành tổng thể. Dùng G2–G4 đối chiếu phiên, lượt thực và trace. Tiêm lỗi quan sát để kiểm quyết định vẫn giữ nguyên khi 008 không ghi được. [D10 đã duyệt](../../agent/review-rag-llm-ci.md). Dùng [bản kê cố định](../../../scripts/ci_cases.json) để đối chiếu từng lần chạy. Nghiệm thu hiệu năng dựa trên biên bản máy đo riêng.
