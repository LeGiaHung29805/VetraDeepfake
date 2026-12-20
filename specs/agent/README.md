# Single Agent Vee · Hồ sơ duyệt 001–007

**Dự thảo 0.2 · 20/12/2026 · Chờ duyệt**

Nhánh `feature/agent-single-vee` · Nền `574729c` · [Danh mục dự án](../README.md)

[48 tình huống bằng tiếng Việt](examples.md) · [Đọc ví dụ 7 bước](001-agent-orchestration/samples/session.json) · [Luật](003-agent-rule-base/data-model.md) · [Câu hỏi](004-agent-question-bank/data-model.md) · [Chỉ số](metrics.md) · [Nguồn](sources.md) · [Biên bản rà tài liệu](review.md)

**Đọc trước** · [12 quyết định từ phản biện](decisions.md) · [Phần đã có trên develop và phần còn thiếu](integration.md) · [12 nhóm ca đối chứng](acceptance.md)

## Một Vee trong suốt phiên

```mermaid
flowchart TD
  A[Tải video và kiểm quyền] --> B[Backend kiểm trạng thái và kênh]
  B -->|Hoàn tất hoặc từ chối chấm có lý do| C[001 Vee tiếp nhận kết quả kỹ thuật]
  B -->|Lỗi cứng| Z[Dừng và nêu cách xử lý]
  C --> D[002 Chuẩn hóa bằng chứng theo yêu cầu]
  D --> E[003 Backend áp dụng luật]
  E --> F[006 Hiện kết quả kỹ thuật và hướng dẫn]
  F -->|Đủ điều kiện hỏi| G[004 Phát một câu còn thiếu]
  G -->|Trả lời hoặc bỏ qua| D
  F -->|Chốt hoặc dừng hỏi| H[Giữ mẫu nền và kiểm quyền khi đọc]
  H -->|005 Có thẻ phù hợp còn quyền| I[Hiện thêm căn cứ và nguồn]
  H -->|Mở sửa| D
```

007 chấm lại từng bước trên dữ liệu tách riêng. Mọi nhánh dùng chung trạng thái do backend quản lý. Khi PAUSE, hướng dẫn xuất hiện ngay và nhánh phát câu đóng. Đọc thêm nguồn là tùy chọn.

## Quyết định đề nghị duyệt

Giữ backend chịu trách nhiệm quyết định hành động. Vee giải thích căn cứ, hỏi từng ý còn thiếu và cho người xem sửa. Đề nghị duyệt phần cốt lõi trên hồ sơ dựng trước. Chưa dùng video riêng, chưa phát hành tri thức và chưa gọi mô hình sinh.

| Nội dung | Đề xuất | Đánh đổi cần theo dõi |
|---|---|---|
| Ngưỡng can thiệp | Giữ bốn hành động policy-4.4. Tạm dừng khi có yêu cầu bí mật rõ hoặc tổ hợp rủi ro đã quy định. | Đo cả bỏ sót, báo nhầm và mất cơ hội hỏi. Một lời đề nghị thanh toán riêng lẻ chỉ dẫn đến Xác minh. |
| Hội thoại | Dừng phát câu khi đã PAUSE, tối đa ba ý toàn phiên. Cho tự bổ sung, từ chối và rút dữ kiện. | Có thể bỏ qua câu hữu ích nếu xếp sai thứ tự. Chấm riêng mức phù hợp và tác hại. |
| Phiên bản | Bộ đề xuất `vi-2` dùng ADVANCE_FEE_REQUIRED cho phí trả trước, khóa cả từ điển, câu, luật tương thích và nhãn. | Giữ cách đọc cũ cho phiên cũ. Không nâng cấp ngầm một phần. |
| Nguồn | HINT chỉ gợi ý, MATCH mới dùng thẻ. Chặn nguồn đã rút ngay khi đọc lại. | Chấp nhận độ phủ thấp hơn khi thiếu quyền. Tách thử nhận diện từ mới của ENG03 phần 12. |
| Chất lượng | Khóa giao thức trước đo, có đối chứng và người gán nhãn độc lập. | Mục tiêu trong [bảng đo](metrics.md) đang chờ duyệt. Tập công khai không chứng minh hiệu quả thực tế. |

## Người xem trải qua điều gì

Ví dụ dựng là một clip nhờ chuyển khoản. Người xem bổ sung rằng mình bị thúc giục, sau đó nhận ra đã nhớ nhầm.

