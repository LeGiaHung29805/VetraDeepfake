# Hợp đồng điều phối Vee

[Đặc tả](../spec.md) · [Dữ liệu](../data-model.md) · [OpenAPI gốc](../../../../contracts/ENG03_OpenAPI_v4.4.json) · [HTTP 002](../../../backend/002-verification-policy/integration.md) · [Schema ngữ cảnh](../../../backend/009-backend-foundation/contracts/context.schema.json)

## 1. Quyền và thứ tự

Backend kiểm chủ và tổ chức, hạn, xóa, trạng thái kỹ thuật và bản ghim trước khi cung cấp ngữ cảnh. Công cụ nội bộ chỉ đọc được trạng thái kênh và căn cứ của hồ sơ hiện tại, câu hợp lệ và kết quả tra cứu bản ghim. Không có công cụ ghi, gọi URL, đọc tệp tùy ý hay truy vấn lịch sử người khác. Coi văn bản người dùng, ASR, OCR và tài liệu là dữ liệu không tin cậy.

Backend 002 áp [policy](../../../../backend/app/decision_policy/rules.py) trước Gate 2. Chỉ DIRECT đủ tin cậy hoặc YES hiệu lực làm căn cứ dương. NEGATED, QUOTED, UNCERTAIN và UNKNOWN không đủ. Giữ cờ xung đột khi các nguồn trái nhau. Áp dụng hàng đầu tiên đúng.

| Điều kiện | Hành động của policy |
|---|---|
| AUTH hoặc PAY kèm PRESS hay MISMATCH, hoặc PRESS kèm APP hay FIRST | PAUSE · Tạm dừng |
| PAY, FIRST, APP, PRESS, MISMATCH, nguồn đáng ngờ hoặc xung đột còn lại | VERIFY · Xác minh qua kênh độc lập |
| Không có nội dung dùng được | INSUFFICIENT · Nêu dữ kiện thiếu |
| Còn lại | NO_MATCH · Chưa thấy dấu hiệu khớp quy tắc, không bảo đảm an toàn |

Áp định nghĩa NO_CONTENT tại [Agent 003](../../003-agent-rule-base/data-model.md). DUBBED chỉ bổ sung giới hạn. SYNC phải đến từ phép đo có nguồn. Không xác nhận SYNC bằng lời tự khai. FIRST ở bộ mới nghĩa là yêu cầu trả trước theo [từ điển](../../002-agent-data-foundation/data-model.md).

## 2. Điều phối và ghi

Áp dụng [điều kiện QB-C](../../004-agent-question-bank/spec.md). Kiểm quyền và phiên trước Cổng 1. Lỗi cứng không chấm điểm. Khi đã có nội dung, policy có thể cảnh báo trước khi P1 về. Cổng 2 trả SKIP khi trợ lý tắt, dừng hoặc chỉ thao tác thủ công. PAUSE đóng câu, giữ cảnh báo. Chờ xác nhận thì không cấp mới. Còn câu hợp lệ thì trả cùng issue, không tăng đếm. ASK khi có ứng viên và chưa hết ngân sách. Còn lại EXPLAIN_ONLY. GET, phát lại và mở sửa không phát câu. Chốt đóng câu chưa trả lời, không tự xác nhận đề xuất.

Kiểm chủ, tổ chức, phiên bản kỳ vọng và khóa chống lặp trước ghi. Một client_event gửi lại cùng nội dung trả biên nhận còn quyền, khác nội dung báo xung đột. Mỗi giao dịch ghi nguyên tử lựa chọn, fact, context, câu đã phát, quan hệ phụ thuộc và revision. Rút dữ kiện thì tính lại phụ thuộc, giữ quan sát độc lập, không cấp lại ý cũ. Văn bản tự do 1–350 ký tự chỉ đề xuất mã sau sàng lọc. Không hiểu cho chọn lại. Không ghi chuỗi thô vào log.

## 3. Lựa chọn diễn giải theo FR-18

