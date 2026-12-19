# Phân quyền, thời hạn lưu và quy trình xóa

## Hiện thực m11 · Chính sách mẫu

[T021–T024](integration.md) bổ sung thông báo trước upload, snapshot hạn bất biến và tiến độ xóa sau tải lại trang. Chính sách fixture-v1 có hạn dọn 1 giờ, backup 7 ngày và receipt 8 ngày; mọi giá trị là thử nghiệm. Các header Retention-Policy/Retention-Notice xác nhận đúng phiên bản trước đọc multipart web. VERIFIED chỉ xác nhận dọn trực tuyến tại thời điểm nêu trong biên nhận. Lỗi/quá deadline tiếp tục khóa đọc và hiện trạng thái chờ/bị chặn. Kho riêng quét cả tệp muộn sau lần kiểm trước, cập nhật BLOCKED khi còn tệp không dọn được, không gia hạn marker khi retry.

Diễn tập phục hồi chỉ chạy trong namespace thử riêng. Sổ độc lập có chữ ký, instance_id và mốc chụp tối thiểu bằng mốc backup. Khóa API/worker, vô hiệu lease và phiên đăng nhập cũ, áp lại xóa/quyền/role/KB, dọn quá hạn và kiểm filesystem trước READY. Adapter set không ký của bản nền không còn mở được gate. Chính sách cá nhân/production vẫn cần quyết định riêng bên dưới.

## Phần mở rộng tri thức m10

Scan job hết hạn sau 7 ngày, build artifact sau 15 phút, audit/replay workflow sau 8 ngày; purge dọn bằng quyền riêng. Nội dung đã phát hành immutable, đọc luôn kiểm nguồn/hạn/thu hồi; rollback không xóa revocation. Dữ liệu topic chỉ tổng hợp đóng góp còn đồng ý, không tự trở thành thẻ. Nguồn thật cần chốt chính sách riêng trước bật connector. [Thiết kế và bảng quyền](../003-knowledge-release/workflow.md).

[Quan hệ](data-model.md) · [Hợp đồng mở rộng](../contracts-v2.md) · [Ca kiểm](quickstart.md)

## Ai được xem gì

Kiểm theo thứ tự phiên đăng nhập và tổ chức → vai trò đúng miền → quan hệ với tài nguyên → mục đích → phiên bản và hạn. Kiểm lại trước ghi, trước cấp byte và khi phát lại kết quả. Thiếu dữ liệu kiểm quyền thì từ chối. Tài khoản có nhiều vai phải chọn đúng miền làm việc. Quyền quản trị không tự bao gồm quyền đọc hồ sơ.

| Chủ thể | Được truy cập | Từ chối điển hình |
|---|---|---|
| Chủ | Lịch sử của mình, bằng chứng còn hạn, phiên, tự khai, chốt, quyền, kết quả review và xóa | Hồ sơ cùng hash của người khác, gán vai trò, thay điểm |
| case_reviewer | Chỉ ca ASSIGNED cho chính mình, đúng bản chốt, đúng scope còn hiệu lực | Xem trước khi nhận, sau đóng hoặc chỉ có training |
| operator | Danh sách giả danh, trace đã lọc, bộ đếm, tóm tắt theo danh sách cho phép | Tệp, ảnh thu nhỏ, transcript, chat, mật khẩu, xuất toàn bộ ORM |
| editor / reviewer / publisher | Nguồn được phép, mã tổng hợp và công đoạn tri thức theo vai | Tra ngược người đóng góp, duyệt thay, xem hồ sơ cá nhân |
| Worker phân tích | Tệp của job có lease, ghi kết quả một lần qua giao dịch hoàn tất | Đọc tự khai để tính điểm, ghi sau xóa, đổi bản ghim |
| Tiến trình dọn | Danh sách đối tượng phải xóa, biên nhận, kết quả dọn | Cấp lại quyền xem, phục hồi phiên, thay nội dung tri thức |

Cấp quyền truy cập media cho chuyên viên khi hội đủ điều kiện về phân công và hạn tệp. Quyền chat chỉ cho xem câu hỏi và lựa chọn đã xác nhận còn hiệu lực của bản được giao. Lời trên video thuộc media, lời người xem bổ sung thuộc chat. Bản nháp không thuộc hai phạm vi chia sẻ. Dùng quyền hiện tại của hồ sơ với bản chốt đang hoạt động. Mở sửa hủy phân công trước khi nhận lượt mới.

## Rút quyền và đóng góp

