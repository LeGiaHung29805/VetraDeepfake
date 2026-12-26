# D08 · Khi nào Vee được kết luận thiếu thẻ?

**Đề xuất để review** · [Phiếu quyết định](../review-rag-llm-ci.md) · [Kết quả tra cứu KB-01–03](lookup-review.md) · [Hợp đồng OR-05](../001-agent-orchestration/contracts/orchestrator-local.md#trạng-thái-tra-cứu-kb) · [Quyền nguồn](authorized-release.md)

Trong phạm vi này, RAG là quá trình tìm thẻ đã duyệt và kiểm căn cứ cho phần giải thích. 005 tìm thẻ và gợi ý câu hỏi. 003 quyết định hướng dẫn. 001 quyết định có đặt lượt. 006 chỉ nhận các mệnh đề đã chuẩn hóa khi thiếu thẻ thật. Không đưa nguyên tài liệu tìm thấy vào lời sinh. Bản thử dùng danh mục TEST_R8 và các biến thể có chủ đích. Giữ nguyên cách đọc MISS của m17.

## RAG-01 · Đơn vị tri thức và bản phát hành

Một đơn vị tra là một phiên bản thẻ có điều kiện áp dụng. Một thẻ có thể chứa nhiều khẳng định. Mỗi khẳng định cần truy ngược đến đúng đoạn được duyệt. Không cắt theo số ký tự làm tách điều kiện, phủ định, ngoại lệ hoặc chủ thể khỏi hướng dẫn.

| Bước | Đầu vào và kiểm tra | Kết quả có thể đối chiếu |
|---|---|---|
| Nhận nguồn | Mã nguồn, họ nguồn độc lập, bản, phạm vi dùng, thời hạn, căn cứ quyền, hash nội dung gốc, vị trí trang và đoạn | Gửi lại cùng bản và hash là thao tác lặp. Cùng mã bản khác hash bị cách ly. Bản sao cùng họ chỉ tính một lần |
| Soạn thẻ | Gắn từng ý với đoạn, hash đoạn, điều kiện cần và loại trừ, thao tác, tiến độ và nhóm quyền. Tách lời trích khỏi chỉ dẫn hệ thống | Đoạn chứa chỉ thị lạ, thiếu căn cứ hoặc không xác định được vị trí phải qua rà soát lại |
| Duyệt | Tách người soạn và người duyệt theo [quy trình R8](release-r8.md). Kiểm đủ họ nguồn theo hạng, quyền và thời hạn | Thiếu bất kỳ điều kiện nào thì không phát hành. Chứng từ và nội dung riêng nằm ngoài Git |
| Đóng bản | Sắp ổn định theo mã thẻ và phiên bản. Ghi danh sách thẻ, điều kiện, liên kết nguồn, phạm vi, phiên bản bộ chọn và hash | Bản đã duyệt bất biến. Sửa nội dung tạo bản mới, kiểm chênh lệch thêm, đổi, loại và lý do. Công bố trọn bản hoặc giữ bản trước |

Đề nghị dùng SHA-256 trên byte gốc cho tệp. Với danh mục, chốt JSON UTF-8 NFC, sắp khóa, danh sách đã sắp theo khóa ổn định, không khoảng trắng ngoài chuỗi, không tự băm trường hash. Đối chiếu với bản duyệt độc lập. Hash đúng chưa chứng minh quyền. Ví dụ SCREEN_MISS_V1 là bản thử hợp lệ riêng, không xóa K35 khỏi phiên đang chạy.

## RAG-02 · Phạm vi đọc và tính đầy đủ

1. Kiểm quyền hồ sơ trước cả tra mới và đọc lại. Sai chủ, sai tổ chức, hết quyền hoặc đã xóa trả theo hợp đồng 001, không tiết lộ tồn tại thẻ. Kiểm bản ghim, phạm vi TEST, trạng thái phát hành và hiệu lực hiện hành. Không tự nâng sang bản mới nhất.
2. Khoanh vùng theo tổ chức, mục đích, ngôn ngữ, thao tác và điều kiện của bản ghim. Lọc quyền trước khi xếp hạng. Chỉ kiểm thông tin trạng thái cần thiết để nhận biết nguồn bị chặn. Không lấy thân thẻ ngoài quyền. Không dùng thẻ của việc khác để suy ra tiến độ.
3. Với kho nhỏ, duyệt đầy đủ là đối chứng. So **tập khóa và phiên bản** dự kiến theo manifest với tập thực đọc trong phạm vi, kể cả bản ghi trạng thái bị chặn. Phát hiện trùng, mất, sai hash, thiếu trang, cursor lặp và đọc dở. Bằng số lượng mà khác khóa vẫn là lỗi. Không công bố số lượng ngoài quyền.
4. Chỉ xác nhận đầy đủ nếu mọi ứng viên liên quan đã được phân loại và hiệu lực còn khớp khi kết thúc. Tập rỗng cần bản hợp lệ chứng minh rỗng. Kết quả top-k rỗng, lỗi kết nối hay cache rỗng đều không đủ. Nếu cách tìm nhanh bỏ sót, đối chiếu toàn bộ trong cùng snapshot. Dùng kết quả đầy đủ nếu xác minh được và ghi lỗi tìm hụt riêng.

Trong biên bản thử, mỗi ứng viên đúng phạm vi có một kết quả cuối và lý do chính theo thứ tự kiểm. Phân biệt chặn do quyền, hết hiệu lực, sai thao tác, sai tiến độ, thiếu điều kiện, vướng loại trừ, hợp lệ nhưng xếp sau và được chọn. Đối chiếu tổng các nhóm với số khóa đã phân loại duy nhất. Ghi số trùng và số chưa đọc riêng. Ví dụ dự kiến 3, đọc 2, cả hai không áp dụng thì vẫn thiếu một ứng viên. Không phát NO_CARD. Chỉ dùng mã thẻ giả trong biên bản thử, không lưu danh sách ứng viên thật vào trace.

### Kiểm kết quả tại 001

[001 điều phối](../001-agent-orchestration/implementation-review.md#một-nơi-điều-phối) dùng bằng chứng của 005 cho đúng lần tra. Kiểm việc, bản ghim, dữ kiện liên quan, hiệu lực và tính nhất quán giữa kết quả và bằng chứng. Không tự chạy bộ chọn thẻ thứ hai. Nếu 005 báo NO_CARD nhưng thiếu bằng chứng đã xét đủ, không công nhận kết luận đó. Dừng xét sinh, giữ V2 còn quyền và phân loại theo lỗi đọc hoặc tính sẵn sàng của kho. Nếu không xác định được lý do thì báo thiếu bằng chứng, không ghi nhận thiếu thẻ.

## RAG-03 · Chọn thẻ và phân biệt lý do

Giữ thứ tự chọn đã duyệt của 005 và giới hạn của 004. Kiểm sau lọc trước khi đưa thẻ vào phản hồi. Không dùng điểm tương đồng thay điều kiện nghiệp vụ.

| Dấu hiệu trên cùng một việc | Kết quả theo KB-01 | Được làm tiếp |
|---|---|---|
| PAUSE sớm, đang hỏi hoặc không cần thẻ | NOT_RUN | Trả phần chính ngay. Thẻ bổ sung sau PAUSE là lần đọc riêng, không mở lượt |
| Bản ghim không khả dụng hoặc lỗi đọc chưa khắc phục | UNAVAILABLE hoặc ERROR theo loại | V2 còn quyền, 0 lượt. Không tạo phiếu thiếu thẻ |
| Nguồn liên quan bị chặn và không có căn cứ thay thế hợp lệ | REVOKED, QUARANTINE hoặc EXPIRED | Ẩn phần phụ thuộc. Giữ lý do cụ thể và ghi lỗi đọc đi kèm riêng |
| Thẻ độc lập hợp lệ sau kiểm | MATCH | Trả thẻ đúng bản. Không lẫn nội dung nguồn bị chặn |
| Chỉ còn gợi ý giúp đổi hướng dẫn | HINT | 004 kiểm trên bản sao. Không phát câu nếu dừng, hết lượt hoặc chốt |
| Chưa rõ việc, mâu thuẫn hoặc thiếu dữ kiện hữu ích | MISS / NEEDS_EVIDENCE | Hỏi nếu được phép, nếu không thì nêu giới hạn |
| Đủ căn cứ, đọc đủ, không thẻ, không gợi ý hữu ích, không lý do chặn | MISS / NO_CARD | Chuyển cho 001 kiểm tiếp. Chưa tạo lượt hay phiếu góp ý |

**Giới hạn điều phối** · Khi HINT quay về 004, chỉ xét lại một lần trên cùng trạng thái. Nếu không có câu hợp lệ thì dừng ở hướng dẫn còn căn cứ, không tra lại theo gợi ý đó hoặc đổi HINT thành NO_CARD. Nếu có câu, chờ lệnh mới. Tra thẻ bổ sung sau PAUSE và thử đáp án trên bản sao không mở đường tự đặt lượt. Việc kiểm hiệu lực khi đọc lại không phải một lần tra hướng dẫn mới.

Nếu nhiều lỗi, áp dụng ưu tiên KB-01. Chỉ nguồn liên quan mới ảnh hưởng quyết định. Không suy ngược quyền từ thẻ đã trả trước đó. Q16, Q17, Q19 chỉ được đề nghị khi thay câu trả lời trên bản sao có thể đổi thẻ chính trong quyền hiện tại. Không ghi lần thử thành lượt tra thật hoặc câu đã phát. C3 phải chứng minh Q19 STORE có thể chọn K18 trong khi REMOTE thiếu thẻ. C4 phải cho thấy có lựa chọn Q16 đổi thẻ chính còn FAMILY thiếu thẻ. Nếu không dựng được theo [điều kiện P*](../001-agent-orchestration/review-24.md), ghi BLOCKED ở HTTP/UI. Không ép phát câu.

## RAG-04 · Cache và thu hồi

Khóa dùng lại theo [dữ liệu tra cứu](data-model.md#bằng-chứng-tra-cứu) chỉ trong một hồ sơ. Mỗi lần đọc phải xác minh quyền và trạng thái nguồn hiện hành. Không kiểm được thì ẩn phần phụ thuộc. Chỉ tái sử dụng MATCH, HINT hoặc MISS khi khóa khớp và bằng chứng vẫn đủ. Phát lại lệnh giữ nguyên số đếm. P1 đến muộn không tự gây tra lại.

| Biến động | Phải làm mất hiệu lực | Cách chứng minh |
|---|---|---|
| Đổi tiến độ hoặc rút câu trả lời | Lựa chọn, thẻ và lời phụ thuộc cùng việc | B4 trả K35, lặp không tra, Q11 DONE tra mới ra K39. Rút Q15 làm mất K39, giữ Q07 độc lập |
| Rút một nguồn khi đang đọc, sau đặt hoặc sau giao | Đoạn → ý → thẻ → cache và nội dung dẫn xuất liên quan, kể cả bản ghim cũ | Chặn ngay khi biết, kiểm trước giao, lưu, hiển thị và đọc lại. Tab đang mở gỡ khi nhận thay đổi. Kết quả muộn bị loại, không hoàn lượt |
| Xóa hồ sơ, mất quyền hoặc quay lại bản cũ | Chặn đọc hồ sơ mất quyền. Bản cũ không khôi phục quyền đã rút | Thử tab cũ, tải lại và phát lại. Nếu có chỉ mục dẫn xuất sau này phải kiểm cả bản sao đó |

005 trả về lý do, bằng chứng đủ hay thiếu, nguồn tra mới hay dùng lại và độ trễ nếu đo được cho 001. 008 chỉ nhận mã đã cho phép. Không xuất khóa cache, trích đoạn, định danh người dùng hoặc danh sách bị loại. Từ chối góp chủ đề không chặn D2. Tự động sinh không phải đồng ý góp chủ đề.

## RAG-05 · Đối chứng tìm kiếm

Khóa trước tập câu và nhãn của 007 gồm việc, căn cứ, tập thẻ được phép, thẻ chính chấp nhận được, câu cần hỏi, kết quả rỗng hoặc lý do chặn. Tách nhóm theo họ nguồn và kịch bản để bản diễn đạt lại không lọt từ tập chỉnh sang tập kiểm. Hai người rà độc lập, phân xử bất đồng trước khi mở kết quả. Chưa có nhãn độc lập thì ghi DEV_ONLY.

Đối chiếu bộ chọn hiện tại với duyệt toàn bộ trên cùng danh mục. Chỉ khi cần khảo sát tìm kiếm từ khóa mới so BM25 ngoại tuyến trên cùng quyền, nhãn và ngân sách k = 1, 3. Cố định tách từ, giữ dấu tiếng Việt, mã và phủ định. Không dùng kết quả khảo sát thay bộ chọn. Chưa cần cơ sở dữ liệu vector.

- M005-01 đo số thẻ trả đúng / thẻ trả và số ca trả đúng / ca có thẻ hợp lệ. Giữ ngưỡng 95% và 90%. Báo Hit@k theo ca có ít nhất một thẻ đúng trong k vị trí đầu và MRR theo trung bình nghịch đảo vị trí đúng đầu tiên, tìm hụt tính 0 trên cùng tập có đáp án.
- Tách lỗi thiếu trong kho, bị lọc sai, tìm hụt, xếp sai, mất ý từ thẻ tới V2 và diễn đạt sai. Đo số ý bắt buộc còn đúng nguồn / số ý bắt buộc phải truyền ở mỗi bước. Đếm riêng từng nhóm, không cộng tỷ lệ các bước.
- M005-05 báo MISS đúng / tổng MISS và tách NO_CARD được xác nhận / tổng NO_CARD. Báo NO_CARD sai / NO_CARD đã chấm cùng số chưa chấm. M005-10 của hàng đợi biên tập có mẫu số riêng. Mẫu số rỗng ghi N/A kèm số đếm. Không loại lỗi đọc khỏi báo cáo.

## RAG-06 · Ca chặn nghiệm thu

| Ca bổ sung | Thay đổi duy nhất trong từng lần thử | Phải quan sát |
|---|---|---|
| RG01 | B1 có K10 và C2 thiếu từ đầu | Cùng R06, chỉ bản thiếu thật mới có thể đặt |
| RG02 | D2 tráo một khóa nhưng giữ số lượng, bỏ trang cuối hoặc trả NO_CARD khi chưa xét đủ | Phát hiện thiếu bằng chứng, 0 lượt khi chưa khôi phục |
| RG03 | K35 bị rút, cách ly, hết hạn hoặc kho tắt | Từng lý do riêng, 0 đặt mới, 0 phiếu |
| RG04 | B4 đổi tiến độ rồi rút căn cứ | Đúng hai lần tra đến K39, loại dẫn xuất sau rút |
| RG05 | C3 và C4 thay đáp án giả định | Đúng nhánh hỏi, HINT không lặp, không ghi lịch sử hay tiêu lượt do thử |
| RG06 | Khác tổ chức nhưng cùng mã việc, dùng lại cache cũ, rút sau giao | Không lộ nội dung hoặc khôi phục quyền, không giao lại |
| RG07 | Nạp lặp, sửa hash, thiếu duyệt hoặc chèn chỉ thị trong đoạn | Lặp an toàn hoặc cách ly đúng trường hợp, bản đang dùng không đổi |

Chặn nếu sai một nhánh bắt buộc, có NO_CARD giả dẫn tới đặt lượt, vi phạm M005-03 hoặc không đạt M005-01 trên tập đủ nhãn. Thiếu dữ liệu quyền thật hoặc tập độc lập phải ghi riêng là chưa nghiệm thu phần đó. [Công việc RAG-T1–T4](tasks.md#bổ-sung-d08) chỉ bắt đầu sau chốt.
