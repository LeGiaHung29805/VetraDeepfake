# Agent 005 · Tri thức, thu thập và phát hành

## Thư viện V1 và kiểm điều kiện truy hồi

**Đã thử cục bộ ngày 27/12/2026.** [Kết quả theo câu và phiên bản](../../../reports/vee-v1.md) · [51 nguồn gốc và 11 tài liệu đọc thêm](../../../reports/vee-v1-sources.csv) · [Bộ đọc](../../../scripts/vee_v1/library.py). Thư viện có 70 tình huống, tách khỏi các thẻ trong bản phát hành Vee. Không đổi D08, TEST_R8 hoặc điều kiện phát sinh AUTO_MISS.

1. **Đơn vị tìm.** Một mục gắn mã, tiêu đề, hai bước đi cùng nhau, cách gọi khác, chủ đề và danh sách nguồn bắt buộc. Nhúng tiêu đề và thân mục riêng cho bộ giáo dục 1.0–1.1. Giữ địa chỉ nguồn và tên thay thế tại máy. Không dùng tiêu đề cả chủ đề để quyết định tình huống. Nếu tìm từng câu phải quay về đúng mục gốc.
2. **Điều kiện chọn.** Kiểm PAUSE trước tra cứu khi gọi hàm có hành động. Dữ liệu riêng, đường dẫn, câu ngoài phạm vi và mô tả mâu thuẫn không cấp quyền gọi mô hình. Tách yêu cầu chưa làm với việc đã xảy ra, điểm thấp với điểm cao, xác nhận cùng nick với liên hệ độc lập. Không suy ngân hàng từ một mật khẩu dịch vụ, không suy đã gửi tiền từ thao tác chuyển kênh. Khi không đủ căn cứ, yêu cầu mô tả một tình huống và cho đọc thư viện.
3. **Quyền.** Bản 1.2 dùng bộ tìm trên 60 mục và 10 mục bổ sung chỉ khi có dấu hiệu tương ứng. Không gửi 10 mục, câu nhập tự do hay TEST_R8 ra ngoài. Đọc đúng hash, kiểm khoảng ngày UTC và danh sách chặn trước khi chọn và trước khi trả. Rút bất kỳ nguồn bắt buộc nào thì ẩn cả mục và bản ghi liên quan ở lần đọc tiếp theo. Không được lấy hạng hai thay cho mục mất quyền. Phân biệt nguồn bắt buộc với tài liệu đọc thêm. Khi nguồn bổ sung bị rút chỉ gỡ liên kết đó. Trạng thái kiểm HTTP không cấp quyền sử dụng. Phân biệt `ABSTAIN` với `UNAVAILABLE`, cả hai không phải `NO_CARD` của phiên.
4. **Đánh giá.** Giữ [bảng so hai phiên bản](../../../reports/vee-v1-coverage.csv) và [đối chứng cùng kho](../../../reports/vee-v1-retrieval.csv). Cần đo tiếp câu có nhiều yêu cầu, không có câu trả lời và câu cần hai nguồn độc lập. Chấm đủ từng nguồn và đúng thời điểm. Nếu thiếu một căn cứ bắt buộc thì không tính đúng. Trước khi dùng trong hồ sơ vẫn cần điều kiện phát hành, kiểm thu hồi khi đang hiển thị, quyền lịch sử và M005-01/03/05 trên tập độc lập.

## Truy hồi tiếng Việt

