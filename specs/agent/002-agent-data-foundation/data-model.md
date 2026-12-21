# 002 · Bằng chứng ML0 và phần mở rộng EE1

## Phần nền của ENG03_44

[20 bản ghi đầu vào](samples/evidence44.json) · [Schema](contracts/evidence44.schema.json) · [11 ca liên kết trong bộ đối chứng](../acceptance44.md)

Mỗi bản ghi thuộc đúng một case_id và action_ref. Đây là nhãn dựng trước lượt hỏi, đủ để kiểm việc đưa căn cứ vào luật. Không dùng chúng để đo chất lượng phát hiện từ video. Ràng buộc mẫu bổ sung cho hợp đồng sự kiện ở [đặc tả](spec.md).

| Trường | Nghĩa và điều kiện |
|---|---|
| event_id, evidence_ids, profile, extractor_version | ID sự kiện duy nhất, tham chiếu nguồn có trong hồ sơ dựng, phiên bản diễn giải và bản trích. Không suy quyền từ ID. |
| actor, target, action_ref | Bí danh theo hồ sơ. Khi các sự kiện đã được liên kết, giữ riêng người nói, đối tượng và việc được yêu cầu. Chưa rõ việc thì chưa cho ghép luật. |
| source, start_ms, end_ms, confidence | Không có mốc thì cả hai null. Có mốc phải đúng khoảng nửa mở và trong thời lượng khi có media. MANUAL là lời thoại nhập. SELF_REPORT không có mốc media, không có điểm. ASR, OCR trong mẫu chỉ là nhãn kênh giả lập. |
| label, aspect | APP cần INSTALL_REQUEST hoặc SCREEN_REQUEST. Nhãn khác dùng null. Ba nhãn tự khai MISMATCH, UNVERIFIED_ORIGIN, DUBBED không đến từ kênh media. SYNC chỉ từ phép đo. |
| polarity, status | Chỉ ACTIVE được xét. SELF_REPORT chỉ dùng YES, NO hoặc UNKNOWN. PENDING là mã dự kiến, chưa xác nhận. RETRACTED bị loại khỏi dữ kiện hiệu lực. QUOTED chỉ cho biết có nội dung. UNCERTAIN không tự nâng thành DIRECT. |

