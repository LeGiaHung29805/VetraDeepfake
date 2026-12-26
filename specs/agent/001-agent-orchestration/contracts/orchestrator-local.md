# Agent 001 · Hợp đồng nội bộ Orchestrator local

**Lần 3 · AUTO_MISS và FLEX_V1 · Đã duyệt phạm vi OR-T1 đến OR-T4.** [Chi tiết chờ chốt](../implementation-review.md) · [Bảng OR-A23](../review-24.md). Chưa thay hợp đồng chạy hiện tại.

[Đặc tả và phiếu quyết định](../orchestrator.md) · [API Vee v2 hiện hành](session-api.md) · [Cổng EXPLAIN](../explain.md) · [Kiểm đầu ra 006](../../006-agent-response-templates/explain.md)

## Phiên bản và tương thích

| Chế độ ghim khi tạo phiên | Sự kiện được cấp lượt | Trải nghiệm |
|---|---|---|
| Tắt | Không có | Dùng V2. Mặc định ngoài phạm vi thử. |
| Pilot m17 | FINALIZE đầu có lựa chọn, theo [EX001-01–05](../explain.md) | Phiên cũ tiếp tục dùng lựa chọn và fixture hiện hành. |
| `AUTO_MISS` | ANSWER, REPLACE trước lần chốt đầu hoặc EVIDENCE_UPDATE bổ sung căn cứ mới khi phiên còn mở và chưa từng chốt | Hiện V2 và trạng thái chờ ngay sau ghi. Tự bổ sung lời giải thích khi hợp lệ. |

Chế độ do backend ghim cho hồ sơ thử mới, có công tắc dừng. Với phiên cũ thiếu trường chế độ, đọc theo cấu hình pilot đã lưu hoặc V2 nếu không bật. Không chuyển phiên cũ sang tự động. Đề xuất thay mốc xét của EX001-02 và EX001-05, lựa chọn của EX001-04 và điều kiện giữ lượt trước chốt của FR-18 riêng cho AUTO_MISS. Các kiểm tra quyền, điều kiện nội dung và ngân sách vẫn áp dụng.

Giao diện AUTO_MISS dùng lệnh trả lời và chốt thông thường, bỏ lựa chọn giải thích lúc chốt. Dùng `explanation` hiện có để đọc PENDING, READY hoặc FALLBACK kể cả trước chốt. Khi chưa đặt lượt, trả trạng thái trống theo V2. Nếu tắt chế độ trong lúc chờ, hủy giao hoặc loại kết quả đến muộn. Khi bật lại, chỉ xét sự kiện mới đủ điều kiện và còn ngân sách. GET chỉ đọc. Trường `explain` của client cũ không được cấp lượt hoặc chọn kết quả trong AUTO_MISS. Thử lỗi bằng fixture phía máy chủ. Giữ đường thu hồi, quyền chủ hồ sơ và CSRF. Giới hạn localhost, 0 gửi mạng. Cấu hình thật cần duyệt riêng cả quyền gửi và hạn mức.

## Bản chiếu Shadow

