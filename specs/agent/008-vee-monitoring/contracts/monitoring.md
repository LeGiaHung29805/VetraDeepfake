# Hợp đồng · ops-v3 trên Backend 008

**Đã triển khai trên localhost.** [Mô hình](../data-model.md) · [Phiếu M01](../quickstart.md) · [Hợp đồng đang chạy](../../../backend/008-system-monitoring/contracts/monitoring.openapi.json).

## 1. Tương thích và quyền

Giữ GET `/api/v1/admin/monitoring/overview` và GET `/api/v1/admin/monitoring/traces/{trace_id}` cùng lớp `/web`. Chọn `Accept: application/vnd.vetra.ops-v3+json`, `schema_version=ops-v3`, Content-Type tương ứng, `Vary: Accept`, `Cache-Control: no-store`. Giữ nguyên JSON v4.4 mặc định, wildcard và ops-v2. Chỉ trả v3 khi yêu cầu đích danh với chất lượng dương cao nhất, ưu tiên v3 nếu hòa với lựa chọn đích danh khác. Không có lựa chọn hợp lệ trả 406. Cập nhật OpenAPI và kiểm hợp đồng trước khi phát hành.

Bearer STAFF hoặc cookie STAFF HttpOnly cùng nguồn qua web, không trộn hai loại. Kiểm MFA, vai trò operator hiện hành, tổ chức do máy chủ quyết định. 401 khi hết phiên, 403 khi sai quyền, 404 cho trace ngoài tổ chức, xóa hoặc hết hạn, 422 cho tham số sai, 503 khi mất DB chung. Không nhận org_id, không mở rộng quyền case_reviewer. Kiểm lại quyền trước truy vấn và hạn trước khi trả. Từ chối trước tiếp nhận vẫn là trace 008 với `case_ref=null`, `vee=null`.

## 2. Dữ liệu trả về

- Overview v3 giữ các trường tổng quan v2, trừ mã phiên bản. `counts` giữ nghĩa cũ. Thêm `vee` gồm `availability`, `missing_sources`, `missing_fields`, `coverage` theo nhóm, `runtime` và các nhóm chỉ số trong [từ điển](../data-model.md). Lý do thiếu dùng đường dẫn trường. `generated_at` là lúc lập báo cáo, `as_of` của 008 vẫn là mốc heartbeat. Thêm `vee.observed_through` là mốc quan sát Vee mới nhất hoặc null.
- `vee.runtime` tách cấu hình hiện tại của tiến trình cho V2, kho, Shadow và EXPLAIN với phân bố chế độ ghi nhận trong lứa. Cấu hình gồm bật/tắt/không xác định, thời điểm đọc, phạm vi PROCESS_LOCAL. Hiệu lực từng bước gồm V2, TEST_R8 hoặc bản ghim được phép, SHADOW, SIMULATION, DISABLED hoặc UNKNOWN theo tính năng. Không lộ cấu hình bí mật.
- `case_traces` giữ liên kết đã lọc của 008, thêm `protocol` và `vee_state` trong v3. Cho lọc liên kết theo `protocol=V2|LEGACY|NONE` và `vee_state=ACTIVE|STOPPED|FINALIZED` trước giới hạn 20, chỉ tác động danh sách, không thay tổng. Tổ hợp mâu thuẫn trả 422. Nêu rõ số liên kết bị giới hạn, đề nghị thu hẹp lứa. Hai tham số mới chỉ nhận trên overview v3.
- Trace v3 giữ thông tin đầu, pin và biểu diễn sự kiện cũ. `events` là hợp phân biệt bởi `stage`, thêm các dòng `stage=VEE`. Một danh sách, một giới hạn 200 dòng đầu theo thời gian, lấy dư một để báo `truncated`. Tóm tắt `vee` đọc độc lập từ nguồn đủ, không suy từ phần hiển thị. Nêu version hiện tại, trạng thái, số chốt, số câu, P1 attachment, hành động gần nhất có đo, các pin an toàn, tình trạng ghi Shadow và EXPLAIN. Gắn version và thời điểm cho “gần nhất”, che trường đã mất quyền hoặc lỗi thời.
- `availability` gồm AVAILABLE, PARTIAL, NO_DATA, UNAVAILABLE. Không có phiên khi nguồn tốt là NO_DATA. `partial=true` nếu v2 hoặc Vee thiếu dữ liệu bắt buộc. Lý do gồm LEGACY_UNOBSERVED, SOURCE_UNAVAILABLE, SOURCE_LIMIT, NOT_MEASURED, EMPTY_DENOMINATOR, REDACTED, INCONSISTENT. Không có phép đo không có nghĩa lỗi nghiệp vụ. Khi không có phiên Vee trên một trace, giữ `vee=null` và phân biệt bằng `protocol` hoặc missing_sources.
- Không để trường mới lọt vào JSON cũ. Các đối tượng đóng theo phiên bản, nhóm mã và số lượng hữu hạn. Thời gian RFC 3339 UTC, số đếm nguyên không âm hoặc null, trường tùy chọn không có bằng chứng để null với lý do tương ứng.

