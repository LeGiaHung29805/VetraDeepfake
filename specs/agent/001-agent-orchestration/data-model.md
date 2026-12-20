# Dữ liệu và vòng đời module 001

Bản chiếu nội bộ đề xuất, dùng lại [mô hình 009](../../backend/009-backend-foundation/data-model.md) và [ngữ cảnh](../../backend/009-backend-foundation/contracts/context.md). Không tạo hồ sơ Agent riêng. R là request_id, S là session_id, V là revision của hướng dẫn. Chỉ backend xác thực tổ chức, chủ, hạn và khóa bản ghi. Không cho Agent truy vấn trực tiếp.

| Đối tượng và trường | Ràng buộc |
|---|---|
| `Context.scope` | Một R, tối đa một S, kết quả kỹ thuật cuối, chính sách và bộ ghim được hỗ trợ. Chỉ cung cấp trạng thái kênh, mã sự kiện cùng nguồn, cực tính, tham chiếu đoạn hợp lệ, hành động và lý do. Không chuyển điểm P1 vào bộ chọn câu. |
| `Context.version` | Phiên bắt đầu tại 0. Mỗi lệnh mới được nhận tăng một. Replay và đọc không tăng. Tách khỏi V và số lần chốt. |
| `Context.facts` | Chỉ dữ kiện hiệu lực đúng S. YES, NO, UNKNOWN có nghĩa riêng. Mỗi mã có tối đa một giá trị hiệu lực. Chỉ YES làm căn cứ dương. Đóng cả hậu duệ phụ thuộc khi rút cha. |
| `Context.pending` | Tối đa một đề xuất chưa xử lý. Chỉ lưu mã và giá trị hợp lệ theo phiên bản. Không có nguyên văn. Không tự chốt hoặc phát thêm câu khi còn đề xuất. |
| `Gate.mode` | ASK, EXPLAIN_ONLY hoặc SKIP kèm mã lý do. Trạng thái hỗ trợ độc lập với hành động và trạng thái phiên. |
| `Gate.question` | ASK tham chiếu một câu trong ngân hàng ghim, gồm ID, ý định, lý do, thứ tự 1–3. Chỉ một câu mở. Các chế độ khác không cấp câu. Không lặp ý kể cả khi đổi ID. |
| `Decision.revision` | V bắt đầu tại 1. Tăng một khi tập căn cứ đổi hoặc mở sửa, kể cả khi hành động giữ nguyên. Chốt tối đa một lần mỗi (R,V). Lưu tham chiếu những gì đã dùng. |
| `Knowledge.hit` | HINT, MATCH, MISS hoặc REVOKED từ bộ đã kiểm. Thiếu khả năng kiểm chứng thì không gán MISS. Lưu mã thẻ, nguồn, bản và quan hệ dẫn xuất khi có. |
| `Explain.key` | Khóa duy nhất (R,EXPLAIN), tham chiếu (R,V) đã chốt. Tái dùng `explanation_calls` của m04. Xóa theo hồ sơ, không hoàn lại lượt khi sửa. |
| `Explain.status` | Đề xuất RESERVED → SUCCEEDED, FAILED, TIMED_OUT hoặc DISCARDED. RESERVED bị bỏ dở vẫn chiếm lượt. Kết quả muộn không ghi đè trạng thái cuối. |
| `Trace.fields` | Mã trace, attempt, hồ sơ nếu được phép, gate, loại sự kiện, chế độ, trạng thái kênh, V, bộ ghim, mã câu, mã dữ kiện được phép, trạng thái lượt, thời gian ms. Tách mã nhạy cảm theo quyền, không ghi văn bản, tệp hay định danh cá nhân. |

## Vòng đời

- ACTIVE cho phép hỏi. Chọn stop đưa về EARLY_STOPPED, giữ dữ kiện. Cả hai cho bổ sung và chốt. COMPLETED chỉ sửa sau reopen, giữ dấu dừng và số câu đã phát. EXPIRED chặn tiếp tục. Hết ngân sách câu hoặc PAUSE không tự ghi lệnh stop của người xem.
- Gửi lại cùng sự kiện và ý định trả biên nhận cũ sau khi lọc quyền. Hai ý định khác nhau cùng phiên bản chỉ một lần ghi thành công. Mọi lần hiển thị kiểm lại thu hồi, kể cả câu chờ.
- Phiên cá nhân chỉ dùng trong R. Hàng chờ chỉ nhận mã được phép sau chốt và đồng ý riêng của 004. Chỉ tri thức đã phát hành qua 003 được tái sử dụng. Không sao chép đề xuất, chat hoặc đoạn vào hàng chờ.
- Áp dụng [hạn và xóa](../../backend/009-backend-foundation/lifecycle.md) cho vết, căn cứ và lượt. Khi phục hồi, đối chiếu sổ xóa và ngân sách trước khi cho phép xử lý. Không xác minh được lượt cũ thì cấm thử lại.

## Bản chiếu kiểm AG05

[Phiên dựng](samples/session.json) và [schema](contracts/session.schema.json) theo [quy ước chung](../README.md#du-lieu). Mỗi dòng là ảnh chụp ngay sau một lệnh thành công. Không dựng cơ sở dữ liệu mới hoặc bổ sung trường vào phiên công khai.

`session.id`, `session.op`, `session.version`, `session.revision`, `session.action`, `session.mode`, `session.question`, `session.pending`, `session.yes`, `session.finalized`, `session.asked_count`, `session.observed`, `session.explain_used`, `session.technical_ref`, `session.sources`.

`version` đi 0–6, `revision` đi 1, 1, 2, 2, 3, 4, 4. `technical_ref` là bí danh của cùng kết quả dựng P1=0,79. `observed` giữ PAY. `yes` chỉ gồm PRESS sau xác nhận đến trước khi rút. `pending` không làm đổi quyết định. `asked_count` giữ 1 khi PAUSE đóng Q03. `finalized` chỉ đúng ở hai bước chốt. `explain_used` đếm đặt chỗ, bằng 0 cho chuỗi này. `sources` là tài liệu tham khảo tình huống, độc lập với nguồn bằng chứng khi chạy thật.

## Liên kết phiên và phạm vi

`Context.facts` giữ tối đa một giá trị hiệu lực mỗi mã trong hợp đồng hiện tại. Với bộ mới, mỗi dữ kiện liên quan đến hành động phải nêu rõ yêu cầu áp dụng. Nếu có nhiều yêu cầu cùng mã, chỉ cho phép một yêu cầu được chọn rõ để xác nhận trong MVP. Không áp dụng giá trị ấy cho các yêu cầu còn lại. Chưa lưu và đọc lại được phạm vi thì không dùng dữ kiện đó để ghép luật. Hợp đồng chi tiết ở [điều phối](contracts/orchestration.md) và [phát câu](../004-agent-question-bank/data-model.md).

Đổi chủ hoặc hết quyền chặn đọc trước cả đường dự phòng. Hai tab gửi cùng ý định đã nhận thì trả biên nhận còn quyền, không tăng version. Lệnh khác mang phiên bản cũ trả xung đột, không tự phát lại.
