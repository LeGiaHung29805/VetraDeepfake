# Agent 001 · Hợp đồng nội bộ Orchestrator local

**Dự thảo chờ duyệt · OR-T1 đến OR-T4**

[Đặc tả và phiếu quyết định](../orchestrator.md) · [API Vee v2 hiện hành](session-api.md) · [Cổng EXPLAIN](../explain.md) · [Kiểm đầu ra 006](../../006-agent-response-templates/explain.md)

## Giao diện dữ liệu

Ảnh chụp nội bộ chỉ có hiệu lực với một hồ sơ gốc và tổ chức. Backend tạo ảnh chụp từ bản đã ghim và căn cứ đã kiểm. Đường HTTP V2 tiếp tục dùng kiểu hiện hành. Bảng dưới là ràng buộc để triển khai nội bộ sau duyệt.

| Trường | Quy tắc |
|---|---|
| `request_id`, `org_id` | ID nội bộ từ hồ sơ đã xác thực. Client không tự đặt tổ chức. Mọi query, replay và background task áp quyền hồ sơ. |
| `session_version` | Số nguyên không âm, tăng đúng một lần cho lệnh ghi phiên thành công trong đường commands. Ánh xạ từ `VeeSessionView.version` và kiểm cùng `expected_version`. |
| `guidance_revision` | Định danh phiên bản hướng dẫn dựa trên phiên bản trình bày, policy, căn cứ và trạng thái ghim. Thay đổi câu chữ hay thẻ phụ trợ không tự đổi kết quả kỹ thuật. Dữ kiện mới sau khi chốt phải có nguyên nhân có căn cứ khi đổi quyết định. |
| `evidence_revision` | Mã của tập căn cứ còn hiệu lực trên snapshot. Thay khi thêm, rút, sửa hoặc thay đổi hiệu lực của căn cứ. Phiên bản P1 có đường riêng. |
| `pins` | Các bản policy, ngân hàng câu hỏi, mẫu tiếng Việt, hồ sơ kỹ thuật và KB. Ghim theo hồ sơ. Thu hồi hiện hành được áp lên bản ghim. Bundle cũ thiếu decoder hoặc dữ liệu tương thích trả lỗi trạng thái rõ ràng. |
| `technical` | Tham chiếu bundle/kết quả và `PENDING`, `ATTACHED` hoặc `UNAVAILABLE`. Nếu ATTACHED thì dùng trạng thái và P1 nguyên gốc. Khi chưa có, giữ giá trị rỗng. |
| `actions[]` | Danh sách phạm vi `action_ref` duy nhất, luật, hành động, căn cứ liên quan. Phần tử đầu theo thứ tự của policy đã duyệt. Không ghép mệnh đề khác phạm vi khi so luật. |
| `evidence[]` | Mã căn cứ, cùng hồ sơ, phiên bản, phạm vi, kiểu quan sát hoặc tự khai, cực tính, thời điểm và tình trạng nguồn. Không đưa chuỗi người dùng hoặc đường dẫn tự do vào ngữ cảnh của bộ sinh. |
| `question`, `asked_count` | Một câu đang mở hoặc rỗng. Câu theo mã issue, action_ref, bộ câu hỏi và lựa chọn có kiểu. Bộ đếm 0–3 là số câu chủ động đã phát, cả lần bị bỏ qua. |
| `lookup` | Trạng thái và mã lý do trong bảng tra cứu. Chỉ MATCH có thể kèm thẻ. Danh sách thẻ và trích dẫn cùng phạm vi với hành động tương ứng. |
| `explain_attempt` | Khóa `(org_id, request_id, EXPLAIN)`. Giữ lượt đã đặt và snapshot lần chốt đầu, thời hạn và kết quả dạng mã. Không giữ phần bổ sung nếu đã thu hồi hoặc mất quyền. |

### Ví dụ ảnh chụp sau khi Q15 Có

```json
{
  "request_id": "11111111-1111-4111-8111-111111111111",
  "org_id": "22222222-2222-4222-8222-222222222222",
  "session_version": 1,
  "guidance_revision": "G1",
  "evidence_revision": "EV1",
  "session_state": "ACTIVE",
  "pins": {
    "policy": "ENG03_44",
    "questions": "QB-C.2",
    "templates": "V2",
    "knowledge": "TEST_R8"
  },
  "technical": {
    "attachment": "ATTACHED",
    "result_ref": "P1_FIXTURE_01"
  },
  "actions": [
    {"action_ref": "ACT_CONTEXT", "action": "VERIFY", "rule": "R08", "fact_refs": ["Q15_0"]}
  ],
  "evidence": [
    {
      "ref": "Q15_0",
      "action_ref": "ACT_CONTEXT",
      "kind": "CONFIRMED",
      "meaning": "SCREEN_REQUEST",
      "polarity": "POSITIVE",
      "version": 1,
      "effective": true
    }
  ],
  "question": null,
  "asked_count": 1,
  "lookup": {
    "action_ref": "ACT_CONTEXT",
    "status": "MATCH",
    "reason": "ELIGIBLE_CARD",
    "card_ids": ["K35"]
  },
  "explain_attempt": null
}
```