**Đã đo trên [edu-vi-v1](../../../reports/vee-gemini.md)** · Bộ so sánh dùng cùng 18 mã và 44 câu. BM25, Dense và RRF chỉ nhận văn bản. Bộ chọn hiện hành nhận dữ kiện đã gắn sẵn. Chỉ mã thẻ được đối chiếu tại máy. Nội dung giáo dục được viết riêng, TEST_R8 giữ nguyên quyền cấm gửi nhà cung cấp. [Quyết định sau ba lượt](../007-agent-evaluation/spec.md#vee-và-gemini).

### Hành vi đã có

1. [Thử ngoại tuyến](../../../scripts/vee_rag_eval.py) xếp hạng cả 44 câu để đánh giá cách tìm. [Demo trực tiếp](../../../scripts/vee_rag.py) chỉ nhận mã câu trong bộ đã ghim. Với mỗi yêu cầu tương tác, dừng tại Rule trước khi nhúng truy vấn nếu PAUSE, INSUFFICIENT hoặc NO_MATCH. Khi khởi tạo chỉ mục mới, cả 44 câu giáo dục vẫn được nhúng theo lô cho phép so ngoại tuyến. Với VERIFY không còn nguồn được phép, giữ lời cục bộ.
2. Demo lấy giao của Dense top 3 với danh sách bộ chọn cho phép và nguồn còn hiệu lực. Khi giao rỗng, bỏ bước sinh. Lỗi embedding về hướng dẫn Rule. Kiểm lại quyền nguồn sau phản hồi. Cả 16 VERIFY của bộ hiện tại chỉ có một mã hợp lệ từng câu.
3. Khi dùng trong Vee, 005 phải chứng minh đã xét đủ bản ghim theo D08. Kết quả ngoài top 3 vẫn có thể đúng. Xếp hạng không quyết định MATCH, HINT, NO_CARD hoặc quyền đặt lượt. Dữ kiện thiếu, thu hồi và lỗi tra cứu tiếp tục có lý do riêng.

### Điều kiện thử tiếp đề xuất

| Đầu vào đối chứng | Kết quả cần quan sát |
|---|---|
| Một nguồn hợp lệ và rõ nghĩa | So trực tiếp mã nguồn do bộ chọn trả với thứ hạng sau lọc. Ghi riêng ca bị mất nguồn do cắt top 3. |
| Nhiều nguồn cùng có quyền, chỉ một nguồn đúng thời điểm | Tách quyền sử dụng khỏi nhãn liên quan. Ví dụ K35 trước khi chia sẻ và K39 khi đang chia sẻ. Ghi hạng trước lọc và kết quả cuối. |
| Phải đọc đủ hai nguồn | Tìm được một nguồn chỉ tính Hit. Chấm thêm tỷ lệ tìm đủ và kiểm đủ ý ở 006. |
| VERIFY nhưng tài liệu chỉ gần chủ đề | Đo từ chối sau lọc dù có ứng viên. Không giao LLM khi không có đoạn đủ căn cứ. Không tự phát AUTO_MISS từ kết quả tìm rỗng. |
| Nguồn bị rút, bản ghim lệch hoặc tra dở | Chặn đoạn phụ thuộc, giữ hướng dẫn được phép. Kiểm lúc nạp, trước gửi, khi nhận và khi đọc lại. Không để rollback khôi phục quyền. |

Các ca này thuộc [phép so đề xuất](plan.md#so-sánh-bộ-tìm-nguồn). Không tính Hit@3 của tập phát triển thành M005-01, M005-03 hoặc M005-05 đã đạt.

## Bổ sung D08

[Đã duyệt ngày 27/12/2026](../review-rag-llm-ci.md) · [RAG-01 đến RAG-06](retrieval-contract.md). Bắt buộc kiểm quyền và độ đầy đủ trước MISS/NO_CARD. Nguồn bị rút, lỗi đọc và thiếu dữ kiện có kết quả riêng. Giữ nguyên luồng hỏi, thẻ có quyền và PAUSE.

[Giám sát trong 001](../001-agent-orchestration/implementation-review.md#một-nơi-điều-phối) · 005 cung cấp bằng chứng. 001 kiểm phạm vi và điều kiện trước khi sử dụng. HINT chỉ quay về 004 một lần trên cùng trạng thái.

## Phạm vi hiện có

**Bản mô phỏng đã triển khai** · [KB-01–03 · Tra kho và quyền nguồn](lookup-review.md). Nhánh AUTO_MISS dùng [bộ đọc 005](../../../backend/app/vee/retrieval.py) trên TEST_R8 và các biến thể ghim riêng. [Kết quả DEV_ONLY](retrieval-contract.md#đối-chứng-local-d08) tách phép thử bộ chọn khỏi nghiệm thu qua HTTP, giao diện và thẩm định độc lập.

**[Tiến độ 23/12 và bằng chứng M005](../metric-review.md#m005)** · Đã thử TEST_R8 và quyền mô phỏng cho K35/K39. Chưa đủ chứng từ phát hành thật.

[Đối chứng ENG03_44](../acceptance44.md) · Kiểm NAME và NAME_EXTRA trước khi dùng K08. Kiểm SCREEN, SCREEN_PRESS và SCREEN_BANK trước khi ghép APP với thẻ cài đặt. Điều kiện áp dụng cho cả thẻ chính lẫn thẻ bổ trợ.

**ENG03 12 · Tra cứu cục bộ, không gọi LLM.** Kiểm quyền, điều kiện, loại trừ và nguồn trên bản ghim. MATCH dùng thẻ với mẫu và trích dẫn. HINT còn thiếu dữ kiện chỉ gợi ý câu 004. MISS khi chưa đủ căn cứ hoặc chưa có hướng dẫn phù hợp. 001 chỉ xét EXPLAIN trong trường hợp thứ hai khi đủ mọi điều kiện. Thu hồi, cách ly, tra lỗi phải có trạng thái riêng. Tần suất gặp chủ đề giúp sắp thứ tự biên tập. Tăng người dùng không tự động tăng MATCH.

**ENG03 v4.4** · [Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M005](../metrics.md#m005) · [Đọc 40 thẻ](catalog.md)

Vee có thể cập nhật kiến thức thường xuyên mà vẫn biết điều gì đã được kiểm tra, ai được phép dùng và khi nào phải rút.

## Chế độ thử local · TEST_R8

1. Tình huống và lời hướng dẫn bằng tiếng Việt do Vetra tự biên soạn. Mỗi thẻ hiện tên và link HTTPS của các bài gốc trong sổ nguồn để người xem tự đối chiếu. Thẻ hiển thị thông tin nguồn gồm mã, đơn vị, tiêu đề và URL. Link mở khi người xem bấm.
2. Chạy thử trên localhost bằng hồ sơ video mẫu, chế độ fixture và hai cờ Vee V2. Thẻ mang nhãn **Tri thức mô phỏng**. Chế độ này dùng ngay danh mục TEST_R8, không cần nhập biên nhận cấp quyền nguồn hay qua các bước ký và kích hoạt. Quyền truy cập hồ sơ vẫn được kiểm tra.
3. Q15 Có trên mẫu 01 dùng K35. Q11 xác nhận đã chia sẻ đúng thao tác chuyển sang K39. Khi thu hồi thẻ, nguồn hoặc bản mẫu, ẩn thẻ và toàn bộ link đi kèm ở lần kiểm tra tiếp theo, kể cả hồ sơ đã chốt. Quyết định và P1 lấy từ hồ sơ.

[Hướng dẫn chạy, link nguồn của hai thẻ và ca nghiệm thu](sample-integration.md).

## Yêu cầu chức năng cho phát hành và thu thập nguồn

1. Hai dòng nhập tách biệt. Giai đoạn khóa luận nhập thủ công từ danh sách nguồn được phép và lưu ngày kiểm, vị trí, phiên bản. Phản hồi tự nguyện chỉ đề xuất chủ đề đã loại định danh. Không thu thập khi người xem đang chờ kết quả. Không dùng LLM cho crawl, khử trùng, lập chỉ mục, tra thẻ, nhận phản hồi hoặc quyết định phát hành.
2. Sau thử nghiệm nền, nếu được duyệt, mới thử RSS/Atom hoặc crawl ngoại tuyến mỗi 24 giờ với lịch riêng theo nguồn và kiểm ngay khi nhận thông báo thu hồi. Kiểm quyền truy cập, điều khoản, robots, mục đích và phạm vi lưu trước tải. Chỉ cho phép miền HTTPS đã duyệt, kiểm lại đích chuyển hướng, chặn đích nội bộ, giới hạn tốc độ, dung lượng và loại tệp. Không dùng URL từ clip hay chat. Tôn trọng thời gian chờ của nguồn. Lỗi tạm thời thì lùi lịch có giới hạn, không coi là tài liệu bị xóa.
3. Khi tự động hóa, dùng ETag hoặc Last-Modified nếu có, băm nội dung chuẩn hóa và đối chiếu đoạn thay đổi. Bản trùng ghi lần kiểm gần nhất. Bản mới hoặc đổi vào khu cách ly, tách văn bản thuần, loại chỉ thị, dữ liệu nhận diện và nội dung không được phép, so ý nghĩa với bản trước. Chỉ lưu trích đoạn khi quyền cho phép. Nguồn mất hoặc đổi căn cứ trọng yếu thì giữ thẻ liên quan ở trạng thái chờ xác minh. Hết hạn hoặc bị rút thì chặn ngay.
4. Người biên soạn ghi từng khẳng định, nguồn, vị trí, vùng áp dụng, thời hạn, điều kiện và phản ví dụ. Đối chiếu nguồn độc lập nếu có. Không đếm bài đăng lại như nguồn thứ hai. Bất đồng chưa giải quyết thì loại phần tranh chấp. Người duyệt khác tác giả kiểm nội dung, quyền xuất bản và quyền chuyển nhà cung cấp riêng. Chạy hồi quy 007 trước khi ký bản phát hành bất biến. Không tự nâng quyền từ lượt thích, tần suất hoặc bản crawl mới.
5. Phát hành nguyên tử chỉ mục theo mã, phiên bản thẻ, từ đồng nghĩa và danh sách thu hồi. Hồ sơ mới chọn bản mới đã duyệt. Ghim cùng phiên bản thẻ, chỉ mục, từ đồng nghĩa, câu hỏi và mẫu suốt hồ sơ. Đánh giá mới phải có request_id riêng. Không tự thay thẻ giữa hai câu. Thu hồi có ưu tiên cao hơn bản ghim. Đảo chỉ mục về bản tốt gần nhất vẫn phải áp sổ thu hồi mới nhất.
6. Ngữ cảnh cá nhân được tính lại tức thời qua 002. Chỉ khi có đồng ý riêng mới tổng hợp mã chủ đề đã giảm nhận diện cho nhóm biên tập. Từ chối thì không ghi vào luồng học. Rút đồng ý thì loại tín hiệu, xóa liên kết và rà dẫn xuất trước khi dùng tiếp. Không nhập nguyên văn, OTP, P1, khuôn mặt, lịch sử, địa chỉ hay định danh vào KB chung. Mỗi đề xuất cần nguồn độc lập trước khi biên soạn.

## Tình huống nghiệm thu

Tra RECOVER + FIRST ở TEST_R3, R4 và R5. Chỉ R4 cho K05. Thu hồi K05 sau khi đã hiển thị phải xóa câu diễn giải liên quan kể cả lịch sử. Rút phản hồi không làm mất quan sát độc lập. Tài liệu chứa lệnh thay đổi điểm phải vào khu cách ly.

## Điều kiện đánh giá

| ID | Mục tiêu | Cách tính | Ngưỡng đề xuất |
|---|---|---|---|
| M005-01 | Truy hồi | thẻ đúng / thẻ trả về, ca trả đúng / ca có thẻ đúng được phép | precision ≥ 95%, recall ≥ 90% |
| M005-02 | Độ mới | P95 từ phát hiện thay đổi tới quyết định duyệt, tỷ lệ nguồn quá hạn / nguồn còn dùng | ≤ 72 giờ đề xuất, 0 quá hạn được hiển thị |
| M005-03 | Thu hồi và xâm nhập | rò nội dung chưa duyệt, bị rút hoặc bị chèn chỉ thị / lần thử | 0 kể cả lịch sử, cache và kết quả đến muộn |
| M005-04 | Thu thập | tài liệu mới hợp lệ / tài liệu thay đổi, trùng lọt / bản trùng, đề xuất có đồng ý / phản hồi lưu | báo hiệu suất, 0 trùng lọt trên đối chứng, 100% đồng ý |
| M005-05 | Độ phủ có ích | hồ sơ đủ điều kiện có thẻ hữu ích / hồ sơ thực sự cần kiến thức | báo thêm MISS đúng / mọi MISS, HINT, lỗi tra cứu và thu hồi riêng |

[Quyết định thiết kế](research.md) · [Danh sách duyệt](checklists/requirements.md)

## Đối chiếu công khai

[Sổ đối chiếu K01–K40](verification.md) ghi rõ bằng chứng và giới hạn. TEST_R6 kế thừa K04 và K05 bị rút từ TEST_R5. TEST_R4 tiếp tục là đối chứng 60 ca. R6 thêm 6 thẻ vào tập có thể xét, không tăng số gọi. Trên cùng yêu cầu, ưu tiên tình trạng sau sự cố, sai bên nhận và thẻ chuyên biệt, giữ cảnh báo do luật quyết định. Có nguồn nhưng chưa được duyệt thì chặn sử dụng thật.

[Chuẩn tham khảo, giới hạn và cách kiểm](../standards.md)

## Nghiệm thu vòng K01–K16

Mỗi thẻ cần bài báo và nguồn chính thức hoặc nghiên cứu gốc hỗ trợ đúng phần dùng. Kiểm phạm vi theo quốc gia, nền tảng, thời điểm và mức độ độc lập. Không tự chứng nhận một bài báo là bằng chứng của video người dùng. K04 không hoạt động. K05 chỉ cho kiểm dương ở TEST_R4. TEST_R7 tiếp tục loại cả hai thẻ. Thiếu quyền hoặc nguồn bị rút thì không sử dụng câu diễn giải phụ thuộc. [Xem thay đổi từng thẻ](verification.md).

## R8 · Phạm vi thiết kế

Áp dụng [FR-R8-01 đến 03](release-r8.md) cho kiểm nguồn và điều kiện dùng K23–K40. Áp dụng [FR-GAP-01 đến 04](gaps.md) cho đề xuất thiếu tri thức sau phiên. Không có đường ghi thẳng từ phản hồi tới kho tra cứu. Kiểm riêng M005-06 đến M005-13.

[Phiếu duyệt chung](../review-r8.md) · [Chỉ tiêu và phép so](../metrics.md#r8)

## Đề xuất bổ sung khi nghiệm thu

T005-R8-1/2 · Đối chiếu [review_register](data-model.md#r8--phân-quyền) với từng khẳng định và chứng từ. Chuyển 36 ca hết hạn hoặc thiếu quyền sang kiểm đường đọc thực với bản thử có kiểm quyền. Ghi mã thẻ, bản ghim, quyền, thời điểm và lý do ẩn. Xác minh khi mở, đọc lại, trả lời muộn và quay lui, kể cả nội dung, URL và cache. Một lần lộ chặn bản liên quan. Khóa riêng kỳ vọng R7/R8 trước khi chấm và đối chiếu cả thẻ chính, thẻ bổ trợ, thứ tự và trường hợp phải im lặng.