| Thời điểm | Hệ thống làm gì | Người xem thấy gì |
|---|---|---|
| Tải lên | Backend kiểm quyền, loại tệp, trạng thái xử lý và khả năng dùng từng kênh. Ghim phiên bản theo hồ sơ. | Trạng thái phân tích. Lỗi cứng thì dừng. Khi đang xử lý chỉ hiện cảnh báo sơ bộ có nguồn nếu có. |
| Kết quả kỹ thuật cuối | Gate 1 trả nhánh hình, tiếng, cả hai hoặc từ chối chấm kèm giới hạn. Trong ví dụ P1 dựng bằng 0,79. 002 ghi PAY có nguồn. | Điểm kỹ thuật riêng và lời yêu cầu được phát hiện. Điểm không xác định mức độ đáng tin của người gửi. |
| Bắt đầu · STEP_0 | 003 chọn VERIFY. Gate 2 chọn Q03 từ 004. | “Người gửi có thúc giục bạn làm ngay không?” Có thể xem lý do, chọn Có, Không, Chưa rõ, bỏ qua hoặc dừng. |
| Bổ sung · STEP_1 | Người xem gõ “Họ giục tôi chuyển ngay”. PRESS mới là đề xuất. | Vee hỏi xác nhận cách hiểu. Hướng dẫn vẫn là Xác minh. Không tăng số câu chủ động. |
| Xác nhận · STEP_2 | PAY + PRESS đủ R02. Đóng Q03 và ngừng hỏi, đã dùng một câu. | Tạm dừng chuyển tiền. Vee phân biệt lời trong clip và thông tin tự khai. Không buộc chốt để thấy cảnh báo. |
| Chốt · STEP_3 | Kiểm lại quyền, bộ ghim và nguồn. Mẫu cơ bản luôn sẵn. Chỉ trong giả lập R2 đủ quyền mới xét K03. | Hướng dẫn bản 2. Không gửi nội dung ra ngoài. |
| Mở sửa, rút, chốt lại · STEP_4–6 | Rút PRESS, giữ PAY độc lập. Trở về VERIFY, không hỏi lại. Lưu hướng dẫn bản 4. | Biết điều gì đã đổi. P1 vẫn 0,79. Số câu vẫn là một. |

**Hai phản ví dụ** · Nếu có lời trực tiếp yêu cầu đọc OTP, cảnh báo ngay từ đầu với 0 câu. Nếu chỉ phát hiện lệch hình và tiếng thì có thể hỏi về bản dịch khi đủ điều kiện. Việc xác nhận lồng tiếng chỉ giúp giải thích giới hạn của phép đo.

## Đọc theo mốc

Mỗi `spec.md` nêu nhu cầu và tiêu chí. `data-model.md` giải nghĩa trường và vòng đời. `research.md` giải thích lựa chọn. `quickstart.md` có ca kiểm độc lập. `plan.md` đặt ranh giới tích hợp và phục hồi. `tasks.md` chia việc sau duyệt. `checklists/requirements.md` chỉ rà tài liệu.

