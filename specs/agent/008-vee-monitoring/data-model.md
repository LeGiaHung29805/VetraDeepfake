# Dữ liệu và mẫu số · Agent 008

[Đặc tả](spec.md) · [Hợp đồng](contracts/monitoring.md) · [M01](quickstart.md). Nguồn mới là `vee_monitoring_steps` tại m19. [Bằng chứng](../../../reports/vee-monitoring.md).

## 1. Phạm vi truy vấn

Dùng đúng [lứa 008](../../backend/008-system-monitoring/integration.md). Xác minh STAFF, MFA, operator, tổ chức và hạn trước khi lấy khóa nối. Mọi bảng đọc trong cùng ảnh chụp REPEATABLE READ. Lấy hồ sơ còn quyền với `created_at ∈ [from,before)` UTC, mặc định 24 giờ, tối đa 31 ngày, lọc `synthetic`, thiết bị, gói và số worker trước giới hạn. Đếm sự kiện suốt vòng đời còn lưu của lứa tới lúc đọc, kể cả chốt sau `before`. Không lọc lại bằng thời điểm mở phiên Vee. Từ chối trước cấp mã ở nhóm riêng của 008.

Lấy tối đa 5.000 hồ sơ. Giới hạn mỗi nguồn chi tiết 50.000 hàng sau lọc, lấy dư một để phát hiện vượt. Tổng hợp từng nguồn theo khóa trước khi ghép, không nối phẳng phiên × câu × thẻ × điểm. Giới hạn tổng quan độc lập với 20 liên kết và 200 dòng trace. Không tính tổng từ danh sách liên kết. Khi nguồn bị cắt hoặc đọc lỗi, chỉ số cần nguồn đó là null, không ước lượng từ phần đầu.

## 2. Nguồn chuẩn và các khóa nội bộ

| Đối tượng | Căn cứ | Quy tắc |
|---|---|---|
| Case | `analysis_requests`, `ku_pins`, `monitoring_events` | Từ `trace_id` trong tổ chức tới đúng `request_id`. Chỉ trả `case_ref` giả danh và mã trace. Pin mô hình của 008 khác bản KB Vee |
| Session | `vee_session_versions` m15, khóa hồ sơ + version | v0 xác nhận phiên. Mỗi lệnh hợp lệ thêm một phiên bản. Lấy trạng thái mới nhất theo version, không theo thời gian phản hồi. `finalized` ưu tiên trước `stopped`. Xác định luồng cũ bằng `verification_sessions` theo [protocol](../../../backend/app/vee/protocol.py). Hai luồng cùng tồn tại là lỗi dữ liệu |
| Issue | Hồ sơ + số `issue` | Lần phát thực sự đã lưu, gồm issue 0. Tách active và tự mở. Đóng, sửa, rút hoặc thay đổi quyền không xóa lịch sử phát. Không công bố lựa chọn |
| Decision | Một lần quyết định + thứ tự việc nội bộ | Ghi lúc chạy 003 trên đúng ngữ cảnh. Giữ hành động, mã luật, mẫu, việc đứng đầu. Tên việc hiển thị là số thứ tự ổn định trong hồ sơ. Không ghép các việc thành một bộ dữ kiện |
| Lookup | Lần đọc thực tế + mục đích + việc | Phân biệt `GUIDANCE`, `PAUSE_EXTRA`, `QUESTION_GATE` và `EXPLAIN_GATE`. Một lần tra trả hai thẻ vẫn là một lần khớp. Không coi các ứng viên thử cho câu hỏi là thẻ đã trả |
| Shadow | m18, khóa `(request_id,evidence_revision,policy,action_ref,operation)` | `evidence_revision` dùng `risk_revision` đã lưu. Có thể nhỏ hơn version. Khóa đầy đủ chỉ dùng nội bộ. Đếm trạng thái đã lưu theo lịch sử, không đánh giá lại hiệu lực điểm |
| Explain | m17, một dòng mỗi hồ sơ, gắn version chốt | Đọc trạng thái, reason, các mốc reserved, dispatched, completed, used. Dòng bị cập nhật có thể mất lịch sử trước thu hồi. Chỉ hiện mốc đủ bằng chứng |
| Step | Nguồn quan sát mới theo hồ sơ, liên kết nội bộ tới lệnh/lần đọc/tác vụ | Chỉ bổ sung lý do và mốc thiếu. Sự kiện phản chiếu m15/m17/m18 không được cộng lần hai. Thiếu quan sát không làm mất bản nghiệp vụ |

