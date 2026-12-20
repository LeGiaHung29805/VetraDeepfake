# Vee · Module 002 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m002)

[events · 12 dòng](samples/events.json) · [Schema](contracts/events.schema.json) · [lexicon · 66 dòng](samples/lexicon.json) · [Schema](contracts/lexicon.schema.json)

[Bổ sung 0.2 · observations · 12 dòng](samples/observations.json) · [Schema](contracts/observations.schema.json)

## Danh mục và phạm vi của nhãn

`events.id` là mã ổn định trong một phiên bản. `name` đặt nhãn cho người xem, `boundary` ghi chỗ dễ nhầm, `origin` là danh sách loại nguồn được phép. Đối chiếu chi tiết trong [12 dòng](samples/events.json).

| Nhóm | Mã | Cách dùng |
|---|---|---|
| Yêu cầu | AUTH, PAY, PRESS, APP, ADVANCE_FEE_REQUIRED | Cần hành động, chủ thể và đối tượng phù hợp. Một mệnh đề có thể chứa PAY và ADVANCE_FEE_REQUIRED. Chỉ nối PRESS với yêu cầu cùng tình huống. |
| Bối cảnh | RECOVER, REPOST, DISCLOSE | Chứng minh chủ đề hoặc lời công bố. Không xác thực tài khoản, người nói hay tính trung thực. |
| Người xem | MISMATCH, DUBBED, UNVERIFIED_ORIGIN | SELF_ONLY. Chỉ nhận qua lựa chọn hoặc xác nhận có cấu trúc. Quan sát ngoài có thể gợi kiểm, không tự cấp YES. |
| Phép đo | SYNC | MEASUREMENT riêng, cần hai kênh hợp lệ, đoạn, phương pháp và bản đo cùng hồ sơ. Chỉ dùng giải thích và hỏi. |

`lexicon.group` gom họ câu. `source` là kênh dựng. `text` là câu do nhóm viết. `focus` đặt một mã cần kiểm, `label` chấm riêng mã đó. ABSENT không suy ra phủ định. DIRECT nghĩa là lời yêu cầu hoặc xác nhận rõ về ý đang xét. Với SELF_REPORT, cả câu rõ vẫn chờ xác nhận. Không dùng tập một nhãn trọng tâm làm chuẩn đánh giá đa nhãn.

## Luồng chuẩn hóa

1. Từ ASR, OCR hoặc bản chép MANUAL được phép, giữ tham chiếu nguồn, khoảng thời gian và vai nói của từng mệnh đề. Chuẩn hóa Unicode, khoảng trắng và chữ hoa để so. Không tự khôi phục phủ định hoặc điền đối tượng thiếu. MANUAL phải có xuất xứ hợp lệ. Chat của người xem luôn là SELF_REPORT.
2. Xác định người yêu cầu, người được yêu cầu và hành động. Tách trích dẫn lồng trong lời kể. Phủ định trong trích dẫn giữ phạm vi trích, phân tích riêng mệnh đề ngoài. Mất chủ thể, mốc nguồn hoặc phủ định quan trọng thì hạ thành UNCERTAIN, không tự nâng độ tin cậy theo số lần lặp.
3. Gắn các mã riêng và cực tính DIRECT, NEGATED, QUOTED, UNCERTAIN. Vắng mặt thì không ghi sự kiện. Hợp nhất bản trùng theo mã, vai, mốc, cực tính và nguồn. Bảo toàn nguồn trái nhau. Không coi nhiều bản chép cùng đoạn là nhiều nhân chứng.
4. Dùng hợp đồng [backend/005](../../backend/005-media-evidence/plan.md) và [ngữ cảnh](../../backend/009-backend-foundation/contracts/context.md) đã duyệt khi nối thật. Không có trường biểu diễn quan hệ mệnh đề thì chặn ghép khác phạm vi từ trước khi chiếu sang tập mã. Không tự thêm trường vào phản hồi.
5. Bộ cũ giữ FIRST theo nghĩa giao dịch đầu tiên. Bộ đề xuất `vi-2` chỉ nhận điều kiện phải đóng phí trước khi nhận dịch vụ. Đọc bằng bản ghim cũ khi khôi phục. Không nâng cấp một phần. Mã không nhận ra bị cách ly, thiếu ghim thì dừng đường ghi.

## Vùng nhiễu cần mở rộng

Mỗi ý có hai ví dụ trực tiếp và bốn đối chứng. Phân bổ lại kênh giữa các ý để giảm tương quan kênh với nhãn. Bổ sung riêng dấu bị mất, phủ định xa động từ, ngôn ngữ địa phương, lỗi OCR, nhiều người và yêu cầu khác đoạn trước thử thật. Không dùng chat, bí mật, âm thanh thật hay tên cá nhân làm dữ liệu mẫu.

## Đối chiếu trường

