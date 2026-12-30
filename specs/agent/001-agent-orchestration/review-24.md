# OR-T4 · Phiếu chạy 24 tình huống localhost

[Bổ sung D08–D10](../review-rag-llm-ci.md) · Các biến thể RG, LG và CG dùng để chẩn đoán và kiểm CI. Không thêm vào mẫu số 24 ca hay dùng lại cùng hồ sơ để tạo lượt thứ hai.

[Quay lại phiếu chốt](../review-vee-v2.md) · [Căn cứ và câu mẫu](scenarios.md) · [Ma trận OR-A01–28](contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất) · [Kiểm nghĩa](../006-agent-response-templates/flex-review.md)

**Đã chạy 24 ca theo D04 ngày 27/12/2026.** Có 21 ca đi từ upload tới chốt và đọc lại qua HTTP, hai ca luật và một ca hợp đồng. Cột lượt là kỳ vọng đã khóa. [Kết quả từng tầng](../../../reports/vee-auto-miss.md). Mỗi ca là một hồ sơ độc lập hoặc một đầu vào kiểm luật. Không dùng đáp án để chọn nhánh trong chương trình.

## Chuẩn bị để chạy lại

1. Ghi run_id, commit, giờ, môi trường, phiên bản và hash của bộ hồ sơ, luật, câu hỏi, KB, mẫu, bộ kiểm và bảng kỳ vọng tách riêng. Dùng PostgreSQL test với schema riêng và máy chủ chỉ nghe loopback. Tài khoản người xem và operator tách biệt. Tắt nhà cung cấp thật và chặn mọi kết nối ra ngoài. Không chạy đồng thời hai bộ tạo schema.
2. Với mỗi ca phiên, tải lên clip mẫu có quyền, gắn căn cứ gắn nhãn bằng bộ thử phía máy chủ, không truyền đáp án, luật, thẻ hay điểm qua lựa chọn client. Thử P1 hiển thị trước và sau ở nhóm riêng. Ghi bản kỹ thuật trước khi nhận câu trả lời. Với ca luật, đưa trực tiếp đúng tín hiệu cho 003. Không tạo hồ sơ HTTP giả cho ca chỉ kiểm được ở tầng này.
3. Mở Vee qua web, kiểm POST phiên, chờ đúng issue do 004 phát, chọn đúng mã, kiểm phản hồi ngay sau lệnh và lúc nhận bổ sung. Nếu có câu đủ điều kiện khác trước câu đích, ghi lại và dùng câu trả lời đã khóa trong dữ kiện. Chưa có đường đến hợp lệ thì BLOCKED tại tầng đó. Không tự gán issue, không dùng STOP để làm đủ cổng.
4. Chốt, tải lại, tra trace bằng operator. So luật, hành động, nguồn, lý do hỏi hoặc im lặng, kết quả kho, Shadow, đặt/giao/nhận/trả, chốt và P1. Thử replay và ca lỗi bằng hồ sơ mới. Nếu một ca chỉ chạy được bằng fixture nội bộ thì ghi đúng phạm vi đó.
5. Trả danh mục liên kết phiên và trace cục bộ còn hạn cho người duyệt theo quyền. Ghi thời điểm hết hạn và cách tạo lại. Dùng mã ca thay mã hồ sơ trong báo cáo công khai. Không đưa token, đường dẫn tệp riêng, nội dung người xem hoặc ảnh chưa lược vào báo cáo.

## Bảng đáp án OR-A23

**P** là mục tiêu chạy qua phiên HTTP với dữ kiện mẫu phía máy chủ. **L** là kiểm đầu vào luật trực tiếp. **P*** cần chứng minh đường phát câu ở 004 trước khi tính là ca phiên. UI chỉ đánh dấu đạt nếu đã thao tác và quan sát thật. Cột lượt là số giao giả lập mới tại mốc xét, không phải lượt gọi nhà cung cấp. Với PAUSE, cột kho tính tại phản hồi đầu.