Đây là dữ liệu minh họa cho hợp đồng nội bộ. API vẫn trả kết quả kỹ thuật từ P1 đã lưu và quyền của hồ sơ hiện hành. Orchestrator không chuyển ID người dùng hoặc dữ liệu kỹ thuật vào payload của bộ sinh.

## Trạng thái tra cứu KB

| Trạng thái | Điều kiện | Bước tiếp theo |
|---|---|---|
| `MATCH` | Bản ghim đọc được, có thẻ phù hợp, còn quyền và còn hiệu lực. | V2 kèm thẻ đúng phạm vi và nguồn. 0 lượt EXPLAIN. |
| `HINT` | Kho chỉ có gợi ý câu hợp lệ, hiện thiếu đúng căn cứ mà câu có thể giải quyết. | 004 xem xét nếu còn cửa hỏi. Trên phiên đã chốt không phát câu mới. 0 lượt. |
| `MISS` với `NO_CARD` | Đọc hết tập phù hợp của bản ghim thành công, không có thẻ thích hợp và không vướng thu hồi hoặc lỗi. | Có thể kiểm tiếp cổng EXPLAIN nếu đủ căn cứ. |
| `MISS` với `NEEDS_EVIDENCE` | Thiếu căn cứ để đưa ra hướng dẫn phù hợp. | Dùng V2 nêu giới hạn, hoặc hỏi nếu hợp lệ. 0 lượt. |
| `REVOKED`, `QUARANTINE` | Căn cứ phát hành bị rút hoặc cách ly. | Ẩn nội dung phụ thuộc, giữ V2 còn quyền. 0 lượt. |
| `UNAVAILABLE`, `ERROR` | Kho tắt, sai bản/môi trường, thiếu quyền hiển thị, hoặc lỗi tải/kiểm kho. | V2 còn quyền, ghi mã lỗi. 0 lượt. |

Không coi ô `knowledge: null` là một trạng thái tra cứu. Nếu cả việc kiểm bản ghim và áp danh sách thu hồi chưa hoàn thành thì không có kết quả đủ tin cậy để mở EXPLAIN.

## Ma trận chuyển trạng thái

| Sự kiện | Kiểm trước khi xử lý | Ghi và hiển thị |
|---|---|---|
| `START` | Hồ sơ hợp lệ, giao thức và bundle tương thích. | Tạo phiên một lần. Gắn trạng thái kỹ thuật, dựng hành động ban đầu, xét một câu nếu có ích. Mở lại phiên có sẵn chỉ đọc theo quyền. |
| `READ` và replay lệnh | Quyền hiện thời và phiên ghim còn đọc được. | Dựng bản chiếu hiện hành, giữ biên nhận lệnh đã ghi. Không cấp câu hoặc giữ lượt mới. Có thể ghi dấu sử dụng khi trả phần giải thích lần đầu. |
| `ANSWER` hoặc `SKIP_QUESTION` | Cùng issue, phạm vi và phiên bản. Câu còn mở, chưa bị PAUSE đóng. | Lưu lựa chọn, cập nhật căn cứ. SKIP chỉ đóng câu hiện tại. Giữ số lần phát đã tính và chọn câu khác nếu luật cho phép. |
| `OPEN_CONTEXT` | Q07 hoặc Q11 được server liệt kê cho đúng việc. | Lưu lần phát tự mở cùng action_ref. Giữ ngân sách câu chủ động. Điểm và cảnh báo vẫn đọc được. |
| `STOP` | Phiên đang tương tác. | Đóng câu chủ động và duy trì V2. Không giữ lượt EXPLAIN khi phiên ở trạng thái dừng. |
| `FINALIZE` | Lệnh theo phiên bản hiện hành. Chỉ xét phần bổ sung nếu đúng điều kiện lần đầu. | Lưu bản chốt và V2 trước. Chỉ duy nhất bản ghi giữ lượt thành công mới xếp EXPLAIN. Mọi tab thấy V2 ở thời điểm chờ. |
| `REOPEN`, `REPLACE`, `RETRACT` | Chủ hồ sơ và phiên bản khớp. Sửa được chọn trên lần phát đã lưu. | Tính lại căn cứ theo phạm vi. Vô hiệu dẫn xuất phụ thuộc. Phiên mở sửa giữ chế độ dừng hỏi chủ động, lịch sử, P1 và ngân sách. |
| `EVIDENCE_UPDATE` | Adapter fixture nhận cập nhật có nguồn và phiên bản mới hơn. | Chiếu lại chính sách. Có PAUSE mới thì ưu tiên cảnh báo, đóng câu chủ động và loại phần bổ sung cũ không còn khớp. Không ghi thêm câu từ lượt đọc. |
| `TECHNICAL_READY` | Kết quả thuộc đúng request và phiên bản bundle. | Gắn phần kỹ thuật cho hiển thị. Giữ nguyên hướng dẫn nếu căn cứ quyết định không đổi. Không sinh câu hay EXPLAIN chỉ vì P1 về. |
| `REVOKE`, `EXPLAIN_RESULT` | Kiểm quyền, nguồn, thời hạn, revision và trạng thái trong giao dịch đọc/ghi thích hợp. | Thu hồi ẩn nội dung phụ thuộc. Kết quả muộn chỉ gắn nếu cả snapshot, trạng thái và quyền hiện tại đều đúng. Hết quyền xem trả lỗi, không trả mẫu của hồ sơ. |

