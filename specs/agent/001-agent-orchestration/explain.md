# Agent 001 · Điều phối EXPLAIN

## AUTO_MISS với FLEX_V1 · Đã duyệt phạm vi local

[Các quyết định còn mở](../review-vee-v2.md) · [Giao dịch, chốt và tương thích](implementation-review.md).

Tại cập nhật đầu tiên thỏa [điều kiện Orchestrator](orchestrator.md#điều-kiện-tự-động), 001 tự giữ một lượt cho hồ sơ mà người dùng chưa cần chốt. 003 đã chọn VERIFY. 005 đã trả MISS/NO_CARD. Nếu còn thiếu căn cứ ảnh hưởng hướng dẫn, 004 hỏi trước theo ngân sách. Khi đã khớp thẻ thì chỉ dùng hướng dẫn có sẵn. Khi PAUSE phải cảnh báo ngay.

001 khóa revision và tập 2–6 căn cứ cùng việc, ít nhất một CONFIRMED. Dữ kiện người dùng nhập tự do chỉ có hiệu lực sau xác nhận. 001 chuyển các bí danh và mã nghĩa cho [006 sinh lời giải thích linh hoạt](../006-agent-response-templates/explain.md#diễn-giải-linh-hoạt). Chỉ xét điều quan sát trực tiếp đã kiểm trong video và lời người dùng xác nhận. Một tín hiệu dẫn xuất từ chính câu trả lời không được đếm hai lần. Nếu toàn bộ hành vi mới chưa có cách biểu diễn tin cậy, trả V2 và nêu giới hạn.

Khóa dùng chung mọi chế độ. Hợp đồng mới thay mốc chốt, lựa chọn thủ công và cách lưu mã câu trong pilot. Tự chuyển giao sau commit, giữ hạn 3 giây từ đặt lượt, 2,5 giây từ giao, dùng hạn đến trước. Chốt không tạo thêm lượt. Mở sửa, rút hoặc thay căn cứ cần thiết làm mất hiệu lực phần sinh. [Giao dịch, lỗi và tương thích](contracts/orchestrator-local.md) · [24 ví dụ](scenarios.md) · [Cảnh báo theo Rule](risk-score.md)

## Đối chứng EXPLAIN sau khi chốt

**Pilot đã duyệt ngày 22/12/2026.** Các mục sau mô tả hành vi m17.

[Phiếu duyệt và ca nghiệm thu](../review-explain.md) · [Hợp đồng điều phối hiện có](contracts/orchestration.md) · [Kiểm lời giải thích của Agent 006](../006-agent-response-templates/explain.md)

## Kết quả người dùng nhận được

Vee hiện kết quả kỹ thuật và hướng dẫn V2 theo luồng hiện tại. Khi người dùng có đủ dữ kiện và chọn **Giải thích thêm** lúc chốt lần đầu, Vee có thể bổ sung tối đa ba câu nói rõ căn cứ của quyết định. Hướng dẫn V2 vẫn đọc được ngay trong lúc bổ sung. P1, hành động, trình tự hướng dẫn, ngân sách hỏi và dữ kiện đã lưu do backend quản lý. Mọi hồ sơ giới hạn một lần đặt chỗ EXPLAIN, kể cả khi dùng nhiều tab hoặc thiết bị.

## Điều kiện xét lượt

| ID | Kiểm trước khi đặt chỗ | Kỳ vọng khi không đạt |
|---|---|---|
| EX001-01 | Đúng chủ và tổ chức. Hồ sơ còn hạn, chưa xóa. Phiên, bản ghim, căn cứ và revision còn hiện hành. | Mất quyền xem thì từ chối trả hồ sơ. Xung đột phiên bản dùng xử lý của phiên Vee. |
| EX001-02 | Luồng STANDARD. Lệnh chốt đầu tiên thực sự được lưu. Trước lúc chốt đã xử lý câu và đề xuất đang chờ, không có lệnh dừng hoặc căn cứ mâu thuẫn. Đã có ngữ cảnh người dùng xác nhận cùng thao tác. | Giữ luồng cục bộ. Đóng câu khi chốt không biến câu chưa trả lời thành đủ điều kiện. |
| EX001-03 | Kết quả hành động chính là VERIFY. Tra kho theo đúng bản ghim trả MISS thật do chưa có thẻ phù hợp. Có 2–6 mệnh đề hợp lệ cho cùng thao tác, ít nhất một mệnh đề do người dùng xác nhận và đủ căn cứ cho lý do của VERIFY. | PAUSE, INSUFFICIENT, NO_MATCH, MFI-01, SKIP đều dùng V2. MATCH dùng mẫu và thẻ. HINT chỉ dùng cho bước hỏi còn hợp lệ. Thiếu căn cứ, ERROR, QUARANTINE và REVOKED dùng V2. |
| EX001-04 | Khi chốt, người dùng chủ động chọn giải thích thêm. Chế độ giả lập được bật và phép thử có cấu hình ngân sách. Nếu sau này có chế độ gọi thật được duyệt, còn phải có xác nhận riêng cho phép gửi dữ liệu, quyền trên từng mệnh đề và hạn mức còn đủ. | Giữ V2. Chọn giải thích local, quyền hiển thị thẻ và quyền gửi ra ngoài là ba trạng thái riêng. |
| EX001-05 | Hồ sơ gốc chưa từng đặt chỗ EXPLAIN. | Đọc hướng dẫn hiện tại. Đọc lại, gửi lại lệnh, mở sửa, chốt lần sau và đổi mô hình không cấp thêm lượt. |

**MISS** là kết quả tra cứu KB thành công mà không có thẻ phù hợp. **NO_MATCH** là hành động do luật chọn. Để phân biệt MISS với thiếu dữ kiện, lỗi kho và thẻ đã bị thu hồi, phần tích hợp sau duyệt cần nhận trạng thái tra cứu có mã rõ ràng. Trường `knowledge: null` của Vee V2 hiện tại không đủ để cấp lượt. Thiếu trạng thái tin cậy thì trả V2.

## Thao tác của người dùng và vòng đời lượt

1. Tùy chọn giải thích đi cùng lần chốt đầu tiên và mặc định tắt. Nếu không đủ điều kiện, người dùng vẫn chốt bình thường. Gửi yêu cầu giải thích sau khi đã chốt chỉ đọc kết quả hiện tại theo quyền. Yêu cầu ở tab thứ hai không thể bổ sung vào một lần chốt đã thành công.
2. Backend lưu lần chốt và bản V2, sau đó mới cho phép chuyển giao. Việc kiểm cổng và đặt chỗ dùng ảnh chụp quyết định vừa chốt, khóa chống lặp theo tổ chức, hồ sơ gốc và mục đích EXPLAIN. Nếu cần tách giao dịch, bản ghi đã chốt phải chỉ rõ có đủ điều kiện và đã yêu cầu ở lần đầu để tránh cấp lượt theo trạng thái mới khi công việc đến muộn. Người dùng có thể xem V2 ngay sau commit.
3. Chỉ tiến trình thắng quyền chuyển `RESERVED → DISPATCHED` được giao đúng một yêu cầu. Kiểm lại quyền, công tắc, trạng thái dữ kiện, phiên bản và thời hạn ở sát điểm chuyển giao. Đánh dấu chuyển giao trước khi gửi. Nếu tiến trình chết hoặc không rõ đã gửi chưa, đóng lượt về V2. Không gửi lại, không đổi nhà cung cấp, không phát yêu cầu dự phòng song song, không streaming hay gọi công cụ.
4. Sau khi Agent 006 kiểm đầu ra, backend chỉ gắn phần bổ sung nếu lần chốt, revision hướng dẫn, phạm vi việc, căn cứ và quyền còn khớp. Mở sửa, đổi căn cứ trọng yếu, thu hồi, xóa, hết hạn hoặc tắt EXPLAIN làm kết quả cũ mất hiệu lực. Nếu vẫn có quyền xem, dựng V2 hiện hành. Nếu mất quyền xem, trả lỗi truy cập như phiên Vee.
5. Đọc lại và phát lại lệnh trả bản hiện hành đã kiểm quyền, kể cả phần bổ sung từng được chấp nhận. Không gọi lại bộ sinh. Xóa hồ sơ thì xóa dữ liệu phụ thuộc theo vòng đời hồ sơ. Ngân sách không tạo lý do để giữ hồ sơ đã xóa.

| Trạng thái đề xuất | Ý nghĩa |
|---|---|
| `UNUSED` | Chưa đặt. Nếu lần chốt đầu không đạt cổng thì hồ sơ không có cơ hội mới ở lần chốt sau. |
| `RESERVED` | Một lượt đã giữ cho snapshot lần chốt đầu. Lượt vẫn tính nếu công việc hủy trước gửi. |
| `DISPATCHED` | Một tiến trình đã nhận quyền chuyển giao. Mạng thật, nếu được duyệt sau, được đếm riêng. |
| `ACCEPTED` | Đầu ra đúng hợp đồng và được gắn với snapshot còn hiệu lực. Chỉ tính **đã dùng** sau lần đầu thực sự trả nội dung cho người có quyền. |
| `FALLBACK` | Đóng lượt và giữ V2. Ghi mã nguyên nhân như `TIMEOUT`, `SCHEMA_INVALID`, `STALE_REVISION`, `SOURCE_REVOKED` hoặc `DISPATCH_UNKNOWN`. |
| `DENY` | Hồ sơ hoặc phiên mất quyền xem. Từ chối trả cả V2 lẫn phần bổ sung riêng của hồ sơ. |

## Dữ liệu nội bộ và giao diện

| Bản ghi | Trường tối thiểu đề xuất |
|---|---|
| Ảnh chụp lần chốt | Mã hồ sơ gốc và tổ chức nội bộ, mã lần chốt, revision hướng dẫn, mã thao tác, bản ghim Vee/KB/mẫu, hành động, lý do tra cứu, tập mệnh đề và phiên bản căn cứ. |
| Lượt EXPLAIN | Khóa duy nhất của hồ sơ, trạng thái, cờ giả lập, phiên bản hợp đồng và cấu hình, mốc đặt/giao/hết hạn, mã kết quả, chỉ số thời gian, đặt chỗ/giao/ra mạng/đã dùng và chi phí khi áp dụng. |
| Phần bổ sung hiển thị | Mã câu đã duyệt và tham chiếu căn cứ nội bộ. Render lại bởi 006. Không lưu phản hồi thô từ bộ sinh hoặc dữ liệu riêng trong log, xác minh lại phụ thuộc trước khi trả. |

V2 vẫn hiển thị trong lúc chờ. Giao diện có thể hiện dòng **Đang chuẩn bị giải thích thêm** và báo một lần khi có nội dung. Lỗi hoặc hết thời gian trả về lời dẫn hiện tại, không hiện nút **Thử lại** cho EXPLAIN. Cảnh báo PAUSE mới đến được ưu tiên ngay. Bản duyệt này đề xuất hợp đồng có phiên bản riêng cho phần bổ sung, giữ nguyên hợp đồng ENG03 v4.4. Phần `explanation_calls` đã dự trữ ở migration m04 gắn với quyết định của giao thức cũ. Kế hoạch sau duyệt phải đối chiếu quan hệ đó với phiên Vee hiện tại trước khi chọn mô hình lưu trữ.

## Hạn mức và nghiệm thu

- Đề xuất chốt xử lý trong **3 giây kể từ khi bản V2 đã chốt**, gồm chờ, chuyển giao và kiểm đầu ra. Từng lượt bộ sinh tối đa **2,5 giây**, dùng mốc đến trước. Phản hồi tại hoặc sau hạn bị loại. Giới hạn **180 token đầu ra** dành cho adapter có bộ đếm token trong giai đoạn được duyệt. Lượt giả lập kiểm giới hạn câu, ký tự và thời gian theo hợp đồng 006.
- Đối chiếu M001-01–04. Báo số hồ sơ sai cổng, trùng đặt, trùng giao hoặc gửi mạng trên toàn bộ ca và nhóm đủ điều kiện. Mục tiêu 0 cho từng lỗi. Báo riêng số hồ sơ đủ điều kiện, đã đặt, đã giao, ra mạng, được dùng, fallback và từ chối quyền. P95 tới hành động đầu so V2 đề xuất không tăng quá 10%, PAUSE không chờ EXPLAIN.
- Bộ kiểm có thể dựng cờ quyền mô phỏng để đi qua cả nhánh cho phép và từ chối. Các cờ đó thuộc fixture, không phải giấy chấp thuận gửi thật. Giả lập local chỉ dùng dữ kiện mẫu, mọi lượt ra mạng và chi phí bên ngoài bằng 0. Nếu đề xuất gọi thật ở lượt duyệt khác, cần chốt nhà cung cấp và phiên bản mô hình, điều khoản lưu và dùng lại dữ liệu, vùng xử lý, chi phí/lượt, trần tổng, chính sách dừng, vai trò phụ trách, xóa và quy trình sự cố. Trạng thái mở mặc định tắt. Không tự động nâng từ chế độ giả lập.

Phiên local đang chạy dùng hồ sơ mẫu 01 với chủ đề Thanh toán, snapshot KB rỗng EXPLAIN_PAY_V1 và lời khai Q10. Điểm lưu trên clip này là 79%. Ví dụ 38% trong phiếu duyệt là fixture thiết kế riêng. Lượt hiện tại lưu bảng EXPLAIN riêng trên m17 của cơ sở dữ liệu thử.

[Ca nghiệm thu cụ thể](../review-explain.md#ca-nghiệm-thu) · [M001 hiện hành](../metrics.md#m001)
