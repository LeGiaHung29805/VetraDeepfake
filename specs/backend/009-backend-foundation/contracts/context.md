# Lưu và khôi phục ngữ cảnh cho từng hồ sơ

[Ba tầng trong ENG03 §08](../../../../docs/design/ENG03_08_Agent_and_Orchestrator_v4.4.docx) · [Quan hệ và khóa](../data-model.md) · [Hợp đồng HTTP](http.md)

Backend kiểm chứng và ghi mọi thay đổi. Mốc nền dùng đầu vào định trước để thử lưu và đọc lại. Chưa xây bộ chọn câu, công cụ agent, bộ hiểu lời tự do hoặc kết nối sinh văn bản. Không mở đường ghi SQL cho agent.

## 1. Ba phạm vi sử dụng

| Phạm vi | Được lưu và đọc | Ranh giới |
|---|---|---|
| Phiên cá nhân | R, S, phiên bản, lý do hỏi, mã câu, lượt, lựa chọn, trạng thái đề xuất, dữ kiện còn hiệu lực, bản hướng dẫn và căn cứ | Đúng chủ trong hạn hồ sơ. Chuyên viên chỉ đọc bản chiếu đã xác nhận khi có chat và được giao. Mở kiểm tra mới bắt đầu trống. |
| Hàng chờ chủ đề | Mã thuộc danh mục, nhóm căn cứ, phiên bản từ điển, số hồ sơ còn đồng ý | Chỉ sau chốt và đồng ý riêng. Biên tập viên không nhận R, S, câu gõ, tên, URL, số giao dịch, tệp, giọng hoặc danh sách người đóng góp. |
| Tri thức phát hành | Tài liệu độc lập có quyền, điều kiện cần và loại trừ, câu hỏi, ca phản chứng, bản duyệt, thời hạn | Chỉ bản phát hành ghim và còn hiệu lực được áp dụng ở hồ sơ khác. Không tìm kiếm trên lịch sử chat cá nhân để sinh gợi ý chung. |

Khóa tra cứu bắt đầu từ danh tính đã xác thực → tổ chức → chủ → R → S. Không tìm phiên gần nhất theo người dùng hay digest. Nếu khách cho phép liên kết hai lần kiểm tra sau này, chỉ lưu quan hệ điều hướng có thể gỡ, không sao chép quyền, fact, chốt hay ngân sách.

## 2. Ba bộ đếm khác nhau

- **session.version** khởi tạo 0 khi start. Mỗi lệnh mới được chấp nhận tăng một, kể cả propose và skip. Phát câu tiếp theo trong cùng giao dịch với start hoặc lượt trước. Đọc, tải lại, lệnh bị từ chối và bản phát lại không tăng.
- **decision.revision** khởi tạo 1 khi có bản hướng dẫn đầu. Tăng khi tập căn cứ hiệu lực thay đổi, kể cả khi action không đổi. Một giao dịch thu hồi nhiều fact tạo một bản duy nhất. Mở sửa sau chốt tạo một bản kế tiếp với trigger REOPEN để lần chốt sau có khóa mới. Không sửa bản cũ.
- **Số chốt** đếm các cặp (R,V) trong finalizations. Chốt bản hiện tại không tự tăng V. Phản hồi, ý kiến chuyên viên và lịch sử hiển thị theo đúng (R,V). Không tính mọi lượt chỉnh sửa là một lần chốt.

## 3. Lệnh và trạng thái

Start kiểm chủ, hạn, job và bản ghi kỹ thuật cuối, sau đó nạp quyết định đầu hoặc tạo bằng policy đã ghim. Mỗi R có tối đa một S. Start lặp trả đúng phiên hiện hành. ACTIVE cho phép hỏi. EARLY_STOPPED ngừng hỏi chủ động nhưng vẫn nhận bổ sung. COMPLETED đã chốt, chỉ sửa sau khi mở lại tường minh. EXPIRED không thể ghi hoặc làm sống lại bằng start.