## Điểm kiểm giao dịch

1. Máy chủ lấy khóa hồ sơ theo quyền và phiên bản trước khi thay đổi dữ kiện. Ghi một lần cho mỗi ý định tương đương. Kiểm trùng mã lựa chọn trước chuẩn hóa thứ tự. Không ghi dữ liệu thô nhạy cảm trong nhật ký hay biên nhận.
2. Ghim snapshot cần thiết trước khi xếp EXPLAIN. Công việc chạy ngoài thời gian giữ khóa lệnh chốt. Trước khi giao và trước khi hiển thị, đọc lại quyền và trạng thái. Khi không biết có giao hay chưa, đóng lượt bằng V2 và giữ ngân sách đã dùng.
3. Kiểm thu hồi trên mỗi lần chiếu câu có nguồn. Trên tab đang mở có thẻ hoặc lời giải thích, giữ cơ chế kiểm lại theo định kỳ và khi quay về tab. Phản hồi V2 đủ dùng ở mọi trường hợp lỗi còn quyền.
4. Khi trả từ chối, dùng ngữ nghĩa xác thực và HTTP hiện có. Khi xung đột ghi, trả phiên bản hiện hành để đồng bộ. Khi bundle đã ghim không còn tương thích, mã lỗi chỉ mô tả điều kiện đọc, không chọn bản mới thay cho chủ hồ sơ.

## Ma trận nghiệm thu được đề xuất

| Ca | Kịch bản | Kỳ vọng | Yêu cầu |
|---|---|---|---|
| OR-A01 | Upload mẫu OTP, P1 còn chờ và KB lỗi. | PAUSE vẫn được trả trước phần bổ trợ. 0 câu chủ động, 0 lượt EXPLAIN. | OR-02/03/05 |
| OR-A02 | Job thành công đến muộn, job lỗi và ABSTAIN. | Vùng kỹ thuật ghi đúng trạng thái và nguồn. 0 lần chat ghi lại P1. | OR-02/08 |
| OR-A03 | PAY và PRESS khác việc. | Trả đúng từng phạm vi. Không cộng gộp để ra PAUSE sai. | OR-03 |
| OR-A04 | Mở, bỏ qua và thử gửi lại nhiều câu. | Một issue mở, tối đa ba lần phát. Lần đọc lại giữ nguyên lịch sử và bộ đếm. | OR-04/07 |
| OR-A05 | Q15 Có → K35, Q11 DONE → K39. Mở sửa và rút Q15. | K39 mất điều kiện khi rút, Q07 độc lập còn nếu hợp lệ. P1 giữ bản cũ. | OR-04/05/08 |
| OR-A06 | MATCH, HINT, MISS thiếu dữ kiện, MISS thật, lỗi kho, thu hồi, cách ly. | Đúng mã trạng thái và nhánh, chỉ MISS thật có thể vào cổng giải thích. HINT sau chốt không phát câu. | OR-05/06 |
| OR-A07 | VERIFY + MISS có Q10 và opt-in ở lần chốt đầu. | V2 trả trước, tối đa một lần giao giả lập. Kết quả đúng căn cứ. | OR-06/07 |
| OR-A08 | Hai tab, replay sau sửa, thu hồi hay kết quả muộn. | Một lệnh thắng, lời cũ mất hiệu lực đúng quyền, không tăng ngân sách. | OR-01/07/08 |
| OR-A09 | Người khác, sai tổ chức, hết hạn hoặc đã xóa. | API từ chối, không kèm bất kỳ dữ liệu nào của hồ sơ. | OR-01/09 |
| OR-A10 | Tắt cờ, chuyển bản ghim tương thích và bundle không tương thích. | Không đổi phiên cũ sang bản mới. Mặc định dùng V2, có mã lỗi khi không có bản đọc phù hợp. | OR-07/09 |
| OR-A11 | So thời gian và số gọi với V2 trên cùng fixture. | Báo mẫu số và thời điểm đo. PAUSE không đợi kho/adapter, 0 kết nối ra ngoài, không vượt ngân sách. | OR-03/06/10 |
| OR-A12 | Hành vi HTTP cũ trên web và bearer, cùng dữ liệu mẫu. | Đường và semantics ENG03 vẫn dùng được. Trường DTO nội bộ không rò ra API ngoài phạm vi đã duyệt. | OR-01/07/09/10 |

Ma trận OR-A01–OR-A12 là ca sẽ chạy sau khi duyệt Orchestrator. Kết quả EX-01–EX-14 hiện có thuộc pilot giả lập và tiếp tục dùng làm kiểm hồi quy.
