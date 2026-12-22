# Agent 006 · Soạn và kiểm lời giải thích EXPLAIN

**Đã duyệt 22/12/2026 · Lượt đầu dùng bộ sinh giả lập local**

> [Đề xuất AUTO_MISS chờ duyệt](../001-agent-orchestration/contracts/orchestrator-local.md) áp dụng cho phiên thử mới. Vee tự diễn giải khi đủ căn cứ và thiếu thẻ. [Ca Q15](../001-agent-orchestration/contracts/orchestrator-local.md#ca-q15-thiếu-k35) đề xuất thêm hai mã câu cho 006. Các điều kiện pilot bên dưới dùng làm đối chứng.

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