1. Khóa hồ sơ, phiên nếu có, rồi consent_heads. So expected_version chung của quyền. Mỗi thay đổi tạo biên nhận nối tiếp. Hai tab cùng version chỉ một thay đổi thắng. Nếu trạng thái đã như yêu cầu thì trả trạng thái và biên nhận gần nhất, không tạo quyền mới.
2. Rút media chặn ngay manifest, thumbnail, transcript, Range và yêu cầu byte tiếp theo. Rút chat chặn bản chiếu hội thoại. Hủy luồng đã mở, yêu cầu UI giải phóng bộ đệm. Khi mất cả hai quyền xem thì hủy review còn mở. Không thể thu hồi byte đã tải xuống.
3. Training chỉ ghi ý định sử dụng. Rút quyền loại khỏi mọi đợt chuẩn bị về sau. Không tự xuất tập dữ liệu và không hứa loại ảnh hưởng khỏi mô hình đã học.
4. Khi chốt có đồng ý share_codes hợp lệ, chọn tối đa một nhóm chủ đề trong danh mục. Không có mã phù hợp thì không tạo dòng. Cập nhật topic_contributions theo R, không cộng theo lượt chốt. Khóa nhóm cũ và mới theo thứ tự ID. Nếu đổi nhóm, giảm nhóm cũ, tăng nhóm mới trong cùng giao dịch. Mở sửa, rút mã, hết hạn hoặc xóa vô hiệu và trừ đóng góp đúng một lần. Nhóm về 0 biến mất khỏi hàng chờ. Kiểm lại điều kiện từ bảng gốc trước khi đọc hoặc xử lý bất đồng bộ. Đối soát định kỳ bằng COUNT DISTINCT R cho hồ sơ đã chốt còn đồng ý.
5. Hàng chờ chỉ là gợi ý điều tra. Tài liệu nguồn độc lập và thẻ đã xuất không mang khóa định danh người góp. Rút đóng góp không tự xóa thẻ có căn cứ độc lập. Nếu phát hiện thẻ chứa dữ liệu riêng, ngừng phục vụ và xử lý qua thu hồi.

## Chính sách lưu đề xuất

Chốt `retention_policy_id` và hạn tuyệt đối tại lúc nhận. Không kéo dài thời gian bằng retry, mở lại, cấp quyền hoặc đổi phiên bản. Bộ kiểm dùng đồng hồ giả. Các hạn thử dưới đây phục vụ kiểm biên, không phải cam kết dành cho người dùng thật.

| Dữ liệu | Mốc tính hạn và hành vi |
|---|---|
| Clip, bản tạm, crop, âm thanh, ảnh XAI, embedding, transcript có nội dung | Theo PRD, dọn ngay khi xử lý xong, đề xuất muộn nhất 1 giờ từ lúc bắt đầu nhận kể cả lỗi. Hủy trước hạn nếu chủ xóa. Không sao lưu tệp tạm. |
| Lời gõ riêng và bí mật | Xử lý trong bộ nhớ để nhận diện lựa chọn rồi loại bỏ. Chặn ghi vào log HTTP, lỗi, trace, hàng đợi, biên nhận và bản xuất. Tệp ASR/OCR nếu cần tạm thì áp hạn media, chỉ giữ phần đã che. |
| Phiên và đề xuất | Hạn cấu hình từ start, không quá hạn hồ sơ. Kiểm thử ở 24 giờ. Hết hạn khóa ghi và hủy đề xuất, không trả câu đang chờ. |
| Hồ sơ, bản chụp, tự khai, chốt, quyền, feedback và review | Hạn từ created_at. Kiểm thử ở 7 ngày. Xóa sớm theo yêu cầu. Sau khi phiên hết hạn chỉ giữ lịch sử chuẩn hóa cần giải thích trong thời hạn đã công bố. |
| Audit, khóa chống lặp và chứng từ xóa | Hạn riêng hữu hạn theo chính sách. Khóa lặp phủ ít nhất khoảng retry đã công bố. Chứng từ xóa tối thiểu phủ cửa sổ khôi phục bản sao. Dùng mã giả danh, loại liên kết nhận diện khi không cần nữa. |
| KB và registry | Vòng đời theo quyền nguồn, hạn phát hành, thu hồi và yêu cầu tái hiện. Không chứa clip riêng hoặc tự khai. |

**Tác động UX** · Mặc định video có thể đã dọn trước khi người dùng nhờ chuyên viên. Trả trạng thái hết hạn và cho xem tóm tắt hoặc chat nếu còn quyền. Không nhận review chỉ có media đã mất. Nếu ca đang xử lý mất nguồn xem cuối cùng, hủy với lý do không còn tài liệu. Muốn kéo dài lưu để phục vụ review cần một chính sách và luồng đồng ý riêng trước khi mở tính năng đó. Không âm thầm giữ tệp cho đủ chức năng UI.

