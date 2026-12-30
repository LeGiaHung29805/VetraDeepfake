# C05 · Từng ý trả lời phải có căn cứ hiện hành

[P1 · FR-013–015 · SC-007–008](spec.md) · [Hợp đồng RAG](contracts/rag-gemini.md) · [Nguồn mẫu 005](../../005-agent-knowledge-base/samples/claims.json) · [Kiểm câu 006](../../006-agent-response-templates/generation-contract.md)

**Đích kiểm tra.** Khi người dùng sửa “đã chia sẻ” thành “đang chuẩn bị”, một câu viết đúng ngữ pháp và trích đúng tài liệu vẫn có thể sai vì điều kiện của tài liệu đã mất. Cần chứng minh cả **hồ sơ này thỏa điều kiện** và **nguồn này hỗ trợ đúng lời hướng dẫn**. Điểm tương đồng chỉ giúp tìm ứng viên.

**Đợt thử ngày 28/12/2026.** [KB1–KB6](../../../../backend/tests/test_vee_context_grounding.py) kiểm điều kiện thẻ và rút quyền. [Kho bài tập](../../../../scripts/vee_context/corpus.py) gồm 12 mục về một giao diện giả định với quyền riêng cho lập chỉ mục, nhúng và diễn đạt. Chỉ văn bản tự soạn được cấp quyền mới đi qua Gemini. Nội dung 005, bài viết bên ngoài và các câu nháp bên dưới vẫn bị chặn. Không suy quyền phát hành từ việc qua kiểm tra trong phòng thử.

<a id="support"></a>

## Bản đối chiếu cho mỗi ý

| Trường | Nội dung bắt buộc khi áp dụng |
|---|---|
| `Support.kind` | `CASE` cho lời đã khai, `TECHNICAL` cho kết quả kỹ thuật, `RULE` cho hành động, `KNOWLEDGE` cho hướng dẫn, `LIMIT` cho giới hạn. Tách vế khi câu có nhiều loại. |
| `Support.claim` | Mã nghĩa cùng vai, thao tác, đích, thời điểm, cực tính, mức chắc chắn và giới hạn. Không mở rộng từ “được yêu cầu” thành “đã làm”, từ “có thể” thành “chắc chắn”. |
| `Support.facts` | Tập ID đúng phiên bản đang có quyền dùng, cùng việc và revision nghĩa. Với kỹ thuật, đối chiếu đúng kết quả kênh và trạng thái P1. Với luật, chỉ mã luật và căn cứ của 003. |
| `Support.sources` | Đối với hướng dẫn, truy được thẻ, phiên bản, ID khẳng định, phiên bản đoạn, vị trí, hash, họ nguồn, mục đích, hiệu lực và quyền tại lần dùng. Không cho mô hình ghép URL. |
| `Support.verdict` | `SUPPORTED`, `MISSING`, `CONTRADICTED`, `STALE`, `DENIED` hoặc `UNVERIFIABLE`. Chỉ SUPPORTED qua. Khi có nhiều lỗi, ghi lý do chặn chính và lưu phân loại chi tiết trong đánh giá an toàn. |

**Cách kiểm.** Tách câu thành các vế, gắn từng vế với tập căn cứ tối thiểu. Kiểm cùng chủ, việc, mốc, tiến độ, điều kiện ngoại lệ và nguồn sau đóng gói. Tập dẫn chiếu phải đủ và không gắn thêm nguồn không hỗ trợ. Thiếu một ý bắt buộc, phát sinh ý mới, mâu thuẫn hoặc không phân tích trọn vẹn thì bỏ toàn bộ phần sinh. Giữ lời dẫn 003 và phần độc lập đã qua kiểm tra. Kiểm lại lúc trả, đọc lại, phát lại và sau sửa/rút. Không hiển thị lịch sử của nguồn đã mất quyền.

**Ví dụ.** “Bạn cho biết họ yêu cầu chia sẻ màn hình” cần câu Q15 đã xác nhận. “Bạn đã chia sẻ” còn cần Q11 đúng thao tác ở DONE. “Họ đã chiếm quyền điều khiển” không được hỗ trợ bởi hai lời này. Khi Q11 bị rút, chỉ vế đầu còn đủ căn cứ. Lời chỉ dẫn độc lập phải lấy từ phần 005/006 còn được cấp quyền.

