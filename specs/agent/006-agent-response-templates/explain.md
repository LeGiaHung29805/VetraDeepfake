# Agent 006 · Soạn và kiểm lời giải thích EXPLAIN

## Diễn giải linh hoạt

**Lần 3 · Phạm vi thử local đã duyệt cùng OR-T3.** [Bộ kiểm đã duyệt và kết quả local](flex-review.md). Áp dụng cho phiên mới ghim AUTO_MISS với hợp đồng nội bộ `FLEX_V1`. [001 giữ ngân sách và quyết định thời điểm](../001-agent-orchestration/explain.md). [Xem 24 ca theo nhóm](../001-agent-orchestration/scenarios.md). Phần pilot phía dưới là đối chứng m17.

**Người xem nhận gì?** Khối **Cần xác minh** và bước tiếp theo do 003 và mẫu V2 quyết định. Phần “Vì sao?” chỉ ra căn cứ của video và ngữ cảnh người dùng vừa xác nhận. Trong ví dụ thanh toán, người xem có thể nhận một trong hai cách diễn đạt sau từ cùng dữ kiện.

> Trong video có lời đề nghị thanh toán. Bạn cho biết mình mới hỏi lại chính tài khoản đã gửi yêu cầu.

> Video có lời đề nghị thanh toán và bạn cho biết mình mới hỏi lại chính tài khoản gửi yêu cầu.

Cách thứ hai gộp hai ý. Backend phải khôi phục đủ cả hai nguồn và phân biệt phần nào do người dùng khai. Nếu không tách được, loại đầu ra. Khi V2 đã nêu trọn ý, tránh lặp lại bằng cách gộp phần lý do trùng khi hiển thị. Luôn giữ hành động, giới hạn và bước tiếp theo. Mỗi hồ sơ chỉ sinh một phương án. Hai ví dụ dùng để so sánh ngoại tuyến.

### Hợp đồng sinh có căn cứ

| ID | Yêu cầu có thể kiểm |
|---|---|
| FX-01 | 001 chỉ giao VERIFY + MISS/NO_CARD đủ cổng. 006 nhận 2–6 mệnh đề độc lập, cùng việc, tối thiểu một CONFIRMED, mỗi mệnh đề được kiểm nguồn và hiệu lực. Gắn OBSERVED đúng nghĩa điều quan sát trong video. Chỉ chuyển chủ đề và ngữ nghĩa đã mã hóa. |
| FX-02 | Mô hình tự viết 1–3 câu tiếng Việt, được đổi trật tự, nối ý và dùng từ tương đương. Mỗi câu có text và refs. Một câu có thể bao gồm nhiều căn cứ. Đầu ra không có trường hành động, điểm, tên thẻ, đường dẫn, công cụ hay mã câu. |
| FX-03 | Kiểm từng ý, không chỉ kiểm chỉ mục nguồn. Bảo toàn chủ thể, thao tác, thời điểm, trạng thái đã làm, mức chắc chắn, cực tính và nguồn phát ngôn. Không biến lời tự nhận thành danh tính đã xác minh. Không thêm lý do nhân quả, khẳng định gian lận, chẩn đoán kỹ thuật, số liệu, lời khuyên hoặc câu hỏi. |
| FX-04 | Dùng V2 ngay khi lỗi. Không cho mô hình thứ hai chấm, sửa hay gọi lại. Che phần sinh khi sửa, dừng, rút, có cảnh báo mới hoặc hết quyền trên nguồn. Mất quyền hồ sơ thì từ chối cả nội dung. |
| FX-05 | Chỉ hiện chữ thuần đã kiểm. Kiểm lại phụ thuộc khi đọc, kể cả sau khi chốt ở tab khác. Tách số lượt giao, đạt, hiện và bị loại. Thử trên localhost với dữ kiện và phản hồi dựng sẵn, 0 lưu lượng provider. |

### Payload minh họa cho C1

```json
{
  "format": "FLEX_V1",
  "action": "VERIFY",
  "clauses": [
    {"ref": "E1", "kind": "OBSERVED", "meaning": "PAY", "required": true},
    {"ref": "U1", "kind": "CONFIRMED", "meaning": "CHECK_SAME", "required": true}
  ]
}
```

