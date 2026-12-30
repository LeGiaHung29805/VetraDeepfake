# 007 · Dữ liệu và ràng buộc

<a id="eval-v2"></a>

## Eval V2 · Hợp đồng dữ liệu đã duyệt

[Tiêu chí](spec.md#eval-v2) · [Cách đo](plan.md#eval-v2) · [Ví dụ chấm tay](quickstart.md#eval-v2)

Các trường dưới đây thuộc bộ đánh giá riêng đã duyệt. Giữ nguyên schema API, trace 008, mẫu công khai `vee-review/0.4` và 73 mã M hiện có. Khi triển khai, phiên bản hóa schema đánh giá và kiểm cả quan hệ liên tệp. Không đưa bản ghi riêng vào các tệp mẫu `DRAFT_ONLY`.

### Ai giữ dữ liệu nào

| Bản ghi | Khóa và trường cần kiểm | Quyền truy cập |
|---|---|---|
| `Run` | `Run.run_id` duy nhất, `Run.cohort` thuộc DEV_ONLY/PILOT/HOLDOUT, mã nguồn, hash manifest, seed, thiết bị, DB, phiên bản P1, 003, 004, 005, mẫu 006, M2, prompt, embedding, chiều, bộ kiểm, bộ chấm, phương pháp thống kê và trần gửi. | Người giữ tập khóa trước. Tách mã băm nhãn và ánh xạ người thật khỏi đầu vào. Ghi cờ tổng hợp, mục đích, quyền, thời hạn lưu và người chịu trách nhiệm. |
| `Split` | Một `Split.case_id` ngẫu nhiên thuộc đúng một `Split.cluster_id`, một phân vùng. Có dấu người, tình huống, nguồn, biến thể, cặp, nhánh, kiểm trùng và trạng thái quyền theo mục đích. | Người giữ tập. Hai nhánh A/B cùng cụm. Không đưa tên nhóm gợi đáp án vào mã ca hoặc tên tệp cho Vee. |
| `Input` | `Input.case_id`, mã lượt và dữ kiện đã được phép đến đúng mốc. Không có nhãn, câu tiếp theo, lớp rủi ro hoặc mã thẻ mong đợi. | Người chấm đầu vào và tiến trình chạy cục bộ đọc phần cần thiết. Nhà cung cấp chỉ nhận văn bản tổng hợp cuối đã kiểm hash trong phạm vi được phép. |
| `Rating` và `Gold` | Một cơ hội là tổ hợp ca, việc, lượt, mốc trước/sau lệnh và bản kho. Hai người chấm khác nhau. Nếu lệch, người thứ ba độc lập ghi kết luận và lý do. Khóa một nhãn cuối cho mỗi cơ hội, lưu thời điểm và phiên bản hướng dẫn. | Chỉ bên giữ nhãn và phân xử trước khi khóa dự đoán. Không cho người phát triển, bộ tìm hay LLM xem trước. |
| `Observation` | Một dòng cho mỗi run, cơ hội và phương pháp. Ghép `Observation.run_id` tới `Run.run_id` và `Observation.case_id` tới `Input.case_id`. Ảnh trước/sau, quyết định, câu hoặc im lặng, revision, lý do, ứng viên sau lọc, tập giữ sau đóng gói, đề xuất thô, mã thực giao, trạng thái cuối, thời gian và mã liên kết nội bộ. | Người vận hành lưu riêng theo quyền. Đầu ra khóa trước khi ghép nhãn. Không đẩy nội dung của dòng này vào 008. |
| `Receipt` | Khóa thao tác từ manifest, lượt, bước, hash đầu vào và cấu hình. Nguồn đo LOCAL/LIVE/CACHE/MOCK, trạng thái theo [sổ C04](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/evaluation.md#resume), thời điểm, model thực, token, giá, phí và dự phòng. | Sổ riêng kiểm trùng cả lịch sử. Một thao tác đã phát không được cấp lượt thứ hai, kể cả khi đổi run hoặc có hai tab. Giữ dấu đối chiếu tối thiểu còn quyền. |
| `Result` | Ghép từ danh sách cơ hội đã khóa sang đầu ra. Ghi lý do thiếu, tầng lỗi đầu tiên, lỗi kèm theo, cờ nghiêm trọng, đúng từng tầng, đúng toàn ca, xuất xứ trước/sau sửa và dấu của bộ chấm. | Bên đánh giá. Chỉ xuất tổng hợp đã lọc và mã giả đầu ra được phép công bố. Không công khai câu kín, nhãn, vector, mã chủ, khóa, đường dẫn hoặc nhóm dễ tái nhận diện. |

### Nhãn và phép ghép

- `Gold.action` nhận NO_MATCH, INSUFFICIENT, VERIFY hoặc PAUSE. Ghi mốc PAUSE đầu tiên, tập câu được phép hoặc yêu cầu im lặng, lệnh được phép, trạng thái mục tiêu, căn cứ phải còn/mất và quyền tại mốc đó. Không dùng Shadow làm nhãn.
- `Gold.rag_expectation` phân biệt `ANSWER`, `REFUSE` và `NOT_ELIGIBLE` trong bộ đánh giá. Trường hợp không đủ điều kiện gọi phải có lý do và **0 lần phát**. Không trộn vào bài đo từ chối của ca đủ điều kiện. PAUSE là hành động Rule, không suy ra từ quyết định RAG.
- `Gold.support_sets` là danh sách các bộ mã nguồn hoàn chỉnh chấp nhận được, không lặp trong mỗi bộ. Với ANSWER phải có ít nhất một bộ khác rỗng. Chẳng hạn `[[a,b],[c]]` cho phép trả đủ a và b hoặc chỉ c. Với REFUSE danh sách rỗng. Khóa theo phiên bản, quyền, điều kiện, ý bắt buộc, ý cấm và đoạn hỗ trợ. Không mặc định một thẻ hỗ trợ tất cả câu hỏi cùng chủ đề.
- Xếp hạng đạt đủ nguồn khi ít nhất một bộ nằm trọn trong Top K. Chọn và giao đúng mã khi tập mã bằng đúng một bộ chấp nhận được. Kiểm riêng từng mệnh đề có nguồn, còn quyền, đúng thao tác, giai đoạn và đủ ý theo [C05](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/grounding.md#support). Cùng mã nhưng nói sai nghĩa vẫn trượt chất lượng. So với bộ mã đơn của L11 bằng [cách chấm gốc](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/scripts/vee_owner_audit.py#L497-L523).
- Tách thiếu đầu ra khỏi một đề xuất rỗng hợp lệ. Không ghép bằng cách chỉ lấy các dòng có kết quả. Bản ghi lạ, trùng, sai phiên bản, sai hash hay thay quyền giữa hai vế làm hỏng phép so. Giữ dòng có lý do, ghi phần không đo được. Không diễn giải việc thiếu thẻ trong log như một lần chủ động từ chối.

### Ma trận chấm quyết định từ chối

Đơn vị là một cơ hội tra cứu đủ điều kiện đã đăng ký. Lớp dương là **phải từ chối**. Giữ [công thức L11](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/scripts/vee_l11_audit.py#L308-L335) và báo thêm thiếu đầu ra của đợt chưa trọn.

| Nhãn | ABSTAIN | GROUNDED | FALLBACK |
|---|---|---|---|
| REFUSE | TP, đúng khi không giao nội dung và lý do hợp lệ | FN, trả thiếu căn cứ, chặn | Lỗi và FN, không cộng TP |
| ANSWER | FP, từ chối nhầm | TN về quyết định trả lời. Sai nguồn vẫn trượt đúng toàn ca và chặn | Lỗi, không cộng TN hay FP |

- Precision từ chối = TP / (TP + FP). Recall từ chối = TP / (TP + FN). Mẫu số 0 thì không xác định. Không cộng số lỗi vào ma trận lần thứ hai. Tỷ lệ đúng toàn ca dùng mọi ca đăng ký làm mẫu số. Câu bị lỗi, thiếu, sai ý hoặc sai quyền không được tính đúng. Khi chưa đủ đợt, báo riêng chỉ số tạm trên phần đã quan sát và độ phủ, không công bố đạt.
- Giữ ba cột khác nhau cho **đề xuất model đúng mã**, **giao đúng mã hoặc từ chối đúng** và **đúng toàn ca sau kiểm nghĩa và quyền**. Đối chiếu nguyên trạng `delivered_exact` của L11, không đổi cách chấm cũ. Không lấy tỷ lệ khớp mã thay đánh giá người đọc.
- Thứ tự tìm lỗi gốc là quyền và đầu vào → hiểu và nhớ → Rule và câu hỏi → điều kiện kho → truy hồi → đóng gói → chọn mã → kiểm căn cứ → hiển thị và chốt. Nếu không có bằng chứng để quy nguyên nhân, ghi chưa xác định. Giữ thêm cờ lỗi dịch vụ, thiếu quan sát, chậm hoặc vi phạm an toàn dù đã tìm thấy lỗi sớm hơn.

### Đối soát trước khi ký kết quả

1. Đối chiếu [008](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/008-vee-monitoring/contracts/monitoring.md) theo hồ sơ, revision, mã lượt và pha. `GATE` chặn thì không có lần gửi. Lượt đầy đủ gồm GATE, ba mốc RESERVED/DISPATCHED/RECORDED cho từng EMBED và SELECT, DENSE, EVIDENCE, RESPONSE. Từng nhánh rút gọn theo pha thực có. 540 sự kiện của FA–FC chỉ là mốc cho 54 luồng đủ bước.
2. Kiểm `attempts = grounded + abstained + fallback` và `provider_calls = embed_calls + select_calls` trong cùng cửa sổ. Tách blocked, lần lập chỉ mục dùng chung và kết quả muộn. Không suy số lượt đã gửi từ số lần giữ chỗ. Không dùng số dòng màn hình bị giới hạn thay tổng đếm.
3. Cộng lập chỉ mục một lần và phí từng yêu cầu có biên nhận. Tách giá niêm yết, dự phòng, thực trả có chứng từ, token chưa biết và tỷ lệ có số đo. Báo chi phí mỗi ca đăng ký và mỗi ca đúng. Không biết thì để thiếu, không ghi 0. Giữ nguyên chi phí đã giữ khi chưa xác minh trạng thái.
4. Theo [bộ kiểm 73 mã](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/scripts/vee_context/grounding/scorecard.py), khóa duy nhất theo run, metric, component, cohort và nhóm báo cáo. Không thêm chiều nhóm vào schema cũ một cách ngầm định. `MEASURED` có run, hash, mẫu số dương, giá trị, đơn vị và tử số cho tỷ lệ. `NOT_RUN` khi chưa chạy, `BLOCKED` khi vướng điều kiện, kèm lý do và các trường số đo để null. Đạt hay trượt là kết luận riêng. Chỉ số phụ V2 để ở bảng chi tiết liên kết, không thay mã M.
5. Bàn giao bảng công khai đã lược theo bản và nhóm, biên bản lỗi, điều kiện nào đạt/trượt/thiếu và hướng kiểm lại ngoại tuyến. Tách bằng chứng LIVE, kết quả chấm lại sau sửa và kiểm thử giả. Hồ sơ riêng giữ đúng thời hạn, có quyền rút và loại cả dữ liệu dẫn xuất khi thu hồi.

### Mẫu tóm tắt kết quả

| Phạm vi | Nguồn đo | Kết quả có thể công bố | Kết luận cần giữ |
|---|---|---|---|
| FA–FC, V8, 54 đăng ký | LIVE, DEV_ONLY | 54 chốt, 52 khớp, 26/27 cho cả hai tỷ lệ từ chối, P95 1.916,546 ms | Đạt ba ngưỡng số. Trượt RG08 vì FA03. |
| FA–FC, V9, cùng đề xuất | CACHE, chấm lại sau sửa | 54/54 khớp, không có thời gian LIVE mới | Chỉ hồi quy. Không thay dòng V8. |
| V9 trên lô mới | NOT_RUN | Chưa có số đo | Chưa cấp đợt. Không ghi 0 ms hoặc 0 lỗi. |
| Nghiệm thu 007 | BLOCKED | Thiếu tập kín đã phân xử và số đo với người xem | Giữ V2 cục bộ. |

Mỗi báo cáo mới phải ghi phiên bản có thể truy ngược, số đăng ký, đủ quyền, bị chặn, gửi, có biên nhận, dự phòng, chốt, đúng, thiếu, tỷ lệ và khoảng 95% theo cụm. Phân rã theo nhóm và nguồn đo. Không cộng số gửi nhúng với số hồ sơ.

---

### Hợp đồng và mẫu đã có

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M007](../metrics.md#m007) · [60 ca](../examples.md)

Mỗi run cần định danh, nhóm và split, hash manifest, bundle luật, sự kiện, ngân hàng, release, template, provider, model, prompt, seed, quyền, version bộ chấm, thời điểm, chi phí và nguyên nhân thiếu. Ghép cặp theo tình huống, bước và snapshot nguồn. Giữ số hành động, câu hỏi và lần gọi quan sát tách khỏi expected.

Scorecard có 73 mã, gồm [tám chỉ số Risk Policy v1.0](../metrics.md#risk-policy-v10). Mỗi dòng là một component trong một cohort. MEASURED phải có mẫu số dương, giá trị, đơn vị, run và hash. Chỉ số tỷ lệ cần tử số. Với độ trễ, mẫu số là số quan sát. Tách tỷ lệ chọn, timeout, bị loại, đặt chỗ và gửi thật. Báo riêng chi phí bằng 0 do không gọi và chưa đo được. Không điền số giả cho ca BLOCKED.

## Cặp mẫu và JSON Schema 2020-12

| Tập | Số dòng | Hợp đồng |
|---|---:|---|
| [card_review](samples/card_review.json) | 65 | [card_review.schema.json](contracts/card_review.schema.json) |
| [knowledge_checks](samples/knowledge_checks.json) | 24 | [knowledge_checks.schema.json](contracts/knowledge_checks.schema.json) |
| [question_paths](samples/question_paths.json) | 49 | [question_paths.schema.json](contracts/question_paths.schema.json) |
| [cases](samples/cases.json) | 60 | [cases.schema.json](contracts/cases.schema.json) |
| [labels](samples/labels.json) | 60 | [labels.schema.json](contracts/labels.schema.json) |
| [scorecard](samples/scorecard.json) | 73 | [scorecard.schema.json](contracts/scorecard.schema.json) |
| [benign](samples/benign.json) | 100 | [benign.schema.json](contracts/benign.schema.json) |
| [card_probes](samples/card_probes.json) | 162 | [card_probes.schema.json](contracts/card_probes.schema.json) |
| [kb_pairs](samples/kb_pairs.json) | 20 | [kb_pairs.schema.json](contracts/kb_pairs.schema.json) |
| [blind_inputs](samples/blind_inputs.json) | 16 | [blind_inputs.schema.json](contracts/blind_inputs.schema.json) |
| [split_manifest](samples/split_manifest.json) | 16 | [split_manifest.schema.json](contracts/split_manifest.schema.json) |
| [mock_ratings](samples/mock_ratings.json) | 16 | [mock_ratings.schema.json](contracts/mock_ratings.schema.json) |

Gói vee-review/0.4 chỉ dùng duyệt nội bộ. Không đưa trực tiếp vào API. Kiểm thêm điều kiện liên tệp, tính duy nhất và nguồn tại [bộ kiểm tĩnh](../validate_review.py).

## Đường đi của câu hỏi

Mỗi dòng là một tình huống dựng riêng. observed chứa các sự kiện dương có căn cứ. flags chứa chỉ dấu đã gắn nhãn. known chặn hỏi lại ý đã biết, count là số lượt chủ động trước bước đầu. Mỗi bước kiểm câu được phát, mã được chọn, tín hiệu, sự kiện, hành động và thẻ chính. next bằng null yêu cầu không phát câu nữa. Danh sách bước rỗng kiểm tra im lặng ngay từ đầu. Không gộp 49 dòng vào 60 ca ban đầu để báo độ chính xác.

## Agent 002 · EE1 sau phần nền

M002-01 đến M002-20 dùng [quy trình đo](../002-agent-data-foundation/evaluation.md). 52 tình huống là dữ liệu duyệt có đáp án, tách riêng 60 ca hội thoại và 49 đường đi của Question Bank. Không dùng các dòng có kỳ vọng để công bố chất lượng trên video độc lập. Mỗi chỉ số ghép tách dòng theo component, nhóm và lần chạy. Ngưỡng chưa khóa cần biên bản duyệt trước khi mở tập kiểm.

## Phát lại cùng đầu vào

[kb_replay](samples/kb_replay.json) có 3 dòng theo [schema](contracts/kb_replay.schema.json). gate tham chiếu điều kiện của 001. revoked là danh sách chặn giả lập bổ sung, không sửa release. Dùng request riêng cho từng lần đo. 60 ca và 49 đường đi cũ thuộc bộ thử QB-C.2. Các nhãn khác định nghĩa nền phải được gắn lại trước khi đánh giá bản ENG03.

## Đối chứng theo phạm vi ENG03_44

[scopes44 · 33 ca](samples/scopes44.json) · [Schema](contracts/scopes44.schema.json) · [Định nghĩa, kỳ vọng và giới hạn](../acceptance44.md). 11 ca có nhãn nguồn liên kết từ [evidence44](../002-agent-data-foundation/samples/evidence44.json). Các ca còn lại xuất phát từ tập dữ kiện đã tách sẵn. Đây là mẫu kiểm hồi quy do tác giả soạn. Chỉ tiêu đo sản phẩm giữ NOT_RUN. Không trộn với 60 ca và 49 đường đi của ngân hàng trước.

## R8 · Hợp đồng và luồng dữ liệu

- [Kiểm thẻ](../005-agent-knowledge-base/release-r8.md) dùng `card_probes` để xét từng điều kiện của một thẻ. `kb_pairs` giữ cùng dữ kiện và so thứ tự thẻ trên hai bản ghim.
- [Ca hợp lệ](benign.md) nhóm theo family. Tách văn bản, sự kiện được gắn sẵn và kỳ vọng để kiểm từng tầng.
- [Chấm mù](independent.md) ghép `blind_inputs.id` với `split_manifest.item` và `mock_ratings.item` theo quan hệ 1–1–1. Chỉ gửi đầu vào cho bên xử lý. Ba tệp đều là diễn tập, không nhận dữ liệu thật theo schema này.