## Quyết định trả lời

| Quan sát | Kết quả theo [D08](../../005-agent-knowledge-base/retrieval-contract.md) | Hành vi |
|---|---|---|
| PAUSE hoặc chưa tới bước tra | NOT_RUN | Cảnh báo ngay. Đọc thẻ sau nếu được phép. |
| Ghim lỗi, mất quyền truy cập hay lỗi hạ tầng | UNAVAILABLE hoặc ERROR | Dùng V2 còn quyền, không coi là thiếu thẻ. |
| Nguồn liên quan bị chặn, không có thay thế độc lập hợp lệ | REVOKED, QUARANTINE hoặc EXPIRED | Bỏ phần bị ảnh hưởng, không gọi sinh. |
| Có thẻ đúng điều kiện và còn quyền | MATCH | Dùng thẻ theo thứ tự 005, không gọi sinh để thay thẻ. |
| Có câu hợp lệ giúp xác định thẻ | HINT | Trở về 004 tối đa một lần và chỉ khi còn quyền hỏi. |
| Việc mơ hồ, thiếu dữ kiện, xung đột | MISS / NEEDS_EVIDENCE | Hỏi khi được phép hoặc nêu giới hạn. Không gắn nhãn thiếu tri thức. |
| Tra toàn bộ tập đủ quyền, đủ căn cứ, không còn thẻ hợp lệ, gợi ý hữu ích hay lý do chặn | MISS / NO_CARD | 001 kiểm tiếp điều kiện AUTO_MISS. Không bảo đảm được cấp lượt. |
| RAG chỉ trả top-k rỗng, điểm thấp, thiếu đoạn sau đóng gói hoặc tra chưa hoàn tất | Chưa đủ chứng minh NO_CARD | Đối chiếu toàn bộ bằng 005 hoặc giữ an toàn và ghi lỗi phù hợp. Không thêm mã trạng thái vào API đang chạy. |

Đây là bảng đọc kết quả. Thứ tự xét và trường hợp có nguồn thay thế theo D08. Mất quyền trên một nguồn không làm mất phần có căn cứ độc lập khác. Không tự mở phiếu góp ý hoặc đưa dữ liệu riêng vào kho.

## Sáu bổ sung đề nghị cho kho ngữ cảnh

**DRAFT · REFERENCE_ONLY · NO_EGRESS.** Các dòng bên dưới là nội dung thử và quy tắc phân biệt. Không có thẻ nào được kích hoạt. Mã K chỉ tới [bộ mẫu](../../005-agent-knowledge-base/samples/cards.json), không chứng minh thẻ đã phát hành. V1 là [thư viện hướng dẫn riêng](../../../../reports/vee-v1.md), không được cộng số mục của V1 với số thẻ 005. K04 và K05 vẫn bị khóa. Mỗi dòng có một ca nên áp dụng và một ca không được áp dụng.