## Xóa có thể kiểm chứng

- **Nhận xóa** · Kiểm chủ dưới khóa R. Ghi deleted_at, vô hiệu lease, hủy review, thu hồi quyền và đóng góp, loại khỏi chỉ mục phục vụ, ghi deletion_jobs và outbox trong một giao dịch. Trả 202 sau commit. 202 chưa xác nhận dọn xong. Mã biên nhận và tham chiếu khóa DELETE đã băm có khóa cho phép kiểm tra trùng trong thời hạn quy định.
- **Dọn** · REQUESTED → PURGING → VERIFIED. Inventory riêng bao phủ tệp đang tải dở, thư mục worker, dẫn xuất, cache, chỉ mục, bản sao đọc, payload sự kiện, dữ kiện và hồ sơ. Xóa đối tượng trước khi bỏ tham chiếu. Kiểm lại cả bản ghi phát sinh muộn. Nếu lỗi, chuyển RETRY_WAIT có lịch thử hữu hạn rồi BLOCKED có cảnh báo. Không mở khóa đọc khi dọn thất bại.
- **Khôi phục** · Giữ sổ xóa tối thiểu độc lập với bản sao phục hồi. Cô lập môi trường khôi phục, phát lại sổ và các thu hồi quyền/KB mới hơn bản sao, loại dữ liệu quá hạn, đối soát rồi mới mở lưu lượng. Chưa đối soát được thì tiếp tục chặn. Tách mốc dọn trực tuyến và thời điểm bản sao cuối hết hạn trong báo cáo.
- **Bằng chứng** · Lưu mã công việc, loại kho, số đối tượng còn sót, mốc kiểm, trạng thái và mã lỗi. Kiểm cả trường hợp worker cũ ghi tệp tạm sau hủy. Dùng quét đối tượng mồ côi theo mã job và hạn độc lập. Không đưa tên tệp hay đường dẫn kho vào log vận hành.

## Điều kiện trước nhận tệp cá nhân · 009 T022–T023

Chủ sản phẩm và người phụ trách dữ liệu ghi quyết định cho mỗi loại dữ liệu ở bảng trên, gồm phiên bản, căn cứ dùng, thời điểm bắt đầu, hạn tối đa, bản sao cuối và người xử lý khi dọn trễ. Hạn 1 giờ, 24 giờ và 7 ngày chỉ dùng thử. Khi chưa có quyết định, giữ chế độ mẫu. Clip nghiên cứu có quyền được kiểm riêng trong kho cô lập theo điều kiện của nguồn.

- Trước khi truyền byte đầu tiên, hiển thị phiên bản thông báo và chính sách, mốc tính hạn, phần được giữ sau khi dọn và cách xóa. Nếu thiếu hoặc thay đổi chính sách, dừng gửi và yêu cầu xem lại. Lúc tiếp nhận ghi phiên bản đã áp dụng và hạn tuyệt đối. Không dùng quyền training để thay thế.
- DELETE trả 202 cùng Receipt. Đề xuất đọc tình trạng riêng bằng mã biên nhận và phiên đúng chủ, kể cả sau khi hồ sơ biến mất. Chỉ trả trạng thái, thời hạn dọn, mốc cập nhật và mã lỗi đã lược. Ngoài phạm vi hoặc hết hạn biên nhận trả 404. Không mở lại GET hồ sơ. Bổ sung hợp đồng máy đọc và ca kiểm trước bật.
- REQUESTED, PURGING và RETRY_WAIT đều đang xử lý. BLOCKED hoặc quá deadline cần thông báo tồn đọng và cảnh báo vận hành. VERIFIED xác nhận dọn trực tuyến sau đối soát. Hiển thị riêng mốc hết hạn bản sao cuối. Thử lỗi kho, retry, phát lại DELETE và phục hồi bản sao từ trước khi xóa. Không báo đã dọn xong dựa trên 202.

## Dữ liệu vận hành m08

[008](../008-system-monitoring/integration.md) chỉ lưu tham chiếu giả danh và số đo có kiểu. Event có ca không vượt expires_at của ca; từ chối trước mã giữ bảy ngày trong chế độ thử; heartbeat giữ một ngày. Retry không kéo dài event cũ hoặc hồ sơ. Channel xóa CASCADE theo ca. Purge dọn event/heartbeat hết hạn, đọc trace kiểm lại ca còn hạn và chưa xóa trước trả. Không giữ tên tệp, transcript, dữ kiện, prompt hoặc lời nhập trong nguồn đo. Chưa thay quyết định retention cần có trước nhận tệp cá nhân.
