# 007 · Dữ liệu và ràng buộc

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