### Ví dụ một dòng đề xuất, thời điểm và UUID minh họa

```json
{
  "event_id": "00000000-0000-4000-8000-000000000006",
  "stage": "VEE",
  "kind": "KNOWLEDGE",
  "observed_at": "2026-12-23T17:00:06Z",
  "duration_ms": null,
  "duration_reason": "NOT_MEASURED",
  "source": "OBSERVATION",
  "version": 1,
  "revision": 1,
  "work_index": 1,
  "status": "DEFERRED",
  "reason": "PAUSE_FIRST",
  "context": {"purpose": "GUIDANCE", "lookup": "NOT_RUN"}
}
```

## 3. Từ điển bước

Mỗi dòng Vee có các trường như ví dụ. `source` là SESSION, OBSERVATION, SHADOW hoặc EXPLAIN. `status` là OK, SKIPPED, DEFERRED, PENDING, FALLBACK, ERROR hoặc UNKNOWN. `reason` là mã có nghĩa trong nhánh tương ứng. Với mốc đơn giản thành công có thể dùng RECORDED. Không truyền câu chữ tùy ý. UI ánh xạ mã sang tiếng Việt. `context` chỉ nhận trường của loại tương ứng sau kiểm tra danh sách cho phép.

| kind | Thông tin và lý do có thể công bố |
|---|---|
| SESSION | STARTED, RESUMED, STOPPED, FINALIZED, REOPENED. Bản ghim theo loại, trạng thái và số lần chốt. REPLAY hoặc STALE_VERSION nếu có đo riêng, không tạo lần chốt |
| TECHNICAL | PENDING, ATTACHED, UNAVAILABLE kèm mã lý do đã lược. COMPLETE của worker và lần Vee thấy P1 là hai mốc riêng |
| RULE | R01–R14, action PAUSE, VERIFY, INSUFFICIENT hoặc NO_MATCH, thứ hạng, cờ winner và mã mẫu. Ưu tiên hành động theo 003 rồi rank và thứ tự định danh nội bộ. Không để lộ dữ kiện kích hoạt |
| QUESTION | ISSUED, ANSWERED, SKIPPED_BY_USER, REPLACED, RETRACTED, CLOSED hoặc SILENT. Mã câu, issue, loại chủ động/tự mở, số đã dùng. Lý do USEFUL_GAP, USER_OPENED, PAUSE, USER_STOP, LIMIT_REACHED, ALREADY_KNOWN, CONFLICT, CARD_GATE_CLOSED, FINALIZED, NO_ELIGIBLE_QUESTION theo nhánh quan sát |
| KNOWLEDGE | Mục đích, trạng thái trong bảng dưới, mã bản ghim, số thẻ trả và mã thẻ còn quyền. Lý do PRIMARY_ELIGIBLE, SPECIFIC_OVER_GENERIC hoặc ALLOWED_PAIR chỉ khi bộ chọn xác nhận. Không trả nội dung, URL hoặc mã nguồn bị rút |
| SHADOW | Policy, revision, số thứ tự việc và thao tác đã lược. SAVED kèm trạng thái kết quả, DISABLED, NOT_PINNED, STALE, ACCESS_OR_VERSION, INVALID_OR_UNAVAILABLE, FAILED khi có bằng chứng. Không trả snapshot hay giá trị |
| EXPLAIN | GATE, RESERVED, DISPATCHED, ACCEPTED, RETURNED hoặc FALLBACK. Lý do và chế độ theo mục 5. Phân biệt ACCEPTED ở đây với tiếp nhận upload |

