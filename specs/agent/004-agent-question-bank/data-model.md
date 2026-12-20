# Vee · Module 004 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m004)

[questions · 8 dòng](samples/questions.json) · [Schema](contracts/questions.schema.json)

[Bổ sung 0.2 · issuances · 5 dòng](samples/issuances.json) · [Schema](contracts/issuances.schema.json)

## Cách đọc ngân hàng

`id` nhận diện câu. `intent` mới là khóa chống hỏi trùng. `prompt` dùng mặc định. `alternate` là cách viết khác để kiểm hiểu và tiếp cận. Ghim biến thể trước phiên. `reason` giải thích lý do hỏi. Chọn Có, Không, Chưa rõ qua `answers`. SKIP bỏ câu, giá trị null, không tạo fact. Stop áp toàn phiên theo [001](../001-agent-orchestration/contracts/orchestration.md).

| Ưu tiên | Điều kiện tối thiểu | Giá trị cần làm rõ |
|---|---|---|
| Q01 | AUTH_UNCLEAR | AUTH, cấm yêu cầu nhập giá trị |
| Q02 | RECOVER | ADVANCE_FEE_REQUIRED theo nghĩa phí trước |
| Q03 | PAY, APP hoặc ADVANCE_FEE_REQUIRED | PRESS |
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

## Trường hợp đồng mới · issuances

[Schema](contracts/issuances.schema.json) · [Mẫu](samples/issuances.json). Các trường bắt buộc hiện diện, null chỉ ở vị trí schema cho phép.

`issuances.id`, `issuances.request_id`, `issuances.session_id`, `issuances.bundle`, `issuances.question_id`, `issuances.intent`, `issuances.scope_ref`, `issuances.question_text_snapshot`, `issuances.reason_code`, `issuances.ordinal`, `issuances.issued_version`, `issuances.decision_revision`, `issuances.closed_version`, `issuances.close_reason`, `issuances.answer`.

## Ràng buộc lần phát

`issuances.id` là khóa logic của một lần phát. `question_id` trong mẫu là mã câu của ngân hàng. Trên đường truyền cũ giữ nguyên nghĩa của question_id do server cấp. Dùng quan hệ hiện có giữa S, mã câu đang mở, thứ tự và issued_version nếu đủ phân biệt. Chỉ thêm trường công khai qua hợp đồng có phiên bản khi không thể chứng minh lần phát bằng dữ liệu cũ.

- Khi phát, giữ nguyên văn câu đã duyệt hoặc tham chiếu bất biến tái tạo đúng câu, mã ý, lý do, bản ghim, scope_ref, version và revision lúc phát. Cấm lấy câu chữ do client gửi làm bản chuẩn. Giữ dữ liệu theo vòng đời hồ sơ và lọc thu hồi khi đọc.
- Với mỗi S, ordinal tăng từ 1 đến 3, ý đã hỏi không lặp, tối đa một câu mở. Nếu đã đóng, closed_version phải lớn hơn issued_version. Đóng câu và phát câu kế có thể thuộc cùng version. Nếu chính thao tác trả lời gây PAUSE, giữ ANSWERED cùng giá trị và ghi hành động riêng. PAUSE đóng do bằng chứng mới đến khi chưa trả lời thì answer là null.
- Kiểm request và session, phiên bản kỳ vọng, câu đang mở, bộ ghim và điều kiện còn hiệu lực trước ghi. Một câu chờ có thể tồn tại qua lệnh propose. Không ép version lúc trả lời luôn bằng version lúc phát. Khi xung đột, đọc lại cả phiên và context, không gán câu trả lời cũ cho câu mới.
- Câu về một yêu cầu phải đi cùng nhãn hoặc đoạn có quyền để định vị. Khi không thể chỉ rõ đang hỏi việc nào, chuyển sang EXPLAIN_ONLY và cho chọn thủ công. Câu trả lời theo phạm vi đã chọn. Giới hạn ba câu và chống lặp vẫn tính toàn S.

Q06 hỏi thẳng tình trạng lồng tiếng. Q08 chỉ xác nhận có công bố thuộc nhóm lồng tiếng hoặc AI. Nếu không biết công bố cụ thể thuộc loại nào, không suy video dùng AI. Giữ thứ tự cố định và kiểm cặp biến thể với cùng đáp án.
