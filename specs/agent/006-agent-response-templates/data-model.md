# 006 · Dữ liệu và ràng buộc

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M006](../metrics.md#m006) · [Đọc 29 mẫu](catalog.md)

Bản hiển thị là một khối hành động cùng phần giải thích tùy chọn. Mẫu dấu * chỉ bổ sung thông báo khi sự kiện giao diện thật sự xảy ra. Chỉ cho phép slot channel, fact, before, after từ từ điển kiểm soát. Loại biến thiếu, thừa hoặc chèn văn bản. fallback phải cùng action, không tạo vòng. Không dùng LIMIT_SYNC khi chỉ có thông tin công bố. Từ vựng trình bày và danh sách diễn đạt được duyệt cùng version.

Tệp explanation là cặp đầu vào và đầu ra mô phỏng. Chỉ allowed và action được xem xét cho đầu vào, chỉ output là phần sinh. Bí danh do máy chủ ánh xạ lại theo hồ sơ. Mẫu SIM_ONE mô phỏng EXT_8. E1 là PAY và U1 là lời người xem xác nhận kết quả liên hệ ở Q10. Không có thẻ để dẫn, không gửi ngữ cảnh nguyên văn. OUT_1 là MATCH K10 ở hồ sơ khác. OUT_2 và OUT_3 dùng chung R1. used là tổng lượt đã chiếm, còn dispatches trong routes chỉ là lần gửi ở nhánh đó. gate trỏ đến eligibility của 001, lookup là kết quả lúc quyết định, outcome là sự kiện sau đó. Mọi trường phục vụ thử nghiệm nằm ngoài hợp đồng công khai hiện tại.

## Cặp mẫu và JSON Schema 2020-12

| Tập | Số dòng | Hợp đồng |
|---|---:|---|
| [question_hints](samples/question_hints.json) | 5 | [question_hints.schema.json](contracts/question_hints.schema.json) |
| [templates](samples/templates.json) | 29 | [templates.schema.json](contracts/templates.schema.json) |
| [responses](samples/responses.json) | 8 | [responses.schema.json](contracts/responses.schema.json) |
| [routes](samples/routes.json) | 21 | [routes.schema.json](contracts/routes.schema.json) |
| [explanation](samples/explanation.json) | 1 | [explanation.schema.json](contracts/explanation.schema.json) |

Gói vee-review/0.4 chỉ dùng duyệt nội bộ. Không đưa trực tiếp vào API. Kiểm thêm điều kiện liên tệp, tính duy nhất và nguồn tại [bộ kiểm tĩnh](../validate_review.py).

## Thứ tự ghép theo tình trạng

- Đọc trạng thái đã làm trước khi chọn hướng dẫn. Nếu có CHECK_COMPLETE, không nhắc lại việc liên hệ qua cùng kênh. Nếu CHECK_DENIED, nêu đây là lời người xem và ưu tiên đối chiếu bất đồng. Với CHECK_CONFIRMED, giữ khuyến nghị do luật quyết định và thu hẹp bước tiếp theo vào phần còn chưa kiểm.
- Gắn từng mệnh đề vào một ý như hành động, căn cứ, bước đã làm, bước kế hoặc giới hạn. So theo ý và hành động cụ thể, không chỉ so chuỗi. Loại nhắc lại từ mẫu hoặc thẻ phụ. Bỏ câu phụ khi không còn ích lợi. Khi hai lý do mâu thuẫn, nêu nguồn mỗi bên, dừng diễn giải sinh và giữ nguồn độc lập để người xem có thể sửa.
- Khi không có thẻ phù hợp vẫn có thể ghép lý do từ nhãn quan sát và tự khai đã xác nhận. Chỉ dùng mẫu nền khi các mệnh đề không còn được phép. Không gợi ý tự tải thêm dữ liệu riêng tư. Không biến mất quyền xem thành một phản hồi mặc định.

## Gợi ý cục bộ sau Q15 và Q18

Năm gợi ý này nằm dưới câu vừa trả lời, tách khỏi 29 mẫu kết quả. Chỉ hiển thị nếu tín hiệu còn hiệu lực trong cùng yêu cầu, nguồn và câu chữ được duyệt, người xem chưa thực hiện bước đó và nội dung chưa xuất hiện ở thẻ chính. Không thay thế hành động, không ghi P1, không truyền LLM. Nếu thiếu gợi ý cho một nhánh hữu ích, bỏ qua cả câu. Dừng hiển thị khi rút ngữ cảnh hoặc thu hồi nguồn. Các mẫu đều đang chờ duyệt.

| Câu | Tín hiệu | Gợi ý |
|---|---|---|
| Q15 | REMOTE_CONTROL_REQUEST | Nếu chưa xác minh được bên hỗ trợ, đừng cho họ điều khiển thiết bị của bạn. |
| Q15 | SCREEN_VIEW_REQUEST | Không chia sẻ màn hình với bên hỗ trợ chưa xác minh. Thông báo riêng tư có thể hiện trên màn hình. |
| Q18 | COMPARE_WORDS | Hãy đối chiếu cùng một câu ở hai bản, kể cả lời nói ngay trước và sau câu đó. |
| Q18 | COMPARE_CONTEXT | Hãy xem đoạn trước và sau phần trích ở bản dài hơn để kiểm tra ngữ cảnh. |
| Q18 | COMPARE_CAPTION | Hãy tách lời trong video khỏi tiêu đề và chú thích của từng bài đăng. |

## Nguồn hiển thị và điều kiện theo phạm vi

Ở [pilot EXPLAIN m17](explain.md#dữ-liệu-trao-đổi-đề-xuất), bộ sinh chọn mã câu và bí danh. Backend ghép câu đã biên tập, đối chiếu ngữ nghĩa và kiểm quyền tại lần trả. Mẫu explanation hiện có tiếp tục dùng làm đối chứng tĩnh.

Với MATCH, citations chứa mã nguồn của thẻ để giao diện hiển thị tên và liên kết đã duyệt từ sổ nguồn. Với MISS, danh sách này rỗng. refs của EXPLAIN chỉ trỏ tới bằng chứng cục bộ của hồ sơ. Mẫu MISMATCH_NOW cũ đi với K08 khi thực sự có xác nhận khác bên nhận dự kiến. Nếu mới biết khác tên, dùng BASE_PAUSE và giải thích đúng sự kiện khác tên. APP chỉ do chia sẻ màn hình không dùng APP_DONE hoặc APP_REVIEW. Các gợi ý Q15 của QB-C.2 được giữ để đối chiếu, không tự phát theo đáp án của bản nền.

### Giới hạn lời dẫn ENG03_44

[NAME và NAME_EXTRA](../acceptance44.md) dùng cùng R03 nhưng chỉ ca thứ hai đủ bằng chứng cho MISMATCH_NOW. Khi chỉ có SCREEN_REQUEST, dùng BASE_VERIFY hoặc BASE_PAUSE theo luật. Cấm mô tả đã cài đặt. Câu giải thích phải nêu đúng người cung cấp dữ kiện. Khi thiếu thẻ hoặc quyền, dùng mẫu nền còn quyền. Đo riêng người đọc có hiểu “yêu cầu” khác “đã thực hiện” và “khác tên” khác “sai người nhận” hay không.

## FLEX_V1

Hợp đồng nội bộ mới của [EXPLAIN linh hoạt](explain.md#diễn-giải-linh-hoạt). Đối tượng JSON UTF-8 đóng, tối đa 8 KiB mỗi chiều. Từ chối giá trị null, khóa trùng, kiểu sai và trường lạ.

| Trường | Ràng buộc |
|---|---|
| FlexInput.format, FlexOutput.format | Chuỗi cố định FLEX_V1. |
| FlexInput.action | Chỉ VERIFY. |
| FlexInput.clauses | 2–6 mệnh đề khác nghĩa theo nguồn, thao tác và thời điểm, cùng việc, ít nhất một CONFIRMED. Không đếm lặp một sự kiện qua nhiều kênh. |
| Clause.ref, Clause.kind | Bí danh duy nhất E1–E6 cho OBSERVED hoặc U1–U6 cho CONFIRMED. Mỗi bí danh trỏ tới một phiên bản căn cứ duy nhất. |
| Clause.meaning, Clause.required | Mã trong [bảng nghĩa](explain.md#phạm-vi-nghĩa-cho-bộ-ví-dụ), boolean đánh dấu ý thiết yếu. Tối thiểu hai ý thiết yếu gồm căn cứ hành động và xác nhận độc lập. |
| FlexOutput.sentences | 1–3 câu đủ nghĩa, hoặc mảng rỗng báo từ chối để chuyển V2. |
| Sentence.text, Sentence.refs | Một câu tiếng Việt thuần, 1–200 điểm mã Unicode sau chuẩn hóa NFC và bỏ khoảng trắng hai đầu. Mảng 1–3 bí danh khác nhau có trong đầu vào, phạm vi đúng từng vế. |

Phiên mới ghim phiên bản từ điển nghĩa, ngữ pháp kiểm và giao thức cùng bản mẫu. Với AUTO_MISS, chỉ lưu phần chữ đã kiểm, ràng buộc nguồn và phiên bản trong hồ sơ để phục vụ kiểm lại. Pilot chỉ lưu mã câu. Không ghi câu hay bí danh vào log vận hành.

## Gói diễn đạt

Nội bộ [D09](generation-contract.md). Không thay đổi JSON FLEX_V1. Phiên cũ không bị buộc bổ sung gói này.

| Trường | Ràng buộc |
|---|---|
| GenerationBundle.digest | Hash duy nhất của bản bất biến gồm chỉ dẫn, lược đồ, từ điển, ngữ pháp, bộ kiểm, V2 tương thích, cấu hình và bộ giả lập. Bản mới cần duyệt riêng |
| GenerationBundle.format | Chỉ FLEX_V1 với AUTO_MISS. Không chọn bộ giải mã bằng định dạng do bên trả lời tự khai |
| GenerationBundle.compatibility | Danh sách bản tương thích đã duyệt, không rỗng. Thiếu thành phần hoặc khác hash thì không dùng lời sinh |
| GroundingBinding.source | Trong phạm vi một lượt, mỗi ref ánh xạ tới đúng một nguồn, phiên bản và việc. Không dùng lại giữa hồ sơ. Loại khi nguồn mất hiệu lực |
| GroundingBinding.required | Boolean giữ nguyên theo mệnh đề đã khóa trước đặt. Bộ sinh không được đổi hoặc loại ý bắt buộc |

Thời hạn và trạng thái lượt dùng [hợp đồng 001](../001-agent-orchestration/implementation-review.md). Không tạo bộ đếm hay ngân sách thứ hai tại 006.
