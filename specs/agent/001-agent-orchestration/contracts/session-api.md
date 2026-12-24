# Agent 001 · API phiên Vee v2

[Bản OpenAPI cho bearer](../../../backend/009-backend-foundation/contracts/backend.openapi.json) · [Bản OpenAPI cho web cùng origin](../../../backend/009-backend-foundation/contracts/web.openapi.json) · [Luồng điều phối](orchestration.md)

Mỗi hồ sơ phân tích có tối đa một phiên Vee v2. Dùng các đường bên dưới trực tiếp với bearer của người dùng, hoặc thêm tiền tố `/web` để dùng phiên đăng nhập trên web. Các thao tác POST cần `Idempotency-Key`. POST trên web còn cần `Origin` của ứng dụng và `X-CSRF-Token`. Tài khoản cần là chủ hồ sơ và thuộc cùng tổ chức. API kiểm lại quyền ở cả lần đọc, lần ghi và lần gửi lại. Hồ sơ người khác, hồ sơ hết hạn và hồ sơ đã xóa trả 404.

| Phương thức | Đường dẫn | Công việc |
|---|---|---|
| POST | `/api/v1/deepfake/vee/v2/sessions/{request_id}` | Tạo hoặc đọc lại phiên. Body là `{}` hoặc `{"topic":"SCREEN"}`. Nếu dùng POST để đọc lại, gửi cùng lựa chọn lúc tạo. |
| GET | Cùng đường dẫn | Đọc phiên, câu đang mở và tư vấn hiện tại. Không cấp thêm lần hỏi hay tạo phiên. |
| POST | Thêm `/commands` | Trả lời, sửa, bỏ qua hoặc rút câu. Dừng, chốt, mở lại hoặc tự bổ sung ngữ cảnh. |

`topic` gồm AUTH, PAYMENT, INSTALL hoặc SCREEN. Đây là thao tác có cấu trúc do người xem chọn để mở câu hỏi về một vấn đề. Ví dụ SCREEN dùng khi người xem muốn kiểm tra một yêu cầu chia sẻ màn hình trong tình huống hỗ trợ chưa xác minh. Hành động chỉ đổi khi có lựa chọn xác nhận hoặc căn cứ được hệ thống chấp nhận. Phiên này nhận tối đa một chủ đề mở đầu. Khi không chọn, Vee vẫn trả hướng dẫn theo dữ kiện đang có.

## Cảnh báo PAUSE trước khi đọc thẻ

Với PAUSE, POST tạo phiên, mọi lệnh và GET mặc định trả ngay lời dẫn từ luật, `technical` và `knowledge: null`. Không chờ chọn thẻ hay kiểm thu hồi thẻ. Trường boolean `knowledge_deferred` mặc định false, bằng true khi đã ghim kho đang bật và có thể đọc bổ sung. Đây chưa phải kết luận MISS. Không mở câu chủ động hay cấp lượt EXPLAIN. Việc kiểm chủ hồ sơ và quyền xem vẫn bắt buộc trước khi trả.

Sau khi hiển thị cảnh báo, client có thể GET cùng đường dẫn với `?include_pause_knowledge=true`. Máy chủ đọc lại phiên hiện hành, kiểm quyền, nguồn, thời hạn và thu hồi trên bản ghim. Trả toàn bộ phiên, với `knowledge_deferred=false`, có thể không có thẻ. Không tạo revision, không tăng số câu. Nếu không đổi dữ kiện hay kết quả kỹ thuật thì giữ hành động và P1. Các hành động khác giữ cách chọn thẻ và câu hỏi hiện có. Client cũ không yêu cầu bổ sung vẫn nhận cảnh báo, không nhận thẻ PAUSE.

Khi người dùng ghi lệnh, rời tab hay đổi hồ sơ, hủy lượt đọc nền và bỏ kết quả muộn. Lỗi mạng khi tra thẻ thì ẩn thẻ chưa xác minh lại, giữ cảnh báo. Mất quyền hồ sơ thì gỡ cả phiên. [Ca kiểm HTTP](../../../../backend/tests/test_vee_early_pause.py) · [Số đo M001-04](../../../../reports/vee-early-pause.md).

## Ví dụ lưu câu trả lời

Gửi tới đường `/commands`. Lấy `bundle_digest`, `expected_version` và `issue` từ bản phiên đang hiển thị. Giá trị `issue` ví dụ bên dưới là lần phát đầu tiên.

```json
{
  "op": "answer",
  "bundle_digest": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "expected_version": 0,
  "client_event_id": "dc0a107d-ea89-4ecb-b190-603a5f326ed7",
  "issue": 0,
  "selections": ["YES"]
}
```