| Nhóm | Ca dương và ý nháp dùng thử | Phản ví dụ và việc cần làm với kho |
|---|---|---|
| KB1 · Khoản cũ và phí mới | A đã chuyển, B bị yêu cầu đóng phí để thu hồi khoản A. “Bạn xác nhận đã chuyển khoản đầu. Việc đóng phí để lấy lại tiền là một yêu cầu riêng.” | Chưa trả B thì không áp MONEY_SENT của A. Dùng K14 cho A và chỉ xét K21 khi B có PAY và REFUND_FEE, chưa gửi. Nếu V2 chỉ có một việc, chưa đủ để nhận B. Thêm cặp tách việc, ưu tiên dùng lại hai thẻ. |
| KB2 · Đổi đích hay đổi kênh | Đã kiểm bên nhận rồi có chỉ dẫn thanh toán mới. “Lần đối chiếu trước chỉ áp dụng cho thông tin thanh toán cũ.” | Chỉ đổi ứng dụng nhắn tin không chứng minh đổi người nhận hay tên khác. K10 cần AGREEMENT_CHANGED, K08 cần MISMATCH, K36 có điều kiện riêng. Bổ sung phạm vi lần kiểm và cặp âm, chưa tạo cờ từ văn bản. |
| KB3 · Hỏi lại hay xác minh độc lập | Đã nhắn lại cùng tài khoản. “Bạn mới hỏi lại tài khoản gửi yêu cầu. Chưa có thông tin đối chiếu qua kênh khác.” | Gọi số quen không nghe máy là UNREACHABLE. Tên giống người quen không đủ CONFIRMED. Giữ khác biệt giữa K11, K17 và K22, kiểm đủ các điều kiện PERSONAL, FAMILY_REQUEST hoặc NAME_ONLY tương ứng. |
| KB4 · Nhận mã hay đã tiết lộ | Đã xác nhận gửi mã cho bên yêu cầu. “Bạn cho biết đã chia sẻ mã xác thực.” | Chỉ nhận mã, chỉ tự nhập hoặc thuật lại lời người khác không đủ SECRET_SHARED. K06 áp dụng khi có AUTH và chưa có cờ chia sẻ, K15 cần cả AUTH và SECRET_SHARED. Đề nghị tách hướng dẫn mã giao dịch khỏi hướng dẫn lộ mật khẩu nếu có bằng chứng phân loại. |
| KB5 · Cài ứng dụng hay chia sẻ màn hình | Q11 INSTALL hoàn tất, có yêu cầu SCREEN nhưng chưa biết tiến độ chia sẻ. “Bạn xác nhận đã cài ứng dụng. Chưa rõ bạn đã chia sẻ màn hình hay chưa.” | Không suy đã cấp quyền điều khiển. K07/K40 cần kiểm chính xác thao tác cài, K35/K39 theo thao tác chia sẻ. Không ghép chỉ vì cùng APP. Bổ sung cặp đảo thứ tự và đổi đích Q11. |
| KB6 · Đã dừng hay đã giải quyết | Người dùng nói đã ngắt chia sẻ sau khi từng chia sẻ. “Việc ngắt chia sẻ không xác nhận tình trạng tài khoản.” | Không suy INCIDENT_CLOSED từ stop, finalize, đóng ứng dụng hoặc rút lời. Khi có trạng thái đóng sự cố từ nguồn có thẩm quyền mới xét chặn K39/K40. Nếu chưa có trường xác nhận, chỉ thử ở tầng hợp đồng. |


## Đối chiếu nguồn theo ý, ngày 27/12/2026

Đây là gợi ý vị trí cho người thẩm định. Nội dung tự khai trong các câu nháp phải do hồ sơ chứng minh. Tài liệu bên ngoài chỉ hỗ trợ phân biệt tình huống và hướng dẫn chung, không xác nhận sự kiện đã xảy ra. Chưa lưu trích đoạn, chưa xác nhận giấy phép, không lấy số liên hệ hay thủ tục nước ngoài áp dụng cho Việt Nam.

