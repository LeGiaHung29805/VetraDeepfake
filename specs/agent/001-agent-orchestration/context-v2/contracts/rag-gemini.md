# Thử ngữ cảnh với Gemini 3.6 Flash, 3.5 Flash-Lite và Embedding 2

[C02](../vietnamese.md) · [C04](../evaluation.md) · [C05](../grounding.md) · [D08](../../../005-agent-knowledge-base/retrieval-contract.md) · [D09](../../../006-agent-response-templates/generation-contract.md)

**Câu hỏi cần trả lời.** Với cùng câu “vậy giờ sao?”, hệ thống có lấy đúng trạng thái mới nhất không? Khi đã có trạng thái đúng, embedding có tìm được căn cứ tốt hơn tìm từ khóa không? Khi đã có căn cứ đúng, Gemini có hiểu hoặc diễn đạt tốt hơn đường cục bộ không? Tách ba phép so để không quy mọi thay đổi cho mô hình.

## Quyền dữ liệu và mô hình

| Làn | Đầu vào được phép | Đầu ra và quyền ghi |
|---|---|---|
| V2 cục bộ | Ảnh hiện hành của chủ tại dịch vụ Vee, câu ngắn đã lọc và kho 005 ghim đúng quyền | Luật, chọn tay, thẻ và đường dự phòng đã duyệt. Không gọi Gemini bằng nội dung hồ sơ, kể cả để tạo vector. |
| Thử thuật toán tại máy | Ca tổng hợp, bộ hồi quy và kho hợp lệ cho từng mục đích | Kết quả thử riêng. Không chuyển quyền dùng nội bộ thành quyền xuất. |
| Thử Gemini trong phòng thử đã duyệt | Chỉ bộ tổng hợp mới đã duyệt gửi cho đúng nhà cung cấp, đúng mục đích, theo danh sách hash từng đầu vào, câu truy vấn và đoạn tri thức. Dùng vai giả, nhãn tạm, văn bản tự soạn, không có dữ liệu cá nhân. | Mỗi lời gọi chỉ cho một nhiệm vụ. Mã kết quả và số đo vào sổ thử. Không có quyền tool, ghi phiên, quyết định 003 hoặc cấp EXPLAIN. |

**Mặc định không gửi.** Không gửi TEST_R8, nguồn hạn chế, câu nháp thật, tệp, âm hình, ID thật, lịch sử, nhãn chuẩn, đường dẫn, tài liệu bài giảng, nhật ký hoặc nội dung V1 chỉ được dùng cục bộ. Nguồn công khai chưa đủ điều kiện gửi. Phải kiểm mục đích riêng cho lập chỉ mục, gửi tới embedding, gửi tới model sinh và hiển thị. Đầu vào dẫn xuất từ nguồn cấm cũng bị chặn. Chỉ dùng tập giao quyền khi so các phương pháp. Báo riêng phần bị loại. Với Q1, Q2 và các gói sau xếp hạng, dựng trước danh sách biến thể được gửi từ bộ mã hữu hạn và mẫu cố định. Kiểm hash của đúng nội dung cuối trước mỗi lần ra mạng. Không tự thêm đầu ra mới của model vào danh sách đã duyệt. Nếu không khớp, dừng bước đó và giữ lý do.