| Ca | Tầng | Đầu vào hoặc thao tác cần quan sát | Luật và hành động | Kỳ vọng kho, hiển thị hoặc lý do | Lượt | Thực tế |
|---|---|---|---|---|---:|---|
| A1 | P | Yêu cầu OTP trực tiếp, P1 thấp | R01 PAUSE | Cảnh báo ngay, giữ kín mã, chưa tra | 0 | PASS HTTP và trace |
| A2 | P | PAY và PRESS cùng khoản | R02 PAUSE | Dừng chuyển tiền, không chờ kho | 0 | PASS HTTP và trace |
| A3 | P | PAY, Q04 YES khác tên | R03 PAUSE | Nêu khác tên, không kết luận sai người nhận | 0 | PASS HTTP và trace |
| A4 | P | Q14 YES và PRESS cùng việc | R04 PAUSE | Dừng cài đặt, đóng câu chủ động | 0 | PASS HTTP và trace |
| B1 | P | PAY, Q09 CHANGED | R06 VERIFY | MATCH K10, đối chiếu qua kênh quen | 0 | PASS HTTP và trace |
| B2 | P* | PAY, Q19 STORE | R06 VERIFY | MATCH K18, kiểm tại điểm bán | 0 | PASS HTTP và trace |
| B3 | P | Q14 YES, tự mở Q11 DONE đúng ứng dụng | R08 VERIFY | MATCH K40, hướng dẫn sau cài | 0 | PASS HTTP và trace |
| B4 | P | Q15 YES, Q11 DONE cùng việc | R08 VERIFY | K35 chuyển K39, không còn lời nhắc trước khi chia sẻ | 0 | PASS HTTP và trace |
| C1 | P | PAY và Q10 SAME | R06 VERIFY | NO_CARD, PAY + CHECK_SAME | 1 | PASS HTTP và trace |
| C2 | P | Như B1, kho không có thẻ phù hợp từ đầu | R06 VERIFY | NO_CARD, PAY + AGREEMENT_CHANGED | 1 | PASS HTTP và trace |
| C3 | P* | Chuyển tiền trực tiếp, Q19 REMOTE | R06 VERIFY | NO_CARD, TRANSFER_REQUEST + QR_REMOTE | 1 | PASS HTTP và trace |
| C4 | P* | Nhờ chuyển tiền, Q16 FAMILY | R06 VERIFY | NO_CARD, TRANSFER_REQUEST + CLAIM_FAMILY | 1 | PASS hợp đồng · BLOCKED HTTP/UI |
| D1 | P | Tự xưng hỗ trợ, Q14 YES | R08 VERIFY | NO_CARD, SUPPORT_INTRO + INSTALL_REQUEST | 1 | PASS HTTP và trace |
| D2 | P | Tự xưng hỗ trợ, Q15 YES | R08 VERIFY | NO_CARD, SUPPORT_INTRO + SCREEN_REQUEST | 1 | PASS HTTP và trace |
| D3 | P | Khôi phục tài khoản, Q02 DEPOSIT, chỉ FIRST | R07 VERIFY | NO_CARD, RECOVERY_TOPIC + RECOVERY_DEPOSIT | 1 | PASS HTTP và trace |
| D4 | P | PAY và Q05 FORWARDED | R06 VERIFY | NO_CARD, PAY + FORWARDED | 1 | PASS HTTP và trace |
| E1 | P | PRESS đơn lẻ | R09 VERIFY | Thiếu thao tác, xét Q12 nếu hợp lệ | 0 | PASS HTTP và trace |
| E2 | L | MISMATCH độc lập, không PAY | R10 VERIFY | Thiếu căn cứ thanh toán. Không tái dùng dẫn xuất sau rút | 0 | PASS luật |
| E3 | P | UNVERIFIED_ORIGIN có nguồn độc lập | R11 VERIFY | HINT, xét Q05. Không suy kênh là giả | 0 | PASS HTTP và trace |
| E4 | L | Chỉ CONFLICT cùng việc | R12 VERIFY | Chặn sinh. PAY còn dương là biến thể riêng ra R06 | 0 | PASS luật |
| F1 | P | NO_CONTENT, thiếu nội dung hữu ích | R13 INSUFFICIENT | Nêu giới hạn, không ép trả lời | 0 | PASS HTTP và trace |
| F2 | P | Chỉ trích dẫn OTP, P1 cao | R14 NO_MATCH | Giữ mẫu, không biến trích dẫn thành yêu cầu | 0 | PASS HTTP và trace |
| F3 | P | FIRST và PRESS cùng việc, không PAY | R05 PAUSE | Dừng ngay. Khác việc phải tách R07 và R09 | 0 | PASS HTTP và trace |
| F4 | P | PAY, Q10 UNREACHABLE, giả lập nói đã phủ nhận | R06 VERIFY | NO_CARD, loại toàn bộ vì sai nghĩa, FALLBACK | 1 | PASS HTTP và trace |

**Kiểm tổng kỳ vọng** · 24 ca, 14 luật, 5 PAUSE, 17 VERIFY, 1 INSUFFICIENT và 1 NO_MATCH. 15 ca không giao, 9 ca giao một lần gồm C1–D4 nhận đúng và F4 loại. Với ca L, số 0 là kỳ vọng không đủ điều kiện, không phải phép đo adapter. Chỉ báo tổng thực đo cho những tầng có bằng chứng. Không nhập ca chưa chạy vào cột 0, không suy tỷ lệ cuộc gọi thật từ 9/24.

### Những điểm phải khóa trước chạy

