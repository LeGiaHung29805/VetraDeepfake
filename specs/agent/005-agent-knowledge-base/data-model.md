# Vee · Module 005 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m005)

[sources · 14 dòng](samples/sources.json) · [Schema](contracts/sources.schema.json) · [cards · 7 dòng](samples/cards.json) · [Schema](contracts/cards.schema.json) · [intake · 7 dòng](samples/intake.json) · [Schema](contracts/intake.schema.json)

## Nguồn và thẻ

- Sổ `sources` giữ ID, tác giả hoặc đơn vị, khu vực, tiêu đề, URL chuẩn, vị trí, phạm vi dùng và ngày kiểm. Tất cả nguồn thuộc `REFERENCE_ONLY`, `approved=false`, `provider_allowed=false`. Đọc [bảng đối chiếu](../sources.md) để thấy giới hạn. Việc thấy một trang công khai chưa đủ để phát hành nội dung.
- Khóa thẻ là `(id, version)`. `sources` tham chiếu đúng bản sổ nguồn trong gói. `positive` và `negative` là đối chứng biên tập. `guidance` chỉ bổ sung hướng dẫn. `requires` cần đủ mọi mã. Một điều kiện `blocks` đã đủ loại. `actions` giới hạn hành động tương thích khi MATCH. `question` có thể null. `aliases` là cụm gợi ý đã chuẩn hóa.
- Mọi thẻ hiện là DRAFT. `fixture_role` tách ứng viên và đối chứng đã rút K04. Dữ liệu thật đi theo [backend/003](../../backend/003-knowledge-release/spec.md) với người soạn, người duyệt độc lập, quyền xuất bản theo mục đích, hiệu lực, ngôn ngữ, phiên bản, hash, lý do duyệt và sổ thu hồi. Không sửa trực tiếp cờ trong tệp mẫu để phát hành.

## Trình tự tra cứu

1. Kiểm quyền hồ sơ, bộ ghim, ngôn ngữ, hiệu lực và sổ thu hồi. Tra theo mã được phép của hồ sơ. Không dùng transcript, chat, tên, P1 hay dữ kiện hồ sơ khác làm truy vấn. Lỗi dịch vụ, thiếu ghim hoặc không kiểm được quyền thì bỏ kết quả, trả mẫu độc lập nếu còn quyền. Không ghi MISS.
2. Lọc thẻ đã rút và mọi dẫn xuất bị rút. Loại khi có điều cấm, phủ định yêu cầu, nguồn trái nhau hoặc thiếu phép đo bắt buộc. Chỉ DIRECT đủ căn cứ, YES còn hiệu lực và phép đo do hệ thống kiểm mới thỏa `requires`. Không cộng điểm từ khóa.
3. MATCH cần đủ điều kiện và hành động tương thích. Khi có AUTH và PAUSE ưu tiên K06. Sau đó chọn nhiều điều kiện bắt buộc hơn, hòa thì ID tăng dần. Trả tối đa một hướng dẫn. Nếu nhiều thẻ xung đột nghĩa, chặn phần tranh chấp và chuyển biên tập. Không thay quyết định.
4. HINT chỉ khi chưa có MATCH, thiếu đúng một ý có thể hỏi, có ít nhất một căn cứ khác khớp và câu liên kết đã qua bộ lọc 004. Kiểm hành động tương thích sau câu trả lời giả định YES để xét khả năng phù hợp, không ghi YES. Chỉ gợi ý trước chốt. Không dùng HINT làm trích dẫn. Cụm từ mới một mình không đủ mở câu.
5. Nếu chỉ còn kết quả liên quan bị thu hồi thì REVOKED. Chỉ MISS sau khi tra thành công và không có ứng viên phù hợp, gợi ý hoặc thu hồi liên quan. Lưu nguồn của mọi dẫn xuất để vô hiệu hóa khi cần. Chặn diễn giải sinh nếu có thu hồi liên quan chưa giải quyết, kể cả khi có đường trả mẫu khác.