- Dùng `["SKIP"]` để đóng câu mà không khẳng định nội dung. Một lệnh `retract` chỉ nhận `issue` của câu đã trả lời, cùng ba trường phiên bản và mã lệnh ở ví dụ. Lệnh `stop`, `finalize`, `reopen` chỉ nhận ba trường đó ngoài `op`. Mở lại chỉ cho phiên đã chốt và giữ dừng hỏi chủ động.
- Lệnh mới từ phiên bản cũ trả 409 và `current_version`. Cùng mã lệnh và nội dung giống nhau trả `accepted_version` cũ cùng phiên **hiện tại**. Cùng mã lệnh với nội dung khác trả 409. Thứ tự các lựa chọn trong cùng tập không ảnh hưởng việc nhận diện gửi lại.
- Trường `question` có `issue`, mã câu, phạm vi việc, lý do hỏi và lựa chọn. Nếu căn cứ khẩn đến muộn, API ưu tiên PAUSE. Câu từng phát vẫn tính trong ngân sách và máy chủ từ chối đáp án đến sau.
- Với kho mẫu đã ghim, Q16, Q17 và Q19 chỉ được phát nếu ít nhất một lựa chọn có thể đổi thẻ chính hợp lệ của việc đang quyết định hướng dẫn. Khi quyền hoặc thu hồi làm mất điều kiện này, API ẩn câu tại lần đọc tiếp theo, giữ nguyên số lượt đã phát và trả `VEE_ISSUE_CLOSED` cho đáp án đến muộn.
- Mỗi trạng thái được lưu nguyên tử cùng biên nhận. Bản đầu có phiên bản 0. Kho lưu phiên giữ mã cấu hình, lần phát và mã lựa chọn của bộ câu. Khi hồ sơ bị xóa vật lý, PostgreSQL xóa phiên và biên nhận phụ thuộc. Nếu tiến trình phục vụ đổi bộ cấu hình và không còn mã bộ cũ, API trả 409 `VEE_BUNDLE_UNAVAILABLE`. Giữ bộ tương thích khi nâng cấp để đọc tiếp phiên đang mở.

## Tự bổ sung và sửa dữ kiện

- `open_context` dùng `question_id`, `action_ref` và `operation` do server trả trong `context_options`. Có thể chọn Q07 để ghi nguồn còn xem được hoặc Q11 để cập nhật một thao tác cụ thể. Q11 ưu tiên hành động cùng phạm vi có căn cứ. Preview chưa có thao tác được xác nhận có thể chia phần nên Q11 ẩn PARTIAL và backend từ chối mã này.
- Q07/Q11 chỉ có khi người dùng chọn. Cảnh báo PAUSE duy trì, hai câu tự mở không tiêu lượt chủ động và không nối câu chủ động sau khi trả lời. Với Q07, `source_hint` là hướng dẫn đối chiếu từ lựa chọn, không tạo sự kiện REPOST. Với Q11 DONE trên yêu cầu chia sẻ màn hình, chỉ thêm ngữ cảnh đã chia sẻ để cập nhật thẻ, giữ hành động và P1.
- `replace` dùng cùng trường với `answer` và mã lần phát trong `answers[].edit_question`. Chỉ sửa một câu đã lưu khi phiên còn mở. Sau chốt phải mở sửa trước. Khi sửa hoặc rút, backend tính lại phạm vi, vô hiệu lời khai phụ thuộc và giữ bản ghi lịch sử. Q07 độc lập được giữ. Không phát lại câu tự động hay hoàn lượt hỏi.

## Kết quả kỹ thuật trong phiên

`technical.attachment` có ba giá trị. QUEUED hoặc RUNNING trả PENDING với kết quả null. Khi có bản ghi đã lưu, ATTACHED kèm `bundle_id`, `committed_at` và kết quả. FAILED, CANCELLED hoặc thiếu bản ghi trả UNAVAILABLE với lý do và kết quả null. Nếu kho snapshot của job nghiên cứu đã hoàn tất bị mất hoặc không nhất quán, API báo lỗi lưu trữ để kiểm tra.

Đường đọc dùng P1 của đúng request, bao gồm chất lượng và lý do từng kênh nếu backend có snapshot. Bản cũ trả `detail=LEGACY` và chỉ có các trường đã lưu. B1, B2 hoặc ABSTAIN từ luồng m14 giữ `p1=null`. `decision` được tính riêng từ dữ kiện ngữ cảnh và câu trả lời có cấu trúc. API phiên không ghi vào bảng P1.

Bản giả lập [EXPLAIN](../explain.md) dùng m17 và cờ local. POST finalize chấp nhận thêm trường tùy chọn `explain` có giá trị `SUCCESS`, `BAD_GROUNDING` hoặc `TIMEOUT`. Thả trống trường để chốt V2 như cũ. Kết quả phiên có `explanation` với trạng thái AVAILABLE, PENDING, READY và danh sách câu, hoặc FALLBACK và mã lý do. Đọc lại qua GET phiên. POST `/explanation/withdraw` trên đường dẫn của phiên thu hồi phần giải thích mô phỏng của chính hồ sơ. Lệnh này tuân quyền chủ hồ sơ và CSRF trên web. Hợp đồng ENG03 đóng giữ riêng.

[Phạm vi AUTO_MISS đã duyệt, chưa triển khai](orchestrator-local.md#phiên-bản-và-tương-thích) mô tả trạng thái diễn giải sau câu trả lời, cách xử lý lệnh chốt và tương thích với m17.

## Điều kiện chạy thử

Migration `m15` tạo kho phiên. [Runbook backend](../../../../backend/RUNBOOK.md) có lệnh Alembic cho môi trường test. Bộ kiểm tạo schema riêng, thử tải lại phiên, hai tab ghi cùng lúc, lệnh lỗi trước khi commit, P1 về muộn và thu hồi quyền. Đường Vee yêu cầu m15, các đường ENG03 v4.4 hiện có vẫn chạy theo hợp đồng cũ.

Bản này chạy lời dẫn cục bộ. Căn cứ tự động trong API chỉ hỗ trợ đoạn OTP đã gắn nhãn của clip minh họa 03. EXPLAIN giả lập có nguồn fixture riêng cho clip thanh toán. Adapter ASR/OCR và kết nối EXPLAIN thật thuộc các bước tích hợp sau.
