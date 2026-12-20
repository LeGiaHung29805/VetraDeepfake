# Vee · Module 003 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m003)

[rules · 14 dòng](samples/rules.json) · [Schema](contracts/rules.schema.json)

## Bảng quyết định có thứ tự

`id` và `rank` duy nhất, thứ tự từ nhỏ tới lớn. Điều kiện `all` là phép AND. Mảng trống chỉ hợp lệ ở hàng cuối. `why` mô tả mục đích, không được dùng làm bằng chứng.

| Hàng | Điều kiện đủ | Hành động | Khoảng cho lớp sau |
|---|---|---|---|
| R01 | AUTH | PAUSE | Hiện cảnh báo ngay ở mọi chế độ |
| R02–05 | PAY + PRESS, PAY + MISMATCH, APP + PRESS, ADVANCE_FEE_REQUIRED + PRESS | PAUSE | Đóng câu chờ, cho xem và sửa căn cứ |
| R06–11 | Từng mã PAY, ADVANCE_FEE_REQUIRED, APP, PRESS, MISMATCH, UNVERIFIED_ORIGIN | VERIFY | Xét câu làm rõ còn thiếu |
| R12 | CONFLICT | VERIFY | Chỉ nguồn bất đồng, không tự xóa quan sát |
| R13 | NO_CONTENT | INSUFFICIENT | Nêu giới hạn, có thể hỏi nếu còn gợi ý hợp lệ |
| R14 | Còn lại | NO_MATCH | Không bảo đảm an toàn, vẫn có thể làm rõ bối cảnh |

## Cách tính và ranh giới

- Từ cùng hồ sơ và phạm vi yêu cầu do 002 xác lập, lập D gồm sự kiện DIRECT, N gồm NEGATED, Y và F gồm YES và NO còn hiệu lực. Xét `D ∪ Y`. CONFLICT nếu D giao F, N giao Y hoặc D giao N khác rỗng. Phủ nhận lời từ clip không xóa lời đó.
- Theo [decide](../../../backend/app/decision_policy/rules.py), có nội dung dùng được khi `(D ∪ Y ∪ F ∪ N) trừ DUBBED` khác rỗng hoặc có sự kiện QUOTED. NO_CONTENT là phủ định của điều kiện đó. SYNC tách khỏi tập sự kiện policy. Văn bản vô can, UNKNOWN hoặc SYNC đơn độc vẫn có thể INSUFFICIENT. Dữ kiện bổ sung phải làm tính lại cờ này.
- Lấy hành động của hàng đầu tiên thỏa. Ghi các mã dương đã sắp xếp và CONFLICT nếu có làm lý do hiện hành. Ghi riêng mọi hàng cụ thể cùng khớp trong báo cáo kiểm. Không dùng R14 làm lý do khi đã có hàng đúng. Phân biệt phiên bản từ điển thay đổi đầu vào và phiên bản luật thay đổi quyết định.
- Việc dừng hỏi thuộc [001](../001-agent-orchestration/contracts/orchestration.md). Với bộ mới, PAUSE luôn đóng câu còn mở. Tải lại, rút và mở sửa không xóa số lượt. Không hạ cảnh báo khi chỉ đổi điểm, thẻ, quyền diễn giải hay cách nói. Lỗi ghim không trả NO_MATCH mặc định.

## Thử mức can thiệp

Giữ nguyên dữ kiện, thử ba chính sách ngoại tuyến. A giữ nguyên bảng. B nâng mọi VERIFY thành PAUSE. C chỉ PAUSE khi có AUTH, đổi các PAUSE khác thành VERIFY. Các hành động khác giữ nguyên. Ghi hai lượt đo tách biệt, một với luồng dữ kiện cố định và một với câu thực tế từng chính sách cho phép. Tránh gán câu trả lời giả cho câu chưa từng hỏi. Duyệt A theo [M003](../metrics.md#m003) và M004. B và C chỉ là đối chứng, không bật trong sản phẩm.

Rà thêm cặp PRESS khác chủ thể, yêu cầu giả định, có phí hợp lệ và mạo danh có chứng cứ độc lập. Nếu sai do gộp câu hoặc bỏ sót phủ định thì sửa 002 rồi đo lại trước khi đề xuất sửa luật.

## Đối chiếu trường

Áp [quy ước chung](../README.md#du-lieu). Tên trước dấu chấm chỉ tập mẫu, sau dấu chấm là trường mỗi dòng. Kiểu, giá trị được phép, giới hạn và điều kiện bắt buộc nằm trong schema tương ứng.

- `rules.id`, `rules.rank`, `rules.all`, `rules.action`, `rules.why`, `rules.sources`.

## Phép ghép và chọn kết quả toàn hồ sơ

Ràng buộc này áp dụng trước khi tạo tập D, N, Y, F. Đầu vào mới của 003 là các [quan sát](../002-agent-data-foundation/samples/observations.json) và xác nhận còn hiệu lực. Các mã phẳng trong 48 ví dụ cũ mặc định cùng một phạm vi trừ khi có mô tả khác.

1. Giữ riêng từng cặp (request_id, scope_ref) đã kiểm. Liên kết tự khai với yêu cầu cụ thể từ lần hỏi hoặc bước chọn phạm vi. Khi thiếu liên kết, không nhân bản lời khai sang mọi yêu cầu. Mã dương đơn lẻ đã xác nhận rõ có thể xét riêng. Giá trị null không tạo nhóm dùng chung.
2. Xét R01–R12 trong từng nhóm. R02, R03, R04 và R05 cần toàn bộ căn cứ trong cùng nhóm với vai tương thích. Xung đột về cùng ý và cùng việc mới kích hoạt R12. Lời phủ nhận ở việc khác không làm mất DIRECT. Giữ riêng lời đã rút và dữ kiện độc lập.
3. Nếu có kết quả R01–R12, chọn hàng có rank nhỏ nhất trên toàn R. Cùng rank thì giữ tất cả phạm vi khớp, trình bày theo mốc sớm nhất rồi ID. Nếu không có hàng cụ thể, tính NO_CONTENT trên toàn R và chỉ xét R13 hoặc R14 một lần. Không để đoạn trống lấn át đoạn có lời trích.
4. Ghi mã policy, V, phạm vi, hàng thắng, danh sách hàng cùng khớp và tham chiếu căn cứ được phép. Với tổ hợp bị chặn, ghi mã lý do như thiếu liên kết hoặc khác yêu cầu. Không đưa văn bản riêng vào dấu vết. 004, 005 và 006 phải dùng cùng phạm vi khi gợi ý, tra thẻ và nêu lý do.
5. Sau sửa, tính lại từ các nguồn hiện hành. Chỉ đổi P1, câu chữ hoặc quyền hiển thị thẻ thì không đổi hành động. Nếu một quan sát bị vô hiệu vì mất căn cứ độc lập cần tạo bản quyết định mới, lưu lý do theo quyền.

**Ví dụ** · R_SPLIT có PAY ở PAYMENT_A và PRESS ở TASK_B. R06 và R09 cùng cho VERIFY, R06 đứng trước. Không khớp K03. R_SAME có PAY và PRESS ở PAYMENT_A nên R02 thắng, đóng câu và có thể dùng K03. [X04](../acceptance.md) kiểm cả hai.

Ở R13, mô tả chính xác dữ liệu không có, dữ liệu không chắc hoặc nội dung đã đọc nhưng ngoài danh mục. Giữ bốn hành động. Không suy từ thiếu mã rằng không nghe được video.