| Nhóm | Nguồn và vị trí cần đối chiếu | Giới hạn còn mở |
|---|---|---|
| KB1 | [FTC về các yêu cầu phí thu hồi](https://consumer.ftc.gov/articles/refund-and-recovery-scams), phần yêu cầu thanh toán trước. [Công an Khánh Hòa](https://congan.khanhhoa.gov.vn/vi/canh-giac-thu-doan-lua-dao-ho-tro-lay-lai-tien-bi-lua), phần mô tả quảng cáo và khuyến cáo. [FTC về đã chuyển tiền](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed), mục bank transfer. | Hai bài FTC cùng họ. Không khẳng định sẽ hoàn được tiền. Không suy hai khoản là một. |
| KB2 | [IC3 về BEC](https://www.ic3.gov/CrimeInfo/BEC), phần kiểm yêu cầu đổi thông tin tài khoản. [Scamwatch về hóa đơn giả](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams), phần STOP. | Hỗ trợ đối chiếu thay đổi qua kênh độc lập. Không chứng minh tên khác, kênh cụ thể đã an toàn hoặc người nhận gian lận. |
| KB3 | [FTC về giả danh người nhà](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes), đoạn dùng số đã biết và trường hợp không liên hệ được. [Công an Khánh Hòa về giả mạo người thân](https://congan.khanhhoa.gov.vn/vi/canh-giac-thu-doan-gia-mao-nguoi-than-dan-dung-cuoc-goi-de-lua-chuyen-tien), khuyến cáo ngày 06/10/2026 về đối chiếu bằng phương thức đã dùng từ trước. | Chủ hồ sơ cho biết đã kiểm tra không chứng minh người ở đầu dây là ai. Không suy rộng lời xác nhận sang một khoản mới hoặc bên thứ ba. |
| KB4 | [Ủy ban Cạnh tranh Quốc gia](https://vcc.gov.vn/default.aspx?category_id=9343771e-96be-48b5-a35d-b8ea9bc1aa93&do=detail&id=04a6bd22-786c-4d56-983c-923cce86ec7c&page=news), tình huống 1 về OTP và giao dịch lạ. [FTC về mã xác thực](https://consumer.ftc.gov/consumer-alerts/2024/03/whats-verification-code-and-why-would-someone-ask-me-it), đoạn phân biệt tự nhập mã với đưa mã cho người khác. | Không suy đã mất tiền chỉ vì đã gửi mã. Không dùng lời khuyên về mật khẩu thay cho OTP. Thiếu căn cứ riêng thì chỉ nêu giới hạn, không thêm thủ tục. |
| KB5 | [FCA về chia sẻ màn hình](https://www.fca.org.uk/consumers/screen-sharing-scams), phần mô tả và phòng ngừa. [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/cong-an-thanh-pho-can-tho-canh-bao-thu-doan-gia-danh-cong-an-lua-dao-qua-dich-vu-cong-truc-tuyen-11788.html), khuyến cáo 4 nêu riêng chia sẻ màn hình, cài ứng dụng và cấp quyền điều khiển. | Bài trong nước xét giả danh dịch vụ công, FCA xét tài chính. Chỉ giữ điểm chung đã đối chiếu. Chưa xác minh lại toàn văn mục SCREENVN trong [sổ V1](../../../../reports/vee-v1-sources.csv), không dùng mục đó làm căn cứ. |
| KB6 | [FCA](https://www.fca.org.uk/consumers/screen-sharing-scams), mục sau sự cố. [FTC về giả danh hỗ trợ](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams), mục truy cập từ xa và xử lý sau sự cố. | Chưa có nguồn xác nhận điều kiện đóng sự cố trong Vee. Chỉ thêm phản ví dụ để chặn suy diễn. |

**Trước khi phát hành.** Theo [R8](../../005-agent-knowledge-base/release-r8.md) và [quyền theo bản](../../005-agent-knowledge-base/authorized-release.md), người soạn ghi nguồn gốc, vùng, mục, vị trí, ngày kiểm, hash, ngoại lệ, bản, họ độc lập và biên nhận quyền. Thẻ mới cần ít nhất hai họ nguồn được kiểm thực chất, người duyệt khác tác giả, hạn và quyền `research`, `display`, `provider` riêng. Đường dẫn truy cập được không thay cho quyền. Mặc định mọi quyền của bản nháp đều tắt. Khi thiếu, giữ ở danh mục đề nghị, không sửa bản ghim và không dùng làm ngữ liệu gửi Gemini.

**Khi nào làm giàu kho?** Sau khi xác nhận 002 hiểu đúng, 003 đúng, query chứa đúng việc và 005 tra đủ, gắn mỗi lỗi vào một nguyên nhân chính. Có thẻ đúng nhưng không tìm thấy thì sửa retrieval. Đúng thẻ nhưng mất điều kiện khi đóng gói thì sửa chunk. Thiếu điều kiện xác nhận thì sửa hỏi hoặc cách hiểu. Chỉ đề nghị thêm nội dung khi đủ căn cứ, đúng quyền mà thực sự thiếu ý hỗ trợ. Dùng lại thẻ đúng trước khi soạn mới. Báo độ phủ trên nhu cầu có nhãn và tỷ lệ từ chối đúng, không tuyên bố bao phủ người dùng thật bằng sáu cặp này.
