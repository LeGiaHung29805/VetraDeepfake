# Agent 002 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m002)

[events · 12 dòng](samples/events.json) · [Schema](contracts/events.schema.json) · [lexicon · 66 dòng](samples/lexicon.json) · [Schema](contracts/lexicon.schema.json)

## Danh mục và phạm vi của nhãn

`events.id` là mã ổn định trong một phiên bản. `name` đặt nhãn cho người xem, `boundary` ghi chỗ dễ nhầm, `origin` là danh sách loại nguồn được phép. Đối chiếu chi tiết trong [12 dòng](samples/events.json).

| Nhóm | Mã | Cách dùng |
|---|---|---|
| Yêu cầu | AUTH, PAY, PRESS, APP, FIRST | Cần hành động, chủ thể và đối tượng phù hợp. Một mệnh đề có thể chứa PAY và FIRST. Chỉ nối PRESS với yêu cầu cùng tình huống. |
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