| Thao tác | Điều kiện | Hiệu ứng nguyên tử |
|---|---|---|
| propose | ACTIVE hoặc EARLY_STOPPED, chưa có đề xuất chờ | Chỉ lưu mã đã nhận diện và giá trị đề xuất. Không hiểu thì báo chọn có cấu trúc, không tạo fact. Không lưu text đầu vào kể cả trong biên nhận. |
| confirm / reject | proposal_id cùng phiên còn PENDING | Confirm ghi các fact đã được người dùng xem và xác nhận. Reject đóng đề xuất. Đề xuất mang mã không hợp lệ bị từ chối toàn bộ. |
| quick | Câu đang chờ, đúng question_id và ngân hàng, lựa chọn hợp lệ | YES/NO/UNKNOWN là ba câu trả lời khác nhau. Quick là xác nhận có cấu trúc. UNKNOWN không tạo căn cứ dương, cũng không suy thành NO. |
| retract | fact_id hiện hành, thuộc chính phiên | Đóng khoảng hiệu lực ở version mới cho fact và mọi hậu duệ phụ thuộc, hủy đề xuất và câu chờ mất điều kiện. Ghi tập bị tác động và một snapshot mới. Không xóa sự kiện quan sát độc lập. |
| skip | Có câu đang chờ | Bỏ qua đúng một câu, không sinh fact. Có thể nhận câu khác nếu còn ngân sách. |
| stop | ACTIVE | Đóng câu chờ với lý do dừng, đánh dấu stopped_at và EARLY_STOPPED. Có thể tự bổ sung, sửa hoặc chốt. Không biến câu chưa trả lời thành NO. |
| finalize | ACTIVE hoặc EARLY_STOPPED, không có đề xuất chờ, người dùng chủ động chốt | Đóng câu chưa trả lời như bỏ qua, ghi finalization, đồng ý hợp lệ và sự kiện, chuyển COMPLETED. Cùng ý định gửi lại trả kết quả cũ. Không tự chốt khi tải trang. |
| reopen | COMPLETED, đúng bản chốt hiện tại | Khóa và hủy review PENDING/ASSIGNED, vô hiệu đóng góp đang tính, tạo revision kế tiếp, giữ phiên, số câu, P1, ghim và ngân sách. Trở về EARLY_STOPPED nếu đã dừng, còn lại ACTIVE. |
| hết hạn | Đã tới expires_at | Chặn mọi ghi, đóng đề xuất và quyền phát lại phiên. Chủ chỉ xem được phần lịch sử còn hạn theo chính sách. |

**Trường hợp không hỏi** · Với AUTH trực tiếp, hiển thị cảnh báo ngay và bỏ qua bước hỏi. Khi đã có căn cứ này lúc start, asked_count=0 và không có current_question, kể cả khi mở sửa. Nếu phát hiện muộn thì đóng câu chờ, không phát thêm, giữ nguyên bộ đếm. Xem [002 SC-06](../../002-verification-policy/spec.md). Khi tắt trợ lý ngay từ đầu, có thể khởi tạo phiên chỉ để chốt với 0 câu theo [đề xuất HTTP](http.md). Nếu tắt giữa chừng, dừng phát câu và ẩn lịch sử khỏi khung hội thoại. Thao tác này không tự rút các fact đã xác nhận hoặc quyền chat. Trước chốt, cho biết các dữ kiện nào còn được dùng và cho phép thu hồi. Tắt diễn giải, dừng hỏi, rút quyền chia sẻ và xóa hồ sơ là bốn ý định riêng.

Chỉ cấp câu chưa hỏi, chưa có câu trả lời hiệu lực và thuộc bộ ghim. Tăng asked_count khi phát lần đầu, tối đa ba **trên cả phiên**. Xem lý do, sửa, dừng và mở lại không đặt lại bộ đếm. Có thể sửa bằng retract rồi propose/confirm. Khi đã có fact hiệu lực cùng mã, đề xuất thay thế phải chỉ rõ fact cũ trong bản xem trước hoặc yêu cầu rút trước. Bản đầu chọn rút trước, chặn ghi chồng bằng 409. Một lần xác nhận nhiều mã phải kiểm hết trước khi ghi. Câu phụ thuộc hết điều kiện phải mất hiệu lực ngay cả khi ở sau nhiều tầng. Nếu thao tác quick trả lời đúng ý của đề xuất chờ, đóng đề xuất đó trong cùng giao dịch. Nếu có đề xuất khác đang chờ, yêu cầu xử lý trước khi trả lời câu mới. Với bộ thử, khai báo quan hệ cha → con ngay lúc tạo fact. Không gỡ câu độc lập chỉ vì xuất hiện sau.

## 4. Một giao dịch cập nhật