Áp [quy ước chung](../README.md#du-lieu). Tên trước dấu chấm chỉ tập mẫu, sau dấu chấm là trường mỗi dòng. Kiểu, giá trị được phép, giới hạn và điều kiện bắt buộc nằm trong schema tương ứng.

- `events.id`, `events.name`, `events.boundary`, `events.origin`, `events.sources`.
- `lexicon.id`, `lexicon.group`, `lexicon.source`, `lexicon.text`, `lexicon.focus`, `lexicon.label`, `lexicon.sources`.

## Trường hợp đồng mới · observations

[Schema](contracts/observations.schema.json) · [Mẫu](samples/observations.json). Các trường bắt buộc hiện diện, null chỉ ở vị trí schema cho phép.

`observations.id`, `observations.request_id`, `observations.bundle`, `observations.event_code`, `observations.polarity`, `observations.speech_act`, `observations.actor_ref`, `observations.target_ref`, `observations.scope_ref`, `observations.source_channel`, `observations.source_ref`, `observations.source_revision`, `observations.clause_ref`, `observations.segment_ref`, `observations.start_ms`, `observations.end_ms`, `observations.extraction_method`, `observations.evidence_status`, `observations.quality_flag`, `observations.observed_at`.

## Từ lời nói đến một quan sát đủ căn cứ

Bộ `events` định nghĩa loại. Mỗi dòng `observations` là một lần xuất hiện trong R. Đây là hợp đồng nội bộ **đề xuất** cho ASR, OCR hoặc bản chép tay có nguồn. SYNC dùng bản đo của backend/005. Tự khai chờ và dữ kiện đã xác nhận thuộc 001, không chuyển thành DIRECT bằng cách thay nguồn.

| Dữ liệu | Ý nghĩa và kiểm tra ngoài schema |
|---|---|
| request_id, id, bundle, observed_at | Khóa theo hồ sơ, phiên bản đồng bộ, giờ máy chủ UTC. Kiểm chủ, hạn và version trước khi dùng. |
| source_ref, source_revision, source_channel, extraction_method | Gắn đúng nguồn, lần chép và phương pháp. Bản chép sửa tạo bản mới. Tránh đếm ASR và phụ đề sao lại cùng câu như hai nguồn độc lập. |
| clause_ref, segment_ref, start_ms, end_ms | Tham chiếu mệnh đề và đoạn trong cùng R, khoảng nửa mở với 0 ≤ đầu < cuối ≤ thời lượng. NO_SEGMENT có cả ba trường đoạn null, không cho tua hoặc khẳng định trực tiếp. |
| actor_ref, target_ref, scope_ref | Bí danh trong R cho người yêu cầu, bên được yêu cầu và việc cụ thể. Không thu danh tính hay nhận diện sinh trắc. Hai mệnh đề chỉ cùng phạm vi khi xác lập được cùng việc, vai tương thích và có liên kết từ nguồn. Gần nhau về thời gian là chưa đủ. |
| speech_act, polarity, quality_flag, evidence_status | VERIFIED ở đây chỉ xác nhận xuất xứ và khả năng sử dụng đoạn. Không xác thực người nói hoặc sự thật của thông điệp. DIRECT về yêu cầu cần REQUEST, vai rõ, đoạn hợp lệ, phạm vi và CLEAR. |

Trích dẫn, lời cảnh báo và mệnh đề gốc được tách riêng. Khi nguồn mâu thuẫn về bản chép, thiếu vai hoặc có dấu hiệu mất phủ định, hạ quan sát nghi vấn thành UNCERTAIN. Giữ quan sát độc lập đã kiểm. Tín hiệu NEGATION_RISK chỉ dùng khi có chỉ dấu như hai bản chép khác nhau ở từ phủ định hoặc âm thanh đứt đúng vị trí. Nếu chỉ có một bản chép sai và không có dấu hiệu cảnh báo, hệ thống có thể bỏ sót lỗi. Ghi lỗi theo đối chiếu mù với bản chép chuẩn. Không giả lập khả năng biết trước từ bị mất.

### Tương thích bộ mã

| Hồ sơ | Nghĩa và cách xử lý |
|---|---|
| Bộ cũ đã ghi FIRST | Dùng đúng phiên bản cũ. Không sửa hàng lịch sử và không đổi người nhận mới thành điều kiện phí. |
| Tài liệu dự thảo 0.1 | Mã FIRST trả trước chỉ tồn tại trong ví dụ đã soạn. Tạo bản mẫu 0.2 có mã mới, giữ mã ca EX_FIRST và GP_FIRST để đối chiếu. |
| vi-2 đề nghị | Dùng ADVANCE_FEE_REQUIRED cho điều kiện trả phí trước. Ghim cùng Q02, R05, R07, K05, từ điển, nhãn và báo cáo. Không tự ánh xạ về FIRST của API cũ. |

Trước khi bật vi-2, đối chiếu enum, DB, bộ đọc, dữ liệu xuất, giao diện và thẻ của backend. Nếu thiếu tương thích, giữ bộ cũ cho hồ sơ thật và chặn phát hành bộ mới. Quay lui chỉ đổi lựa chọn cho hồ sơ tạo sau đó và vẫn kiểm danh sách thu hồi.