Khi có nhiều nhánh chặn, ghi nhánh thực sự kết thúc xử lý. Với phiên cũ chỉ ghi những gì có nguồn, UNKNOWN kèm LEGACY_UNOBSERVED nếu thiếu. Không tự suy rằng đã chạy qua từng điều kiện. Các lý do mới phục vụ quan sát, không bổ sung quyết định vào Orchestrator.

## 4. Kho ghim

| lookup và reason | Ý nghĩa cho operator |
|---|---|
| NOT_RUN / PAUSE_FIRST | Hoãn để cảnh báo, `status=DEFERRED`. Lần đọc bổ sung có định danh riêng |
| NOT_RUN / NOT_NEEDED | Bỏ qua có chủ ý, chưa có lần đọc |
| MATCH / PRIMARY_ELIGIBLE, SPECIFIC_OVER_GENERIC, ALLOWED_PAIR | Có thẻ đúng phạm vi và còn quyền. Trả mã chính trước, tách số thẻ khỏi số lần |
| HINT / QUESTION_ONLY | Chỉ gợi ý câu nếu có nguồn xác nhận, không tính MATCH |
| MISS / NEEDS_EVIDENCE | Đã xác nhận thiếu dữ kiện để hướng dẫn |
| MISS / NO_CARD | Đủ căn cứ, đọc hết bản ghim hợp lệ, không có thẻ phù hợp và không vướng chặn |
| REVOKED, QUARANTINE, EXPIRED / CARD_BLOCKED, SOURCE_BLOCKED, RELEASE_BLOCKED | Chặn theo đối tượng, gỡ mã thẻ và chi tiết phụ thuộc |
| UNAVAILABLE / DISABLED, PIN_MISSING, PIN_MISMATCH, RIGHTS_DENIED | Không thể dùng kho |
| ERROR / READ_FAILED, VALIDATION_FAILED | Có lỗi đọc hoặc kiểm tra, giữ lời dẫn cục bộ |
| UNKNOWN / LEGACY_UNOBSERVED, SOURCE_UNAVAILABLE | Không đủ chứng cứ phân loại |

Nếu còn thẻ thay thế hợp lệ, ghi MATCH cho thẻ đã trả và cờ loại ứng viên bị chặn. Lượt kiểm quyền sau thu hồi không được biến lịch sử thành MISS. Khi không xác minh được quyền hiện tại, ẩn mã thẻ và giữ trạng thái đã lược. Không gọi kho để phục dựng. Chỉ phân biệt nhánh ở nơi đã có bằng chứng.

## 5. EXPLAIN