- B2 và C3 dùng bản có ít nhất một lựa chọn làm thay đổi thẻ chính. Ví dụ Q19 STORE chọn K18 trong khi REMOTE phải không có thẻ phù hợp để xét C3. Kiểm mọi thẻ thay thế. Không rút thẻ sau khi phát câu.
- C4 chỉ hợp lệ ở tầng phiên khi Q16 vẫn có lựa chọn khác có thể đổi thẻ chính trong khi FAMILY không còn thẻ phù hợp ngay từ đầu. Thông thường FAMILY có thể dẫn K17. Nếu không dựng được bản hợp lệ, giữ ca đối chứng ở tầng hợp đồng 001/006 và báo BLOCKED ở HTTP/UI. Không nới quy tắc 004 để đạt 9 lượt. [Bằng chứng điều kiện phát câu](../../../reports/vee-question-card-gates.md).
- D1/D2 có quan sát tự xưng hỗ trợ độc lập với cờ gợi ý. D3 chỉ nêu điều kiện đặt cọc và chủ đề khôi phục tài khoản. Câu D3 đầu trong bản gốc có cụm “bên hỗ trợ”. D03 giữ nguyên E1/U1, đổi vế này thành “Bạn cho biết họ yêu cầu đặt cọc trước.” để tránh gán danh tính không có trong mã nghĩa. Giữ bản thứ hai làm đối chứng riêng. Không tính hai lần cùng một bản.
- Với F3, xác minh đường tạo đúng FIRST mà không kéo thêm PAY. Mọi ca P thiếu đường tạo tín hiệu hợp lệ đều phải ghi giới hạn như C4. Với E2/E4 kiểm cả trường hợp loại dẫn xuất không còn nguồn. Không ghi 24/24 trình duyệt từ kết quả lẫn nhiều tầng.

## Biên bản cho từng lần chạy

Ghi riêng mã ca, biến thể, tầng, mốc thời gian, bản ghim, nhóm P1, chuỗi sự kiện, câu dự kiến/thực phát và số thứ tự, Rule dự kiến/thực, quyết định đầu/cuối, lookup và lý do, thẻ, số giữ/giao/chấp nhận/trả/gọi mạng, trạng thái chốt, bằng chứng đã lược, sai khác và người xác minh. Dùng PASS, FAIL, BLOCKED hoặc NOT_RUN riêng cho luật, phiên, UI và trace. Một đường lỗi không được che bởi kết quả đạt ở tầng khác.

**Đối soát trong 001** · Theo [OR-T4](implementation-review.md#or-t4--kiểm-quyết-định-và-bằng-chứng), ghi thêm mốc thắng quyền giao riêng với lần bộ giả lập thực sự nhận. Ghi điều kiện chặn đầu tiên đã chứng minh, bước nào đã bỏ qua, trạng thái sau đọc lại và nguồn chứng minh. Không tăng số ca khi cùng một hồ sơ được kiểm ở nhiều tầng. Không đưa dữ kiện riêng vào biên bản.

| Ca đọc nhanh | Điều cần đối chiếu ngoài hành động | Lỗi phải phát hiện |
|---|---|---|
| **A4** | R04 PAUSE, 0 câu chủ động mới sau cảnh báo, 0 lượt EXPLAIN | Đợi tra thẻ hay đợi ghi quan sát mới trả cảnh báo |
| **B4** | K35 → K39 sau Q11 DONE. Gửi lặp không thêm lần tra mới | Dùng lại thẻ cũ khi tiến độ đổi |
| **D2** | Một đặt, một quyền giao, một giao giả lập khi đủ cổng và không tiêm lỗi | Cấp thêm lượt khi chốt hoặc đọc lại |
| **F4** | R06 giữ nguyên, một giao, 0 lời được nhận, V2 còn quyền | Biến không liên hệ được thành phủ nhận hoặc tự gọi lại |

| Nhóm còn lại trong OR-T4 | Bằng chứng phải kèm |
|---|---|
| OR-A01–05 | P1 sớm/muộn, PAUSE khi kho bị giữ, tách việc, ngân sách và sửa/rút đúng nguồn |
| OR-A06–12 | Ma trận KB, pilot, sai quyền, giao dịch đồng thời, tương thích web/bearer/ENG03 và thời gian |
| OR-A13–17 | Q15 với hai nguồn, thiếu nguồn, SKIP, STOP, thẻ hợp lệ và từng kiểu chặn |
| OR-A18–22 | Hai thứ tự chốt và trả lời, mất quyền, đổi hành động, biên thời gian, P1 muộn, chế độ cũ |
| OR-A24–25 | 16 đúng, 16 sai và các mẫu ngoài hợp đồng. Không gộp vào 24 ca |
| OR-A26 | B0–B3, RP01–36, H01–12, giữ P1 và quyết định, tính Shadow P95 ≤ 50 ms. Tách hợp đồng và HTTP |
| OR-A27–28 | Hai tiến trình giao, mất bộ kiểm và ba đối chứng. Báo tỷ lệ trên đúng mẫu số |

**Điều kiện kết luận** · Đối chiếu từng dòng của [ma trận gốc](contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất). Không chấp nhận sai hành động, sai nguồn, lộ nội dung, đổi P1, vượt ngân sách hoặc gọi mạng. 100% ca đủ điều kiện không tiêm lỗi giao một lần và giải thích đúng, ca bị chặn không đặt mới. Báo cả ca lỗi cố ý. Thời gian theo [nghiệm thu local](../../operations/001-operations-acceptance/local-review.md). Có bất kỳ nhóm bắt buộc chưa chứng minh được thì ghi rõ phần chưa đạt, không đóng OR-T4 toàn bộ.