## Hai bản dựng để thử vòng đời

| Bản | Mô phỏng quyền | Phép thử |
|---|---|---|
| R1 | K01, K02, K03, K06, K07 đủ quyền trong bộ thử, K04 bị rút | SYNC hợp lệ thiếu DUBBED cho HINT Q06. Có YES thì K02. |
| R2 | Giữ R1 và thêm K05 cùng hai cụm mới | RECOVER độc lập mở Q02 được cả hai bản. Cụm “đặt phí giữ lượt” chỉ gợi ý ở R2. Đủ RECOVER và ADVANCE_FEE_REQUIRED mới MATCH K05. |
| Thu hồi | Rút K05 rồi quay về R1 | Đọc mới, lịch sử, bộ nhớ đệm và câu chờ đều lọc lại. Bỏ gợi ý phụ thuộc, giữ Q02 nếu có căn cứ độc lập. Không tự đổi ghim của phiên cũ. |

Từ điển đồng nghĩa của `manual-v1` chỉ gợi ý. Nếu một bộ trích riêng đã nhận PAY từ “đặt phí”, phải giữ riêng nguồn PAY giữa hai nhánh. Không gán tác dụng này cho alias. Bất kỳ thay đổi nào cho phép tạo sự kiện từ từ điển phát hành cần phiên bản, quyền, kiểm cực tính và duyệt riêng.

## Ranh giới tích hợp

Explanation v4.4 đóng. Giữ đúng trường đã quy định. [API backend/003](../../../backend/app/knowledge_releases/routes.py) đã có `GET /api/v1/deepfake/assessments/{request_id}/knowledge`. [owner_view](../../../backend/app/knowledge_releases/service.py) kiểm chủ và đọc thẻ ở revision hiện hành. Phản hồi có release_id, question_bank_version, trạng thái, thẻ và source_id khi khớp. Trường match hiện là MATCH hoặc NONE. Không dịch NONE thành MISS, không suy HINT từ danh sách alias.

### Bằng chứng và thu hồi

- Trước hiển thị cần nối đúng R, V, bộ ghim, thẻ và phiên bản nguồn. Khi hai lần đọc có thể lệch V, dùng bản chiếu nhất quán của server hoặc hợp đồng có phiên bản mang revision để đối chiếu. Nếu chưa chứng minh được, chỉ dùng mẫu còn quyền. Không tự nối bằng số thứ tự gần nhất.
- Phần riêng của quản trị giữ phiên bản tài liệu, vị trí nguồn, quyền trích và mục đích, hạn, bản băm, người duyệt, thời điểm phát hành và thu hồi. Người xem chỉ thấy phần được cấp quyền, có thể gồm tên nguồn, bản và vị trí. Không phát sinh liên kết trực tiếp tới tài liệu hạn chế. Tham chiếu thẻ không thay cho đoạn bằng chứng media.
- Đọc lịch sử trả mã quyết định và lý do ở V cũ nếu còn quyền. Khi thu hồi, bản hiện hành bỏ ngay thẻ, alias và nội dung chỉ dựa vào thẻ, đóng câu phụ thuộc và giữ dữ kiện độc lập. Áp cùng điều kiện khi quay lui, làm mới, đọc bản cũ, nhận kết quả muộn hoặc dùng bộ nhớ đệm. Yêu cầu đọc riêng dùng no-store. Thu hồi được kiểm trước mọi lần phục vụ.
- Gợi ý và khớp thẻ chỉ dùng mã cùng yêu cầu theo [003](../003-agent-rule-base/data-model.md). Ví dụ PAY ở việc A và PRESS ở việc B không đủ cho K03. Khi K05 bị rút, Q02 vẫn có thể hợp lệ nếu chỉ dựa vào RECOVER và ngân hàng còn quyền. Không dùng alias để tạo quan sát trong MVP.

## Hai luồng tiếp nhận trước biên tập

