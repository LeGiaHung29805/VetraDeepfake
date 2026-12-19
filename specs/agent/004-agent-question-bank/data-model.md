# Agent 004 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m004)

[questions · 8 dòng](samples/questions.json) · [Schema](contracts/questions.schema.json)

## Cách đọc ngân hàng

`id` nhận diện câu. `intent` mới là khóa chống hỏi trùng. `prompt` dùng mặc định. `alternate` là cách viết khác để kiểm hiểu và tiếp cận. Ghim biến thể trước phiên. `reason` giải thích lý do hỏi. Chọn Có, Không, Chưa rõ qua `answers`. SKIP bỏ câu, giá trị null, không tạo fact. Stop áp toàn phiên theo [001](../001-agent-orchestration/contracts/orchestration.md).

| Ưu tiên | Điều kiện tối thiểu | Giá trị cần làm rõ |
|---|---|---|
| Q01 | AUTH_UNCLEAR | AUTH, cấm yêu cầu nhập giá trị |
| Q02 | RECOVER | FIRST theo nghĩa phí trước |
| Q03 | PAY, APP hoặc FIRST | PRESS |
| Q04 | PAY và RECIPIENT_PRESENT | MISMATCH, không hỏi tên |
| Q05 | ORIGIN_UNCLEAR | UNVERIFIED_ORIGIN |
| Q06 | SYNC hoặc DUB_CONTEXT | DUBBED |
| Q07 | SOURCE_CHECK và DUBBED=YES | REPOST |
| Q08 | SOURCE_CHECK và REPOST=YES | DISCLOSE |

Cờ nội bộ do backend lập từ căn cứ đủ quyền. AUTH_UNCLEAR cần lời liên quan mã đăng nhập còn mơ hồ. RECIPIENT_PRESENT chỉ biết có bên nhận cụ thể. ORIGIN_UNCLEAR cần một nguồn liên hệ cần đối chiếu. DUB_CONTEXT cần dấu hiệu bản dịch từ nguồn được duyệt, không suy từ giọng nói. SOURCE_CHECK cần lý do kiểm đường đăng lại độc lập. Không bật mọi cờ khi thiếu dữ liệu.

## Thuật toán chọn

1. Áp Gate 2 của 001 trước. Không chọn khi PAUSE, đã dừng, hết lượt, đang chờ xác nhận hoặc chốt. Giữ câu đang mở còn hợp lệ kể cả khi chính câu đó là câu thứ ba. Tắt trợ lý vẫn giữ cảnh báo cơ bản.
2. Cần ít nhất một mã trong `any`, toàn bộ `all` và nếu có `parent_yes` thì cha phải là YES đã xác nhận còn hiệu lực. Giữ cạnh phụ thuộc đến phiên bản cha. Không suy điều kiện cha chỉ bằng câu trích. Từ chối chu trình, cha không tồn tại hoặc mã ngoài ngân hàng.
3. Loại câu mất quyền, sai bản, đã phát, đã rút, có câu trả lời kể cả UNKNOWN, DIRECT đủ căn cứ hoặc phủ định rõ cùng phạm vi. Khi mâu thuẫn, cho xem nguồn và tự sửa. Không dùng HINT vượt các bộ lọc.
4. Chọn `rank` nhỏ nhất, ưu tiên HINT hợp lệ nếu đồng hạng, sau đó ID tăng dần. Bản mẫu có thứ tự riêng nên HINT không đảo thứ tự. Không có ứng viên thì EXPLAIN_ONLY. Đếm duy nhất khi phát thành công, khóa đồng thời theo phiên. Với 8 ý hiện tại, tối đa ba câu **toàn phiên**.
5. Sau trả lời, đóng câu, tính lại hành động rồi mới xét câu kế. Rút cha đóng hậu duệ phụ thuộc, giữ dữ kiện độc lập và lịch sử đã hỏi. Nếu vừa rút hoặc mở sửa thì chưa tự cấp câu mới. Đổi nhãn hiển thị, mã câu hoặc thiết bị không làm mới ngân sách.

Ngân hàng dùng 8 ý trong 11 mã hội thoại. PAY, APP, RECOVER có thể đến từ quan sát hoặc bổ sung có xác nhận. Không buộc hỏi đủ mọi mã. Đối chiếu giới hạn phát hành của backend/003 khi lập bản thật.

## Đối chiếu trường

Áp [quy ước chung](../README.md#du-lieu). Tên trước dấu chấm chỉ tập mẫu, sau dấu chấm là trường mỗi dòng. Kiểu, giá trị được phép, giới hạn và điều kiện bắt buộc nằm trong schema tương ứng.

- `questions.id`, `questions.rank`, `questions.intent`, `questions.any`, `questions.all`, `questions.parent_yes`, `questions.prompt`, `questions.alternate`, `questions.reason`, `questions.answers`, `questions.answers.YES`, `questions.answers.NO`, `questions.answers.UNKNOWN`, `questions.answers.SKIP`, `questions.sources`.