### Ràng buộc cho nguồn quan sát

| Trường | Ràng buộc |
|---|---|
| Step.id | UUID bất biến cho một lần quan sát. Khóa chống lặp nội bộ gồm hồ sơ, nguồn, mã lần xử lý, bước, số thứ tự việc và thứ tự con. Giao lại cùng khóa giữ một bản, khác nội dung báo xung đột và cô lập khỏi nghiệp vụ |
| Step.at | Thời điểm quan sát UTC có múi giờ, bắt buộc. Thứ tự hiển thị theo at, thứ tự con trong cùng lần, id. Dùng liên kết cha khi biết, không suy nguyên nhân theo đồng hồ |
| Step.version, Step.revision | Số nguyên từ 0 hoặc null khi không áp dụng. Revision đã biết không vượt version của lần xử lý gốc. Gắn Shadow muộn về đúng revision |
| Step.stage, Step.status, Step.reason | Mã trong [hợp đồng](contracts/monitoring.md). Mỗi kết quả bỏ qua, hoãn, lỗi hoặc dự phòng có lý do. Mã ngoài danh sách phải lược, báo thiếu |
| Step.duration_ms | Số nguyên không âm hoặc null. Chỉ dùng đồng hồ đơn điệu quanh đúng bước, không suy từ khoảng giữa sự kiện |
| Step.context | Chỉ các mã được phép theo từng bước. Không nhận JSON tự do, không sao chép toàn bộ state. Mỗi bản thuộc một hồ sơ, hết hạn cùng hồ sơ hoặc sớm hơn |

Ghi sự kiện gắn lệnh theo kết quả commit. Với replay, lấy phiên hiện hành nhưng không phát lại bước nghiệp vụ. Một lần đọc bổ sung thực sự mới có thể tạo quan sát I/O riêng, kể cả khi cùng version. Gộp theo hồ sơ khi báo độ phủ. Không biến polling thành số câu, thẻ duy nhất hoặc số chốt. Nhánh dự phòng sau lỗi là một lần xử lý với mã lỗi gốc.

## 3. Từ điển chỉ số

Ký hiệu C là lứa hồ sơ. V là tập có v0 trong C. Dùng khóa riêng của từng dòng trên. Các tỷ lệ trả tử số, mẫu số và tỷ số trong [0,1]. Mẫu số 0 thì tỷ số null với `EMPTY_DENOMINATOR`. Khi nguồn đầy đủ và tập rỗng, số đếm là 0.