[Hợp đồng quyền](../../backend/004-identity-consent/spec.md) và [phát hành](../../backend/003-knowledge-release/spec.md) vẫn thuộc backend. [Bảy kịch bản](samples/intake.json) biểu diễn điều kiện và kết quả mong đợi. DROP và ERASE là ca thử loại bỏ, chỉ lưu trong bộ dựng.

| Luồng | Trình tự | Chặn hoặc rút |
|---|---|---|
| DOCUMENT | Kiểm chủ quản, mục đích, quyền trích, ngày kiểm lại và hạn. Với quyền hợp lệ mới nhận thủ công, chuẩn hóa, kiểm trùng theo nguồn, định danh ngoài và hash bản chuẩn. Rà thông tin cá nhân và lệnh nhúng. | Các ví dụ chỉ có quyền tham khảo. Không nhập toàn văn. Bản sửa cần revision mới. Nguồn bị rút chặn mọi dẫn xuất. |
| FEEDBACK | Sau chốt, kiểm biên nhận góp mã riêng còn hiệu lực. Chỉ nhận chủ đề mã hóa đã lược. Đồng ý training hoặc chat không thay thế quyền này. Tìm nguồn độc lập trước khi chuyển người biên tập. | Không đồng ý thì bỏ, rút quyền thì xóa đóng góp và tính lại nhóm. Không tạo thẻ tự động dù phản hồi lặp lại. |

Tách danh tính và biên nhận ở backend. Không có ID hồ sơ, đoạn, văn bản tự do hoặc thông tin nhận diện trong bảng chủ đề. `sources` ở nhánh phản hồi là tài liệu độc lập người biên tập tìm thêm. `REVIEW_TOPIC` chỉ cho phép rà chủ đề. Mọi nhánh đều có `can_publish=false`. Kiểm 7/7 đường xử lý đúng, 0 đóng góp tồn tại sau khi rút và 0 thẻ sinh thẳng từ phản hồi.

## Điều kiện mở rộng K05 theo ENG03 phần 12

Ngoài thử HINT, tách một phép thử **sau khi có bộ trích mới được duyệt**. Ghim từ điển và ánh xạ ADVANCE_FEE_REQUIRED có phiên bản riêng cùng R2. Giữ nguyên model và clip, dùng cặp “Đặt phí giữ lượt trước để được hỗ trợ khôi phục tài khoản” và “Đừng đặt phí giữ lượt”. Chỉ trong nhánh này bộ trích có thể lập DIRECT ADVANCE_FEE_REQUIRED có mệnh đề và nguồn cho câu thứ nhất. Câu phủ định, trích dẫn và lời tự khai chưa xác nhận không được sinh DIRECT. Rút ánh xạ thì loại dẫn xuất tương ứng và tính lại từ căn cứ còn quyền. So bản chỉ gợi ý và bản có bộ trích theo M002, M003, M005. Nếu chưa có hợp đồng cho ánh xạ thì ghi BLOCKED cho thử nghiệm mở rộng.

## Đối chiếu trường

Áp [quy ước chung](../README.md#du-lieu). Tên trước dấu chấm chỉ tập mẫu, sau dấu chấm là trường mỗi dòng. Kiểu, giá trị được phép, giới hạn và điều kiện bắt buộc nằm trong schema tương ứng.

- `sources.id`, `sources.publisher`, `sources.region`, `sources.title`, `sources.url`, `sources.locator`, `sources.use`, `sources.checked_on`, `sources.rights`, `sources.provider_allowed`, `sources.approved`.
- `cards.id`, `cards.version`, `cards.title`, `cards.requires`, `cards.blocks`, `cards.question`, `cards.sources`, `cards.guidance`, `cards.positive`, `cards.negative`, `cards.aliases`, `cards.state`, `cards.fixture_role`, `cards.actions`.
- `intake.id`, `intake.stream`, `intake.consent`, `intake.topic`, `intake.sources`, `intake.expected`, `intake.can_publish`.