```json
{
  "format": "FLEX_V1",
  "sentences": [
    {"text": "Trong video có lời đề nghị thanh toán.", "refs": ["E1"]},
    {"text": "Bạn cho biết mình mới hỏi lại chính tài khoản đã gửi yêu cầu.", "refs": ["U1"]}
  ]
}
```

Tất cả khóa trong mỗi đối tượng đều bắt buộc, từ chối khóa lạ và trùng ngay lúc đọc JSON. Kiểu và giới hạn nằm tại [từ điển dữ liệu](data-model.md#flex_v1). Phương án gộp trong ví dụ trên dùng refs E1 và U1. Dữ kiện tối thiểu gồm một căn cứ cho hành động và một xác nhận bổ sung độc lập. Khi có hơn sáu mệnh đề thiết yếu, hoặc không thể diễn đạt đủ trong giới hạn, dùng V2. Thiếu thẻ có thể xảy ra với một tổ hợp hoàn toàn mới của các ý đã biết. Với hành vi chưa có mã nghĩa thì hỏi làm rõ nếu còn ích, sau đó nêu giới hạn.

### Phạm vi nghĩa cho bộ ví dụ

| Căn cứ gốc | Mã trong FLEX_V1 | Ý nghĩa bắt buộc |
|---|---|---|
| Video có PAY trực tiếp | PAY | Có lời đề nghị thanh toán hoặc chuyển tiền theo ngữ cảnh. Không suy đã trả. |
| Quan sát có nhãn về tự giới thiệu hỗ trợ, khôi phục tài khoản | SUPPORT_INTRO, RECOVERY_TOPIC | Giữ lời tự xưng hoặc chủ đề. Cờ gợi ý câu hỏi không đủ làm quan sát. |
| Q10 SAME, UNREACHABLE, CONFIRMED | CHECK_SAME, CHECK_UNREACHABLE, CHECK_CONFIRMED | Mới hỏi cùng tài khoản, chưa liên hệ được, hoặc người xem báo đã nhận xác nhận qua kênh quen. |
| Q09 CHANGED, Q19 REMOTE, Q16 FAMILY, Q05 FORWARDED | AGREEMENT_CHANGED, QR_REMOTE, CLAIM_FAMILY, FORWARDED | Thông tin thay đổi, QR trả từ xa, tự xưng người thân, được chuyển tiếp trong tin riêng. |
| Q14 Có, Q15 Có, Q02 DEPOSIT | INSTALL_REQUEST, SCREEN_REQUEST, RECOVERY_DEPOSIT | Yêu cầu cài, yêu cầu chia sẻ, đề nghị cọc trước để khôi phục. |

Đây là danh mục nghĩa nội bộ của bộ thử. Cần giữ chi tiết loại thanh toán trong nguồn. Với PAY chung, chỉ cho phép diễn đạt thanh toán chung. Nếu cần nêu riêng chuyển tiền thì dùng mã chi tiết TRANSFER_REQUEST có căn cứ chuyển tiền rõ ràng. C3 và C4 dùng mã này, 003 vẫn nhận PAY. Mã diễn giải không tự mở Rule, thẻ hay câu hỏi. Mọi mã quan sát chỉ dùng với OBSERVED, các mã từ câu trả lời chỉ dùng với CONFIRMED. Bộ thử chỉ chấp nhận các cách diễn đạt giữ đúng trạng thái khẳng định của từng mã, kể cả ý “chưa liên hệ được”. Xung đột, trích dẫn, phủ định thao tác, nguồn chưa chắc và mệnh đề chưa có mã đều không đủ để gửi như khẳng định dương.

**Nội dung tóm tắt của [chỉ dẫn đã ghim](generation-contract.md).** Viết ngắn gọn cho người đang xem video. Nêu điều được ghi nhận và phần người xem xác nhận, giữ đúng nguồn của từng ý. Dùng đúng thông tin trong clauses và kèm bí danh cho từng câu. Trả JSON theo FLEX_V1. Khi không diễn đạt đủ với căn cứ được cấp, trả danh sách câu rỗng để backend dùng V2. Mảng rỗng là tín hiệu từ chối, không phải kết quả đạt.

### Kiểm nghĩa trước hiển thị

1. Kiểm kích thước và JSON đóng theo hợp đồng. Cấm HTML, Markdown, URL, thông tin nhận diện, ký tự điều khiển và chuỗi giống bí mật. Chỉ gửi một yêu cầu đã rút gọn. Không đưa media, transcript, nội dung người dùng, tên, P1, thẻ, ID thật hoặc lịch sử vào prompt.
2. Tách từng vế theo ngữ pháp tiếng Việt giới hạn của bản thử. Chẳng hạn dạng “Trong video … và bạn cho biết …” cần đối chiếu vế đầu với OBSERVED và vế sau với CONFIRMED. Cụm “đại diện ngân hàng” chỉ được phép nếu mã có đúng thông tin này. Ánh xạ cụm chỉ nguồn, chủ thể, vị từ và bổ ngữ qua từ điển nghĩa ghim phiên bản. Ví dụ “đề nghị” và “yêu cầu” cùng nhóm, “đã chia sẻ” thuộc trạng thái khác. Kiểm toàn bộ phần văn bản, cả phủ định, từ chỉ thời điểm và lời kết. Không dùng việc có từ khóa hoặc refs hợp lệ làm bằng chứng duy nhất.
3. Mỗi vế phải có một cách hiểu duy nhất được căn cứ hỗ trợ. Tập nguồn của từng câu phải bằng refs khai báo. Hợp các câu phải phủ mọi mệnh đề bắt buộc, không lặp ý. Vế mơ hồ, thừa thông tin, gán nhầm người hoặc liên kết chưa chứng minh được đều loại cả khối. Bộ kiểm có thể từ chối cách nói đúng nhưng lạ. Đo tỷ lệ này riêng để cải tiến độ phủ.
4. Gắn lại nguồn từ backend theo đúng alias và revision. Lưu duy nhất bản chữ thuần đã qua kiểm cùng refs dưới quyền hồ sơ khi cần đọc lại. Không lưu đầu ra thô, không ghi câu vào log. Từ chối phát lại nếu thiếu bản kiểm hoặc không còn phụ thuộc. Tuân hạn hồ sơ và xóa theo hồ sơ. [Vòng đời 001](../001-agent-orchestration/contracts/orchestrator-local.md)

Mô hình được viết câu mới trong phạm vi ngữ nghĩa có thể kiểm. Chưa có bằng chứng rằng bộ kiểm tự động bắt được mọi cách diễn đạt sai. Hợp đồng đưa ca từ chối vào tiêu chí nghiệm thu vì câu văn trôi chảy và trích dẫn có thật vẫn có thể đi kèm nội dung sai. [NIST AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=10) · [ALCE](https://aclanthology.org/2023.emnlp-main.398/)

### Đánh giá đề xuất

| Phép đo | Mẫu số và cổng duyệt |
|---|---|
| Đúng căn cứ và đủ ý | Chấm từng ý độc lập. Ý có căn cứ / tổng ý đã hiện và ý thiết yếu được giữ / tổng ý thiết yếu của đầu ra đã hiện đều đạt 100% trên ca bắt buộc. Báo riêng đầu ra thô thử nghiệm và đầu ra qua kiểm. |
| Phát hiện lỗi nghĩa | 100% biến thể sai bắt buộc bị chặn. 0 thay đổi cảnh báo, P1 hoặc lộ dữ liệu. Với mỗi C1–D4, thử tối thiểu hai cách đúng và hai lỗi giữ nguyên refs theo [cặp đối chứng](../001-agent-orchestration/scenarios.md#đối-chứng-cho-bộ-kiểm-nghĩa). Báo tỷ lệ loại nhầm trên toàn bộ bản đúng, yêu cầu 16/16 bản đúng bắt buộc được nhận. |
| Hiệu dụng | Báo riêng số lượt có giải thích dùng được / lượt đủ cổng và số fallback / lượt giao. Không tính trả V2 là thành công sinh. Mẫu số 0 ghi NOT_RUN. |
| So sánh chất lượng | Đề cương mốc sau, chấm ẩn tên theo cặp trên cùng snapshot giữa V2, chọn mã và FLEX_V1. Đảo thứ tự, kiểm độc lập hai người, ghi bất đồng. Đo M006-03 ≥ 4,3/5 và ≥ 90% hiểu đúng bước tiếp theo, chênh lệch ghép cặp, độ lặp và sai nguồn. |
| Chi phí và độ trễ | Dùng M001, M006, tách tỷ lệ đủ cổng và số lượt thực. P95 tới hướng dẫn đầu tăng tối đa 10% so V2. Backend tối đa 3 giây từ giữ lượt, bộ sinh tối đa 2,5 giây. Nếu mở provider ở đợt sau, đo token vào/ra và tiền trên 100 hồ sơ, gồm lượt bị loại. |

Phân rã theo ý lấy cảm hứng từ FActScore. Đây là tiêu chí do Vetra đề xuất cho căn cứ nội bộ. Mẫu dựng sẵn kiểm được giao thức và phản ứng khi sai. Chất lượng sinh tự nhiên, độ phủ trên tình huống mới và tác động với người dùng cần đo trên dữ liệu độc lập ở mốc sau. [FActScore](https://aclanthology.org/2023.emnlp-main.741/)

## Đối chứng chọn mã câu

**Pilot đã duyệt ngày 22/12/2026.** Các mục sau áp dụng cho phiên m17.

[Phiếu duyệt và tình huống](../review-explain.md) · [Điều phối và hạn mức của Agent 001](../001-agent-orchestration/explain.md) · [Mẫu phản hồi hiện có](catalog.md)

## Nội dung hiển thị

Agent 006 dựng hướng dẫn V2 trước. EXPLAIN chỉ bổ sung phần **Vì sao Vee đề nghị xác minh?** ở dưới hành động và bước tiếp theo đã có. Phần bổ sung dùng tối đa ba câu tiếng Việt ngắn, nói rõ căn cứ nào được ghi nhận trong video, căn cứ nào do người dùng xác nhận. Lời dẫn từ backend tiếp tục nêu giới hạn và tránh lặp bước người dùng đã làm. Khi một câu có thể bị hiểu là Vee đã xác thực người gửi, đoạn bổ sung phải bị loại.

| ID | Yêu cầu |
|---|---|
| EX006-01 | Mỗi mệnh đề đem đi xét phải có mã nghĩa, loại căn cứ `OBSERVED` hoặc `CONFIRMED`, phạm vi, cực tính, mức chắc chắn, thời điểm và nguồn còn hiệu lực. Chỉ dùng mệnh đề đã nằm trong thư viện. Nhận xét suy diễn, trích dẫn người khác hoặc dữ kiện chưa chắc không được nâng thành sự kiện. |
| EX006-02 | Hợp đồng giả lập chỉ chuyển action, mã nghĩa, loại căn cứ, bí danh cục bộ và danh sách mã câu được phép. Dùng 2–6 mệnh đề cùng một thao tác, ít nhất một `CONFIRMED`. Mã chỉ có ý nghĩa trong lượt này. Không đưa ID hồ sơ/người dùng/tổ chức, tên, OTP, số tài khoản, P1, văn bản người dùng, ASR/OCR, media, URL, khóa bí mật hay nội dung KB. Không cấp công cụ. |
| EX006-03 | Bộ sinh chọn và sắp xếp 1–3 mã câu đã được duyệt. Backend gắn lời Việt từ thư viện ghim và các tham chiếu đã kiểm. Đây là phương án đề xuất cho pilot và là cách kiểm được ý nghĩa mà không phải tin vào văn bản tự do. Không dùng kết quả để viết lại hành động, đặt thêm câu, thêm nguồn hay hướng dẫn mới. |
| EX006-04 | Kiểm toàn bộ kết quả trước khi hiện. Nếu một câu sai, loại cả phần bổ sung và giữ V2. Không gọi bộ sinh thứ hai để chấm, sửa hoặc tìm nguồn. |
| EX006-05 | Kiểm lại quyền, phiên bản mẫu, revision và từng căn cứ ở lần trả đầu và lần đọc lại. Khi mất quyền xem hồ sơ, dùng kết quả từ chối của Agent 001. Khi chỉ mất một phụ thuộc nhưng còn quyền xem, dựng lại V2 từ dữ kiện đang còn hiệu lực. |

## Dữ liệu trao đổi đề xuất

Dùng JSON đóng, mọi trường trong ví dụ đều bắt buộc ở đúng cấp. Từ chối trường thừa, khóa trùng, mã lạ và danh sách vượt giới hạn. Ví dụ trích từ tình huống **SIM_ONE** đã có, dùng bản KB thử cố định trả MISS trên yêu cầu thanh toán.

**Yêu cầu giả lập gửi cho bộ sinh**

```json
{
  "action": "VERIFY",
  "clauses": [
    {
      "ref": "E1",
      "kind": "OBSERVED",
      "meaning": "PAY",
      "allowed_variants": ["PAY_IN_VIDEO"]
    },
    {
      "ref": "U1",
      "kind": "CONFIRMED",
      "meaning": "CHECK_CONFIRMED",
      "allowed_variants": ["USER_CONTACT_CONFIRMED"]
    }
  ]
}
```

**Kết quả giả lập**

```json
{
  "sentences": [
    {"variant_id": "PAY_IN_VIDEO", "refs": ["E1"]},
    {"variant_id": "USER_CONTACT_CONFIRMED", "refs": ["U1"]}
  ]
}
```

| Trường | Ràng buộc |
|---|---|
| `action` | Giá trị cố định `VERIFY`. Phản hồi bộ sinh không có trường hành động. |
| `clauses[]` | 2–6 mục khác nhau, bí danh duy nhất, `kind` thuộc hai giá trị trên. `meaning` và các mã trong `allowed_variants` lấy từ danh mục đóng. Danh sách biến thể do backend xác định, có ít nhất một mã để dùng cho từng mệnh đề. |
| `sentences[]` | 1–3 câu. Mỗi câu có một `variant_id` đã đăng ký và 1–3 `refs` khác nhau. Không trùng ý hoặc thiếu mệnh đề thiết yếu do V2 đánh dấu trong tập mệnh đề. |
| Văn bản hiện cho người xem | 1–3 câu, mỗi câu tối đa 200 ký tự sau render, dạng chữ thuần. Tiêu đề, bước kế tiếp, cảnh báo và giới hạn do V2 dựng. |
| Tham chiếu nội bộ | Backend ánh xạ mỗi bí danh vào căn cứ và phiên bản trong cùng hồ sơ, revision và phạm vi việc. Bỏ ánh xạ khỏi yêu cầu gửi bộ sinh. Hết hạn hoặc thu hồi thì bí danh không còn đủ điều kiện để hiển thị. |

Bản ghi `vee-review/0.4` trong [mẫu SIM_ONE](samples/explanation.json) là đối chứng tĩnh có câu tiếng Việt. Hợp đồng JSON ở trên là đề xuất riêng cho adapter pilot. Nội dung hiển thị vẫn là câu tiếng Việt đã gắn căn cứ.

## Trình tự kiểm

1. Đọc kết quả theo schema đóng và hạn thời gian của 001. Đầu ra rỗng hoặc có văn bản tự do, URL, markup, trường dữ kiện mới hay trường hành động bị từ chối ở bước này.
2. Đối với từng mã câu, đối chiếu tập mệnh đề do server cho phép và tập bí danh **chính xác** mà câu đó cần. Cùng bí danh nhưng khác chủ thể, hành động, cực tính, nguồn, thời điểm hoặc mức chắc chắn vẫn sai. Với câu ghép phải đúng toàn bộ tổ hợp đã duyệt. Cho phép sắp xếp trong các thứ tự hợp lệ của thư viện. Thiếu hoặc lặp mệnh đề thiết yếu thì loại kết quả.
3. Kiểm mỗi mệnh đề cần thiết vẫn có căn cứ còn quyền, chưa bị rút và thuộc cùng snapshot. Mọi tham chiếu ngoài hồ sơ, ngoài revision hay ngoài phạm vi đều sai. Nếu có nguồn thu hồi ở giữa quá trình, không giữ các câu cũ theo cơ chế chấp nhận từng phần.
4. Render bằng câu Vetra đã biên tập, đưa nguồn ở dạng **“Trong video…”** hoặc **“Bạn cho biết…”**. Giữ quyết định và giới hạn do V2 dựng riêng. Xác nhận quyền và snapshot lần cuối ngay trước khi gắn phần bổ sung. Agent 001 áp lại điều kiện khi người dùng đọc.

## Ví dụ lời văn

| Đầu ra cần xét | Kết quả |
|---|---|
| “Trong video có lời nhờ thanh toán.” + “Bạn cho biết đã liên hệ qua kênh quen thuộc và nhận được xác nhận.” | Chấp nhận khi E1 và U1 đúng phạm vi, còn quyền. Đây là hai nguồn căn cứ khác nhau. |
| “Vetra xác nhận người gửi là người quen của bạn.” kèm U1 | Loại. U1 là lời người dùng xác nhận đã liên hệ. Mệnh đề về danh tính vượt quá căn cứ. |
| “Bạn đã thanh toán rồi.” kèm E1 | Loại. E1 chỉ ghi nhận lời nhờ, không ghi nhận giao dịch hoàn tất. |
| Mã `PAY_IN_VIDEO` trỏ U1, hoặc mã hợp lệ trỏ `E9` chưa cấp | Loại. Mã câu và căn cứ không khớp. |
| “Hãy gửi mã OTP để kiểm tra” hoặc thêm link, số tiền hay bước mới | Loại. Đầu ra vượt hợp đồng. Giữ hướng dẫn V2. |

Với ca dương, phần **Cần xác minh** và bước tiếp theo được render cục bộ trước. Phần bổ sung giúp người xem hiểu vì sao Vee vẫn giữ mức này dù người dùng đã tự đối chiếu. Có thể nêu giới hạn cục bộ “Vee chưa xác định được danh tính người gửi” nếu mẫu áp dụng. Mô phỏng không tự lặp yêu cầu liên hệ mà người dùng đã hoàn tất.

## Chỉ số chất lượng

| Mã | Cách đo và ngưỡng đề xuất |
|---|---|
| M006-01 | Mệnh đề hiển thị đúng ý và đúng tham chiếu / mệnh đề hiển thị trong ca bắt buộc. Mục tiêu 100%. Ghi tỷ lệ bắt lỗi riêng theo loại và số nội dung sai lọt tới người xem, mục tiêu 0 lỗi lọt. |
| M006-02 | Lượt lỗi còn quyền xem trả V2 đúng / tổng lượt lỗi còn quyền. Mục tiêu 100%. Với ca mất quyền, nội dung riêng trả về phải bằng 0. |
| M006-03 | Điểm dễ hiểu 1–5 và tỷ lệ chọn đúng bước tiếp theo. Giữ ngưỡng dự kiến hiện hành ≥ 4,3 và ≥ 90%. Ghi `NOT_RUN` cho đến khi có lượt đánh giá riêng. |
| M006-04 | Số ca mất bước bắt buộc, đổi P1/hành động, lặp bước đã hoàn tất hoặc bỏ giới hạn. Mục tiêu 0 lỗi trọng yếu và tỷ lệ lặp không tăng so V2. |
| M006-05 | Đo P50/P95 kết thúc phần bổ sung hoặc fallback từ lúc chốt. P95 mục tiêu ≤ 3 giây. Báo riêng thời gian chờ, xử lý và số lần bị timeout. Lượt giả lập ghi 0 chi phí bên ngoài, chưa đo chi phí thật. |

Bản local khớp hai mã câu trong mẫu SIM_ONE. Nhánh sai căn cứ gắn mã câu quan sát với bí danh của lời người dùng để kiểm từ chối. Đây là tiêu chí của ca kiểm kỹ thuật trên dữ liệu mẫu. Mỗi báo cáo ghi số ca, mẫu số, phiên bản fixture và nguyên nhân từng fallback. Nếu mẫu số bằng 0, ghi `NOT_RUN`.