Bộ kiểm xác nhận thứ tự mốc, nguồn và phép chiếu vào D, N, Y, F theo từng việc. Cần kiểm riêng phân vai, sự tồn tại của đoạn, thời lượng thật, quan hệ nguồn và chất lượng từng kênh khi có video được phép. [Khác biệt nghĩa giữa các phiên bản](../acceptance44.md#compat) phải giải quyết trước khi nhập dữ liệu cũ.

## Năm kho thử EE1

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

[Tổng quan](spec.md) · [Danh mục dễ đọc](catalog.md) · [Năm kho](data-model.md) · [Nguồn](research.md) · [Tình huống](quickstart.md) · [Đánh giá](evaluation.md)

**Đang xem mẫu EE1.** Quy mô dữ liệu mở rộng đề xuất ở [hồ sơ dữ liệu](governance/DATASET_CARD.md). [Manifest và quyền truy cập](governance/DATA_SPLIT_PROTOCOL.md) quản lý nguồn, nhóm và tập bên ngoài các hợp đồng minh họa. Dữ liệu thật phải tách đầu vào với nhãn. Không nạp đáp án HOLDOUT vào EE1.

Mỗi kho có cặp JSON mẫu và JSON Schema Draft 2020-12. Khóa phiên bản gồm format, edition, kind và id. EE1 là gói duyệt nội bộ, chỉ dùng tiếng Việt và scope DRAFT_ONLY. Đổi nghĩa một mã phải tạo phiên bản mới, ghi thay đổi và phát lại bộ hồi quy.

| Kho | Mẫu | Schema | Quy mô | Kiểm tra chính |
|---|---|---|---:|---|
| 1. Event Dictionary | [events.json](samples/events.json) | [Schema](contracts/events.schema.json) | 12 mã | Định nghĩa, nguồn cho phép, đầu vào 003 |
| 2. Event Lexicon | [lexicon.json](samples/lexicon.json) | [Schema](contracts/lexicon.schema.json) | 52 nhóm, 174 biến thể | Biên từ, nhập nhằng, vai trò loại trừ |
| 3. Event Pattern Library | [patterns.json](samples/patterns.json) | [Schema](contracts/patterns.schema.json) | 22 mẫu | Mỗi mẫu kèm câu khớp và phản ví dụ |
| 4. Event Classification Dataset | [classification.json](samples/classification.json) | [Schema](contracts/classification.schema.json) | 110 câu | 11 ý × 5 nhãn × 2 câu |
| 5. Event Evaluation Dataset | [event_evaluation.json](samples/event_evaluation.json) | [Schema](contracts/event_evaluation.schema.json) | 52 tình huống | 60 quan sát, 65 kỳ vọng, có nhiều vai và nhánh đo |

[14 bản ghi ngữ cảnh](samples/context.json) và [schema ngữ cảnh](contracts/context.schema.json) phục vụ vòng đời tự khai đã có. Đây là dữ liệu nghiệp vụ tách khỏi năm kho biên soạn. [Sổ nguồn dùng chung](../005-agent-knowledge-base/samples/sources.json) cấp các mã nguồn. Xem [đối chiếu](research.md) để hiểu mức hỗ trợ từng nguồn.

## Cách đọc từng kho

**1. events** lưu name, boundary, include, exclude, gate, allowed và rule_input. gate là điều kiện ngữ nghĩa phải thỏa, không phải kết quả dự đoán. Chỉ bảy mã trong risk_inputs của 003 có luật hành động trực tiếp. RECOVER, REPOST và DISCLOSE có thể bổ sung nội dung, DUBBED và SYNC có giới hạn riêng. Không gộp các mã này thành điểm giả mạo.

**2. lexicon** lưu nhóm CUE hoặc EXCLUSION theo event. Chuẩn hóa NFC và so theo cụm từ nguyên vẹn. Từ loại trừ như “mã đơn hàng” chỉ chặn cách hiểu sai ở cụm tương ứng. Nếu cùng câu có cả mã đơn hàng và OTP, tách cụm rồi xét OTP riêng. Cùng một từ có thể thuộc nhiều mã. Không biến mọi lần khớp thành DIRECT.

**3. patterns** tham chiếu nhóm qua sequence có thứ tự trong một mệnh đề, max_gap là số đơn vị cách trắng tối đa giữa hai cụm kề nhau sau tách dấu câu. Mỗi mẫu EE1 cho phép tối đa 6 đơn vị, cần kiểm nghiệm. exclude trỏ tới nhóm loại trừ cùng mã. Mẫu khớp chỉ xuất CANDIDATE hoặc CONFIRM_ONLY. Kiểm cấu trúc match và counter độc lập với mô hình. Tổng hợp theo event, không đếm số mẫu trúng làm số bằng chứng.

**4. classification** là nhãn ngôn ngữ trên một ý trọng tâm, dùng cho phát triển. Có hai ví dụ cho từng cặp focus và label. source mô phỏng kênh, role mô tả người phát ngôn hoặc chữ hiển thị. MANUAL và SELF_REPORT là văn bản mẫu, chưa phải xác nhận nghiệp vụ. ABSENT chỉ có ở phía chấm. Không suy nhãn cho mã khác. family giữ các biến thể gần nhau trong một nhóm. Không biến tần suất cân bằng này thành ước tính tỷ lệ gặp ngoài thực tế. Đầu vào bộ mã hóa chỉ là text đã chuẩn hóa và ngữ cảnh được phép. Không đưa id, family, focus, role chuẩn, nguồn biên soạn, label hoặc trường đáp án vào đặc trưng. Mã EX_* và tên họ chứa đáp án. Khi đo cần ẩn chúng và xáo thứ tự bằng seed đã lưu.

**5. event_evaluation** chứa đầu vào observations và đáp án expected riêng. Trước khi chạy chỉ truyền quan sát được phép, loại reference, expected, expected_rule, reason, mã ca chứa tên sự kiện và thông tin nhóm biên soạn. Với bài kiểm thực sự tách vai, cũng ẩn role và action_ref chuẩn, chấm chúng ở đầu ra. Bộ thử có gắn sẵn vai và phạm vi chỉ kiểm các tầng sau. reference là lời chuẩn khi cần mô phỏng lỗi, tuyệt đối không dùng sửa ASR. Không nhận diện ý SYNC từ chữ. Với đoạn đo, outcome là kết quả giả lập đã phân ngưỡng từ bộ đo để kiểm khả năng tiếp nhận, không phải phép đo thật.

## Từ quan sát đến dữ kiện

| Trường trong bài thử | Ý nghĩa và ràng buộc |
|---|---|
| id, key, origin_ref | id là hồ sơ dựng, key duy nhất trong hồ sơ. origin_ref trỏ tới quan sát nguồn cùng hành động để gộp phụ đề. |
| channel, extractor, quality | Ghi phương thức, phiên bản giả lập và chất lượng. LOW hoặc MISSING không tự tạo bằng chứng dương. |
| start_ms, end_ms | Đoạn nửa mở, đầu không âm, cuối lớn hơn đầu. Tự khai để null. |
| role, action_ref | Bí danh và hành động trong hồ sơ. Khác bên nhận, thời điểm hoặc mục đích phải xét riêng. |
| measurement | Chỉ AV_MEASURE. Kiểm đúng đoạn, có người nói nhìn thấy được, có tiếng và phương pháp hợp lệ. Thiếu bất kỳ điều kiện nào thì NOT_MEASURED. |
| evidence, event, label | Khóa quan sát, mã và cực tính. SYNC để label null. |
| disposition | ACCEPT hoặc NEGATIVE lấy bằng chứng theo nguồn hợp lệ. QUOTED giữ lời dẫn. IGNORE bỏ ý vắng. ABSTAIN chưa đủ căn cứ. REJECT_SOURCE sai nguồn. AWAIT_CONFIRMATION chờ xác nhận. DUPLICATE không tính thêm. MEASURED là đo lệch, WITHIN_LIMIT là đã đo trong giới hạn. |
| expected_rule | Mã đại diện theo 003 trên các ý đủ điều kiện. null nghĩa là ca chỉ chấm trích xuất. Nếu cùng mức, dùng rank nhỏ hơn làm mã đại diện khi so mẫu, vẫn giữ từng hành động riêng. |

Khi triển khai, mỗi căn cứ phải liên kết request, revision, action_ref, evidence_id, nhóm nguồn, đoạn đo, loại kênh, phiên bản xử lý và cấu hình ngưỡng. Không nhận ID ứng viên hay nhãn từ client làm sự thật. Điểm tin cậy chưa hiệu chỉnh phải để trống ở trường xác suất. Mới nhập chữ tự do chỉ được đề xuất. CONFIRMED dương hoặc âm chuyển sang YES hoặc NO của 003, quan sát trực tiếp chuyển sang DIRECT hoặc NEGATED. Không có dữ kiện khác với lời phủ nhận.

## Chuyển từ bản cũ

Bản cũ dùng lexicon.json lưu 66 câu có nhãn. EE1 chuyển chúng sang classification.json, giữ mã EX_*, đổi group thành family, bổ sung nguồn và metadata. Ba câu EX_PAY_3, EX_AUTH_6 và EX_FIRST_6 đổi cách diễn đạt để dành nguyên câu gây lỗi cho bộ hồi quy. Thêm 44 câu. Từ EE1, lexicon.json chỉ chứa nhóm từ LX_*. Bên đọc phải kiểm edition trước khi nạp, không trộn hai định dạng. Không có migration cơ sở dữ liệu trong lượt duyệt này.

Trong context, khóa hiệu lực gồm request, action_ref, entry.key và revision. SET mở, REPLACE tham chiếu bản đang hiệu lực, RETRACT chỉ tới đúng bản cùng khóa. DISCLOSURE cho phép tập giá trị gắn chung lần chọn, thay trọn tập. Không phục hồi giá trị cũ sau rút. Cần lưu provenance và quan hệ phụ thuộc trong kho nghiệp vụ, các mã mẫu chỉ là định danh giả.

## Ngữ cảnh QB-C.2

Tám khóa mới có phạm vi hồ sơ. Chỉ Q13 và Q14 trong nhóm này có thể đồng thời ghi sự kiện. Khi sửa hay rút, chỉ bỏ căn cứ phụ thuộc đúng phiên bản câu trả lời. Giữ nguyên các quan sát độc lập.

| Khóa | Câu | Phạm vi |
|---|---|---|
| AUDIENCE | Q12 | Xác định có nên hỏi tiếp về yêu cầu cá nhân. Không tự ghi PAY, APP hoặc AUTH. |
| PAYMENT_REQUEST | Q13 | Ghi xác nhận PAY theo đúng giao dịch. Nếu đã có PRESS thì tính lại R02 ngay. |
| DEVICE_REQUEST | Q14 | APP chỉ có nghĩa mở liên kết hoặc cài ứng dụng. Không dùng câu này để xác nhận đã cài hoặc cấp quyền. |
| DEVICE_ACCESS | Q15 | Dùng lưu ý cục bộ theo loại quyền. Không suy APP, AUTH, đã cấp quyền hoặc đã mất dữ liệu. |
| CLAIMED_RELATION | Q16 | Chọn K17 khi không liên hệ được hoặc K22 khi chỉ biết trùng tên. Không dùng để xác thực danh tính. |
| FEE_PURPOSE | Q17 | Chỉ câu trả lời CLAIM_BACK cho phép xét K21. Không ghi FIRST hoặc đánh dấu giao dịch hiện tại đã chuyển. |
| CLIP_COMPARE | Q18 | Nêu giới hạn về lời nói, phần bị cắt hoặc chú thích. Không gán giả mạo, bản gốc, REPOST hoặc SYNC. |
| QR_CONTEXT | Q19 | Chỉ STORE cho phép xét K18. NONPAY tách mã khỏi yêu cầu PAY, không tự phủ nhận giao dịch. |