- Cổng hiện hành chỉ cho profile EXPLAIN_PAY_V1 của mẫu thanh toán đủ điều kiện tại chốt đầu theo [m17](../../../../backend/app/vee/explain.py). Quan sát riêng không ghim pilot, cờ tắt, không yêu cầu, PAUSE, chưa đủ căn cứ, đang mở câu, dừng, kết quả kho khác MISS hợp lệ, đã chốt hoặc đã đặt. Khi không chạy cổng, ghi SKIPPED nếu có lý do, không suy từ việc bảng trống.
- Tách `AVAILABLE` của phiên khỏi `RESERVED`. RESERVED → DISPATCHED → ACCEPTED hoặc FALLBACK. Có thể FALLBACK trước giao hoặc sau ACCEPTED khi rút. `used_at` chỉ chứng minh máy chủ chuẩn bị trả, không chứng minh đã đọc. Trạng thái hiện tại và lịch sử ghi riêng.
- Cho phép TIMEOUT, INVALID_GROUNDING, SCHEMA_INVALID, ADAPTER_ERROR, SOURCE_REVOKED, STALE_REVISION, DISABLED. Giữ nguyên mã đã lưu. Quá hạn nhưng chưa có xác nhận chuyển trạng thái thì nêu “quá hạn, chưa có kết quả”, không tự chuyển. Không chạy `explain.project`, `claim`, `finish`, `risk_shadow.current_report`, dịch vụ phiên hay bộ chọn KB từ monitoring.
- Định danh người dùng, request_id, khóa lệnh, câu trả lời, prompt, variants, OTP, tên tệp, transcript, đường dẫn, hash nội dung, action_ref gốc, token, exception, số điểm và cận điểm đều bị loại khỏi phản hồi, log và bộ nhớ lưu dài hạn phía client. Không dùng mã hồ sơ, trace, issue hay định danh bất kỳ người nào làm nhãn metric.

## Bổ sung ops-v3 sau duyệt

Trace trả vee.digest từ toàn bộ mốc đã lược trước giới hạn 200, giữ decision_at và decision_version của quyết định gần nhất đã quan sát. Tóm tắt chỉ dùng mã an toàn, ẩn mã thẻ khi quyền không chắc chắn. Overview trả group_coverage theo nhóm, modes theo hồ sơ và chế độ từng ghi nhận, tách runtime hiện tại. explain.cost và explain.tokens là null kèm NOT_MEASURED. latency.pause_first đo đến lúc chuyển thân phản hồi PAUSE đầu cho lớp HTTP, không tính thời gian người dùng nhận hoặc đọc. Các phiên chưa đo giữ trạng thái thiếu.

| Trường | Cách đọc |
|---|---|
| `vee.digest` | Luật đầu và gần nhất, P1 lúc PAUSE đầu, các câu chủ động, lý do dừng, lượt hoãn, kết quả tra hướng dẫn, mã thẻ còn quyền, Shadow theo revision đầu và cuối, lý do EXPLAIN, dấu gửi lại. Tối đa 3 câu và 2 mã thẻ. Không suy từ 200 dòng hiển thị |
| `vee.modes` | Mỗi nhóm v2, knowledge, shadow, explain đếm theo hồ sơ riêng. NOT_PILOT khi EXPLAIN nằm ngoài phiên thử nghiệm, UNKNOWN khi không có bằng chứng, null khi mất nguồn bắt buộc |
| `vee.group_coverage` | Nguồn, số hồ sơ quan sát được, số hồ sơ kỳ vọng, tính đầy đủ và lý do thiếu. Mẫu số là các hồ sơ có phiên V2. Tách độ phủ nguồn khỏi số mẫu đo thời lượng |
| `SESSION / PAUSE_SENT` | Đo bằng đồng hồ đơn điệu từ lúc vào lớp bảo vệ HTTP tới lúc gửi thân phản hồi. Chỉ ghi khi phiên có thay đổi và hành động thắng là PAUSE. Tổng quan lấy phiên bản sớm nhất trên từng hồ sơ |
| `SHADOW / RECORDED`, `EXPLAIN / RECORDED` | Thời gian chấm một lô hoặc tạo và kiểm đầu ra giả lập thành công. Không tăng số bản m18 hay số lượt m17 |
| `latency` | rule, question, QUESTION_GATE, EXPLAIN_GATE, GUIDANCE, PAUSE_EXTRA, pause_first, SHADOW và EXPLAIN khi có mẫu. Một số phép đo lồng nhau. Không cộng phân vị |

## RG04 · Tra cứu Vee trong hồ sơ mẫu

