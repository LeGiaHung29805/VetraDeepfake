# 003 · Dữ liệu và ràng buộc

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M003](../metrics.md#m003)

R01 áp dụng cho AUTH. R02–05 áp dụng lần lượt cho PAY với PRESS, PAY với MISMATCH, APP với PRESS, FIRST với PRESS. R06–11 yêu cầu đối chiếu khi có một trong PAY, FIRST, APP, PRESS, MISMATCH, UNVERIFIED_ORIGIN. R12 xử lý CONFLICT. R13 thiếu nội dung. R14 còn lại. Xem bảng 14 hàng bên dưới.

Theo 03, Q04 YES xác nhận khác tên, chưa kiểm tra là UNKNOWN. Với PAY, Q04 YES dẫn tới R03. Không kết luận sai người hoặc lừa đảo từ khác tên. Q14 hỏi về cài đặt và Q15 hỏi chia sẻ màn hình. NO ở một thao tác không phủ nhận thao tác kia. Câu trả lời cũ VERIFIED hoặc UNEXPECTED không được tự chuyển sang bộ mới. [10 ca đối chiếu](samples/protocol44.json) và [schema](contracts/protocol44.schema.json) dùng prior là tập dương độc lập, signal là phần thêm sau xác nhận, rule và action là kết quả kỳ vọng. NO_INSTALL giữ APP từ chia sẻ màn hình.

## Cặp mẫu và JSON Schema 2020-12

| Tập | Số dòng | Hợp đồng |
|---|---:|---|
| [policy](samples/policy.json) | 1 | [policy.schema.json](contracts/policy.schema.json) |
| [rules](samples/rules.json) | 14 | [rules.schema.json](contracts/rules.schema.json) |
| [decision](samples/decision.json) | 6 | [decision.schema.json](contracts/decision.schema.json) |

Gói vee-review/0.4 chỉ dùng duyệt nội bộ. Không đưa trực tiếp vào API. Kiểm thêm điều kiện liên tệp, tính duy nhất và nguồn tại [bộ kiểm tĩnh](../validate_review.py).

| Luật | Cần đủ | Hành động | Lý do |
|---|---|---|---|
| R01 | AUTH | PAUSE | Tạm dừng khi có yêu cầu bí mật đủ căn cứ. |
| R02 | PAY + PRESS | PAUSE | Yêu cầu chuyển tiền kèm áp lực. |
| R03 | PAY + MISMATCH | PAUSE | Người dùng xác nhận tên người nhận khác tên người đang liên hệ trong yêu cầu thanh toán. |
| R04 | APP + PRESS | PAUSE | Yêu cầu cài ứng dụng hoặc chia sẻ màn hình kèm áp lực. |
| R05 | FIRST + PRESS | PAUSE | Yêu cầu trả trước kèm thúc ép. |
| R06 | PAY | VERIFY | Đề nghị thanh toán cần đối chiếu. |
| R07 | FIRST | VERIFY | Kiểm lại điều kiện trả trước. |
| R08 | APP | VERIFY | Đối chiếu nguồn yêu cầu thao tác. |
| R09 | PRESS | VERIFY | Làm rõ áp lực hành động. |
| R10 | MISMATCH | VERIFY | Người xem xác nhận khác tên, cần đối chiếu thêm. |
| R11 | UNVERIFIED_ORIGIN | VERIFY | Kiểm tra nguồn nghi ngờ. |
| R12 | CONFLICT | VERIFY | Giữ cả hai nguồn mâu thuẫn. |
| R13 | NO_CONTENT | INSUFFICIENT | Chưa có nội dung dùng được. |
| R14 | Còn lại | NO_MATCH | Chưa có quy tắc phù hợp, không bảo đảm an toàn. |

## Từ nhiều yêu cầu đến kết quả chung

Tách theo action_ref trước khi tính bất đồng. So đối tượng và loại thao tác trước khi chiếu về APP. NO ở cài đặt không phủ định YES ở chia sẻ màn hình. D và F trái nhau về cùng thao tác tạo CONFLICT, giữ bằng chứng dương độc lập. Tính R01–R14 riêng từng việc. Khi nhiều việc cùng mức ưu tiên, đề xuất dùng rank nhỏ hơn rồi action_ref tăng dần để chọn lời dẫn chung. Giữ các lý do riêng. Không hợp các tập mã để chạy lại luật trên toàn video. [Ca đối chứng](../acceptance44.md) tách các phép thử này khỏi bộ lịch sử.