| Mốc và đặc tả | Trọng tâm | Hồ sơ thiết kế | Nghiệm thu | Sau duyệt |
|---|---|---|---|---|
| [001 · Điều phối Vee](001-agent-orchestration/spec.md) | Quyền, hai cổng, sửa và chốt | [Dữ liệu](001-agent-orchestration/data-model.md) · [Căn cứ](001-agent-orchestration/research.md) | [Thử](001-agent-orchestration/quickstart.md) · [Rà soát](001-agent-orchestration/checklists/requirements.md) · [M001](metrics.md#m001) | [Kế hoạch](001-agent-orchestration/plan.md) · [Việc](001-agent-orchestration/tasks.md) |
| [002 · Từ điển sự kiện và tiếng Việt](002-agent-data-foundation/spec.md) | Phân biệt yêu cầu, trích dẫn, phủ định | [Dữ liệu](002-agent-data-foundation/data-model.md) · [Căn cứ](002-agent-data-foundation/research.md) | [Thử](002-agent-data-foundation/quickstart.md) · [Rà soát](002-agent-data-foundation/checklists/requirements.md) · [M002](metrics.md#m002) | [Kế hoạch](002-agent-data-foundation/plan.md) · [Việc](002-agent-data-foundation/tasks.md) |
| [003 · Luật khuyến nghị và điều kiện dừng](003-agent-rule-base/spec.md) | Khi nào dừng hoặc cần xác minh | [Dữ liệu](003-agent-rule-base/data-model.md) · [Căn cứ](003-agent-rule-base/research.md) | [Thử](003-agent-rule-base/quickstart.md) · [Rà soát](003-agent-rule-base/checklists/requirements.md) · [M003](metrics.md#m003) | [Kế hoạch](003-agent-rule-base/plan.md) · [Việc](003-agent-rule-base/tasks.md) |
| [004 · Ngân hàng câu hỏi xác minh](004-agent-question-bank/spec.md) | Hỏi gì, khi nào im lặng | [Dữ liệu](004-agent-question-bank/data-model.md) · [Căn cứ](004-agent-question-bank/research.md) | [Thử](004-agent-question-bank/quickstart.md) · [Rà soát](004-agent-question-bank/checklists/requirements.md) · [M004](metrics.md#m004) | [Kế hoạch](004-agent-question-bank/plan.md) · [Việc](004-agent-question-bank/tasks.md) |
| [005 · Nguồn và thẻ tri thức](005-agent-knowledge-base/spec.md) | Quyền, dẫn nguồn và thu hồi | [Dữ liệu](005-agent-knowledge-base/data-model.md) · [Căn cứ](005-agent-knowledge-base/research.md) | [Thử](005-agent-knowledge-base/quickstart.md) · [Rà soát](005-agent-knowledge-base/checklists/requirements.md) · [M005](metrics.md#m005) | [Kế hoạch](005-agent-knowledge-base/plan.md) · [Việc](005-agent-knowledge-base/tasks.md) |
| [006 · Mẫu hội thoại và giải thích](006-agent-response-templates/spec.md) | Người xem đọc và sửa được gì | [Dữ liệu](006-agent-response-templates/data-model.md) · [Căn cứ](006-agent-response-templates/research.md) | [Thử](006-agent-response-templates/quickstart.md) · [Rà soát](006-agent-response-templates/checklists/requirements.md) · [M006](metrics.md#m006) | [Kế hoạch](006-agent-response-templates/plan.md) · [Việc](006-agent-response-templates/tasks.md) |
| [007 · Đánh giá độc lập và cải tiến](007-agent-evaluation/spec.md) | Bằng chứng để chọn phiên bản | [Dữ liệu](007-agent-evaluation/data-model.md) · [Căn cứ](007-agent-evaluation/research.md) | [Thử](007-agent-evaluation/quickstart.md) · [Rà soát](007-agent-evaluation/checklists/requirements.md) · [M007](metrics.md#m007) | [Kế hoạch](007-agent-evaluation/plan.md) · [Việc](007-agent-evaluation/tasks.md) |

<a id="du-lieu"></a>
## Dữ liệu cần chuẩn bị

Các kho dưới đây là **14 tập dữ liệu logic**. Có thể quản lý bằng tệp được kiểm phiên bản trong giai đoạn duyệt. Chưa cần tạo 14 cơ sở dữ liệu, vector database hay quy trình huấn luyện. Dữ kiện riêng của từng phiên và lịch sử quyền vẫn do backend lưu theo vòng đời của hồ sơ.

| Mốc | Kho hoặc bản chiếu | Số dòng | Kiểm cấu trúc |
|---|---|---:|---|
| 001 | [Phiên minh họa](001-agent-orchestration/samples/session.json) | 7 | [session.schema.json](001-agent-orchestration/contracts/session.schema.json) |
| 002 | [Từ điển sự kiện](002-agent-data-foundation/samples/events.json) | 12 | [events.schema.json](002-agent-data-foundation/contracts/events.schema.json) |
| 002 | [Quan sát theo đoạn và yêu cầu](002-agent-data-foundation/samples/observations.json) | 12 | [observations.schema.json](002-agent-data-foundation/contracts/observations.schema.json) |
| 002 | [Câu tiếng Việt](002-agent-data-foundation/samples/lexicon.json) | 66 | [lexicon.schema.json](002-agent-data-foundation/contracts/lexicon.schema.json) |
| 003 | [Bảng quyết định](003-agent-rule-base/samples/rules.json) | 14 | [rules.schema.json](003-agent-rule-base/contracts/rules.schema.json) |
| 004 | [Ý hỏi, mỗi ý hai cách viết](004-agent-question-bank/samples/questions.json) | 8 | [questions.schema.json](004-agent-question-bank/contracts/questions.schema.json) |
| 004 | [Lần phát và đóng câu](004-agent-question-bank/samples/issuances.json) | 5 | [issuances.schema.json](004-agent-question-bank/contracts/issuances.schema.json) |
| 005 | [Nguồn đã đối chiếu](005-agent-knowledge-base/samples/sources.json) | 14 | [sources.schema.json](005-agent-knowledge-base/contracts/sources.schema.json) |
| 005 | [Thẻ dự thảo](005-agent-knowledge-base/samples/cards.json) | 7 | [cards.schema.json](005-agent-knowledge-base/contracts/cards.schema.json) |
| 005 | [Kịch bản tiếp nhận](005-agent-knowledge-base/samples/intake.json) | 7 | [intake.schema.json](005-agent-knowledge-base/contracts/intake.schema.json) |
| 006 | [Mẫu phản hồi](006-agent-response-templates/samples/templates.json) | 22 | [templates.schema.json](006-agent-response-templates/contracts/templates.schema.json) |
| 007 | [Ca phát triển](007-agent-evaluation/samples/cases.json) | 48 | [cases.schema.json](007-agent-evaluation/contracts/cases.schema.json) |
| 007 | [Phiếu chỉ số chính](007-agent-evaluation/samples/scorecard.json) | 7 | [scorecard.schema.json](007-agent-evaluation/contracts/scorecard.schema.json) |
| 007 | [Nhãn minh họa theo bước](007-agent-evaluation/samples/labels.json) | 8 | [labels.schema.json](007-agent-evaluation/contracts/labels.schema.json) |

Mọi tệp mẫu dùng UTF-8, JSON Schema Draft 2020-12, `format=vee-review/0.2`, `kind` theo tên tệp, `scope=DRAFT_ONLY`, `locale=vi` và `items`. Cấm trường lạ và ID trùng trong một tập. Dùng ID để nối, không nối theo vị trí dòng. Trường `sources` trong mẫu trỏ đến tài liệu tham khảo ngoài, không thay cho đoạn bằng chứng của video hoặc quyền xuất bản. Tập nhãn và phiếu đo tách riêng đầu vào cần chấm.

## Thứ tự chuẩn bị và điều kiện chuyển bước

1. **Trước khi viết chức năng** · Duyệt nghĩa mã 002 và hướng dẫn gán nhãn 007. Khóa phản ví dụ trước khi chỉnh 003. Đơn vị đánh giá giữ tập kín riêng. Nguồn tham khảo và nhật ký quyền bắt đầu từ đây.
2. **Bản tối thiểu** · Kiểm 003 với backend/002, nối 004, mẫu nền 006 và 001 US1–US2 cùng US5. Dùng ca dựng và đo theo 007. Chưa cần triển khai kho tri thức đầy đủ. Khi chưa có KB thì bỏ nhánh dẫn nguồn và không mở diễn giải sinh.
3. **Bản có nguồn** · 005 và 001 US3 cần người rà quyền, người duyệt độc lập, bộ phát hành, kiểm thu hồi và hợp đồng backend/003. Thử K02, K05 và quay lui. Tra lỗi không được coi là MISS.
4. **Mở rộng** · 001 US4 chỉ mô phỏng khi đủ điều kiện, tối đa một lượt trên hồ sơ. [Backend/005 T004](../backend/005-media-evidence/tasks.md) đã chốt ranh giới. Video thật còn đợi [010 T009](../backend/010-inference-integration/tasks.md), [002 T008](../backend/002-verification-policy/tasks.md) và bộ trích được duyệt. Không tự suy hành vi khi thiếu kênh.

## Biên bản quyết định

| Vai trò đề xuất | Phạm vi cần ký nhận | Trạng thái |
|---|---|---|
| Chủ sản phẩm và người phụ trách nghiên cứu | Bốn hành động, giới hạn hỏi, ADVANCE_FEE_REQUIRED, phạm vi bản đầu | Chờ duyệt |
| Backend và trải nghiệm người dùng | Tương thích phiên cũ, chốt và sửa, mẫu, tiếp cận và dẫn nguồn | Chờ duyệt |
| Người phụ trách dữ liệu và quyền | Xuất xứ, nguồn độc lập, thời hạn, rút quyền và xóa | Chờ duyệt |
| QA độc lập | Nhãn kín, cỡ mẫu, mốc so sánh, ngưỡng và chặn phát hành | Chờ duyệt |

Khi duyệt, ghi phiên bản, người quyết định, ngày, phần chấp thuận, ngoại lệ và ca cần kiểm lại. Duyệt thiết kế và cho phép phát hành là hai quyết định riêng.