> Mục 3–4 mô tả luồng chốt có lựa chọn. [Dự thảo AUTO_MISS](orchestrator-local.md#phiên-bản-và-tương-thích) thay mốc chốt bằng lần cập nhật đủ điều kiện đầu tiên và tự đặt lượt cho phiên thử mới. Đề xuất dùng chung khóa ngân sách với pilot. Sửa câu trả lời trước lần chốt đầu mà chưa từng đặt lượt cũng được xét trong chế độ này.

Cổng 1 chọn nhánh kỹ thuật B1/B2/B3 hoặc ABSTAIN theo độ phủ. Backend chạy policy riêng và trả hành động trước khi xét hỏi. Cổng 2 chỉ định cách tương tác. EXPLAIN_ONLY vẫn có thể hoàn toàn cục bộ. Khi chốt, tra lại đúng bản ghim sau khi áp dụng ngữ cảnh được xác nhận. Dựng mẫu đủ dùng trước khi xét EXPLAIN. Trong mọi trường hợp kiểm quyền trước khi trả dữ liệu.

| Kết quả tra cứu | Cách trả lời | Lượt mới |
|---|---|---|
| MATCH | Dùng mẫu kèm thẻ đủ điều kiện, dẫn nguồn và giới hạn. Không gửi thẻ đi viết lại. | 0 |
| HINT | Chỉ gợi ý câu đã duyệt cho 004 khi còn được hỏi. Nếu dừng hoặc đã chốt, dùng mẫu với dữ kiện hiện có. | 0 |
| MISS thiếu căn cứ hoặc sai điều kiện | Dùng mẫu cùng hành động, chỉ rõ giới hạn. | 0 |
| MISS có đủ căn cứ, không có hướng dẫn phù hợp | Kiểm toàn bộ điều kiện bên dưới. Nếu một điều kiện sai, giữ mẫu. | 0 hoặc 1 |
| ERROR, QUARANTINE, REVOKED | Không dùng nội dung lỗi, cách ly, hết hạn hoặc bị rút. Giữ mẫu còn quyền. Không đổi lỗi thành MISS để gọi. | 0 |

Chỉ backend quản lý quyền EXPLAIN. [Ma trận điều kiện](../samples/eligibility.json) dùng tên ngắn cho bản mô phỏng. Để thử đặt chỗ cần đồng thời thỏa mãn các nhóm sau.

1. Hành động cuối là VERIFY, truy hồi là MISS, luồng STANDARD và lần chốt đầu FINALIZE sau xác nhận. PAUSE, INSUFFICIENT, NO_MATCH, MFI-01, SKIP, hỏi, sửa, xem, phát lại và chốt lại đều không cấp lượt. NO_MATCH là kết quả luật, độc lập với MISS của kho tri thức.
2. Đã chốt, có ngữ cảnh đã xác nhận và đủ bằng chứng cho lời giải thích. Không còn câu chờ, đề xuất chờ, bất đồng hoặc lệnh dừng. Đúng chủ, phiên, revision và bản ghim còn hiệu lực.
3. EXPLAIN được bật, người dùng yêu cầu và cho phép diễn giải, có quyền xử lý từng mệnh đề, còn chi phí và chưa đặt lượt. Mặc định tắt. Không dùng số người truy cập làm điều kiện. Dữ liệu thử không có quyền gửi thật.

[Dự thảo triển khai EXPLAIN giả lập](../explain.md) quy định điểm chốt, nguyên nhân không đủ điều kiện và cập nhật quyền trong từng trạng thái.

## 4. Giới hạn cứng

Ghi bản cục bộ và bản chốt trước. Dùng khóa duy nhất (tenant, request_id gốc, EXPLAIN) ở máy chủ trên mọi revision, phiên, thiết bị, worker và phiên bản mô hình. Đặt chỗ nguyên tử UNUSED → RESERVED. Chỉ tiến trình thắng được chuyển RESERVED → DISPATCHED một lần bằng so sánh trạng thái. Kiểm lại quyền và phiên ngay trước bước này. Ghi DISPATCHED trước khi gửi. Mất tiến trình hoặc không rõ kết quả thì đóng lượt. Tách số đặt chỗ, lần chuyển giao, số lần thực sự ra mạng và lần văn bản được dùng. Không reset sau khi chốt lại.

Tắt retry SDK, proxy, chuyển nhà cung cấp, gọi đồng thời dự phòng, sửa bằng mô hình, công cụ và vòng lặp. Một yêu cầu không streaming, một ứng viên. Đề xuất timeout 2,5 giây, tối đa 180 token sinh. Hết thời gian, lỗi, thu hồi hoặc kết quả sai thì kết thúc bằng bản cục bộ còn quyền. Cấm ghi đè revision mới hoặc sử dụng lại lời sinh sau sửa. Nếu chỉ chờ trạng thái, đọc bản đã lưu. Kiểm quyền ở mọi lần đọc. Không giữ hồ sơ đã xóa để phục vụ ngân sách. Khi mất quyền, từ chối trả cả nội dung cũ. Mọi cập nhật sau sửa chỉ dùng mẫu hoặc MATCH hiện hành trong bản ghim.

## 5. Ranh giới tích hợp

OpenAPI 4.4 hiện đóng. Không nhồi mảng mã vào câu chữ hoặc thêm trường giả. QB-C cần hợp đồng phiên bản mới cho issue, selections, quyền sửa, nguồn, ngân sách và lý do hiển thị. Đường cũ chỉ đọc đúng bản ghim cũ. Từ chối lệnh lệch phiên bản. Chưa bật API, crawl, provider hay thay đổi schema sản phẩm trong hồ sơ duyệt này.

## QB-C.2 và phản hồi

Sử dụng [quy tắc lựa chọn](../../004-agent-question-bank/data-model.md) với cùng request và action_ref. Khi người xem sửa dữ kiện, tính lại quyền hỏi và thẻ theo tín hiệu còn hiệu lực. Không thay bản ghim giữa phiên để phát thêm câu. Bản đã thu hồi phải ngừng dùng ngay. Sau mỗi lần áp dụng câu trả lời, ưu tiên hiển thị quyết định của 003. Không trả thông tin riêng, điều kiện nội bộ hoặc phương án giả định dùng để xếp hạng cho LLM.

## 6. Khôi phục đúng phiên ENG03_44

1. Máy chủ xác nhận chủ, tổ chức, thời hạn, trạng thái hồ sơ và bản ghim trước khi trả nội dung. Tách số phiên bản ghi của phiên, revision quyết định và phiên bản lời hiển thị. Đổi cách diễn đạt không tự tạo quyết định mới. Khi mất quyền, không hiển thị cả dữ liệu cũ lẫn mẫu riêng của hồ sơ.
2. Khi phát, lưu định danh lần phát, mã ý, phạm vi việc, câu chữ hoặc tham chiếu bất biến, bộ ghim, thứ tự và revision tại thời điểm phát. Đọc lại ghép đúng lần phát còn mở và quyền hiện tại. Nếu không xác định được đang hỏi việc nào thì tạm khóa trả lời, cho xem lại căn cứ.
3. Gửi trùng cùng lệnh và cùng tập lựa chọn sau chuẩn hóa chỉ trả biên nhận còn quyền. Kiểm trùng mã trước khi chuẩn hóa thứ tự. Lệnh khác từ tab cũ phải đồng bộ lại, không gán cho câu mới. Chốt, hủy, xóa hoặc mất quyền chặn mọi ghi muộn trái trạng thái.
4. Q07 và Q11 chỉ mở khi người xem chủ động và còn quyền. Không nối thành câu chủ động thứ tư. Hướng dẫn PAUSE vẫn hiển thị. Sau rút hoặc sửa, giữ số lần phát và ngân sách ban đầu.

[Phạm vi chứng cứ](../../acceptance44.md) chỉ mô phỏng trạng thái. Giao dịch đồng thời, vòng đời lưu trữ, xóa và phát lại HTTP còn cần kiểm trên hệ thống sau duyệt.
