# 005 · Quyền nguồn và cách chọn thẻ TEST_R8

[Phiếu duyệt](../review-r8.md) · [Danh mục](catalog.md#r8) · [Bảng căn cứ](verification.md#k23) · [Sổ tham khảo](samples/sources.json) · [Bảng khẳng định](samples/claims.json)

## Mục đích và giới hạn

Người xem cần biết bước tiếp theo nào phù hợp với hành động đang xét, nguồn nào hỗ trợ và điều gì còn chưa rõ. Giữ việc trích xuất ở 002 và chính sách ở 003. Thẻ chỉ hỗ trợ giải thích sau khi có hành động. Cờ của KB không được tạo fact, biến P1 thành chứng cứ lừa đảo, thay đổi quyền hỏi hoặc làm phát sinh lệnh gọi bên ngoài.

K01–K22 giữ nguyên nội dung và thứ tự lịch sử. K23–K40 thêm phiên bản 1. TEST_R8 kế thừa TEST_R7, giữ thu hồi K04, K05, có 38 ứng viên mô phỏng. [Sổ duyệt](samples/review_register.json) và [schema](contracts/review_register.schema.json) yêu cầu từng thẻ trỏ đúng phiên bản, nguồn, họ nguồn và trạng thái. Hai thẻ đã rút có trạng thái WITHDRAWN. 38 thẻ còn lại PENDING. 40/40 thẻ vẫn DRAFT, 80 nguồn chỉ REFERENCE_ONLY, 0 thẻ được phép hiển thị thật. Mọi cờ cấp quyền của dữ liệu mẫu đều bị khóa ở false.

## FR-R8-01 · Từ tài liệu tới quyền dùng

1. Biên tập ghi nhà xuất bản, địa chỉ gốc, ngày kiểm, vị trí, ngôn ngữ, vùng, phạm vi trích dẫn, căn cứ sử dụng, mốc rà lại, phiên bản và dấu vết thay đổi. Lưu trích đoạn hoặc bản sao chỉ khi có quyền. Ngày kiểm không thay cho ngày xuất bản. Khi thiếu bằng chứng về hạn hoặc quyền, giữ lại để rà soát.
2. Gắn từng khẳng định với phiên bản thẻ, nguồn và giới hạn. Bài dẫn lại một thông cáo được tính chung họ. Nguồn về một nền tảng hay quốc gia không đủ suy rộng cách xử lý tại Việt Nam. Với thẻ mới, yêu cầu ít nhất hai họ nguồn và một người kiểm tính độc lập thực tế. Phân biệt bài nghiên cứu, hướng dẫn sản phẩm, cảnh báo có phạm vi và ví dụ kiểm chứng báo chí. Tranh chấp chưa giải quyết phải cách ly phần liên quan.
3. Trước khi dùng thật, cần hồ sơ duyệt tách biệt với schema DRAFT_ONLY. Ghi mã người soạn, người duyệt khác tác giả, mục đích, vùng, phạm vi hiển thị, nguồn có quyền, hiệu lực từ ngày nào đến ngày nào, ngày duyệt và mã nội dung bất biến. Quyền hiển thị, dùng nghiên cứu và gửi nhà cung cấp xét riêng. Một lượt kiểm tự động không ký thay người duyệt.
4. Sau ký, tạo bản phát hành mới, kiểm toàn bộ liên kết và hồi quy trước đổi con trỏ. Đề xuất kiểm lại nội dung có hướng dẫn theo dịch vụ sau 30 ngày, phương pháp sau 90 ngày hoặc sớm hơn nếu quyền yêu cầu. Chặn ngay khi nguồn hết hạn, bị rút hoặc chưa kiểm được quyền. Khi một nguồn của thẻ bị rút, ẩn cả biến thể phụ thuộc cho đến khi biên tập đủ căn cứ và ký bản mới. Áp dụng cả bản ghim cũ, cache, phát lại, quay lui và phản hồi đến muộn.

## FR-R8-02 · Đầu vào được phép

| Thẻ | Căn cứ cần có ngoài mã luật | Giới hạn |
|---|---|---|
| K23–24 | TECH_HIGH, TECH_LOW chỉ từ phân loại kỹ thuật đã duyệt và có hiệu chuẩn. AI_DECLARED phải gắn đúng công bố. RISK_REQUEST là kết quả chiếu của yêu cầu rủi ro có căn cứ, không phải dữ kiện nhập tay. | Không tự đặt ngưỡng từ điểm thô. Khi ABSTAIN hoặc thiếu phân loại thì bỏ thẻ. K24 luôn sau hướng dẫn cụ thể nếu có. |
| K25–28 | COMPRESSION_LIMIT, FACE_INSUFFICIENT, AUDIO_UNREADABLE và CHANNEL_DISAGREEMENT đến từ báo cáo chất lượng có phiên bản. K28 cần BOTH_USABLE. | Không suy nén từ tên nền tảng, không suy bất đồng khi thiếu kênh. NO_AUDIO dành riêng trường hợp không có đường tiếng. |
| K29–34 | Cần căn cứ hoặc xác nhận có cấu trúc về vấn đề cần đối chiếu, cùng bản đăng. Ví dụ Q08 STAGED có thể hỗ trợ STAGED_CONTEXT. | Không suy người nổi tiếng, nghề nghiệp hay sai lệch từ mặt, giọng, cách nói. Chưa có trường nhập tương ứng thì chỉ chạy mẫu. |
| K35, K39 | SCREEN_REQUEST từ quan sát đủ quyền hoặc Q15 YES. SCREEN_SHARED cần xác nhận riêng đã thực hiện đúng thao tác, có thể qua Q11 khi gắn rõ loại hành động. | Q15 YES không mặc định đã làm. Chia sẻ hình không xác nhận quyền điều khiển. Đã làm thì loại K35. |
| K36–38 | Ghi nhận rõ đề nghị chuyển kênh, bị ngăn xác minh hoặc cần xác minh tư cách tổ chức. CONTACT_ORG từ Q05 chỉ là ngữ cảnh. | Không suy PRESS hay UNVERIFIED_ORIGIN. Không tự mở thêm câu. |
| K40 | APP cùng INSTALL_REQUEST và xác nhận đã cài đúng ứng dụng được yêu cầu. | Không tạo APP_INSTALLED từ mở liên kết, Q14 YES hay chia sẻ màn hình. Khi có sự cố đã xử lý thì chặn lời nhắc cũ. |

Cờ chưa có nơi cung cấp là đầu vào dựng có nhãn. Trước tích hợp phải có hợp đồng ghi nguồn, action_ref, phiên bản, tình trạng xác nhận và vòng đời rút. Không dùng từ khóa trong clip để mở cờ. Không tự mở rộng 12 mã hay 18 câu.

## FR-R8-03 · Chọn, giải thích và dự phòng

Kiểm quyền người đọc trước mọi nội dung. Trong cùng hồ sơ và việc đang xét, lọc quyền thẻ, ghim, thu hồi, action, đủ requires, không có blocks. Đầu vào ở việc khác, đang chờ hay chỉ được trích dẫn không đủ. K07, K19, K20 cần bằng chứng cài đặt. K08 cần căn cứ độc lập về khác bên nhận dự kiến. Sau lọc, dùng thẻ hạng nhỏ trước. K23 đủ điều kiện thay K01 và K34 thay K16 để tránh lặp cùng lời giải thích. Không ghi đè dữ kiện hành động khi thay thẻ.

Đề xuất R8 chỉ cho ba cặp có lời bổ trợ theo thứ tự **K06 + K24**, **K15 + K24**, **K25 + K26**. Hai thẻ đầu trong thứ tự lọc phải cùng quyền, có ích riêng và khớp đúng cặp. Các trường hợp khác chỉ dùng một thẻ. Mất quyền giữa lượt thì dựng lại từ nguồn còn quyền. Không có thẻ thì dùng mẫu đúng hành động khi còn quyền hồ sơ. REVOKED, EXPIRED, NO_RIGHTS, QUARANTINE và ERROR không mở EXPLAIN. Luôn phân biệt trạng thái thẻ với trạng thái người dùng có quyền nhận kết quả.

## Nghiệm thu

- [162 phép thử](../007-agent-evaluation/samples/card_probes.json) · [Schema](../007-agent-evaluation/contracts/card_probes.schema.json). Mỗi thẻ có ca đủ, thiếu tín hiệu ở đúng việc, tín hiệu chờ, bị chặn, sai hành động, thu hồi, hết hạn, không có quyền và ghim cũ. K37–K38 hỗ trợ cả bốn hành động nên thay ca sai hành động bằng xung đột. SIMULATED_OK chỉ tồn tại trong phép thử. Mỗi ca kiểm điều kiện riêng, không coi dữ kiện tổ hợp là hội thoại thật.
- [20 cặp TEST_R7 và TEST_R8](../007-agent-evaluation/samples/kb_pairs.json) · [Schema](../007-agent-evaluation/contracts/kb_pairs.schema.json). Giữ nguyên căn cứ và hành động, kiểm lời chính, bổ trợ, thay thế, không có thẻ và thẻ bị rút. Không cộng các ca ứng viên thành số lượt phục vụ.
- [M005-06 đến M005-09](../metrics.md#r8). Khi sai quyền hoặc hướng dẫn nhầm sau sự cố, chặn phát hành. Cần thử lại trên nguồn có quyền, backend, giao diện và cache sau duyệt.