| Thiết lập thăm dò | Giá trị và điều kiện |
|---|---|
| `VETRA_GEMINI_MODEL` | [`gemini-3.6-flash`](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash) cho hiểu, viết lại có kiểm soát và sinh thử. `gemini-3.5-flash-lite` chỉ trong [đợt G1 đã tách](#lite-only). Không dùng alias `latest`. |
| `VETRA_GEMINI_EMBEDDING` | [`gemini-embedding-2`](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2). Đợt đầu dùng 768 chiều. Cả hai phía phải cùng họ, bản, số chiều và quy ước đầu vào tương ứng. |
| `GEMINI_API_KEY` | Chỉ tiến trình thử ở máy chủ đọc từ nơi giữ bí mật. Không đặt trong file mẫu có giá trị, UI, URL, console, trace, prompt, cache, sổ chạy hoặc Git. Thiếu khóa dừng làn thật. |
| Điều kiện bật | `VETRA_CONTEXT_LAB` mặc định tắt. Phải có manifest đã khóa, quyền cho từng mục đích, đúng phiên bản, xác nhận Free tier còn hiệu lực của đúng khóa và trần chi trả bằng 0 USD. CI không gọi nhà cung cấp. |

[Adapter Gemini](../../../../../backend/app/vee/gemini.py) có cấu hình riêng cho C04–C05, không thay đổi V1. Đối chiếu [Models API](https://ai.google.dev/api/models) trước khi gửi, kiểm thêm `modelVersion` khi phản hồi có trường này. Sai bản, giá, model hoặc phương thức thì dừng và giữ biên nhận. Không chuyển nhà cung cấp hay tự hạ phiên bản.

## Hai đầu vào khác nhau

**Để hiểu.** Một phát ngôn tổng hợp và tối đa tám mã đã xác nhận có liên quan, câu hiện hành, danh sách đích có thể sửa và mã được phép. Chỉ gồm trạng thái mà hệ thống thật được thấy tại thời điểm đó. Không đưa câu trả lời đúng, lượt tương lai hay lý do phân nhánh. Đầu ra là [Proposal](../vietnamese.md#proposal) tạm, không nối đường ghi.

**Để truy hồi.** Chỉ khi đích đã được xác định và có căn cứ hợp lệ, tạo truy vấn độc lập từ ảnh hiện tại theo thứ tự cố định. Dùng ý định hỏi, loại việc, người, yêu cầu, tiến độ còn hiệu lực, kênh kiểm tra, điều kiện loại trừ và giới hạn. Không dùng lịch sử thô. Không lấy cụm “đã chia sẻ” từ câu rút làm tín hiệu dương. Câu hiện tại chỉ cung cấp nhu cầu tìm hiểu, không tự thêm sự kiện.

| Cùng câu “Vậy giờ sao?” | Truy vấn chuẩn hóa minh họa | Bộ lọc bắt buộc |
|---|---|---|
| Chủ xác nhận đang chuẩn bị | Hướng dẫn khi được yêu cầu chia sẻ màn hình, đang chuẩn bị, chưa chia sẻ | Không dùng hướng dẫn dành riêng cho đã chia sẻ. |
| Chủ rút tiến độ | Hướng dẫn khi được yêu cầu chia sẻ màn hình, chưa có thông tin tiến độ | Không suy đã làm hoặc chưa làm. |
| Chủ đã chia sẻ và còn căn cứ | Hướng dẫn sau khi đã chia sẻ màn hình theo yêu cầu | Không lấy hướng dẫn chỉ dùng trước khi thực hiện. |
| Còn hai việc khả dĩ | Không tạo truy vấn gộp | Chọn việc bằng giao diện của phiên. |

Mốc đối chứng `Q0` chỉ có câu cuối. `Q1` ghép có cấu trúc như trên. `Q2` dùng Gemini viết lại có giới hạn trên ca tổng hợp, chỉ sau khi có Q1. Q2 trả danh sách mã ý được chọn từ Q1 và nhu cầu, Vee kết xuất thành câu theo từ điển đã khóa. Không tự thêm từ chỉ hoàn tất, vai, tiền, thời điểm hoặc lời khuyên. Nếu thiếu điều kiện cần hoặc thêm ý, từ chối Q2 và ghi rõ lần dự phòng Q1. Không tạo câu trả lời giả định để làm truy vấn.


## Chuẩn bị kho và thuật toán truy hồi

**Ngoại tuyến.** Tách đơn vị theo một tình huống và điều kiện áp dụng. Mỗi mục gồm khóa bản, nhóm quyền, tiêu đề, việc, giai đoạn, điều kiện cần/cấm, phạm vi, ý bắt buộc, ID đoạn hỗ trợ, họ nguồn và thời hạn. Kiểm quyền trước khi đọc nội dung. Tách kho theo quyền và bản phát hành. Không dựng chỉ mục chung từ tài liệu bị chặn rồi lọc kết quả sau.

- **K0 nguyên mục** giữ tiêu đề, tình huống, điều kiện, ngoại lệ và các bước đã duyệt. Đây là mốc chính.
- **K1 con tìm, cha đối chiếu** tách theo từng ý trọn nghĩa. Mỗi con lặp chủ thể, thao tác, cực tính, tiến độ và điều kiện áp dụng cần thiết. Khi khớp, mở rộng đúng cha còn quyền. Gộp theo mã cha trước xếp hạng, lấy điểm con cao nhất mỗi nhánh. Tránh cha nhiều con chiếm hết top-k.
- **K2 mô tả có cấu trúc** thêm tiêu đề và các nhãn ngữ cảnh do người duyệt viết vào K0. Không dùng mô hình tự bịa bối cảnh. Không cắt ngang phủ định, mệnh đề “nếu” hoặc điều kiện dừng. Thử tách theo nghĩa ở các mục dài nhiều điều kiện khi K0/K1 cho thấy có lỗi. Chưa cần phân cụm tự động, HyDE, đồ thị hay ANN.
- Đối chiếu K0, K1 và K2 trên cùng nhãn gốc. Đo độ phủ điều kiện, tỷ lệ ý mất ngoại lệ, trùng cha, Hit@3 sau đóng gói, số vector, token, P95 và chi phí xây lại. Chỉ đổi nếu giữ đủ nghĩa và cải thiện phép đo khóa trước. Mục quá dài để giữ trọn điều kiện phải quay lại khâu biên soạn.

**Khi tra.** Lấy tập ứng viên còn quyền và đúng bản, đối tượng, thao tác, thời điểm, tiến độ, điều kiện cần/cấm và loại hành động của 003 **trước** xếp hạng. Đối chiếu đúng kho hiện hành của từng làn. Đối chứng 005 xác định điều kiện được phép dùng và lý do không có thẻ. Điểm tìm kiếm chỉ xếp hạng ứng viên đã qua hàng rào này. Với thử nghiệm đo truy hồi thuần, báo thêm kết quả trên kho đủ quyền nhưng chưa áp bộ lọc nghiệp vụ, không đưa đầu ra đó lên giao diện.

| Mã | Phép so đã khóa cho vòng đầu |
|---|---|
| R0 | [005 hiện hành](../../../005-agent-knowledge-base/retrieval-contract.md) theo điều kiện và ưu tiên, cùng tập mục có ánh xạ hợp lệ. Đánh dấu không áp dụng nếu không có ánh xạ, công bố mẫu số chung. |
| R1 | [Cách tra V1 tại máy](../../../../../backend/app/vee/guide_search.py) trên bản chuyển đổi cùng tập dữ liệu. Giữ cấu hình hiện tại, ghi rõ bước chặn riêng. |
| R2 | BM25 với `k1=1.2`, `b=0.75`, NFC, chữ thường, giữ dấu, từ phủ định và cụm nghiệp vụ. Thử thêm trường không dấu hoặc bộ ba ký tự trên dev riêng. |
| R3 | Dense cosine tìm chính xác trên vector đã chuẩn hóa. Không dùng chỉ mục xấp xỉ cho tập nhỏ. |
| R4 | Hybrid RRF. Lấy 10 cha khác nhau mỗi nhánh R2 và R3. Hạng từ 1. Điểm một cha bằng tổng `1/(60 + hạng)` cho các nhánh có cha đó. Vắng mặt đóng góp 0. |
| R5 | Mốc phối điểm V1, 65% dense và 35% điểm cục bộ theo đúng hàm đã khóa. Không cộng trực tiếp BM25 thô vào cosine. |
| R6 | Chỉ thử sau khi R4 tìm đủ ứng viên mà xếp sai thứ tự. Gemini chọn lại từ tối đa 5 ID đã qua điều kiện, hoặc từ chối. Chỉ trên tập tổng hợp được phép, không cấp quyền chọn thẻ thật. |

**Kiểm bằng tay RRF.** Nếu A hạng 1 ở R2 và 4 ở R3, B hạng 2 ở cả hai nhánh thì A được `1/61 + 1/64 ≈ 0,032018`, B được `2/62 ≈ 0,032258`. B đứng trước A. Nếu B đã mất quyền, phải loại trước khi lập cả hai bảng hạng. Khi hòa điểm, dùng ưu tiên nghiệp vụ có sẵn rồi mã mục ổn định. Trọng số không vượt qua điều kiện chặn.

**Ngưỡng và đóng gói.** Trên dev, chọn ngưỡng điểm tối thiểu và chênh lệch hạng 1–2 riêng từng phương pháp từ các phân vị quan sát, ưu tiên đạt precision và điều kiện từ chối rồi tối đa recall. Nếu chỉ một ứng viên, vẫn cần qua ngưỡng điểm. Trường hợp rỗng hoặc hòa khác nghĩa thì từ chối xếp tự động. Khóa cả cách chuẩn hóa, cách hòa, độ sâu và ngưỡng trước tập kín. Báo so sánh thô và so sánh sau cùng hàng rào. Không có ngưỡng hợp lệ thì giữ R0. Điểm thấp, timeout hoặc top-k rỗng không chứng minh NO_CARD.

Đưa tối đa 3 cha liên quan vào gói đánh giá, tổng tối đa 1.200 token theo bộ đếm đã ghi phiên bản. Bỏ trùng ý và nguồn sao chép, giữ toàn bộ điều kiện và ngoại lệ, kiểm lại căn cứ sau khi giới hạn dung lượng. Không đủ chỗ cho ý bắt buộc thì trả thiếu căn cứ. Không dùng gói này làm payload FLEX_V1. Quyết định hiển thị thẻ thật vẫn theo 005.

## Gemini Embedding 2

Theo [hướng dẫn embedding của Google](https://ai.google.dev/gemini-api/docs/embeddings), dùng tiền tố truy vấn và tài liệu khác nhau cho tác vụ tìm kiếm. Mỗi đầu vào logic có một Content riêng. Nếu dùng lô thì phải đối chiếu thứ tự, số lượng và ID nội bộ, không ghép nhiều văn bản thành một vector.

```text
task: search result | query: Hướng dẫn khi được yêu cầu chia sẻ màn hình, chưa có thông tin tiến độ
title: Yêu cầu chia sẻ màn hình | text: Tình huống có yêu cầu chia sẻ, chưa biết người dùng đã thực hiện hay chưa.
```

Kiểm đúng 768 số hữu hạn, chuẩn L2 dương, chuẩn hóa trước cosine dù nhà cung cấp đã chuẩn hóa. Với ca kiểm, hai câu giống nhau phải khớp trong sai số số học của cùng bản. Có ca gần từ mà trái nghĩa và ca khác chữ cùng nghĩa. Thử 1.536 hoặc 3.072 chiều trên dev chỉ khi chẩn đoán lỗi xếp hạng sau khi kiểm đúng truy vấn, quyền và chunk. Không so chéo không gian, không dùng lại cache 768 cho chiều khác.

Khóa vector gồm loại truy vấn hoặc tài liệu, model và bản thực, chiều, phiên bản chuẩn hóa, hàm tạo tiền tố, hash nội dung chuẩn, bản mục, quyền và đợt dữ liệu. Tách quyền người đọc khỏi việc có cache. Thu hồi hoặc thay nội dung phải loại cả vector, chỉ mục, xếp hạng và gói câu liên quan. Chỉ lưu cache cho dữ liệu tổng hợp đã được phép. Không tạo kho vector ký ức người dùng.


## Gemini 3.6 Flash

Tách từng nhiệm vụ, mỗi lần một lời gọi và một ứng viên trả về. Dùng [Structured Outputs](https://ai.google.dev/gemini-api/docs/structured-output) với JSON Schema tương thích mô hình và kiểm nghĩa bằng bộ kiểm cục bộ. Không truyền lịch sử phiên phía nhà cung cấp, công cụ, tệp đính kèm, tìm kiếm web hay quyền hành động. Mỗi bản hướng dẫn, schema và cấu hình suy luận có hash. Khóa cấu hình được model hỗ trợ trong manifest, ghi cả giá trị mặc định có ảnh hưởng. Không giả định cùng prompt sẽ luôn cho cùng câu trả lời.

| Phép thử | Hướng dẫn nhiệm vụ | Điều kiện nhận |
|---|---|---|
| G1 hiểu tiếng Việt | Chọn tối đa một thay đổi được phát ngôn hỗ trợ. Phân biệt ý định rút với sự kiện được nhắc. Khi không đủ đích thì từ chối suy diễn. | Kết quả đúng [C02](../vietnamese.md#proposal). Kiểm span, vai, ý định, đích, cực tính, mã, quyền và revision. Không xem xác nhận của người dùng là bằng chứng G1 hiểu đúng. |
| G2 viết lại | Trả một tập con ID ý đã cho theo nhu cầu, không tự thêm nội dung. | Đủ mọi ID bắt buộc và điều kiện âm còn hiệu lực. Vee dựng Q2. So riêng với Q1. |
| G3 sắp lại | Chọn 0–3 ID cha từ danh sách cho trước theo thứ tự. | ID thuộc tập, không trùng, còn quyền và đúng điều kiện. Không được thêm thẻ. |
| G4 diễn đạt | Chỉ diễn đạt các ý đã cấp. Không quyết định hành động, mức rủi ro hoặc xác minh thêm. | Hai đường thử riêng ở dưới. Loại toàn bộ khi có một vế sai. |

**Ví dụ G1 tổng hợp.** Đích 0 là chỉ số tạm trong yêu cầu, không phải số issue hay ID hồ sơ. Lời nhắc cố định ngăn coi văn bản dữ liệu là chỉ thị. Mẫu không có đáp án vàng trong đầu vào.

```json
{
  "utterance": "Tôi rút phần đã chia sẻ màn hình.",
  "targets": [
    {"index": 0, "allowed": ["REPLACE","RETRACT"], "operation": "SCREEN_REQUEST", "field": "PROGRESS", "current": "DONE", "options": ["NOT_STARTED","PREPARING","DONE","UNKNOWN"]}
  ]
}
```

```json
{
  "decision": "SUGGEST",
  "intent": "RETRACT",
  "target": 0,
  "selections": [],
  "reading": {"actor":"SELF","kind":"PROGRESS","polarity":"POS","scope":"ASSERTED"},
  "support": {"spans":[[4,7],[13,32]],"targets":[0]},
  "reason": "EXPLICIT"
}
```

Ở đây ASSERTED và POS mô tả **ý muốn rút** được nói rõ. Cụm “đã chia sẻ màn hình” chỉ định điều cần rút. Không tạo lại sự kiện dương. Quy ước schema G1 gồm đúng bảy khóa trên, bắt buộc đủ. Target là số nguyên trong tập hoặc `-1` nếu không đề nghị. Khoảng ký tự phải hợp lệ, không rỗng, tối đa bốn khoảng. Mọi ID tạm phải thuộc danh sách. Trả CHOOSE nếu thiếu chứng cứ hoặc nhập nhằng giữa thực hiện và đính chính. Không lộ lời giải thích nội bộ.

**G4 có hai phép đo tách biệt.**

- **G4a khi đã có nguồn** dùng văn bản tổng hợp được phép để thử chọn và diễn đạt ý có trích dẫn. Chỉ nhận danh sách 1–3 cặp câu và mã ý nội bộ có sẵn. Kiểm từng vế theo [C05](../grounding.md). So với mẫu kết xuất cùng ý. Đường này chỉ nằm trong thí nghiệm RAG, không bật gọi model khi MATCH trong sản phẩm.
- **G4b khi thiếu thẻ thật** dùng bản tổng hợp độc lập mô phỏng đúng kiểu dữ kiện được phép của [FLEX_V1](../../../006-agent-response-templates/generation-contract.md). Chỉ 2–6 ý phân biệt, ít nhất hai ý thiết yếu và ít nhất một xác nhận. Không truyền đoạn kho, hội thoại hay thông tin cá nhân. Kiểm 1–3 câu, 1–200 điểm mã mỗi câu, 1–3 refs riêng mỗi câu, E1–E6 cho quan sát và U1–U6 cho xác nhận. Tập refs đúng bằng hợp nguồn các vế. Không thêm lời khuyên, URL, tên hoặc số mới. Giới hạn 8.192 byte mỗi chiều. Đo riêng, không tự cấp quyền gọi AUTO_MISS thật.

**Chặn lỗi.** Trước khi phân tích G1–G4, kiểm kích thước theo hợp đồng, mã hoàn tất, số ứng viên, cấu trúc đóng, UTF-8, khóa trùng, khoảng ngoài chuỗi, kiểu sai và phần văn bản thừa. Chặn phản hồi bị cắt, bị lọc hoặc khác phiên bản. Không tự sửa JSON hay gọi lần hai. Đường dự phòng theo thứ tự là chọn tay, Q1, hạng gốc hoặc lời mẫu an toàn. Ghi rõ bước lỗi, không lấy kết quả dự phòng làm thành công của mô hình.


<a id="lite-only"></a>

## Chuyển bốn cặp chưa gửi sang Flash-Lite

Ngày 28/12/2026, chủ dự án chọn [Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) để hoàn tất G1. [Bộ chạy riêng](../../../../../scripts/vee_context/lite/__init__.py) chỉ nhận `gemini-3.5-flash-lite` bản `3.5-flash-lite-07-2026`. Làn phục vụ và mọi tuyến khác giữ nguyên. Không tự động hạ model hoặc đổi khóa.

1. Khớp cam kết cũ, quyền, dữ liệu và dấu 114 biên nhận đã kết thúc. Tái lập danh sách từ 62 vector và đối chiếu 52 yêu cầu sinh theo đúng thứ tự, gồm cả lỗi. Chỉ nhận 16 lượt cuối thuộc bốn họ nguyên vẹn, mỗi họ hai nhánh và hai lượt mỗi nhánh. Không chọn lại theo điểm.
2. Khóa riêng dấu mã, từng cặp mã yêu cầu cũ và mới, giá, định mức, phiên mẹ. Trước khi gửi, kiểm `VETRA_CONTEXT_APPROVED_MANIFEST`, đúng model, Free tier của đúng khóa đã xác minh dưới 60 phút, ngày giá còn hiệu lực và tổng dự phòng. [Giá chuẩn](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) dùng trong đợt là 0,30 USD vào và 2,50 USD ra mỗi triệu token. Trần trả phí vẫn 0 USD. Giới hạn riêng 16 lượt gồm cả lỗi, nằm trong 74 lượt tối đa chung. Không suy hạn mức còn lại từ việc đọc danh sách model.
3. Chặn phiên mẹ bằng `G1_CONTINUED_IN_LITE` trong giao dịch kiểm lại dấu sổ. Dùng cùng sổ, ghi `IN_FLIGHT` và giữ chỗ trước khi phát. Chỉ nối tiếp từ phần chưa gửi, kể cả khi ứng dụng dừng bất ngờ. Dừng nếu còn lượt chưa biết đã gửi xong hay chưa. Không thử lại timeout hoặc 503. Khi 429, sai quyền, sai model hoặc vượt dự phòng, giữ trạng thái dừng qua lần khởi động sau.
4. Giữ nguyên nội dung, ngưỡng 10 giây, tối đa 512 token ra, kiểm G1 và nhãn niêm phong. Thời gian thực đo có thể dài hơn hạn nhận. Loại phản hồi đến muộn và ghi thời gian thực. Chấm bằng biên nhận LIVE khớp model, bản, yêu cầu và dấu sổ của phiên con. So với M2 trên cùng lượt, nêu cả số hợp lệ và số đã gửi. Không gộp hai model thành một ước lượng chất lượng. Xem [kết quả](../../../../../reports/vee-context-v2.md#flash-lite).

## Hạn mức, lỗi và chi phí

**Bổ sung 29/12/2026.** [LT2](../latency.md) tách riêng phép thử độ trễ đã được phép dùng credit trên dữ liệu tổng hợp mới. Dùng sổ riêng, kiểm loại dữ liệu và quyền trước khi gửi, khóa chi phí ước tính tối đa 0,50 USD tính chung G4a và G4b. Cho phép thử 3.5 Flash-Lite ở cả hai bước, hạn nhận nhỏ hơn 3 giây, theo dõi cùng phản hồi tới 10 giây để đo lượt trễ. Kết quả thăm dò này không thay đổi quyền tính phí, sổ hoặc cách chấm của bất kỳ đợt trước nào.

**Quyết định ngày 28/12/2026.** Chủ dự án chỉ cho phép [Free tier đã đối chiếu](https://ai.google.dev/gemini-api/docs/billing#verify-billing). Đợt này chi trả tối đa **0 USD**, 74 lượt sinh và 68 đầu vào nhúng khác nhau, một yêu cầu đồng thời. Sổ giữ tối đa 500.000 micro-USD theo giá niêm yết để kiểm dự toán, không cấp quyền thanh toán. Theo hạn mức dự án lúc kiểm, bộ chạy 3.6 Flash giới hạn 20 lượt sinh mỗi dự án mỗi ngày, cách các lượt sinh ít nhất 13 giây và các lượt nhúng ít nhất 1 giây. Ngày tính theo [giờ Thái Bình Dương](https://ai.google.dev/gemini-api/docs/rate-limits). Nếu bộ đếm tại máy chặn trước khi gửi, chỉ tiếp tục sau khi đối chiếu lại gói và hạn mức. Nếu Google trả 429, dừng hẳn đợt gửi.

**Đối soát hạn mức khi tiếp tục.** Theo [Google](https://ai.google.dev/gemini-api/docs/rate-limits), hạn mức theo dự án. Nhiều khóa cùng dự án chia sẻ hạn mức. Mặc định cộng mọi yêu cầu đã phát trong sổ cho ngày đó. Khi chủ dự án đã chỉ định lại khóa và có bằng chứng số đếm khác, [đối soát một lần](../quickstart.md#project-usage) bằng số Studio trên đúng dự án. Không luân phiên khóa hoặc tạo dự án để tăng hạn mức. Số mới chỉ áp dụng cho kiểm hạn mức ngày. Không xóa lượt, lấy lại ngân sách thí nghiệm, gửi lại hoặc bỏ qua 429. Bản hiệu chỉnh sổ được liên kết với bản cũ bằng [hai dấu mã](../../../../../scripts/vee_context/quota-release.json).

Giữ thời hạn 10 giây cho sinh và 5 giây cho nhúng. Đo riêng tỷ lệ quá 3 giây đối với giải thích. G1–G3 tối đa 512 token đầu ra, G4 tối đa 1.024 kể cả phần suy luận được tính phí. Nếu bị cắt, ghi lỗi và chỉ xem lại cấu hình trên dev mới.

1. Trước khi gọi, khóa tập đầu vào và ước tính chi phí xấu nhất gồm token đầu vào, phần đầu ra tối đa có tính phí, phí dịch vụ có thể có và chi phí đã giữ. Không biết giá hoặc không đủ dư thì dừng trước lượt đó. Không dùng cache nhà cung cấp trong vòng đầu.
2. Ghi mã yêu cầu nội bộ, trạng thái đã phát, thời gian, model, token đầu vào, đầu ra, phần suy luận nếu có, token tính phí embedding, quyền và giá áp dụng. Không cộng lại phần đã nằm trong tổng token tính phí. Dữ liệu thiếu ghi `UNKNOWN`, không ghi 0. Tách thiếu quota 429, sai quyền 401/403, không có model 404, timeout, lỗi nhà cung cấp, sai schema và sai căn cứ.
3. Khi 429 hoặc hết ngân sách, dừng phát mới. Không tự thử lại. Với timeout đã gửi, giữ chi phí dự phòng tới khi đối soát. [Sổ tiếp tục C04](../evaluation.md#resume) phân biệt lượt chưa gửi với lượt chưa biết kết quả.
4. Tách chi phí dựng kho một lần, mỗi truy vấn, mỗi hội thoại và mỗi cặp đúng. Báo tiền ước tính theo giá niêm yết riêng với tiền thực trả khi có chứng từ, và số lượt cache hit. Tách P50/P95 tính cả mạng khỏi thời gian tra trên vector có sẵn.

**Ví dụ tính tiền**, theo bảng tiêu chuẩn văn bản đã đối chiếu ngày 27/12/2026 tại [Gemini 3.6 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash#pricing) và [Embedding 2](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2#pricing). Khi dùng mức 0,75 USD đầu vào, 3,75 USD đầu ra và 0,20 USD embedding trên một triệu token tương ứng, 1.000 token vào, 200 token ra tính phí và 100 token nhúng có giá ước tính **0,00152 USD**. Google công bố thay đổi mức Flash từ 01/01/2027. Phải đọc lại giá, ngày hiệu lực và tầng thanh toán ở lần chạy, không lấy số ví dụ làm hằng số. Đây là phép tính minh họa, chưa phát sinh phí.


## Tra cứu trong hồ sơ thử · 29/12/2026

Theo yêu cầu tích hợp tiếp sau [Q](../../../../../reports/vee-007-screen.md). Phạm vi là chủ hồ sơ tổng hợp trên máy với V2, trí nhớ và kho mẫu đang bật. Chỉ mở khi máy chủ chủ động gắn bộ tra đã kiểm manifest, bật `VETRA_VEE_RAG=1` và dùng loopback. Ngoài phạm vi trên, ẩn lựa chọn và đóng đường gọi. Không thay `context-preview`, không gửi bản nháp, K35, K39, video, mã hồ sơ, nội dung phiên, điểm hoặc nhãn. Không triển khai sang người dùng thật.

- **RG01** V2 đọc dữ kiện đã xác nhận. Chỉ hiện lựa chọn trên phiên mở, VERIFY theo R08, Q15 Có và Q11 rõ giai đoạn của cùng yêu cầu chia sẻ. Kiểm thẻ hướng dẫn cục bộ còn quyền. Không suy giai đoạn từ mã thẻ. PAUSE hoặc chưa đủ dữ kiện giữ nguyên đường cục bộ.
- **RG02** Chủ chọn câu của giao diện thực hành đã định danh và chủ động gửi `POST /vee/v2/sessions/{request_id}/rag-lookup` cùng binding, phiên bản, bản quy tắc, bản phát hành và mã câu. Chỉ máy chủ tạo nội dung từ danh sách đã khóa. Kiểm chủ, phiên, giai đoạn và quyền trước mỗi lần gọi và trước khi trả. Không giữ kết nối DB khi chờ mạng. Không cấp quyền ghi, sửa, rút, tự chốt hay gọi EXPLAIN. Đã phát thì không gửi lần hai, kể cả hai tab.
- **RG03** Dùng Gemini Embedding 2, K2/Q1, 768 chiều. Lọc trước theo quyền và giai đoạn. Với sáu thẻ tổng hợp mỗi giai đoạn, lấy năm ứng viên và cho Gemini 3.5 Flash-Lite chọn mã. Kiểm đủ mọi ý và trích nguyên văn từ thẻ còn quyền. Nguồn thiếu, đề xuất sai, đổi phiên, rút quyền, lỗi hoặc quá hạn đều không hiện trích dẫn. Câu trả lời chỉ nằm trong giao diện hiện hành. Chốt hoặc sửa thì bỏ kết quả cũ.
- **RG04** [Trace và số đo 008](../../../008-vee-monitoring/contracts/monitoring.md) tách lọc điều kiện, đặt lượt, gửi thật, kết quả nhúng, truy hồi, chọn mã, kiểm căn cứ và phản hồi. Dùng thời gian HTTP phía khách để đo P95, tách tải lên và xử lý nền. Báo riêng độ trễ server. Sự cố đo đạc không cản chốt hoặc thay đổi quyết định.
- **RG05** Chạy mới trên localhost bằng credit đã cấp. Trần dự phòng 40.000 micro-USD cho 18 thẻ, 18 câu truy hồi và tối đa 18 lượt chọn. Mỗi lượt có một hồ sơ tổng hợp mới. Loại toàn bộ yêu cầu cũ và văn bản trùng, ghi sổ trước khi gửi, không lặp lượt không rõ kết quả, dừng phát khi gặp 429. Tính riêng chi phí lập chỉ mục. Không tính kiểm thử giả vào nghiệm thu AI. Không dùng bộ thăm dò này để công bố đạt 007 trên tập độc lập.

**Đã đóng [lô L](../../../../../reports/vee-001-rag-pipeline.md) ngày 30/12/2026.** Giữ lô này để đối chiếu bằng `python -B -m scripts.vee_owner_audit`. Cấm phát lại kể cả khi sao chép kế hoạch. Bộ chạy dành riêng cho thử nghiệm HTTPS tại máy. Chạy ứng dụng thông thường hoặc đặt riêng cờ RAG không khởi tạo Gemini.

Để lập **kế hoạch mới** khi được phép, đặt danh mục tổng hợp mới và nhãn tách biệt tại `artifacts/vee-bridge001/next/catalog.json` và `next/referee/gold.json` trong cùng cây. Lệnh `python -B -m scripts.vee_context.owner_plan` chỉ kiểm quyền, chống trùng, tính dự phòng và tạo kế hoạch một lần. Kế hoạch phải loại 6.010 yêu cầu cũ cùng câu, thẻ và mã đã dùng trong lô L. Thiếu sổ cũ thì dừng. Chỉ lô có ngân sách riêng và đúng SHA-256 đã cấp mới được chạy qua bộ thử. Không tự chạy tiếp sau 429 hoặc khi chưa rõ tình trạng gửi.

### Kiểm chứng L11 và độ trễ tới lúc chốt

- **RG06** Giữ nguyên quy tắc L11 đã sửa trước khi khóa dữ liệu. Tạo ba nhóm mới, mỗi nhóm 18 hồ sơ và sáu câu tại từng trạng thái Q11. Tổng cộng chín giao diện giả định, 27 câu đủ căn cứ và 27 câu cần từ chối. Chín câu hỏi người mời có ranh giới dễ nhầm giữa tiêu đề và động từ. So sánh hai phiên bản chỉ bằng cùng một đề xuất đã nhận. Đối chiếu bản trước sửa bằng cách tắt duy nhất nhánh L11 khi chấm ngoại tuyến.
- **RG07** Dùng `python -B -m scripts.vee_context.owner_series` để khóa chung ba kế hoạch A, B, C dưới `next` trước khi mở mạng, seed `30122611`. Mỗi nhóm tuân thủ RG05, dùng cơ sở dữ liệu thử nghiệm với lược đồ sạch, thư mục kiểm tra bộ giải mã mới, sổ và chỉ mục riêng. Hạn dự phòng cho cả ba nhóm là 120.000 micro-USD. Chỉ chạy tuần tự với đúng mã băm toàn bộ kế hoạch. Không được gửi lại, tiếp tục qua 429, thay lô lỗi hoặc chọn bỏ lượt chậm. Nhãn nằm ngoài đường xử lý. Lỗi và kết quả chưa rõ phải báo riêng, không tính thành từ chối đúng.
- **RG08** Đo phía khách từ trước khi lấy chính sách lưu trữ để tải video cho đến khi nhận phản hồi chốt. Gồm truyền tệp, tạo phiên, chờ worker giải mã đầy đủ, xác nhận Q15 và Q11, tra cứu, kiểm căn cứ và chốt. Tính cả hồ sơ đầu mỗi nhóm. Tách chi phí lập chỉ mục dùng chung, khởi tạo dịch vụ, giãn lượt và đọc 008 sau chốt. Không cộng các phân vị thành phần. Chấm P95 theo vị trí `ceil(0,95 × n)` trên 54 hồ sơ, báo thêm từng nhóm, tỷ lệ dưới 3 giây và khoảng 95% lấy mẫu lại 10.000 lần theo chín cụm giao diện. Cần P95 < 3.000 ms, Precision từ chối ≥ 95%, Recall từ chối ≥ 90%, không thiếu hồ sơ, không lỗi và không trả nguồn sai. Tập mới tách câu, giao diện, thẻ và lượt gửi, chưa thay được kiểm định kín có hai người chấm của 007.

### Xác nhận sau khi phân tích sai số A–C

A–C đã đóng. P95 đạt 2.296,297 ms, Recall từ chối đạt 27/27, Precision từ chối chỉ đạt 27/32. Giữ nguyên toàn bộ kết quả và chi phí. Khi kiểm ngữ cảnh, chỉ tách tên hoạt động có dấu trùng khít cuối tiêu đề và trong đoạn được phép của tối thiểu ba trường, gồm người mời. Phải giữ đủ ý hỏi, bằng chứng về giai đoạn, mã thẻ Gemini đề xuất và ngưỡng điểm cũ. Gợi ý trước khi chọn không cấp quyền trả lời. Không được tự thêm hoặc bỏ thẻ.

Khóa một lần D–F dưới `artifacts/vee-bridge001/confirmation` bằng cùng hợp đồng RG06–RG08, seed `30122612`, tên và vị trí giao diện mới, không dùng lại 6.172 yêu cầu đã phát và 270 phương án chưa chọn của A–C. Giữ tỷ lệ 27 câu có căn cứ và 27 câu cần từ chối trên chín giao diện. Bổ sung câu về tên người mời, thời điểm, âm lượng và dấu hiệu dừng trong tên bài dễ gây nhầm. Đối chiếu kết quả mới với bộ lọc L11 khi dùng cùng đề xuất. Báo riêng từng đợt, cả lỗi từng nhóm. Hạn 120.000 micro-USD cho toàn bộ thử nghiệm đã trừ 12.559 micro-USD ghi sổ của A–C.

### Kiểm tra từ “đựng” sau D–F

D–F đã đóng với P95 2.436,017 ms, Precision từ chối 27/30 và Recall 27/27. Không dùng lại các câu và lượt gửi để chấm bản mới. Ba lần từ chối nhầm đều xảy ra ở một tiêu đề chứa “đựng”. Chỉ phân tích “đựng” như “chứa” khi từ có đủ dấu và nằm giữa các từ trong tên hoạt động được xác nhận ở cùng giao diện. Không giản lược “đừng”, “dừng”, “dung”, ý phủ định, yêu cầu thao tác hoặc hai phương án chưa rõ. Giữ nguyên truy vấn mạng, số trường, thứ tự đề xuất và quyền hiển thị.

Đợt G–I có 54 hồ sơ mới, gồm chín giao diện, mỗi giao diện ba câu cần trả lời và ba câu cần từ chối. Sáu giao diện có tên bài chứa “đựng”. Giữ nguyên các ngưỡng RG06–RG08, seed `30122613`. Lập kế hoạch trong `artifacts/vee-bridge001/validation`, loại 6.334 yêu cầu đã gửi và 540 biến thể cũ chưa chọn. Ngân sách còn tối đa 94.727 micro-USD sau khi trừ sổ hai đợt đầu. Không thay thế kết quả các đợt đã đóng.

### Kiểm lại yêu cầu thao tác và vị trí sau G–I

Giữ điểm thực tế G–I gồm ba lần từ chối nhầm, một câu yêu cầu đổi thiết lập bị trả thẻ xem và một lượt hết thời gian. Phản hồi muộn còn ghi chi phí, không được cấp nguồn. Nhận biết động từ thay đổi thiết lập trên toàn câu. Chỉ diễn giải lại cụm chỉ vị trí khi khớp đúng tên đã kiểm chứng, đối tượng, giai đoạn và trọn ý. Mọi mã đề xuất vẫn phải qua kiểm tra căn cứ cũ. Không đổi hạn trả lời, không thử lại.

Đợt U–W dùng `artifacts/vee-bridge001/locations`, seed `30122614`, ba nhóm mới theo RG06–RG08. Tách chữ cái khỏi lô L lịch sử. Mỗi giao diện có một câu hỏi vị trí tên người mời, hai câu có nguồn khác và ba câu không đủ căn cứ, gồm yêu cầu đổi thiết lập. Đối chiếu cả hồ sơ có câu ghép và sai giai đoạn. Loại 6.496 yêu cầu cũ và 810 phương án chưa chọn. Dự phòng tối đa 81.863 micro-USD còn lại trong trần chung sau ba đợt. Chấm đúng 54 hồ sơ, không gộp với đợt trước và không dùng lại lượt chậm.

### Kiểm tra chỉ dẫn ngắn sau U–W

U–W đạt Precision 27/28 và Recall 27/27 nhưng P95 3.164,519 ms. Trong 37/54 hồ sơ, CPU trung bình toàn máy đạt ít nhất 90%. Giữ lại U03 dự phòng và V18 từ chối nhầm. Không bỏ hồ sơ theo tải CPU. Kiểm lại tiêu đề của trường thời gian để phân biệt tên bài với dấu hiệu giao diện và chặn câu nhắc đích danh bài khác. Chỉ dẫn gọn dành cho bảng chia sẻ màn hình giữ câu gốc, năm lựa chọn, lược đồ trả lời, ranh giới quyền, số lượt và hạn chờ cũ. Không rút gọn nguồn.

Khóa X–Z tại `artifacts/vee-bridge001/compact`, seed `30122615`, theo RG06–RG08 với chín bảng mới. Loại 6.658 lượt trước và 1.080 phương án không được dùng. Tổng dự phòng còn 69.391 micro-USD. Mỗi nhóm 18 ca tính từ hồ sơ đầu, một chủ hồ sơ tại một thời điểm. Tính riêng P95 toàn luồng, độ trễ tra cứu, Precision và Recall từ chối, token, số ca trả sai nguồn và số ca hết giờ. Đối chiếu CPU toàn máy để hiểu chênh lệch tải, không gán mọi thay đổi độ trễ cho độ dài chỉ dẫn.

### Kiểm tra thời gian nhận tệp và câu hỏi điều kiện sau X–Z

X–Z đã chốt 54/54, Precision 27/29, Recall 27/27, P95 3.069,080 ms. X11 thiếu cách hiểu đuôi “thì tìm ở đâu”. Y05 có thẻ đúng đứng đầu nhưng mô hình không chọn. Chỉ cho phép đọc lại câu hỏi nơi xem mức loa khi đủ tên bài trên nguồn và đúng giai đoạn. Không thêm thẻ nếu mô hình không chọn. Hướng dẫn chọn nguồn cần nêu rõ “người nào mời” là bên mời và phải chọn đủ ý.

R–T tại `artifacts/vee-bridge001/verified` dùng seed `30122616`, 54 hồ sơ thuộc chín giao diện mới theo RG06–RG08. Loại 6.820 lượt đã gửi, 1.350 biến thể chưa chọn. Trần dự phòng còn 61.228 micro-USD. Giữ nguyên video mẫu, upload, Q15, Q11, chờ worker, kiểm căn cứ, giới hạn thời gian và cách chấm. Kiểm lại nội dung file tải lên và bản cục bộ ở mọi lượt. Chỉ cho phép dùng lại metadata đã kiểm của tệp mẫu đúng mã băm và đúng phiên bản công cụ trong cùng đợt chạy. Xóa bộ nhớ đệm này đầu mỗi nhóm và đối chiếu số lượt kiểm với số hồ sơ. Mỗi worker vẫn giải mã toàn bộ video cho từng hồ sơ, không dùng lại điểm hoặc kết quả AI.

### Lỗi chỉ mục R–T và kiểm nghiệm J, K, N

R–T dừng trước khi mở hồ sơ. Ba lượt nhúng chỉ mục đầu thành công, lượt thứ tư trả HTTP 503. Khóa cả ba kế hoạch, giữ 63 micro-USD đã ghi sổ và 167 micro-USD dự phòng, không thử lại. Ghi R–T là đợt thất bại, không thay nhóm hay tính chỉ số trên số hồ sơ bằng không. Kiểm tra biên nhận lỗi, cả ba danh mục và việc S, T chưa phát trước khi khóa một đợt độc lập.

J, K, N tại `artifacts/vee-bridge001/measured` dùng seed `30122617` với câu, thẻ và giao diện mới. Giữ RG06–RG08 và phiên bản xử lý, chỉ thay bộ dữ liệu và khóa chống lặp. Loại 6.824 yêu cầu đã phát, 1.778 phương án chưa chọn, 5.463 chuỗi kiểm tra trùng. Ngân sách dự phòng còn 60.998 micro-USD trong hạn chung. Khóa tối đa 58.123 micro-USD cho 108 đầu vào nhúng và 54 lượt chọn. Không lấy lại vector, câu hỏi hay kết quả từ R–T. Báo riêng thời gian lập chỉ mục, tỷ lệ từ chối và độ trễ theo từng nhóm cùng toàn bộ 54 ca.

### Chỉ đọc tiêu đề có căn cứ, kiểm lại trên AA–AC

J đã chốt đủ 18 hồ sơ. Năm lượt quá hạn và một lần Flash-Lite trả HTTP 503 khiến J, K, N không đạt, K và N chưa phát. Giữ nguyên [18 kết quả J](../../../../../reports/vee-001-l11-interrupted.csv) và số tiền chưa có biên nhận token. Không đi tiếp trên kế hoạch này. Lỗi còn lại là thiếu gợi ý cửa sổ và hiểu nhầm thời điểm ở câu hỏi tên người mời.

Chấp nhận thêm các động từ thủ công trong tiêu đề đã đối chiếu. Phải khớp tên có dấu trên ít nhất ba trường được phép gồm người mời, khớp phương pháp khi hỏi bên mời, đúng loại cửa sổ và trạng thái. Không rút gọn câu hỏi, thay thẻ do Gemini đề xuất hoặc bỏ yêu cầu phụ. Rút ngắn chỉ dẫn, giữ trần 64 token trả về, năm thẻ, 768 chiều, quyền, thời hạn và kiểm trích dẫn.

Đợt AA–AC tại `artifacts/vee-bridge001/attested`, seed `30122618`, ba nhóm theo RG06–RG08 gồm chín giao diện mới. Khóa trước 54 câu và 54 thẻ, loại 6.878 lượt đã phát, 2.156 phương án chưa dùng và 5.517 chuỗi so trùng. Trừ 62.358 micro-USD gồm hai khoản giữ chỗ chưa rõ chi phí. Dự phòng thêm tối đa 53.679 micro-USD dưới mức còn lại 57.642 micro-USD. Không thay thế R–T hay J, K, N bằng nhóm mới. Dùng lại đúng cách đo từ hồ sơ đầu và báo cả tải máy.

### Phân biệt xem và sửa danh sách, kiểm nghiệm BA–BC

AA–AC đạt thời gian và Recall, thiếu Precision. Sau AB10 kiểm tên hoạt động có dấu ở thẻ thời gian và loại dấu hiệu giao diện lẫn trong tên. Sau AC03 và AC10 tách yêu cầu đọc danh sách người xem với thay, xóa hay cập nhật. Không cho phép áp thẻ của bài khác. Câu ghép tiếp tục cần đủ nguồn. Khi không có mã do Gemini chọn, Vee không tự điền.

Chỉ trong bộ thực hành này, giới hạn phản hồi JSON chọn thẻ ở 32 token. Trong 341 lượt đã có số đo, mức cao nhất là 24. Giữ nguyên lược đồ, năm thẻ, câu hỏi, giới hạn thời gian, thẩm quyền và cách tính giá. Dự phòng đủ 32 token ra mỗi lượt cộng số byte yêu cầu và 256 token đệm đầu vào. Nếu bị cắt hoặc không hợp lệ, dùng dự phòng và tính lỗi.

Khóa BA–BC tại `artifacts/vee-bridge001/fields`, seed `30122619`. Giữ RG06–RG08 trên 54 hồ sơ mới gồm chín giao diện, 27 câu cần từ chối và chín câu gần L11. Loại 7.040 lượt đã phát, 2.426 phương án chưa gửi và 5.571 chuỗi so trùng. Dự phòng tối đa 48.075 micro-USD trong 50.563 micro-USD còn lại. Không dùng lại lượt cũ, không bỏ lỗi hoặc thay nhóm.

### Giữ đủ đầu ra và kiểm lại trên CA–CC

BA chốt đủ 18 hồ sơ, BA03 và BA13 nhận INCOMPLETE và trả dự phòng. Giữ sổ kể cả phí hai lượt này. Không phát BB, BC. Không coi 16/18 là đủ và không quy nguyên nhân chỉ cho giới hạn token. Khôi phục 64 token cho JSON, rút gọn đầu vào thành giai đoạn, câu hỏi, bảng mã → tiêu đề và gợi ý. Giữ nguyên mã, quyền, toàn bộ năm tiêu đề, câu hỏi và thời hạn. Không đổi bộ lọc sau BA.

CA–CC dùng `artifacts/vee-bridge001/concise`, seed `30122620`, chín giao diện và 54 câu theo RG06–RG08. Loại 7.094 lượt đã phát, 2.804 phương án đã khóa chưa gửi, 5.625 chuỗi so trùng. Dự phòng tối đa 46.738 micro-USD trong 48.367 micro-USD còn lại của trần 120.000 micro-USD. Dùng thẻ và câu hỏi mới hoàn toàn, báo riêng từng đợt, không phát lại bất kỳ phiên AI nào.

### Đối chiếu bản đầu vào rút gọn trên DA–DC

Lượt lập chỉ mục đầu tiên của CA nhận HTTP 503. CA–CC dừng trước upload, giữ 168 micro-USD dự phòng và khóa toàn bộ 432 phương án của đợt. Giữ nguyên cách xử lý cho đợt mới DA–DC ở `artifacts/vee-bridge001/screen-fields`, seed `30122621`. Áp dụng RG06–RG08 trên chín giao diện mới, 54 câu có nhãn gồm chín câu gần L11. Loại 7.095 lượt đã gửi, 3.235 phương án chưa dùng và 5.679 chuỗi so trùng. Khóa 46.820 micro-USD trong 48.199 micro-USD còn lại. Không phát lại các phiên cũ.

Tên thư mục tạm ban đầu trùng `final` của 007 nên bị chặn trước khi nhập khóa, chưa có sổ phát. Bản kê chưa phát bị vô hiệu hóa. Trước khi khóa tên mới, đối chiếu nguyên vẹn ba danh mục và nhãn DA–DC. Kiểm tên bảo lưu ngay lúc lập kế hoạch.

Trước lượt đầu DA, GET thông tin mô hình hết hạn ở lần chuẩn bị `field-check`. Bản kê này giữ nguyên để kiểm tra, bị cấm mở lại. Xác nhận ba nhóm hoàn toàn chưa có sổ, chưa mở chỉ mục, không gửi dữ liệu và không có lỗi hạn mức. Khóa lại nguyên văn đầu vào chưa gửi. Mọi mã nội dung và hạn mức phải trùng trước khi bắt đầu.

### Kiểm chứng câu hỏi tên người mời trên EA–EC

DA chốt đủ 18 hồ sơ, DB chốt 5. DB05 đã phát yêu cầu nhúng nhưng không nhận được biên nhận sau 5 giây. Sổ giữ nguyên `UNKNOWN_SENT` và 106 micro-USD. Bản kê DA–DC bị khóa toàn bộ, không dùng lại cả 31 hồ sơ chưa phát. DB03 chỉ hỏi nơi xem tên bên mời nhưng nhận thêm mã danh sách người xem. Vee đã chặn toàn bộ đề xuất đó.

Chủ dự án cho phép một đợt mới trong 45.456 micro-USD còn lại của trần chung ngày 30/12/2026. EA–EC tại `artifacts/vee-bridge001/inviter` theo RG06–RG08, seed `30122628`. Khóa 54 câu, 54 thẻ của chín giao diện, 27 câu cần từ chối và chín câu gần L11. Loại 7.176 yêu cầu đã phát, 3.586 phương án đã khóa chưa gửi và 5.733 chuỗi so trùng. Dự phòng toàn đợt 44.848 micro-USD. Không nối tiếp DA–DC, thay mẫu khi thấy kết quả hoặc gửi lại yêu cầu.

Khi trọn câu chỉ hỏi vị trí tên người mời, tiêu đề có dấu và động từ khớp với căn cứ cùng giai đoạn, thẻ người mời có trong năm nguồn, giới hạn `ids` ở 0 hoặc 1 phần tử **trước** khi gửi. Giữ câu gốc, cả năm mã, khả năng từ chối, trần 64 token và kiểm tra sau khi nhận. Không cắt bớt mã để hợp thức hóa đề xuất sai. Câu nhiều ý giữ lược đồ chung. Đo cả lần khởi động đầu. Tạo ba mẫu định dạng trong một tiến trình FFmpeg, vẫn kiểm metadata và giải mã độc lập từng mẫu. Giữ nguyên giải mã video tải lên, Rule, P1, PAUSE, thời hạn tra cứu 2.750 ms và đối chiếu 008.

**Đã đóng EA–EC.** [Kết quả 54 hồ sơ](../../../../../reports/vee-001-l11-inviter.csv). Đối chiếu 54 chốt, 540 sự kiện RAG, 162 biên nhận thành công. P95 2.023,598 ms, Precision từ chối 27/30, Recall 27/27. EB16, EC05 và EC18 có thẻ đúng đứng đầu nhưng Flash-Lite không chọn mã. Giữ nguyên kết quả. Không phát lại cả 270 phương án chưa chọn. Sổ lũy kế 79.706 micro-USD, gồm dự phòng cho bốn lượt chưa rõ số token của các đợt khác.

### Xác nhận tra cứu thông tin sau khi đã dừng

Chủ dự án duyệt riêng một đợt mới trong 40.294 micro-USD còn lại. FA–FC tại `artifacts/vee-bridge001/timeline`, seed `30122629`, khóa 54 hồ sơ theo RG06–RG08 trước khi mở mạng. Trần dự phòng 39.948 micro-USD. Loại toàn bộ 7.338 lượt đã phát, 3.856 phương án khóa chưa gửi và 5.787 chuỗi so trùng. Câu, thẻ và giao diện đều mới. Giữ đủ ba giai đoạn Q11, mỗi giai đoạn sáu câu một nhóm, ba câu cần từ chối và một câu về tên người mời gần L11. Nhãn riêng không cấp cho bộ chọn.

Gửi đúng câu hỏi, trạng thái và năm tiêu đề nguyên vẹn, mỗi dòng một trường. `DONE` cho phép tra lịch sử. Gợi ý đánh dấu một trường khi toàn bộ câu hỏi vị trí phù hợp với tiêu đề, đoạn nguồn, tên hoạt động và giai đoạn đã xác minh. Không gợi ý nếu yêu cầu kèm thao tác, thiếu trường, sai thời điểm hay có nhiều ý. Kiểm dòng và ký hiệu đánh dấu giả. Mô hình luôn có thể trả rỗng. Vee chỉ trả thẻ được Gemini chọn qua đủ kiểm tra cũ. Giữ nguyên K2/Q1, 768 chiều, Dense top 5, 64 token, 2.750 ms, P1, Rule, PAUSE và chốt độc lập. Không tự chọn nguồn Dense đầu tiên hay biến dự phòng thành từ chối đúng.

Giữ riêng 54 hồ sơ EA–EC đã chốt. Báo cáo câu hỏi lịch sử, L11, chất lượng từ chối, nguồn, P95 gộp và từng nhóm trên quan sát thật của FA–FC. Không gửi lại các phiên hoặc thay dữ liệu giữa đợt.

**Đã đóng FA–FC ngày 30/12/2026.** [Dữ liệu từng hồ sơ](../../../../../reports/vee-001-l11-timeline.csv) gồm 54/54 lần chốt, 540 sự kiện RAG, 108 lượt nhúng và 54 lượt chọn mã. 53 hồ sơ dưới 3 giây. P95 gộp 1.916,546 ms, Precision và Recall từ chối đều 26/27. Có 9/9 câu gần L11 đúng. Nhóm đã dừng đúng 16/18, Precision và Recall đều 8/9. FA01 mất 3.991,469 ms. Giữ nguyên thời gian này. FA03 là trường hợp trả nguồn không đủ căn cứ nên chưa qua RG08. Đã dùng 4.945 micro-USD theo cách làm tròn từng lượt. Cộng toàn bộ thí nghiệm L11 và cả khoản giữ chỗ cũ là 84.651 micro-USD. Quyền chạy một đợt đã kết thúc.

**Kiểm cục bộ V9 sau chấm.** Giữ nguyên câu hỏi, năm ứng viên và mã đã nhận. Với nguồn chỉ nêu vị trí, từ chối yêu cầu khôi phục hoặc phát lại cửa sổ, kể cả khi kèm yêu cầu xem. Không suy ra thao tác từ một hành động đã xảy ra. Nếu câu hỏi đích danh danh sách người xem kết thúc bằng cụm tra vị trí, chỉ giữ đúng mã do Gemini chọn khi cả tiêu đề có dấu, nguồn nguyên văn, điểm, giai đoạn và quyền khớp. Không có mã, sai đối tượng, nhiều ý chưa đủ nguồn hoặc đã thu hồi đều không cho phép trả thẻ.

Với câu tra cứu sau tiêu đề, kiểm riêng ranh giới tên bài với “tra ở đâu” hoặc “nằm chỗ nào”. Không suy “đã xem” từ tên kết thúc bằng “dạ”, “đá” hoặc “đa” đứng trước “xem”. Chỉ kiểm lại đúng một mã trên cùng thẻ, tiêu đề, nguồn và giai đoạn. Câu hỏi mức loa có nêu bài phải khớp cả tên và thời điểm. Câu không dấu thiếu bằng chứng về tên bài phải từ chối. Giữ câu hỏi vị trí chung khi không nêu bài. Xét từng thao tác riêng để lời kể đã mở cửa sổ không che yêu cầu phát lại phía sau. Kiểm thử tại máy không thay đổi đầu vào Gemini từng gửi.

[Đối chiếu](../../../../../reports/vee-001-l11-latency.md) giữ 12 lượt dự phòng, không cấp lại ngân sách hay phát lại. Chỉ FA03 và FC01 thay đổi trong 491 hồ sơ. Không thay kết quả thật bằng số liệu sau chấm. Mở thử nghiệm mới cần kế hoạch khác, quyền và kinh phí riêng. Chưa đủ bằng chứng nghiệm thu 007.
