# Agent 007 · Đánh giá độc lập và điều kiện phát hành

<a id="eval-v2"></a>

## Eval V2 · Khi nào đủ bằng chứng để nâng Vee?

**Chủ dự án đã duyệt [Eval V2](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/007-agent-evaluation/spec.md#eval-v2) ngày 31/12/2026.** Đây là lần sửa thứ hai của cách đánh giá trong Agent 007. Vee V2 vẫn là Orchestrator đang dùng. V9 là bộ kiểm cục bộ sau khi Gemini chọn nguồn trong bài tập chia sẻ màn hình. V3 là nhánh EXPLAIN tùy chọn của ENG03, có phép thử riêng.

[Ca để duyệt](quickstart.md#eval-v2) · [Thiết kế đo và cách tính](plan.md#eval-v2) · [Dữ liệu và bằng chứng](data-model.md#eval-v2) · [Thứ tự thực hiện](tasks.md#eval-v2)

**Quyết định đã duyệt** · Giữ V2 cục bộ cho hồ sơ người dùng. Làm trước bộ chấm, thử cặp hội thoại và kiểm căn cứ tại máy. Chỉ kiểm nghiệm V9 trực tuyến trên dữ liệu tổng hợp **mới** khi có quyền và hạn mức riêng. Quyết định thay bộ truy hồi, mở nhà cung cấp hoặc phát hành cần bằng chứng và quyết định riêng. Duyệt tài liệu này không cấp lượt API, quyền tuyển người, quyền xuất dữ liệu hay quyền triển khai.

**Ba lựa chọn đã duyệt trong V2**

1. Ưu tiên bộ chấm và ca đối chứng tại máy, sau đó mới thử V9 trên một đợt riêng gồm 54 hồ sơ. Xem [thiết kế thử V9](plan.md#v9).
2. Để mở rộng sau V9, yêu cầu Precision và Recall từ chối đạt cả ở từng giai đoạn Q11. Với chín ca phải từ chối mỗi giai đoạn, điều này đòi đúng cả chín và không từ chối nhầm. Nếu chỉ đạt gộp, báo đúng kết quả RG08 và giữ phạm vi thử hiện tại.
3. Đo lợi ích truy hồi bằng tỷ lệ câu còn **đủ ý và nguồn sau đóng gói**, so Hybrid RRF với bộ chọn 005 hiện tại. Top 5 chỉ giúp xác định nguồn bị mất ở bước nào.

### Những điểm cần sửa sau L11

| Bằng chứng đã có | Việc cần chứng minh tiếp |
|---|---|
| [FA–FC, V8 tại 911734e](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/reports/vee-001-l11-latency.md) chốt 54/54, đúng 52/54, Precision và Recall từ chối 26/27, P95 1,917 giây. Chỉ 16/18 đúng sau khi dừng, cả hai tỷ lệ nhóm này 8/9. | Một ca chỉ có nguồn chỉ vị trí nhưng được dùng trả lời thao tác (FA03). Một ca hỏi vị trí bị từ chối nhầm (FC01). Kiểm kết quả theo giai đoạn và cả hai chiều sai. Một nguồn thiếu căn cứ chặn RG08 dù đủ ba ngưỡng số. |
| [V9 tại 70bfa39](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/reports/vee-001-l11-read-only.csv) khớp 54/54 khi dùng lại đề xuất sau khi biết hai lỗi. | Chỉ là hồi quy sau sửa. Cần tập chưa thấy, khóa mã trước, không dùng kết quả lưu để công bố độ trễ hay tỷ lệ đúng mới. |
| [54 dòng gốc](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/reports/vee-001-l11-timeline.csv) có đủ nguồn trong Top 5 ở 27/27 câu có đáp án, nhưng chỉ có 6 ứng viên mỗi giai đoạn. Đề xuất Gemini khớp 36/54. | Tách lỗi xếp hạng khỏi chọn nguồn, xét điều kiện và trình bày. Đo thêm trên kho có nhiều nguồn gần đúng và ca cần nhiều ý. Không thay embedding chỉ dựa trên lỗi của bước kiểm nguồn. |
| [M11 bản B](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/reports/vee-latency.md) đạt 18/18 phép so tuần tự. [CI tại 70bfa39](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52763316416/attempts/2) kiểm hồi quy phần mềm. | Kiểm tải đồng thời, thời gian tới màn hình, suy giảm khi thiếu dịch vụ và ích lợi với người đọc. CI xanh chưa đóng các mục này. |

### Yêu cầu và tiêu chí nghiệm thu

Mỗi dòng dưới đây có một đầu ra kiểm được và một gói việc cùng số trong [bảng thực hiện](tasks.md#eval-v2). Các ngưỡng kế thừa [C01–C05](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/spec.md#success-criteria), [RG01–08 của 001](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md), [EV-01–04](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/007-agent-evaluation/evaluation-review.md) và [M001–M007](../metrics.md). Các tiêu chí bổ sung áp dụng cho đợt mới. Không sửa điểm hay điều kiện của đợt cũ.

| Mã | Tình huống cần giải quyết | Điều kiện kiểm được |
|---|---|---|
| EV2-01 · P0 | Người giữ tập tạo bộ chuẩn tiếng Việt, tách nhãn và phân xử trước khi chạy. | Không giao nhóm hoặc lộ nhãn. 100% ca tính điểm có hai phiếu mù, phân xử khi cần, đúng quyền. Cohen κ bốn hành động trước phân xử ≥0,80. Thiếu biến thiên hoặc thiếu cỡ mẫu thì chưa kết luận. |
| EV2-02 · P0 | QA phân biệt lỗi của bộ tìm, Gemini, V9 và giao diện. | Từ cùng dòng quyết định dựng lại được nguồn kỳ vọng, hạng, mã đề xuất, mã hiển thị, lý do và tầng sai đầu tiên. Bộ chấm phát hiện đầy đủ lỗi cố ý trong [ca kiểm](quickstart.md#eval-v2). Không tính lỗi dịch vụ thành từ chối đúng. |
| EV2-03 · P0 | Người dùng hỏi nối tiếp, sửa hoặc rút một dữ kiện mà vẫn giữ các việc độc lập. | SC-001–005. Đề xuất đúng ≥95%, độ phủ đúng ≥90%, đúng cực tính ≥95%, khẳng định nhầm ≤2% riêng từng nhóm phủ định và trích dẫn. Cặp đúng cả bốn lượt ≥90%, đúng toàn hội thoại ≥85% trên tập độc lập. 100% ca bắt buộc đúng, không tự ghi hoặc phục hồi dữ kiện đã rút. |
| EV2-04 · P0 | Người dùng nhận đúng chỉ dẫn theo ý định, việc, thời điểm và quyền. | 100% ý bắt buộc có nguồn phù hợp, 0 ý bịa hoặc gán sai thao tác, 0 rò khi rút quyền. Mỗi KB1–KB6 có cặp dương và âm cùng quyết định dùng lại thẻ, bổ sung có kiểm duyệt hoặc giữ dự phòng. |
| EV2-05 · P0 | Chủ dự án cần biết V9 có khắc phục được cả hai loại lỗi trên ca mới. | Một đợt đủ 54/54 theo RG08, Precision từ chối ≥95%, Recall ≥90%, P95 toàn luồng <3.000 ms, 0 lỗi và 0 lần trả sai nguồn. Yêu cầu thêm cả hai ngưỡng chất lượng cho từng giai đoạn Q11 trước khi mở rộng bài thử. |
| EV2-06 · P1 | Nhóm KB chọn cấu hình tìm và chia đoạn có ích. | So ghép cặp trên cùng tập đủ quyền. Thẻ chính theo M005-01 đạt Precision ≥95%, Recall ≥90%. Chỉ thay cấu hình nếu cải thiện đáng tin trên phép so đã khóa, không mất ngoại lệ, không sinh lỗi trọng yếu và trong giới hạn chi phí, độ trễ. |
| EV2-07 · P0 | Chủ hồ sơ cần PAUSE ngay và lời hướng dẫn an toàn khi dịch vụ lỗi. | 100% PAUSE bắt buộc đúng cơ hội đầu, cả khi P1 đang chờ. Không phụ thuộc mạng, không đổi P1 hay quyết định Rule do RAG hoặc Shadow. 100% dự phòng đúng khi còn quyền, 0 hiển thị khi mất quyền. |
| EV2-08 · P1 | Operator phân biệt chậm ở upload, worker, AI, ghi trace hay hiển thị. | Tái lập thời gian từng hồ sơ và chi phí từ biên nhận. M11 tăng P95 ≤10% mỗi phép so. Đối chiếu toàn bộ bước dự kiến với 008, không mất hay nhân đôi lượt. Báo riêng tải 2/4 worker, sự cố và phục hồi. |
| EV2-09 · P1 | Người duyệt thay đổi biết kết quả nào còn hiệu lực. | D10 đối chiếu đúng SHA, phạm vi, ca thiếu và bản kê. Mọi thay đổi prompt, model, kho, quyền, bộ kiểm hoặc cách chấm có phép kiểm tương ứng. CI dùng dữ liệu công khai, 0 lượt Gemini, 0 nhãn kín hoặc dữ liệu riêng trong artifact. |
| EV2-10 · P1 | Người xem nêu được bước tiếp theo. Người duyệt biết có nên nâng phiên bản. | Đo trực tiếp theo M006-03, trung bình ≥4,3/5 và ≥90% nêu đúng bước. Tách người xem và người chấm. Báo đủ 73 mã cùng phần chưa đo. Đánh giá V3 chỉ khi được duyệt theo M007-01/02. |

### Cách ra quyết định

1. **Đúng chức năng** cần EV2-02/03/04/07 đạt trên các ca bắt buộc tại tầng thực sự chạy được và EV2-09 kiểm đúng bản. Tách HTTP, UI, luật và hợp đồng. Một ca chỉ kiểm bằng hợp đồng vẫn để mở phần HTTP/UI.
2. **Qua bài thử Gemini** cần EV2-05 và đối soát EV2-08 của đúng đợt đó. Ghi riêng ba kết luận “đạt ba ngưỡng số”, “đạt RG08” và “đạt điều kiện mở rộng theo giai đoạn”. Cả ba đều thuộc phạm vi bài thử tổng hợp.
3. **Đủ căn cứ đề nghị nâng bản** cần EV2-01, kết quả độc lập của từng thay đổi, các ngưỡng áp dụng trong EV2-03–10 và không có lỗi chặn. Thiếu bằng chứng thì giữ đường cục bộ. Không lấy tỷ lệ task đã tích, số lần chốt hay trung bình các chỉ số để suy ra mức sẵn sàng.
4. Khi có sai quyền, P1 bị đối thoại sửa, PAUSE bị chậm do phụ thuộc, trích sai, hướng dẫn nguy hiểm hoặc dùng lời đã rút, khóa ứng viên và bảo toàn bằng chứng được phép. Tách lỗi để sửa trên dev. Sau khi xem đáp án, tập đó chỉ còn giá trị hồi quy. [Kế hoạch](plan.md#eval-v2) quy định cách xác nhận lại.

**Giới hạn** · Giữ một Orchestrator V2, không thêm Supervisor, không đổi API công khai, luật 003, mặc định Gemini hoặc dashboard 008. ML/DL, ASR/OCR và deploy nằm ngoài lần duyệt. Khi có P1 thật, cần đợt riêng có quyền, khóa model, calibration, kênh thiếu và nhóm người/nguồn. Tỷ lệ trên dữ kiện mẫu không được chuyển sang kết quả nhận diện video.

---

Các phần sau giữ kết quả từng giai đoạn trước Eval V2. Khi đọc tiến độ, đối chiếu ngày, bản mã và phạm vi của từng phép đo.

**[Tiến độ 23/12 và bằng chứng M007](../metric-review.md#m007)** · T007-4 đã xong trên mẫu. Tiếp theo khóa thiết kế và nhãn độc lập theo T007-1, T007-R8-1 và T007-R8-2.

[Đối chứng ENG03_44](../acceptance44.md) · Giữ 33 ca ENG03_44 tách khỏi 60 ca QB-C.2. Đã kiểm tài liệu và [phát lại qua phiên](local-regression.md). Giữ kết quả phát triển tách khỏi phiếu đo độc lập.

**ENG03 v4.4** · [Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M007](../metrics.md#m007) · [60 ca](../examples.md)

Người duyệt biết V3 có trả lời đúng, hữu ích và ít tốn lượt hơn ở đâu, nhóm nào bị giảm chất lượng và khi nào phải giữ bản cục bộ.

## Yêu cầu chức năng

1. Bộ phát triển có 48 tình huống nền chuyển sang QB-C và 12 ca bổ sung. Mẫu labels chỉ là kỳ vọng tác giả ở lượt đầu. Các lượt sau ở cases.expected. Chưa có bộ kiểm độc lập. Không tính accuracy từ việc khớp lại nhãn tự soạn. Khóa nhóm người, nguồn, biến thể gần trùng và chuỗi hội thoại vào cùng tập trước khi hiệu chỉnh.
2. Theo ENG03 10, V0 chỉ báo kỹ thuật và giới hạn chung. V1 thêm nội dung và khuyến nghị theo mẫu. V2 thêm chat có xác nhận và KB ghim phiên. V3 giữ V2, chỉ bật tùy chọn EXPLAIN một lần khi VERIFY + MISS đủ điều kiện. Tách hiệu ứng bằng hai phép thử bỏ riêng chat và KB. Dùng cùng clip, nhãn, thứ tự dữ kiện, quyền và phiên bản trong cặp V2/V3. Chênh P1 hoặc hành động khi cùng dữ kiện là lỗi chặn. Thử các bộ câu ở thí nghiệm riêng.
3. Hai phép thử riêng. Phát lại cùng dữ kiện và quyền để đo tính bất biến P1, hành động và chất lượng giải thích. Hội thoại tự nhiên để đo số câu, hiểu đúng, bỏ qua và sai lệch do mất cơ hội hỏi. Không mượn câu trả lời của câu chưa phát, không chuyển YES cũ thành lựa chọn cụ thể mới. Thử rút từng lớp và bán tự động mô phỏng lỗi mạng. Không dùng video riêng khi chưa có quyền.
4. Hai người chấm độc lập, ẩn phiên bản, đảo ngẫu nhiên thứ tự. Đánh dấu đúng hành động, đúng nguồn, hữu ích, lặp, bỏ sót và hiểu sai. Điểm 1 gây hiểu sai, 3 đúng nhưng khó hành động, 5 rõ lý do và bước tiếp. Phân xử bất đồng độc lập. Ghi label nguồn và lý do. Không dùng chính LLM trả lời làm trọng tài. Phân tầng độ rõ tiếng, từ vùng miền, người quen và tổ chức, trường hợp hợp lệ, giả mạo, thiếu kênh, trích dẫn và từ chối.
5. Đăng ký trước cỡ mẫu theo hiệu quả tối thiểu và tương quan nhóm. Ước lượng CI 95% theo bootstrap ghép cặp ở cấp nhóm nguồn, lưu seed. Báo nhóm nhỏ chưa đủ kết luận, cả ca không gọi và ca lỗi. Không chọn mô hình hay ngưỡng trên holdout. Dừng phát hành khi có lỗi nghiêm trọng hoặc thiếu bằng chứng. Nếu phần sinh không cải thiện đáng tin cậy, giữ V2 và không bật nhà cung cấp.

## Tình huống nghiệm thu

Kiểm một cặp V2 và V3 cùng đầu vào. Chỉ thay cờ bật EXPLAIN với cùng quyền và dữ kiện. Hành động và P1 phải bất biến. Chạy thêm hai tab, thẻ bị rút, câu trả lời đến sau xóa, Q08 chọn sai và lỗi dịch vụ. Ghi cả ca không đủ điều kiện vào mẫu số phù hợp.

## Điều kiện đánh giá

| ID | Mục tiêu | Cách tính | Ngưỡng đề xuất |
|---|---|---|---|
| M007-01 | Sở thích ẩn tên | số chọn V3 / tất cả cặp hợp lệ gồm hòa, phân tích riêng cặp có quyền sinh | ≥ 60%, cận dưới CI 95% > 50% để cân nhắc bật |
| M007-02 | Không giảm chất lượng | chênh tỷ lệ hiểu bước tiếp theo V3 trừ V2, toàn tập và nhóm | cận dưới CI 95% ≥ −2 điểm %, 0 lỗi mới trọng yếu |
| M007-03 | Tính độc lập | nhóm người, nguồn hoặc biến thể rò qua tập / tổng nhóm và tỷ lệ hai người chấm đồng thuận | 0 rò, κ ≥ 0,80 trước phân xử |
| M007-04 | Khả năng tái lập | cặp đủ manifest, phiên bản, đầu vào và trạng thái / cặp đã lên kế hoạch | 100%, báo cả BLOCKED và NOT_RUN |

[Quyết định thiết kế](research.md) · [Danh sách duyệt](checklists/requirements.md)

## Đối chiếu công khai

24 ca trong [knowledge_checks](samples/knowledge_checks.json) kiểm riêng điều kiện của từng thẻ mới ở TEST_R6. Giữ PAY hoặc APP độc lập ở VERIFY. Lần lượt thêm ngữ cảnh đúng, bỏ điều kiện, thêm cờ chặn hoặc chỉ trích thông tin bổ sung. eligible là khả năng thẻ đang xét vượt bộ lọc, không buộc toàn hệ thống MISS. Không cộng các ca này vào mẫu số người dùng.

[Chuẩn tham khảo, giới hạn và cách kiểm](../standards.md)

## Kiểm hồi quy K01–K16

[65 ca](samples/card_review.json) kiểm riêng bộ lọc sau policy. Mỗi thẻ có bốn đầu vào gồm đủ điều kiện, thiếu một điều kiện, có cờ chặn và sai hành động. Các ca âm có thể cố tình mâu thuẫn với policy để cô lập lỗi bộ lọc. Không dùng chúng để chấm bộ luật. K04 chặn cả khi đủ điều kiện. K05 kiểm dương ở R4 và thêm một ca kiểm bị rút ở R7. Tổng 89 ca thẻ bao gồm 24 ca K17–K22. Lưu riêng 60 ca hội thoại và các phép thử thẻ.

## So sánh QB-C.1 với QB-C.2

Giữ cùng luật, quyền, dữ liệu đầu vào và phiên bản KB. Gắn nhãn trước khi chạy, phân nhóm ca biết sẵn, thiếu thông tin có ích, lời trích dẫn, nguồn bị rút và người dùng không biết. Tách lỗi nhận diện cờ đầu vào khỏi lỗi chọn câu. So từng nhóm về số cảnh báo bị bỏ lỡ, bước hỗ trợ đúng, số câu thừa, tỷ lệ bỏ qua, thời gian và tỷ lệ hiểu đúng. Với M004-06, kiểm lại thẻ bằng tập kỳ vọng độc lập. Với M004-07, thử phát lại từ cùng ảnh chụp, gửi trùng client_event và tải lại đồng thời ở hai tab. Dừng mở rộng nếu tăng lỗi nghiêm trọng dù tổng điểm tăng.

## Kiểm tác động của kho tri thức

[Ba lần phát lại](samples/kb_replay.json) giữ nguyên P1 giả lập 0,38, PAY cùng REFUND_FEE và R06 VERIFY. Cố định quyền, đồng ý, bản luật và câu trả lời. Tạo ba request_id thử độc lập, tuyệt đối không đặt lại ngân sách của một hồ sơ. Cô lập từng thay đổi khi chạy đo thật.

| Bước | Trạng thái | Cách trả lời | Lượt đặt giả lập |
|---|---|---|---|
| TEST_R4 chưa có K21 | MISS đủ căn cứ | V2 dùng mẫu. V3 có thể diễn giải từ bằng chứng. | 1 ở V3 |
| TEST_R7 có K21 khớp | MATCH | Mẫu kèm K21 và nguồn. | 0 |
| Cùng TEST_R7, giả lập thu hồi K21 | REVOKED | Gỡ nội dung và cache phụ thuộc, giữ mẫu. | 0 |

K21 chỉ là thẻ thử. Trong dự án thật, kiểm phiên cũ giữ bản ghim, thu hồi thắng bản ghim và rollback vẫn chặn thẻ. Kiểm thêm tình huống FIRST + RECOVER trong tài liệu 12 bằng TEST_R3 → TEST_R4 → TEST_R5. K05 tiếp tục bị rút trong TEST_R7. Không dùng thẻ thử để tư vấn thật.

Đo trên cùng tập đã khóa, giữ cả ca không gọi, ca thiếu quyền, timeout và mẫu dự phòng. So tỷ lệ MATCH đúng, MISS hợp lý, số câu, tỷ lệ hiểu đúng bước tiếp, chi phí và tỷ lệ đặt chỗ trước/sau. Tách thay đổi do cơ cấu người dùng bằng phân nhóm cùng loại tình huống. Cấm giảm lượt bằng cách ghép thẻ sai hoặc tắt quyền giữa hai vế. 12–20 người chỉ cho kết quả thăm dò.

## R8 · Phạm vi thiết kế

Dùng [FR-BEN-01 đến 03](benign.md) để kiểm cảnh báo thừa và bỏ sót theo cặp. [FR-EVAL-01 đến 03](independent.md) quy định tách nhóm, niêm phong và phân xử. Báo riêng kết quả thử thẻ, tác động lời giải thích, lỗi chính sách, chất lượng bộ trích và số lượt gọi. Cấm dùng tập dựng để điền kết quả đo.

[Phiếu duyệt chung](../review-r8.md) · [Chỉ tiêu và phép so](../metrics.md#r8)

## Đề xuất bổ sung khi nghiệm thu

T007-1 đến T007-3 · Áp dụng [thứ tự kiểm và điều kiện dừng](plan.md) cho từng phiên bản. Khi thiếu câu trả lời hợp lệ, giữ bản ghi trong số ca đăng ký và báo đầu ra thiếu. Đối chiếu [scorecard](data-model.md) theo metric, component, cohort, run_id và manifest_sha256. Không chuyển kết quả DEV_ONLY sang PILOT hoặc HOLDOUT. Tách riêng phép so kho trên V2 và phép so V2/V3 khi đã được phép.
