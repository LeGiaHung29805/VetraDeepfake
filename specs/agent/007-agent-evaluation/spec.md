# Agent 007 · Đánh giá độc lập và điều kiện phát hành

## Đánh giá hướng dẫn V1

**Đã triển khai phép thử giáo dục ngày 27/12/2026.** [Báo cáo và cách kiểm lại](../../../reports/vee-v1.md) · [Đối chiếu 94 câu](../../../reports/vee-v1-coverage.json) · [100 câu ngắn](../../../reports/vee-v1-short.json). Đây là bằng chứng phát triển cho 005–006. Không đóng M007-01–04, OR-T4 hay điều kiện phát hành.

| Phép đo | Kết quả | Điều rút ra |
|---|---|---|
| 136 phát triển và 136 câu khác cách viết, kho 53 | Dense đúng hạng đầu 102/106 nhưng trả cả 30 câu ngoài phạm vi. Hybrid có ngưỡng đạt 103/104 câu trả đúng. | Chia theo tình huống, giữ kiểm phạm vi. Không chọn bộ thắng chỉ theo thứ hạng. |
| 88 rồi 90 câu mới, kho 60 | Ở tập 90, precision tại máy tăng từ 62/70 lên 67/69. Recall tăng từ 62/68 lên 67/68, bằng Hybrid. | Ưu tiên kiểm đối tượng, hành động và thời điểm. Chưa có lợi ích tăng thêm của vector ở tập này. |
| 94 câu mới, so 60 với 70 hướng dẫn | Từ 58 lên 69 câu trả đúng trên 70 câu dương. Bản 1.2 đúng 37/38 chủ đề đối chiếu, từ chối 22/24 câu âm. | Đạt mốc số học M005-01 trên tập tự soạn. Chưa suy ra tỷ lệ giải đáp người dùng thật. Giữ nguyên ba sai lệch đã đo tại `63649d6`. |
| 100 câu ngắn qua HTTP | Đúng 68/70 câu dương, từ chối đúng 28/30 câu âm. P95 22,72 ms trên máy thử. | Câu hỏi tối đa 8 từ. Tách giới hạn chuyển tiền khỏi khuyến nghị giao dịch, tách điều khiển mic khỏi tín hiệu video. [Bốn mã lỗi](../../../reports/vee-v1.md#kiểm-tra-câu-hỏi-ngắn-qua-http). |
| LLM chọn một trong ba đoạn | 14/16 đúng kịp ở lượt có vector sẵn và 5/8 đúng kịp khi nhúng trực tiếp. Bước tại máy đúng 8/8 trên cùng lượt sau. | Không thêm yêu cầu mạng trên đường trả lời V1. Giữ nguyên biên đo và trạng thái lỗi của từng lượt. |

**Điều kiện tiếp theo.** Khóa nguồn, phiên bản, phương pháp, ngưỡng, ngân sách và cách đếm trước khi mở nhãn. Đơn vị chia là họ nguồn và tình huống, giữ mọi biến thể cùng nhóm. Dùng câu đã được phép hoặc do người đánh giá độc lập soạn. Hai người chấm riêng mã chấp nhận được, ý bắt buộc, thời điểm, quyền và khi phải từ chối. Báo κ trước phân xử. Câu không rõ phải giữ trong mẫu số và báo riêng. Dùng tỷ trọng nhu cầu thực sau khi có dữ liệu đủ quyền. Không tự huấn luyện từ nội dung người dùng.

Với lỗi mới, lưu mã thử, điều kiện, hạng, điểm, lý do dừng, phiên bản kho và độ trễ. Sau khi sửa chỉ dùng câu mới để đo khả năng khái quát. Kiểm thử hồi quy không được cộng vào điểm. Nếu có nhiều câu trả lời hợp lệ, chốt tập mã trước khi chấm. Khi cần đủ hai nguồn, chỉ khớp một nguồn không tính là trả đúng. Phân biệt tỷ lệ đúng trên mọi câu có đáp án, tỷ lệ đúng trên mọi lần trả và tỷ lệ từ chối đúng.

## Vee và Gemini

**Bản đối chiếu ban đầu ngày 27/12/2026.** D01–D10 giữ nguyên. Phép thử V1 ở trên đã triển khai một phần hai đề xuất đầu. Các số bên dưới chỉ thuộc ba lượt cũ. [Kết quả ba lượt Gemini](../../../reports/vee-gemini.md) · [132 dòng theo câu](../../../reports/vee-gemini.csv) · [Kế hoạch đo](plan.md#đối-chứng-gemini).

**Đề nghị giữ Vee V2 cục bộ cho hồ sơ người dùng.** Đã gọi được embedding và LLM thật bằng tiếng Việt. Dense đáng thử tiếp khi có nhiều tài liệu để chọn. Chưa chứng minh người xem được lợi khi thêm bước sinh vào một câu đã có sẵn hướng dẫn hợp lệ.

| Khâu | Đã kiểm được | Còn thiếu để quyết định |
|---|---|---|
| [001 · Điều phối](../001-agent-orchestration/spec.md) | OR-T1–T3 đã chạy trên localhost. Trong 24 ca m20 có 21 phiên từ upload đến chốt và trace, 2 ca luật, 1 ca hợp đồng. | C4 bị chặn trên HTTP và giao diện vì bỏ cả K17 lẫn K22 làm mất điều kiện hỏi Q16. OR-T4 thiếu bằng chứng đủ 28 nhóm, đo thời gian và thẩm định độc lập. |
| [005 · Chọn nguồn](../005-agent-knowledge-base/spec.md#truy-hồi-tiếng-việt) | Trên 38 câu có đáp án, Dense đúng vị trí đầu 33 câu, BM25 22, RRF 28. Dense tìm đủ nguồn trong top 3 cho cả 38 câu. | Ba cách tìm theo chữ đều trả ứng viên cho 6/6 câu ngoài phạm vi. Bộ chọn theo dữ kiện có sẵn đã khớp nhãn cả 44 câu. Chưa đo lợi ích tăng thêm của Dense. |
| [006 · Trả lời](../006-agent-response-templates/spec.md#trích-dẫn-với-gemini) | Đã gọi Gemini thật và giữ hướng dẫn Rule khi lỗi. Số câu trích qua kiểm tăng từ 10/16 lên 13/16 rồi giữ ở 13/16. | 9/48 lượt gặp HTTP 503, 3/48 bị loại ở K07. Chỉ 9/16 câu qua kiểm cả ba lượt. Chưa đo đúng nghĩa, đủ ý và dễ làm theo. |
| 007 · Thời gian và chi phí | P95 embedding trực tiếp giảm từ 818 xuống 702 ms. Chi phí ước tính từ số token đã đo của ba lượt là 0,0071972 USD. | P95 đầu cuối máy chủ tăng từ 2,88 lên 5,05 giây. Số câu qua kiểm trước 3 giây giảm từ 13 xuống 5 trên 16. Thiếu phí của 9 lượt 503 và thời gian đến lúc người xem đọc được kết quả. |
| [D10 · Kiểm tra mã](../review-rag-llm-ci.md#kết-quả-ci-của-bản-tổng-hợp) | [CI của b98a447](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52018821330) đạt 656 ca G2–G4. Ba lượt trên `660ea36` đều đạt 655/656. | G4 trượt cả ba lượt, hai lần ở `authorized` và một lần ở `simulated`. Chưa rõ thao tác gây lỗi. CI chưa đo hiệu năng. |

### Điểm quyết định

- **Khi đã có thẻ đúng**, Vee dùng hướng dẫn cục bộ. Trong demo, mỗi VERIFY chỉ có một nguồn hợp lệ. Gemini chọn câu trong nguồn ấy. Cần so với cách hiện trực tiếp hướng dẫn cùng nguồn và cùng hành động.
- **Khi kho thật sự thiếu thẻ**, demo không có đoạn được phép để gửi. AUTO_MISS của m20 diễn giải từ dữ kiện đã xác nhận bằng FLEX_V1 giả lập. Chưa có phép thử Gemini trên đường này. Không chuyển lỗi tìm kiếm, thu hồi hay thiếu dữ kiện thành lý do gọi sinh.
- **Khi người xem cần dừng**, 003 quyết định PAUSE trước tra kho và mạng. P1 độc lập, Shadow chỉ ghi nội bộ, 001 giám sát ngay trong phiên. Việc chốt, đọc lại hay sửa dữ kiện không cấp thêm lượt.

### Thứ tự đề xuất

1. **Cô lập lỗi K07 và độ trễ.** Giữ nguyên nguồn, câu hỏi và mô hình. So trích nguyên văn với chọn mã câu rồi máy chủ dựng lại câu. Báo riêng lỗi dịch vụ, lỗi kiểm nguồn và số trả đúng kịp thời. Dừng phương án nếu phải nới kiểm nguồn mới tăng tỷ lệ trả.
2. **Đo giá trị của truy hồi trên tập khó hơn.** Thêm tình huống VERIFY có nhiều nguồn cùng hợp lệ, nguồn gần đúng nhưng sai thời điểm và không có câu trả lời. Khóa dữ kiện, quyền và nhãn trước khi chấm. Chỉ giữ bước tìm bằng vector nếu cải thiện so với cùng đầu vào, gồm cả phương án bỏ bước này.
3. **Chấm ích lợi đối với người xem.** So mù với bản cục bộ trên cùng ca, kể cả khi Gemini lỗi. Chỉ cân nhắc kết nối hồ sơ nếu đạt điều kiện [đánh giá độc lập](independent.md), quyền dữ liệu, an toàn và thời hạn của 001. Chưa có phép đo nào ở đây cho phép bật Gemini cho người dùng.

Giữ riêng nghiên cứu trên bộ giáo dục được phép. Không mở thêm monitoring, tầng giả lập hoặc dịch vụ Supervisor. Deploy, ML/DL và ASR/OCR để sau.

## Phạm vi đánh giá chung

[EV-01–04 · Nhãn độc lập, phiếu khảo sát và chỉ số](evaluation-review.md) vẫn chờ thực hiện trên tập độc lập. Bộ bài tập Gemini ở trên chỉ dùng cho DEV_ONLY.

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