[Điều kiện RG01–RG05](../../001-agent-orchestration/context-v2/contracts/rag-gemini.md) áp dụng cho lượt tra cứu chỉ đọc của chủ hồ sơ. Operator đọc cùng cửa sổ và phân quyền của 008 với `application/vnd.vetra.ops-v3+json`. Đọc tổng quan hoặc trace không khởi tạo chỉ mục, gửi câu hỏi hay ghi thêm lượt. Giữ hợp đồng v2 cũ.

| Pha của `KNOWLEDGE` với `purpose=RAG` | Cách đọc |
|---|---|
| `GATE` | Kiểm chủ, hành động, dữ kiện, bản phát hành, câu trong danh sách và chống trùng. Chặn trước khi phát được tính riêng. Yêu cầu không xác thực không có quyền tạo sự kiện trên hồ sơ. |
| `EMBED` và `SELECT` | `RESERVED` là lần giữ chỗ trong sổ. `DISPATCHED` xuất hiện sau khi gửi. `RECORDED` ghi kết quả. Khi lỗi, xem mã cụ thể. Đến muộn thì ghi chi phí nếu có và bỏ kết quả. |
| `DENSE` | Thời gian xếp hạng và số thẻ sau lọc quyền, giai đoạn và chủ đề. |
| `EVIDENCE` | Kiểm từng mã nguồn, độ phủ các ý và khớp nguyên văn. Tách yêu cầu sửa dữ liệu, thiếu ý, không đủ căn cứ, lỗi định dạng và lỗi dịch vụ. |
| `RESPONSE` | Một quyết định trả trích dẫn, từ chối hoặc dự phòng. Thời lượng từ lúc vào hàm tra cứu đến quyết định cuối, chưa gồm vận chuyển HTTP và ghi nền. |

`context.rag` chứa mã lượt ngẫu nhiên, chế độ `GEMINI` hoặc `TEST`, giai đoạn, pha và các số đếm có giới hạn. Gắn bước với hồ sơ, phiên bản và bản sửa dữ kiện hiện hành. Không ghi đơn vị văn bản, mã câu, trích dẫn, lịch sử, khóa, nội dung yêu cầu, số điểm hay vector. Mất phép đo không cản PAUSE, lưu dữ kiện hoặc chốt.

- `vee.runtime.rag_configured` và `vee.runtime.rag` cho biết cấu hình và hiệu lực khi đọc. Số liệu `vee.rag` thuộc các hồ sơ đã lọc. Trường bằng null nếu nguồn đo không đọc được. Hiển thị thiếu dữ liệu riêng với giá trị 0.
- Khử trùng theo hồ sơ, lượt và pha khi đếm gửi hoặc biên nhận. `attempts = grounded + abstained + fallback`. `blocked` không thuộc mẫu số này. `provider_calls = embed_calls + select_calls` chỉ đếm lượt Gemini đã gửi. `test_calls` tách riêng. Không cộng lượt tra cứu vào thẻ chính, EXPLAIN hoặc Shadow.
- Token và phí ước tính lấy từ các biên nhận khớp lượt gửi. `tenths_micro_usd` chia 10.000.000 để ra USD. Báo riêng `unmetered`, không coi lượt thiếu biên nhận là miễn phí. Lập chỉ mục một lần cho cả lô, đối chiếu ở báo cáo lô. P50 và P95 lấy theo thứ hạng làm tròn lên cho từng pha, kèm số mẫu. Khi đo mục tiêu ba giây, dùng đồng hồ đơn điệu phía khách đến byte cuối của phản hồi tra cứu. Đo riêng thời gian upload đến chốt.
- Trong `vee.rag`, `reasons` đếm kết quả cuối. `abstention_reasons` ghép đúng lượt từ chối với nguyên nhân ở bước kiểm căn cứ. Thiếu bước này ghi `NOT_MEASURED`. `blocked_reasons` chỉ đếm lượt bị chặn ở bước kiểm điều kiện. Đặt chỗ chưa phải mẫu thời gian. Đã gửi nhưng thiếu thời lượng kết thúc thì tính một mẫu thiếu cho tới khi nhận số đo. Nhận trùng không tăng mẫu hay phí.