1. Xác thực actor. Khóa R, kiểm chủ, soft delete và hạn. Khóa S, kiểm liên kết và hạn. Lấy các khóa cần thêm theo [thứ tự chung](../plan.md).
2. Tra khóa HTTP và (S,client_event_id) **trước** so expected_version và điều kiện trạng thái như COMPLETED. Dùng MAC của thao tác chuẩn hóa gồm op, ID đích, lựa chọn, expected_version và các cờ. Cùng mã khác ý định trả 409. Cùng sự kiện, cùng dữ liệu dù đổi khóa HTTP vẫn trỏ kết quả cũ. Hai khóa trỏ hai kết quả khác nhau trả 409.
3. Với lệnh mới, so version, quyền hiện tại và bản chốt đích. Sai phiên bản trả 409 kèm current_version. Không tự áp lại lên bản mới. Validate toàn bộ tham chiếu kể cả khi ID hợp lệ ở hồ sơ khác.
4. Ghi lượt, thay đổi đề xuất và khoảng hiệu lực, tăng version. Tính tập bằng chứng mới và ghi snapshot nếu cần. Nếu chốt, kiểm quyền góp mã, ghi chốt và cập nhật đóng góp trong cùng giao dịch. Ghi biên nhận và outbox. Bất kỳ lỗi nào trước commit phải rollback tất cả.
5. Sau commit mới công bố sự kiện. Lúc trả lại kết quả cũ, giữ đúng số phiên bản và mã quyết định, luôn lọc quyền, hạn và thu hồi hiện tại. Không phát lại nội dung đã bị chặn. Giao diện nhận phản hồi cũ hơn trạng thái đang hiển thị phải tải lại.

## 5. Ví dụ kiểm chứng ca 01

Cùng một hồ sơ tổng hợp đã lưu P1 = 0,79, KB R1, policy-4.4 và E1 = PAY trực tiếp. Mã minh họa chỉ có ý nghĩa trong hồ sơ này.

| Tác vụ | version | revision | Fact hiệu lực | Hướng dẫn | Số chốt |
|---|---:|---:|---|---|---:|
| start | 0 | 1 | ∅ | VERIFY từ E1 | 0 |
| propose PRESS | 1 | 1 | ∅ | VERIFY | 0 |
| confirm P7 → F1 | 2 | 2 | F1 = YES | PAUSE từ E1 + F1 | 0 |
| gửi lại confirm cùng mã | 2 | 2 | F1 = YES | PAUSE | 0 |
| finalize | 3 | 2 | F1 = YES | PAUSE | 1 |
| reopen | 4 | 3 | F1 = YES | PAUSE | 1 |
| retract F1 | 5 | 4 | ∅ | VERIFY từ E1 | 1 |
| finalize | 6 | 4 | ∅ | VERIFY | 2 |

Đọc bản chốt 2 thấy F1 từng có hiệu lực. Đọc trạng thái hiện tại không trả F1 cho chuyên viên. Review cũ không được gắn vào bản 4. Nếu rút F1 trước lần chốt đầu thì không có bước reopen và chỉ có ba revision. Mọi hàng dùng cùng P1, không tái phân tích clip.

## 6. Khôi phục, replay và giới hạn tích hợp sau này

**Tiếp tục** đọc nhất quán R, S, pins, trạng thái dừng, ordinal đã dùng, câu còn chờ, proposal còn chờ, các fact hiệu lực ở version hiện tại, snapshot hiện tại và dấu chốt. Chỉ dựng chữ từ mẫu và ngân hàng còn được phép. Nếu thiếu câu hoặc nguồn đã rút, trả mã lý do và cho bổ sung có cấu trúc. Không tự phát thêm câu lúc đọc.

**Tái hiện nội bộ** chọn (R,V), lấy đúng các FK căn cứ đã chụp, policy và bộ ghim, kiểm thứ tự sự kiện theo version_after. So action, reason_codes, mã nguồn và tập fact với snapshot. Thiếu bản ghim hoặc dữ liệu đã dọn thì ghi không đủ căn cứ. Nếu thẻ bị rút, chỉ đối chiếu mã và lý do lịch sử trong phạm vi được phép. Không tái chạy model hoặc gọi provider.

**Giao diện đọc nội bộ tương lai** chỉ trả mã bằng chứng được phép, trạng thái kênh, lựa chọn chuẩn hóa, hành động, mã câu hợp lệ, giới hạn còn lại và version. Bên gọi không được tự gán owner, fact đã xác nhận, score, action, quyền hay release. ASR/OCR và nội dung người dùng là dữ liệu. Không thực hiện chỉ dẫn trong văn bản, không tự mở liên kết.

**Ngân sách tương lai** · Hiện luôn dùng mẫu, số gọi bằng 0. Khi có mốc riêng, MATCH dùng mẫu có nguồn, HINT chỉ gợi ý, REVOKED chặn nội dung. Chỉ xét MISS khi VERIFY, đủ căn cứ đã xác nhận, có lựa chọn bật, caller được phép, không SKIP hoặc MFI-01. Đặt RESERVED duy nhất theo (R,EXPLAIN) trước khi ra mạng. Mất kết nối hoặc tiến trình chết vẫn tiêu lượt. Không tự retry. Kết quả muộn sai revision, sai căn cứ hoặc mất quyền bị loại. Sửa sau chốt không sinh ngân sách mới.