[Hợp đồng Risk Policy v1.0](../data-model.md#risk-policy-v10) áp dụng bên trong sau bước 003. Khi tạo phiên mới, ghim phiên bản nếu được bật. Sau khi ghi dữ kiện, tính trên ảnh chụp cùng revision. READ, TECHNICAL_READY hay EXPLAIN_RESULT không kích hoạt điểm mới. Khi REPLACE, RETRACT hoặc REVOKE làm mất căn cứ, vô hiệu kết quả phụ thuộc trước khi xét bản mới. Bản không tương thích, sai quyền hoặc hết hiệu lực không tạo kết quả sử dụng được. Không chờ kết quả khi trả V2. Chỉ nhận kết quả còn đúng khóa, chế độ và quyền. Khi tắt chế độ, bỏ qua kết quả đang chờ. HTTP giữ nguyên. Bản chạy cục bộ lưu riêng tại [m18](../../../../backend/migrations/versions/m18_vee_risk_shadow.py).

**Cách thực thi trên mẫu**. Phiên mới được bật có hai trường nội bộ `risk_policy` và `risk_revision` trong JSON m15. Revision lấy phiên bản lúc tạo hoặc lần đổi tập câu trả lời chủ động và Q11 gần nhất. Đổi Q07, mở câu, chốt, mở lại và gửi lặp giữ nguyên revision. Tắt cờ vẫn phải tiến revision khi dữ kiện đổi. Tác vụ FastAPI chạy sau phản hồi, không có hàng đợi bền vững. Tác vụ tải lại người dùng, quyền theo tổ chức, dữ kiện và bản ghim dưới khóa đọc. Chỉ ghi khi ảnh chụp còn khớp. Mất tác vụ có thể để trống một revision. Không lấy điểm cũ để điền.

Bảng vee_risk_shadow khóa theo request_id, evidence_revision, policy, action_ref và operation. Tham chiếu phiên m15 tự xóa theo hồ sơ. Mỗi dòng có snapshot mã hóa bằng mã nghiệp vụ, kết quả và thời gian. Đọc nội bộ bằng [current_report](../../../../backend/app/vee/risk_shadow.py) trong giao dịch đã xác thực lại. Bản lịch sử giữ đến lúc dọn hồ sơ, không dùng thay điểm hiện hành. Dùng [bài kiểm quyền](../../../../backend/tests/test_vee_risk_shadow.py) trong schema tạm. Không công bố endpoint đọc điểm.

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
| `pins.explain_format` | FLEX_V1 cho phiên AUTO_MISS mới. Kiểm phiên bản từ điển và ngữ pháp theo [hợp đồng 006](../../006-agent-response-templates/data-model.md#flex_v1). Không giải mã chéo với pilot. |
| `pins.explain_mode` | Backend ghim chế độ theo hồ sơ thử. POST không nhận tên chế độ do client chỉ định. |
| `explain_attempt` | Khóa `(org_id, request_id, EXPLAIN)`. Giữ lượt đã đặt và ảnh chụp tại sự kiện kích hoạt theo chế độ, thời hạn và trạng thái. Pilot lưu mã câu. FLEX_V1 lưu chữ đã kiểm cùng refs, bản kiểm và revision theo quyền hồ sơ. Không giữ phần bổ sung nếu đã thu hồi hoặc mất quyền. |

### Đối chứng sau Q15 Có với K35 hợp lệ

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
    "questions": "ENG03_44",
    "explain_mode": "AUTO_MISS",
    "explain_format": "FLEX_V1",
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

### Ca Q15 thiếu K35

Đề xuất bộ dữ kiện mẫu mới `SCREEN_MISS_V1` cho [ca Q15](../orchestrator.md#q15-khi-kho-thiếu-k35). Hai lần chạy dùng hai hồ sơ độc lập, cùng video và cùng câu trả lời. Hồ sơ đối chứng cũng có quan sát E1 khi so chi phí. Ảnh chụp MATCH ở trên chỉ liệt kê căn cứ cần cho Rule. Bản thử thiếu K35 có danh mục được kiểm hợp lệ ngay từ đầu, không có thẻ thay thế đủ điều kiện. Không rút K35 khỏi phiên đang chạy để tạo MISS.

Phần dưới minh họa các trường khác của hồ sơ thứ hai tại commit ANSWER. `evidence` là căn cứ nội bộ. E1 cần đoạn có nhãn riêng vì hai cờ chủ đề SCREEN chỉ đủ để đề xuất Q15.

```json
{
  "pins": {
    "policy": "ENG03_44",
    "questions": "ENG03_44",
    "templates": "V2_SCREEN_V1",
    "knowledge": "SCREEN_MISS_V1",
    "explain_mode": "AUTO_MISS",
    "explain_format": "FLEX_V1"
  },
  "session_state": "ACTIVE",
  "actions": [
    {"action_ref": "ACT_CONTEXT", "action": "VERIFY", "rule": "R08", "fact_refs": ["Q15_0"]}
  ],
  "evidence": [
    {"ref": "SEG_01", "action_ref": "ACT_CONTEXT", "kind": "OBSERVED", "meaning": "SUPPORT_INTRO", "polarity": "POSITIVE", "version": 1, "effective": true},
    {"ref": "Q15_0", "action_ref": "ACT_CONTEXT", "kind": "CONFIRMED", "meaning": "SCREEN_REQUEST", "polarity": "POSITIVE", "version": 1, "effective": true}
  ],
  "question": null,
  "asked_count": 1,
  "lookup": {"action_ref": "ACT_CONTEXT", "status": "MISS", "reason": "NO_CARD", "card_ids": []},
  "explain_attempt": {"trigger": "ANSWER", "state": "RESERVED", "guidance_revision": "G1", "evidence_revision": "EV1"}
}
```

**Dữ liệu chuyển sang 006.** SUPPORT_INTRO mô tả lời tự giới thiệu có căn cứ từ đoạn mẫu. Backend giữ ánh xạ E1 → SEG_01 và U1 → Q15_0. Danh tính thực tế chưa được xác minh. [Hợp đồng FLEX_V1](../../006-agent-response-templates/explain.md#diễn-giải-linh-hoạt) dùng bí danh một lần.

```json
{
  "format": "FLEX_V1",
  "action": "VERIFY",
  "clauses": [
    {"ref": "E1", "kind": "OBSERVED", "meaning": "SUPPORT_INTRO", "required": true},
    {"ref": "U1", "kind": "CONFIRMED", "meaning": "SCREEN_REQUEST", "required": true}
  ]
}
```

Một cách viết hợp lệ, đổi thứ tự so với ví dụ chính. 006 đối chiếu ý nghĩa và nguồn, chặn mọi suy diễn rằng người dùng đã chia sẻ hoặc cấp quyền điều khiển.

```json
{
  "format": "FLEX_V1",
  "sentences": [
    {"text": "Bạn cho biết họ đã đề nghị chia sẻ màn hình.", "refs": ["U1"]},
    {"text": "Trong video, người nói tự nhận là bên hỗ trợ.", "refs": ["E1"]}
  ]
}
```

## Trạng thái tra cứu KB

| Trạng thái | Điều kiện | Bước tiếp theo |
|---|---|---|
| `NOT_RUN` | Chưa cần tra, còn chờ câu trả lời hoặc đã PAUSE. | Hiện mẫu và câu hợp lệ nếu có. 0 lượt. |
| `MATCH` | Bản ghim đọc được, có thẻ phù hợp, còn quyền và còn hiệu lực. | V2 kèm thẻ đúng phạm vi và nguồn. 0 lượt EXPLAIN. |
| `HINT` | Kho chỉ có gợi ý câu hợp lệ, hiện thiếu đúng căn cứ mà câu có thể giải quyết. | 004 xem xét nếu còn cửa hỏi. Trên phiên đã chốt không phát câu mới. 0 lượt. |
| `MISS` với `NO_CARD` | Đọc hết tập phù hợp của bản ghim thành công, không có thẻ thích hợp và không vướng thu hồi hoặc lỗi. | Tự đặt lượt khi thỏa đủ [điều kiện](../orchestrator.md#điều-kiện-tự-động). |
| `MISS` với `NEEDS_EVIDENCE` | Thiếu căn cứ để đưa ra hướng dẫn phù hợp. | Dùng V2 nêu giới hạn, hoặc hỏi nếu hợp lệ. 0 lượt. |
| `REVOKED`, `QUARANTINE`, `EXPIRED` | Căn cứ phát hành bị rút, cách ly hoặc hết hạn. | Ẩn nội dung phụ thuộc, giữ V2 còn quyền. 0 lượt. |
| `UNAVAILABLE`, `ERROR` | Kho tắt, sai bản/môi trường, thiếu quyền hiển thị, hoặc lỗi tải/kiểm kho. | V2 còn quyền, ghi mã lỗi. 0 lượt. |

Không coi ô `knowledge: null` là một trạng thái tra cứu. Nếu cả việc kiểm bản ghim và áp danh sách thu hồi chưa hoàn thành thì không có kết quả đủ tin cậy để mở EXPLAIN.

### Khi nhận thêm ngữ cảnh

1. Xác thực, kiểm khóa trùng và phiên bản. Lời nhập tự do chỉ đề xuất dữ kiện chờ xác nhận. Dùng mã đã xác nhận để tính lại 003 trên các việc liên quan rồi xét lại ưu tiên toàn hồ sơ. Chặn EXPLAIN nếu còn chờ trả lời, đề xuất, xung đột hoặc thiếu mệnh đề. Nếu thiếu thông tin ảnh hưởng hướng dẫn, ưu tiên 004. UNKNOWN và SKIP không tạo khẳng định.
2. Khi cần thẻ, so khóa gồm tổ chức, hồ sơ, action_ref, hành động, phiên bản luật và KB, tập tín hiệu liên quan đã chuẩn hóa, trạng thái thực hiện và hiệu lực nguồn. Dùng lại MATCH, HINT hoặc MISS còn đúng khi khóa trùng và kiểm quyền, thu hồi, thời hạn đều thành công. Khóa đổi thì tra lại đúng việc. Nếu có thay đổi thu hồi, kiểm lý do chặn trước khi kết luận MISS. Không dùng chung kết quả giữa hồ sơ.
3. Chỉ ANSWER, REPLACE hoặc EVIDENCE_UPDATE làm thay đổi căn cứ trong phiên chưa từng chốt mới xét đặt tự động. Ví dụ sửa Q15 từ Chưa rõ sang Có trước khi chốt được xét lần đầu nếu đủ cổng. Kiểm lại tất cả điều kiện kể cả khi dùng lại kết quả tra. Căn cứ của lời giải thích đổi thì bỏ kết quả cũ, kể cả phản hồi đến muộn. Thay đổi P1 riêng lẻ không làm đổi khóa tra hay căn cứ diễn giải.

## Ma trận chuyển trạng thái

| Sự kiện | Kiểm trước khi xử lý | Ghi và hiển thị |
|---|---|---|
| `START` | Hồ sơ hợp lệ, giao thức và bundle tương thích. | Tạo phiên một lần. Gắn trạng thái kỹ thuật, dựng hành động ban đầu. Cảnh báo sớm được phép hiện khi đang chờ. Mở đối thoại sau khi đã ghi kết quả kỹ thuật và phiên bản, kể cả khi mô phỏng sự kiện hiển thị đến muộn. Mở lại phiên có sẵn chỉ đọc theo quyền. |
| `READ` và replay lệnh | Quyền hiện thời và phiên ghim còn đọc được. | Dựng bản chiếu hiện hành, giữ biên nhận lệnh đã ghi. Không cấp câu hoặc giữ lượt mới. Có thể ghi dấu sử dụng khi trả phần giải thích lần đầu. |
| `ANSWER` hoặc `SKIP_QUESTION` | Cùng issue, phạm vi và phiên bản. Câu còn mở, chưa bị PAUSE đóng. | Lưu lựa chọn, cập nhật căn cứ. ANSWER hợp lệ xét AUTO_MISS sau bước hỏi. SKIP chỉ đóng câu hiện tại. Giữ số lần phát đã tính và chọn câu khác nếu luật cho phép. |
| `OPEN_CONTEXT` | Q07 hoặc Q11 được server liệt kê cho đúng việc. | Lưu lần phát tự mở cùng action_ref. Giữ ngân sách câu chủ động. Điểm và cảnh báo vẫn đọc được. |
| `STOP` hoặc rút diễn giải | Kiểm quyền và điều kiện của từng lệnh. | STOP đóng câu chủ động. Rút diễn giải khóa phần bổ sung. Cả hai ngăn giao mới và vô hiệu phần đang chờ, giữ V2 và ngân sách đã dùng. |
| `FINALIZE` | Lệnh theo phiên bản hiện hành. | Lưu chốt và đóng câu. AUTO_MISS chỉ giữ kết quả hoặc lượt chờ cùng căn cứ. Pilot xét lựa chọn lần đầu theo m17. |
| `REOPEN`, `REPLACE`, `RETRACT` | Chủ hồ sơ và phiên bản khớp. Sửa được chọn trên lần phát đã lưu. | Tính lại căn cứ theo phạm vi. Vô hiệu dẫn xuất phụ thuộc. Chỉ REPLACE trước lần chốt đầu có thể kích hoạt nếu chưa đặt. Phiên mở sửa giữ chế độ dừng hỏi chủ động, lịch sử, P1 và ngân sách. |
| `EVIDENCE_UPDATE` | Adapter fixture nhận cập nhật có nguồn và phiên bản mới hơn. | Chiếu lại chính sách và xét AUTO_MISS khi đủ điều kiện. Có PAUSE mới thì ưu tiên cảnh báo, đóng câu chủ động và loại phần bổ sung cũ không còn khớp. Không ghi thêm câu từ lượt đọc. |
| `TECHNICAL_READY` | Kết quả thuộc đúng request và phiên bản bundle. | Gắn phần kỹ thuật cho hiển thị. Giữ nguyên hướng dẫn nếu căn cứ quyết định không đổi. Không sinh câu hay EXPLAIN chỉ vì P1 về. |
| `REVOKE`, `EXPLAIN_RESULT` | Kiểm quyền, nguồn, thời hạn, revision và trạng thái trong giao dịch đọc/ghi thích hợp. | Thu hồi ẩn nội dung phụ thuộc. Kết quả muộn chỉ gắn nếu cả snapshot, trạng thái và quyền hiện tại đều đúng. Hết quyền xem trả lỗi, không trả mẫu của hồ sơ. |

## Điểm kiểm giao dịch

1. Máy chủ lấy khóa hồ sơ theo quyền và phiên bản trước khi thay đổi dữ kiện. Ghi một lần cho mỗi ý định tương đương. Kiểm trùng mã lựa chọn trước chuẩn hóa thứ tự. Không ghi dữ liệu thô nhạy cảm trong nhật ký hay biên nhận.
2. Ghi cập nhật, V2 và lượt RESERVED đủ điều kiện trong cùng giao dịch với khóa duy nhất theo tổ chức, hồ sơ gốc và EXPLAIN dùng chung mọi chế độ. Rollback thì không có lượt. Sau commit, trả V2 ngay và chỉ tiến trình thắng chuyển RESERVED → DISPATCHED được giao một lần. Khóa lệnh không bao trùm thời gian chờ bộ sinh. Trước khi giao và trước khi hiển thị, đọc lại quyền và trạng thái. Khi không biết có giao hay chưa, đóng lượt bằng V2 và giữ ngân sách đã dùng.
3. Kiểm thu hồi trên mỗi lần chiếu câu có nguồn. Trên tab đang mở có thẻ hoặc lời giải thích, giữ cơ chế kiểm lại theo định kỳ và khi quay về tab. Phản hồi V2 đủ dùng ở mọi trường hợp lỗi còn quyền.
4. Khi trả từ chối, dùng ngữ nghĩa xác thực và HTTP hiện có. Khi xung đột ghi, trả phiên bản hiện hành để đồng bộ. Khi bundle đã ghim không còn tương thích, mã lỗi chỉ mô tả điều kiện đọc, không chọn bản mới thay cho chủ hồ sơ.
5. Khi chốt trong lúc chờ, đối chiếu action_ref, bản ghim, căn cứ, revision hướng dẫn, quyền và trạng thái rút. Chỉ tăng phiên bản lệnh do chốt không làm mất kết quả. Nếu chốt thắng trước lệnh trả lời, lệnh cũ xung đột và không được giữ lượt. Mở sửa làm mất hiệu lực diễn giải.
6. Đến hạn sớm hơn giữa 2,5 giây từ giao và 3 giây từ giữ lượt, loại kết quả kể cả khi đúng bằng hạn. Timeout, sai mã, sai nguồn, mất phụ thuộc hoặc không chắc đã giao đều đóng lượt về FALLBACK nếu còn quyền. Không thử lại, không hiện nút gửi lại. Hủy dữ liệu thô của bộ sinh. Chỉ ghi mã vận hành vào log. Nội dung đã kiểm thuộc hồ sơ, bị vô hiệu khi phụ thuộc thay đổi và xóa theo vòng đời hồ sơ.

## Thứ tự khi nhiều điều kiện cùng sai

**Dự thảo trong 001** · Áp dụng cho AUTO_MISS, giữ giao thức phiên cũ. Đây là thứ tự kiểm trên trạng thái hiện hành của từng thao tác. Không chờ bộ kiểm bổ trợ để trả PAUSE. Các dòng sau chỉ xét khi còn được tiếp tục. Một điều kiện chặn phần bổ sung không hủy cập nhật nghiệp vụ hợp lệ đã ghi.

| Ưu tiên | Kiểm và giới hạn tác động | Ca đối chứng |
|---|---|---|
| 1. Quyền hồ sơ | Kiểm danh tính, tổ chức, chủ, hạn, xóa trước khi chiếu bất kỳ nội dung nào. Mất quyền thì từ chối cả V2 lẫn biên nhận, kể cả khi đã có kết quả đúng. Nếu không xác minh được do lỗi lưu trữ, giữ lỗi dịch vụ theo hợp đồng. Không suy ra hồ sơ đã bị xóa | OR-A09/19 |
| 2. Đường ghi hợp lệ | Lệnh cùng ý định đã nhận thì chiếu lại theo quyền hiện tại. Lệnh mới sai phiên bản trả xung đột. Kết quả nền chỉ được tiêu thụ ở lượt đang chờ tương ứng. Bỏ callback lặp hoặc đã đóng, không ghi đè trạng thái kết thúc | OR-A08/18/27 |
| 3. Hành động hiện tại | Thay đổi căn cứ hợp lệ đi qua 003 theo từng việc. Nếu PAUSE thì ưu tiên cảnh báo, đóng câu chủ động, bỏ phần bổ sung không còn khớp. Không chạy lại Rule vì callback. Không ghép PRESS khác việc vào D2 | OR-A01/03/19/21 |
| 4. Hiệu lực phần bổ sung | Kiểm lệnh dừng, rút, mở sửa, cờ, bản ghim, nguồn và hai revision liên quan. Mất nguồn chặn nội dung phụ thuộc kể cả khi đúng ngữ pháp. Chỉ chốt mà không đổi căn cứ vẫn có thể nhận kết quả. Đổi việc khác phải chứng minh quyết định chính và căn cứ liên quan vẫn tương đương | OR-A15/17–19/22/27 |
| 5. Lượt và hạn | Trước đặt kiểm đủ cổng và ngân sách. Trước giao chỉ một tiến trình được chuyển trạng thái. Khi nhận và ngay trước ghi chấp nhận, kiểm hạn trước khi sử dụng kết quả. Đến đúng hạn thì loại, kể cả khi chữ đúng. Không thử lại | OR-A13/20/27 |
| 6. Nghĩa và hiển thị | 006 kiểm toàn bộ cấu trúc và căn cứ của lời. 001 chỉ chiếu phần đã được chấp nhận và còn hiệu lực. Sai một vế thì giữ V2 còn quyền. Tải lại sau hạn vẫn đọc được lời đã chấp nhận đúng hạn nếu còn hiệu lực | OR-A20/24/25/28 |

**Cách phân xử** · Ở một bước, dùng nguyên nhân chặn đầu tiên đã chứng minh. Cùng hàng 4, xét dừng hoặc rút trước, rồi đến khả năng dùng tính năng và bản ghim, quyền nguồn, sau cùng là thay đổi căn cứ. Luôn ẩn nội dung mất quyền dù có lý do chặn khác. Nếu ở lúc nhận đã hết hạn và nội dung cũng có thể sai, ghi TIMEOUT, không phân tích thêm để đoán lý do khác. Nếu nhận trước hạn nhưng quá hạn khi kiểm xong, không chấp nhận. Rút quyền sau thành công thì che phần đã mất quyền trên lần đọc kế tiếp, giữ lịch sử được phép theo chính sách. Không sửa lý do của bước trước bằng trạng thái hiện tại.

**Quan sát** · Chỉ đọc kết quả đã phát sinh. Không tăng phiên bản, cấp lượt, kích hoạt tác vụ hoặc sửa trạng thái qua đường đọc operator. [Quy tắc bằng chứng](../implementation-review.md#or-t4--kiểm-quyết-định-và-bằng-chứng) tách lỗi nghiệp vụ khỏi mất quan sát.

## Ma trận nghiệm thu được đề xuất

| Ca | Kịch bản | Kỳ vọng | Yêu cầu |
|---|---|---|---|
| OR-A01 | Upload mẫu OTP, P1 còn chờ và KB lỗi. | PAUSE vẫn được trả trước phần bổ trợ. 0 câu chủ động, 0 lượt EXPLAIN. | OR-02/03/05 |
| OR-A02 | Job thành công đến muộn, job lỗi và ABSTAIN. | Vùng kỹ thuật ghi đúng trạng thái và nguồn. 0 lần chat ghi lại P1. | OR-02/08 |
| OR-A03 | PAY và PRESS khác việc. | Trả đúng từng phạm vi. Không cộng gộp để ra PAUSE sai. | OR-03 |
| OR-A04 | Mở, bỏ qua và thử gửi lại nhiều câu. | Một issue mở, tối đa ba lần phát. Lần đọc lại giữ nguyên lịch sử và bộ đếm. | OR-04/07 |
| OR-A05 | Q15 Có → K35, Q11 DONE → K39. Mở sửa và rút Q15. | K39 mất điều kiện khi rút, Q07 độc lập còn nếu hợp lệ. P1 giữ bản cũ. | OR-04/05/08 |
| OR-A06 | MATCH, HINT, MISS thiếu dữ kiện, MISS thật, lỗi kho, thu hồi, cách ly. | Đúng mã trạng thái và nhánh, chỉ MISS thật có thể vào cổng giải thích. HINT sau chốt không phát câu. | OR-05/06 |
| OR-A07 | Pilot m17 có Q10, VERIFY + MISS và chọn diễn giải khi chốt lần đầu. | V2 trả trước, tối đa một lần giao giả lập. Kết quả đúng căn cứ. | OR-06/07 |
| OR-A08 | Hai tab, replay sau sửa, thu hồi hay kết quả muộn. | Một lệnh thắng, lời cũ mất hiệu lực đúng quyền, không tăng ngân sách. | OR-01/07/08 |
| OR-A09 | Người khác, sai tổ chức, hết hạn hoặc đã xóa. | API từ chối, không kèm bất kỳ dữ liệu nào của hồ sơ. | OR-01/09 |
| OR-A10 | Tắt cờ, chuyển bản ghim tương thích và bundle không tương thích. | Không đổi phiên cũ sang bản mới. Mặc định dùng V2, có mã lỗi khi không có bản đọc phù hợp. | OR-07/09 |
| OR-A11 | So thời gian và số gọi với V2 trên cùng fixture. | Báo mẫu số và thời điểm đo. PAUSE không đợi kho/adapter, 0 kết nối ra ngoài, không vượt ngân sách. | OR-03/06/10 |
| OR-A12 | Hành vi HTTP cũ trên web và bearer, cùng dữ liệu mẫu. | Đường và semantics ENG03 vẫn dùng được. Trường DTO nội bộ không rò ra API ngoài phạm vi đã duyệt. | OR-01/07/09/10 |
| OR-A13 | SCREEN_MISS_V1, E1 hợp lệ. Q15 Có, chưa chốt. | Trước Q15 có 0 lượt tra và 0 lượt sinh. Sau trả lời, R08, một tra MISS/NO_CARD, V2 ngay và một lượt tự động. Đủ hai ý E1/U1 và đúng nguồn. Từ chối góp chủ đề vẫn có diễn giải, 0 phiếu góp chủ đề. | OR-03/04/05/06 |
| OR-A14 | Q15 Có chỉ có U1, hoặc E1 khác việc. Thử đếm APP lần hai. | Có thể VERIFY bằng U1. 0 lượt đặt. Hỏi nếu còn câu có ích. Nếu E1 đúng việc đến sau khi vẫn đang mở và đủ cổng thì tự đặt đúng một lượt. | OR-03/04/06 |
| OR-A15 | Q15 Không, Chưa rõ, bỏ qua, dừng, hết lượt hoặc chốt khi câu còn mở. | Không gán SCREEN_REQUEST từ các lựa chọn này. 0 lượt sinh. Không lặp Q15 hoặc phát quá ngân sách. Sửa Chưa rõ thành Có trước chốt với đủ E1 và thiếu K35 thì giao một lượt, sửa sau chốt thì 0 lượt. | OR-04/06 |
| OR-A16 | Q15 Có với K35, lặp cùng dữ kiện, sau đó Q11 DONE cùng việc. | Một tra đầu, 0 tra lại do lặp và một tra mới khi đổi trạng thái. K35 → K39. 0 lượt sinh. | OR-05/07 |
| OR-A17 | Cùng đầu vào A13 nhưng K35 bị thu hồi, hết hạn, cách ly, kho tắt hoặc thiếu quyền. | Từng biến thể có lý do chặn, 0 lượt đặt và 0 phiếu góp chủ đề. Không dùng kết quả đã lưu để vượt thu hồi. | OR-01/05/08 |
| OR-A18 | Hai tab đồng thời trả lời. Chốt trong lúc chờ, đảo thứ tự, phát lại hoặc tải lại. | Nếu ANSWER thắng, chốt hợp lệ cùng căn cứ giữ lượt. Nếu chốt thắng trước, 0 lượt. Không quá một lần giao cho hồ sơ. | OR-06/07 |
| OR-A19 | Đang chờ thì thêm PRESS cùng việc, báo đã chia sẻ, rút Q15, rút diễn giải hoặc mất quyền. | R04 PAUSE với PRESS, K39 khi đủ điều kiện, loại kết quả cũ theo từng biến thể. Mất quyền bị từ chối. 0 lần sinh lại nếu đã đặt lượt. | OR-01/03/08 |
| OR-A20 | Đảo E1/U1, thêm kết luận đã chia sẻ, trễ đúng hạn hoặc tiến trình chết sau đặt. | Loại toàn bộ phần bổ sung. Giữ V2 nếu còn quyền, không hoàn lượt. | OR-06/08/10 |
| OR-A21 | P1 đến trước nội dung, sau cảnh báo hoặc trong lúc EXPLAIN. | Cùng hướng dẫn với cùng dữ kiện. Đo riêng hai mốc. 0 lần tra, hỏi, sinh hoặc chấm lại chỉ vì P1. | OR-02/03/10 |
| OR-A22 | Q10 trong AUTO_MISS, đối chứng pilot không chọn giải thích, tắt cờ, MFI-01, SKIP và phiên cũ. | Chỉ ca AUTO_MISS đủ cổng tự đặt. Phiên cũ giữ hợp đồng trước. 0 lượt gọi mạng cho mọi ca. | OR-06/07/09/10 |
| OR-A23 | [24 ca theo nhóm](../scenarios.md), chạy ở tầng phù hợp. | Đối chiếu tín hiệu, Rule, mức, tra kho, số lượt, lý do từ chối. Tách ca kiểm 003 khỏi phiên qua API. | OR-03/04/05/06/11 |
| OR-A24 | Với C1–D4, mỗi ca hai lời đúng khác nhau và hai lỗi giữ nguyên refs. | Nhận đủ 16 bản đúng, loại 16 bản sai. Đo thêm tập chữ lạ. Một biến thể trên một hồ sơ thử. | OR-06/10/12 |
| OR-A25 | Chèn số liệu, lời khuyên, tên riêng, URL, câu mơ hồ, ref thừa, sai loại, văn bản quá hạn mức hoặc mảng rỗng. | Về V2, không ghi đầu ra thô. Thu hồi khi đang mở hồ sơ và thử đọc lại. | OR-01/08/12 |
| OR-A26 | [Bốn đối chứng cảnh báo](../risk-score.md#bốn-đối-chứng-bắt-buộc), đổi P1, thẻ, đầu ra LLM và đọc lại. Kiểm [RP01–36 và H01–12](../risk-score.md#ca-đối-chiếu-cho-or-a26), trùng khóa, dữ kiện đến muộn, phiên cũ và tắt Shadow. | 0 đổi mức khi cùng dữ kiện. 0 phát khẩn lặp. Rút PRESS đúng phạm vi làm đổi hướng dẫn. Đúng 100% đáp án và chuyển trạng thái hợp lệ theo tầng. P95 Shadow ≤ 50 ms. 0 ảnh hưởng điều phối, 0 lộ điểm qua HTTP hay prompt. | OR-02/03/11 |
| OR-A27 | Hai tiến trình tranh quyền giao. Đổi định dạng cũ và mới, mất từ điển kiểm hoặc nguồn trước trả lời. | Tối đa một giao. Từ chối định dạng lạ. Chỉ chiếu nội dung đã kiểm còn quyền. | OR-07/08/09/12 |
| OR-A28 | So cùng ca giữa V2, pilot mã câu và FLEX_V1. | Tách số liệu local khỏi đánh giá người dùng. Báo đủ mẫu số, tỷ lệ đúng, fallback, thời gian và lượt dùng. | OR-10/12 |

Ma trận OR-A01–OR-A28 sẽ chạy sau khi chốt [chi tiết triển khai](../implementation-review.md). Kết quả EX-01–EX-14 hiện có thuộc pilot giả lập và tiếp tục dùng làm kiểm hồi quy.
