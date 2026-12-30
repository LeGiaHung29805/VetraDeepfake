# OR-T1–OR-T4 · Giám sát trong Orchestrator Vee V2

[Phiếu quyết định D01–D07](../review-vee-v2.md) · [Yêu cầu OR-01–12](orchestrator.md) · [Dữ liệu](data-model.md) · [API hiện hành](contracts/session-api.md) · [Ma trận sự kiện](contracts/orchestrator-local.md#ma-trận-chuyển-trạng-thái)

**Đã chốt ngày 27/12/2026** · Giữ một Vee. Giám sát nghiệp vụ là trách nhiệm của Orchestrator 001. Không tách Supervisor thành agent, module điều phối, dịch vụ hay LLM thứ hai. Không mở Agent 009 hoặc nhóm task SUP.

**Đã duyệt ngày 27/12/2026** · Cách kiểm và xử lý lỗi của bốn bước dưới đây, gồm [D08–D10 về RAG, LLM và CI](../review-rag-llm-ci.md). Phạm vi localhost đã duyệt. Giữ đường API, bổ sung m20 và giao diện chờ. Chỉ máy chủ tạo dữ kiện thử, không cho trình duyệt tự khai tín hiệu máy hoặc kết quả mô phỏng mới.

## Một nơi điều phối

001 kiểm điều kiện trước khi giao việc, kiểm kết quả trước khi dùng và kiểm lại quyền trước khi trả. Mỗi bước kết thúc bằng một hành động cụ thể như trả V2, đặt một lượt, chờ một sự kiện hợp lệ hoặc từ chối. Không có vòng tự lập kế hoạch, gọi lại để xin xác nhận hay tự cấp thêm lượt.

| Bước | Ai chịu trách nhiệm | Điều 001 phải bảo đảm | Bằng chứng để duyệt |
|---|---|---|---|
| OR-T1 | Backend xác thực và quản lý dữ liệu. 001 kiểm quyền trên hồ sơ và bản ghim | Cùng ý định chỉ ghi một lần. Lệnh cũ không ghi đè. Replay không khôi phục nội dung đã mất quyền | OR-A07–10/12/22, M03/08 |
| OR-T2 | 002 cung cấp căn cứ. 003 quyết định hành động. 004 chọn câu | Chỉ dùng dữ kiện còn hiệu lực đúng việc. PAUSE được trả trước phần bổ trợ. Giải thích được vì sao hỏi hoặc dừng | OR-A01–06/14–16/21/26, M04/05/11 |
| OR-T3 | 005 chứng minh kết quả tra. 006 kiểm nghĩa từng vế. 001 quản lý lượt | Chỉ đặt khi đủ mọi điều kiện. Cùng lượt chỉ một tiến trình được giao. Không nhận lời sai nghĩa hoặc đến muộn | OR-A13/17–20/24/25/27, M07/08 |
| OR-T4 | 007 đánh giá, 008 quan sát, CI đối chiếu | Kiểm từng tầng với cùng đầu vào. Thiếu quan sát không đổi hành động. Thiếu bằng chứng bắt buộc thì chưa nghiệm thu | OR-A01–28, [M01–M11](../008-vee-monitoring/quickstart.md) và [CI-04–06](../../operations/001-operations-acceptance/vee-ci.md) |

**Ranh giới ghi** · 001 là nơi duy nhất quyết định chuyển trạng thái nghiệp vụ phiên Vee. Các thành phần chuyên trách giữ quyền ghi dữ liệu của chính mình theo hợp đồng. Kênh kỹ thuật quản lý P1, Shadow ghi kết quả nội bộ và 008 ghi quan sát. Không dùng điểm, số đếm hay kết luận CI để thay Rule. Khởi động lại tiến trình, heartbeat, lease và retry job thuộc Operations. Một lần phục hồi worker không tạo lệnh của người dùng, không cấp lại EXPLAIN.

### Ví dụ để duyệt nhanh

Giữ nguyên D2, người nói tự xưng hỗ trợ và người xem xác nhận Q15 Có. Giả sử đủ các điều kiện khác. Mỗi dòng là một lần thử độc lập, không cộng vào mẫu số 24 ca.

| Chỉ thay một điều kiện | Người xem nhận gì | Điều cần kiểm trong hồ sơ thử |
|---|---|---|
| D2 bình thường, bản ghim thiếu K35 từ đầu | R08 VERIFY và V2 ngay. Sau kiểm có thể hiện lời giải thích | 005 chứng minh NO_CARD. Đặt một lượt, giao giả lập một lần, không gọi mạng |
| Đọc dở danh mục, chưa chứng minh đủ | Vẫn R08 và V2, không có lời sinh | Ghi lỗi đọc. Không tạo lượt hoặc phiếu thiếu thẻ |
| Chốt sau khi đã đặt, giữ nguyên căn cứ | Vẫn có thể nhận lời đúng hạn | Phiên bản lệnh tăng. Bản căn cứ và hướng dẫn giữ nguyên. Không giao thêm |
| PRESS cùng việc đến khi đang chờ, 003 chuyển sang R04 | PAUSE ngay, không hiện lời cũ | Lượt đã đặt vẫn tính. Kết quả cũ đến sau không đổi hướng dẫn |
| Mất quyền hồ sơ trước lúc đọc lại | Không trả nội dung hồ sơ | 404 theo đường đọc hồ sơ ngoài quyền, kể cả replay. Không phục dựng từ trace |
| Chỉ mất nguồn quan sát 008 | Cùng hướng dẫn và giới hạn lượt như D2 bình thường | Đối chiếu bằng dữ liệu thử đã lưu. Tầng trace ghi thiếu, không suy ra 0 lượt |

## OR-T1 · Phiên và quyền

| Khi tạo hoặc đọc | Bản ghim và quyền kích hoạt | Đường đọc |
|---|---|---|
| V2 không bật hoặc hồ sơ ngoài thử | Tắt. Không cấp lượt | Giữ mẫu V2 và cách đọc phiên cũ |
| Pilot m17 | Đọc cấu hình đã lưu, chỉ xét lựa chọn hợp lệ ở chốt đầu | Bộ giải mã câu m17. Không tự nâng cấp |
| Phiên STANDARD mới thuộc bộ thử | Ghim đồng thời AUTO_MISS, FLEX_V1, từ điển nghĩa, ngữ pháp, mẫu, policy, câu hỏi, KB và phiên bản kỹ thuật | Dùng giao diện V2. Chỉ xét sau sự kiện đủ điều kiện trước chốt |
| Thiếu một bản ghim cần thiết | Không tự lấy bản mới. Với phiên cũ thiếu trường mới, dùng dấu hiệu pilot đã lưu hoặc V2 | Thiếu bộ phiên bắt buộc trả 409 VEE_BUNDLE_UNAVAILABLE. Chỉ thiếu bộ kiểm FLEX thì bỏ phần bổ sung, giữ V2 còn quyền |
| MFI-01, tắt cờ, sai môi trường | Không tự đặt hoặc giao. Không di chuyển lượt sang chế độ khác | Đọc phần còn hợp lệ. Bật lại không hồi sinh lượt đã đóng |

**Đường dẫn** · Giữ POST và GET phiên, POST /commands và POST /explanation/withdraw theo [hợp đồng](contracts/session-api.md). Chạy cùng bộ ca với bearer và web cùng nguồn. Web kiểm Origin, phiên và CSRF. Dùng Idempotency-Key cho POST. Không nhận org, mức cảnh báo, release, mode, ngân sách, refs hoặc điểm Shadow từ client. STANDARD là điều kiện nội bộ, không thay profile ENG03_44 trên HTTP.

**Thứ tự ghi** · Kiểm tình trạng lưu trữ, danh tính và quyền trên hồ sơ sống. Khóa theo tổ chức và hồ sơ gốc. Đối chiếu biên nhận trước khi từ chối phiên bản cũ. Cùng client_event_id và cùng ý định chuẩn hóa trả accepted_version cũ cùng bản chiếu hiện tại. Không cho lựa chọn trùng, không xét thứ tự của một tập lựa chọn. Khác nội dung cùng mã hoặc lệnh mới dùng expected_version cũ trả 409. Chỉ trả current_version sau kiểm quyền. Giữ lỗi xác thực hiện hành, 404 cho hồ sơ ngoài quyền, hết hạn hoặc bị xóa. Sai dữ liệu đầu vào trả 422 theo schema. Không trả dự phòng khi mất quyền hồ sơ.

**Lưu và đọc lại** · Bổ sung theo hướng đọc được bản cũ, không ghi đè history. Trước khi bật chế độ mới phải kiểm đọc V2 không có m17, pilot m17, Shadow m18 và quan sát m19 theo [hợp đồng phiên](contracts/session-api.md). Không dùng thiếu bảng của tính năng tùy chọn làm bằng chứng chưa từng dùng lượt. Nếu không xác minh được khóa ngân sách thì không giao. Không ghi nửa giao dịch. Lỗi commit trả lỗi hiện hành, không giao nền, có thể phát lại cùng ý định sau phục hồi.

| Định danh | Thay khi | Không thay chỉ vì |
|---|---|---|
| session_version | Mỗi lệnh ghi phiên thành công tăng đúng một từ 0 | GET, replay, ghi trace, kết quả EXPLAIN |
| evidence_revision | Thêm, sửa, rút hoặc thay hiệu lực căn cứ. Có phạm vi theo việc | Tải lại, đổi trình bày hoặc P1 hiển thị muộn |
| guidance_revision | Căn cứ liên quan, hành động, thẻ hay phiên bản trình bày tạo hướng dẫn cơ sở mới | Chốt cùng căn cứ, nhận phần bổ sung hoặc đọc lại |
| P1 và bản kỹ thuật | Chỉ đường kỹ thuật hợp lệ của hồ sơ | Trả lời, KB, Shadow, EXPLAIN, chốt hay mở sửa |

Mỗi lượt giữ bản ghim và hai revision của cùng giao dịch, action_ref chính và tập nguồn phụ thuộc. Khi người xem sửa, dừng hoặc rút thì luôn áp FX-04. Khi có cập nhật tự động ở việc khác, chiếu lại quyết định chung. Nếu vẫn là cùng việc và cùng căn cứ liên quan thì so theo revision liên quan đã ghim. Không chứng minh được tương đương thì bỏ kết quả cũ. Không ghép dữ kiện khác việc để đủ điều kiện.

## OR-T2 · Quyết định và câu hỏi

1. Tiếp nhận mẫu có quyền. Ghi kết quả kỹ thuật mẫu cùng phiên bản trước đối thoại. Có thể hoãn sự kiện hiển thị P1. Nếu chưa có bản ghi kỹ thuật hợp lệ, chỉ cho cảnh báo sớm, không nhận tự khai như một phiên đã sẵn sàng. Không dựng P1 bằng 0.
2. Xác minh tham chiếu việc, nguồn, phiên bản và hiệu lực. Tách quan sát trực tiếp, tự khai, trích dẫn, phủ định, chưa chắc, xung đột. Khi rút, tính lại cả dẫn xuất và thẻ phụ thuộc. Bỏ bản cập nhật lặp, cũ hoặc sai hồ sơ. Không coi gợi ý hỏi là sự kiện dương.
3. Chạy Rule theo từng việc. Ưu tiên PAUSE, VERIFY, INSUFFICIENT, NO_MATCH. Khi hòa giữ thứ tự ổn định của policy đã ghim. PAUSE đóng câu chủ động, trả lời dẫn khẩn và technical ngay. knowledge_deferred chỉ báo có thể đọc thẻ sau. GET có include_pause_knowledge=true được đọc thẻ đúng quyền sau cảnh báo, không đặt EXPLAIN.
4. Nếu còn câu có thể thay đổi hướng dẫn, dùng [004](../004-agent-question-bank/catalog44.md) theo thứ tự và điều kiện của từng câu. Tối đa một issue đang mở và ba lần phát chủ động cả phiên. SKIP đóng issue, STOP dừng chủ động, không hoàn lượt. Q07/Q11 tự mở chỉ khi server cho phép, giữ riêng bộ đếm. Kiểm lại điều kiện khi trả lời, kể cả mất thẻ làm câu đóng. Q16/Q17/Q19 phải có lựa chọn đổi thẻ chính. Tách phép thử trên bản sao khỏi lượt tra thực.
5. Khi không còn câu hữu ích thì ghi lý do im lặng, không suy đủ dữ kiện từ việc hết lượt. Xét [005](../005-agent-knowledge-base/lookup-review.md). HINT quay lại 004 tối đa một lần cho cùng trạng thái, không lặp vòng tra. Nếu chưa giải quyết được căn cứ liên quan thì khóa sinh.
6. Ghi V2 và biên nhận. Chỉ gửi tính Shadow nội bộ theo phiên bản dữ kiện được phép sau phản hồi. Lỗi Shadow hoặc mất quan sát không làm đổi quyết định. TECHNICAL_READY một mình không phát câu, tra kho, sinh hay chấm lại. Giữ riêng thời điểm PAUSE đầu và thời điểm gắn kỹ thuật.

## OR-T3 · Giữ, giao và hủy một lượt

Chỉ xét **ANSWER hoặc REPLACE hợp lệ trước lần chốt đầu, hoặc EVIDENCE_UPDATE có thêm căn cứ mới**. Tất cả phải qua [bốn điều kiện đã duyệt](orchestrator.md#điều-kiện-tự-động). Đọc lần đầu, START, SKIP, STOP, FINALIZE, REOPEN, RETRACT, thu hồi, sự kiện P1 và callback không phải tín hiệu kích hoạt. Thay Chưa rõ bằng xác nhận trước chốt vẫn cần kiểm đủ điều kiện.

| Tình huống | Ghi bền vững | Quy tắc phản hồi |
|---|---|---|
| Không đủ điều kiện | Không tạo lượt. Ghi lý do quan sát nếu đo được | V2, câu hoặc thẻ hợp lệ. Không mời chọn EXPLAIN trong AUTO_MISS |
| Đủ điều kiện và UNUSED | Một khóa duy nhất (org_id, request_id gốc, EXPLAIN) chung mọi chế độ. Ghi RESERVED, thời điểm, hạn, bản ghim và snapshot cùng V2 | Trả V2 với PENDING sau commit, không đợi bộ sinh |
| Hai tiến trình cùng giao | Chỉ tiến trình đổi được RESERVED thành DISPATCHED có quyền giao. Kiểm lại quyền, cờ, hạn và căn cứ ngay trước giao. Ghi quyền giao trước, thả khóa trước khi chờ | Tối đa một lần gọi giả lập. Nếu không rõ đã gửi chưa thì không gửi lại |
| Nhận kết quả | Khóa lại hồ sơ, kiểm trạng thái, revision, quyền, nguồn, thời hạn và [006](../006-agent-response-templates/flex-review.md). Chỉ ACCEPTED khi còn hiệu lực | READY chỉ có câu đã kiểm. Lần đầu trả cho người có quyền tính riêng. Không suy người xem đã đọc |
| Lỗi hoặc quá hạn | FALLBACK, giữ dấu đã dùng lượt và lý do. Việc thu dọn có thể đóng lượt treo. GET không làm nhiệm vụ giao hay khôi phục | Quá hạn không tiếp tục hiển thị đang chờ kể cả chưa chạy dọn. Phân biệt quá hạn suy từ đồng hồ với trạng thái đã ghi |
| Mất quyền, xóa hoặc thu hồi | DENY là kết quả kiểm quyền hồ sơ. Xóa/ẩn chữ phụ thuộc theo chính sách hiện hành. Không cấp lại lượt khi còn hồ sơ | Mất quyền hồ sơ thì từ chối. Rút riêng nguồn thì chỉ trả nội dung còn quyền |

**Thời gian** · Dùng đồng hồ máy chủ. Hạn là mốc sớm hơn giữa lúc giữ cộng 3 giây và lúc giao cộng 2,5 giây. Trước khi giao chỉ dùng hạn giữ. Tại đúng hạn đã trễ. Kiểm lúc nhận và trước khi chấp nhận. Ví dụ đặt ở 0 ms, giao 800 ms thì 2.999 ms còn có thể nhận, 3.000 ms phải bỏ. Giao ở 100 ms thì mốc loại là 2.600 ms. Không giữ giao dịch DB trong thời gian chờ. Không thử lại, gọi song song, dùng công cụ hay chuyển nhà cung cấp.

### Khi nhiều điều kiện cùng sai

Áp dụng [thứ tự xử lý](contracts/orchestrator-local.md#thứ-tự-khi-nhiều-điều-kiện-cùng-sai) ở từng lần giao, nhận, ghi và đọc lại. Ghi lý do chặn đầu tiên đã kiểm chứng theo từng bước. Không chạy các bước còn lại chỉ để thu thêm lý do cho trace.

### Các cuộc đua bắt buộc

- ANSWER thắng phiên bản n, chốt cũ nhận 409. Đồng bộ và chốt n+1 không đổi căn cứ thì lượt đang chờ được nhận đến hạn. Nếu chốt thắng trước, đáp án cũ nhận 409 và không có lượt.
- Mở sửa sau chốt bảo toàn bộ đếm, vô hiệu diễn giải và không đủ điều kiện tự động lần nữa. Rút lời giải thích khóa phần bổ sung. STOP hủy giao đang chờ và che phần đã sinh theo FX-04. Thu hồi giữa kiểm và đọc phải kiểm lại trước khi trả.
- Q15 chuyển YES sang câu không xác nhận, thêm PRESS cùng việc hoặc Q11 DONE khi đang chờ đều phải xét lại. Khi kết quả cũ mất căn cứ, không để nó ghi đè PAUSE hoặc K39. Thử cả hai thứ tự xử lý giữa sự kiện và callback.
- Tắt trong lúc chờ, mất kết nối sau đặt, tiến trình chết trước hoặc sau giao và callback lặp đều giữ giới hạn tối đa một lượt. Lệnh mới hợp lệ chưa dùng lượt mới có thể xét khi bật lại. Không tự chạy khi đọc.

## Trải nghiệm web và bằng chứng

Giữ hướng dẫn và nút chốt dùng được khi PENDING. Dùng trạng thái sẵn có của explanation. Với AUTO_MISS, không phát AVAILABLE. Đề nghị bỏ qua lựa chọn mô phỏng hợp lệ khi client cũ gửi ở chốt, vẫn từ chối giá trị ngoài schema. Pilot giữ lựa chọn cũ. Không trả refs, bản ghi nguồn nội bộ, dữ liệu riêng hoặc điểm Shadow.

Khi chờ, đề nghị đọc lại sau 0,5 / 1 / 2 / 3 giây từ lúc hiện PENDING, không chồng yêu cầu. Đến hạn thì giữ V2, cho làm mới nếu mất mạng, không hiện lỗi như một lời giải thích. Hủy lịch khi rời hồ sơ. Áp kiểm quyền định kỳ đang có và khi quay về tab, ẩn chữ phụ thuộc khi chưa xác minh được. Loại phản hồi sai hồ sơ, phiên bản cũ hoặc thuộc yêu cầu đọc đã bị thay thế. Cùng version vẫn phải chống phản hồi PENDING cũ ghi đè READY hay khôi phục chữ đã rút.

Kiểm bàn phím, thông báo trạng thái một lần, chữ Việt có dấu, câu 200 ký tự ở 360/768/1440 px, không cuộn ngang, không tự chuyển tiêu điểm hoặc đọc lại cảnh báo trên GET. Tách thời gian backend trả, trình duyệt nhận và lúc lời dẫn hiện. Mở cùng trace trên 008 để đối chiếu [OR-A01–28](contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất).

## OR-T4 · Kiểm quyết định và bằng chứng

Dùng [biên bản 24 ca](review-24.md#biên-bản-cho-từng-lần-chạy), [hợp đồng 008](../008-vee-monitoring/contracts/monitoring.md) và [D10](../../operations/001-operations-acceptance/vee-ci.md). Các phép đối chiếu dưới đây nằm trong nhóm gốc. Không tạo thêm luồng chạy.

1. **Kiểm quyền quyết định.** Giữ cùng dữ kiện và quyền, lần lượt thay thời điểm hiện P1, tắt Shadow, gây lỗi ghi quan sát, cho 006 trả sai nghĩa. Hành động và luật của 003 phải giữ nguyên. Chỉ phần được phép thay đổi mới khác, ví dụ F4 vẫn R06 nhưng không hiện lời sai. Đổi căn cứ thật bằng PRESS cùng việc để xác minh đường chuyển sang PAUSE vẫn hoạt động.
2. **Đếm từ nguồn nghiệp vụ.** Theo từng hồ sơ gốc, kiểm số lần giao giả lập thực tế ≤ số lần thắng quyền giao ≤ số lượt đặt đã commit ≤ 1. Tách chấp nhận, lần đầu trả cho chủ hồ sơ và hiển thị có đo. Chết sau khi thắng quyền giao có thể chưa gọi bộ giả lập. Khi thiếu chứng cứ thì để chưa rõ. Không cộng sự kiện phản chiếu của 008 lần hai.
3. **Kiểm đường đọc.** Mở trace operator nhiều lần không được làm thay đổi phiên, trạng thái lượt, mốc đã trả hoặc số gọi. GET của chủ hồ sơ có thể ghi lần đầu trả lời đã kiểm theo hợp đồng. Kiểm cả tab cũ, trường hợp bị thu hồi và phản hồi đảo thứ tự. Đối chiếu từng mốc theo [MON-01](../008-vee-monitoring/activation-review.md#mon-01--đọc-được-chuỗi-quyết-định). Chỉ dùng mã trạng thái, lý do, phiên bản và thời gian mà hợp đồng cho phép. Không đưa lời FLEX, refs, prompt, dữ kiện thô, điểm Shadow hoặc định danh nội bộ vào trace.
4. **Kết luận riêng từng tầng.** Với ca tiêm lỗi quan sát, hành vi dự phòng đúng có thể đạt. Nếu cần chứng minh một mốc mà nguồn bị mất hoặc hợp đồng chưa biểu diễn được thì ghi BLOCKED cho mốc đó. Giữ FAIL nếu có hành vi sai. Không cho qua toàn bộ OR-T4 khi thiếu bằng chứng bắt buộc. Đo lại PAUSE và hành động đầu theo [OPS-L2](../../operations/001-operations-acceptance/local-review.md#ops-l2--đo-thời-gian-và-tải).

**Phạm vi review** · Chốt cách ưu tiên khi có nhiều lỗi, cách chứng minh một lượt và cách ghi nhận dữ liệu thiếu. [Kết quả 24 ca](review-24.md) đi kèm [giới hạn và bằng chứng](../../../reports/vee-auto-miss.md). Nhà cung cấp thật vẫn tắt.