| Nhóm trên overview | Cách tính |
|---|---|
| `sessions` | Số hồ sơ V. Độ phủ mở phiên = V/C. `active`, `stopped`, `finalized_now` theo bản cuối, tổng bằng V. Mở lại theo mã hiện tại là STOPPED |
| `finalizations` | Số chuyển false → true ở hai version liên tiếp. `finalized_cases` đếm hồ sơ có ít nhất một chuyển. `never_finalized` = V trừ số từng chốt. `reopens` đếm true → false. Có lỗ version thì thiếu phép đếm chuyển liên quan |
| `questions` | `issued` là số issue chủ động đã phát. `answered` là số issue đó nhận câu trả lời hợp lệ đầu tiên khác SKIP, kể cả UNKNOWN. `skipped` đếm SKIP riêng. Tỷ lệ trả lời = answered/issued. Lượt `context_issued` và `context_answered` tự mở tách riêng. `edited`, `retracted` đếm lệnh đã nhận. Không lấy độ dài answers hiện tại làm lịch sử |
| `decisions` | Đếm theo mã luật và hành động từng việc trong lần quyết định mới. Đếm hành động chung theo một việc thắng mỗi lần. `pause_pending` đếm hồ sơ có PAUSE lúc P1 chờ. `stop_reasons` theo lý do cuối cùng kết thúc chuỗi hỏi chủ động của mỗi phiên, không thay PAUSE bằng chốt đến sau |
| `knowledge` | Số lần theo mục đích, kết quả và lý do. `matches` đếm MATCH có thẻ trả ở GUIDANCE hoặc PAUSE_EXTRA. `matched_cases` là hồ sơ riêng tương ứng. Tỷ lệ khớp = matches/(MATCH + HINT + MISS.NO_CARD) cùng hai mục đích. Báo riêng hoãn, thiếu căn cứ, thu hồi, không khả dụng và lỗi ngoài mẫu số. Đếm thẻ theo mã phân biệt trong từng lần trả |
| `shadow` | `pinned_cases` theo pin. `saved_cases` theo hồ sơ có dòng m18, `revisions` theo (hồ sơ, revision, policy), `records` theo khóa đầy đủ, phân nhóm EXACT, RANGE, NA, BASE_ONLY, CONFLICT. `scored_records` = EXACT + RANGE. Độ phủ lưu = saved_cases/pinned_cases cùng policy. Không suy thất bại từ hiệu số |
| `explain` | `eligible` đếm hồ sơ có quan sát đủ điều kiện. `reserved` đếm dòng m17, `dispatched` có dispatched_at, `accepted_now` và `fallback_now` theo trạng thái hiện tại, `returned` theo used_at. Báo số đang chờ RESERVED và DISPATCHED riêng. `provider_calls` chỉ từ nguồn gọi thực hoặc bảo đảm giả lập cô lập. Chi phí/token chưa đo là null. 1 đặt, 1 giao giả lập vẫn có thể 0 gọi thật |
| `latency` | Theo từng bước đã chạy thành công, đơn vị ms. Tách PAUSE đầu và đọc bổ sung, môi trường và loại kết nối khi có. Hạng ceil(p × n) cho P50/P95, kèm n, missing và lý do. Bỏ qua không vào mẫu. 100, 200, 600, thiếu → 200, 600, n=3, missing=1. Không cộng phân vị |

### Đối chiếu AgentOps

Tỷ lệ đặt trên assessment theo ENG03_10 dùng số assessment riêng có đặt chỗ chia số assessment riêng có P1 đã lưu trong lứa, tử số cũng chỉ lấy trong tập đó. Báo thêm nhóm đủ điều kiện có quan sát theo cùng định nghĩa. Tách hồ sơ chưa có assessment khỏi mẫu số này, kể cả khi đã chốt. Không gọi tỷ lệ này là tỷ lệ gọi nhà cung cấp. Lượt chốt ở đây chỉ chứng minh lệnh chốt được lưu.

## 4. Độ tin cậy

Mỗi nhóm báo `observed_cases` trên `expected_cases`, nguồn và độ đầy đủ. Với chỉ số theo bước cần mốc bắt đầu thu, dấu hoàn tất lô và kiểm chuỗi quan sát theo phiên bản hoặc lần xử lý. Nếu thiếu, không khẳng định 0 lần diễn ra. Đếm I/O chỉ cho lượt đã quan sát, ghi rõ phạm vi này vì mất toàn bộ một GET có thể không phát hiện được. Đối với dữ liệu trước khi có đo chỉ chiếu mốc và số đếm chứng minh được. Không chạy lại thao tác để lấp lỗ.

Cấu hình tiến trình tại thời điểm đọc khác chế độ ghi lúc xử lý. Tách `configured` hiện tại theo tiến trình, `pinned` theo phiên và `effective` tại bước quan sát. Không lấy cờ hiện tại điền lịch sử. Một phiên ghim risk nhưng bị tắt lúc giao có thể chưa có dòng m18. Chỉ ghi “đã tắt”, “quá cũ”, “lỗi ghi” khi có mã tương ứng. Không suy PENDING hoặc TIMEOUT từ việc thiếu bản ghi.

## Bổ sung theo T018–T023

Một hồ sơ có thể xuất hiện ở nhiều chế độ nếu chế độ thay đổi. Đếm riêng từng hồ sơ trong mỗi chế độ, dùng UNKNOWN khi thiếu bằng chứng. Độ phủ nguồn đo khả năng quan sát, độc lập với tỷ lệ thành công. Khi truy vấn được m17 mà không có đặt chỗ thì vẫn quan sát được hồ sơ đó. PAUSE đầu lấy phiên bản chuyển trạng thái sớm nhất có hành động thắng PAUSE của mỗi hồ sơ, không tính GET hoặc replay. Không suy số đo từ bước luật.
