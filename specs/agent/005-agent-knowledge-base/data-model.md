# 005 · Dữ liệu và ràng buộc

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M005](../metrics.md#m005) · [Đọc 40 thẻ](catalog.md)

Tra cứu cục bộ theo release, locale, phạm vi, action và mã đã xác nhận. Loại sai quyền, hết hạn, bị rút, thiếu requires, có blocks hoặc sai actions trước khi xếp priority tăng dần. Không nâng từ khóa thành bằng chứng. Một thẻ chính có thể kèm tối đa một thẻ bổ trợ khác ý, cùng hành động và nguồn tương thích. Khi có AUTH ưu tiên bảo vệ bí mật. Đã thực hiện thì ưu tiên bước xử lý sau sự cố. Không dùng hướng dẫn lặp bước đã hoàn tất. Không tìm được thẻ thì dùng mẫu cục bộ và nêu đúng giới hạn. HINT thiếu đúng một dữ kiện chỉ được đề nghị ứng viên đã vượt 004. Không dùng HINT như căn cứ.

CONTACT_NEW, AGREEMENT_CHANGED, CHECK_SAME, CHECK_DENIED lấy từ cặp key/value có xác nhận. CHECK_COMPLETE khi đã xác nhận hoặc phủ nhận độc lập. Q08 AI_IMAGE hoặc AI_VOICE tạo AI_DECLARED. Chỉ có DUB, NARRATION hoặc STAGED tạo OTHER_DECLARED. Không suy DUBBED. MONEY_SENT dùng khi PAY hay khoản FIRST thực sự đã chuyển một phần hoặc toàn bộ, SECRET_SHARED và APP_INSTALLED cần DONE đúng hành động. Không suy PAY từ FIRST. K14 hiện đòi PAY, nếu chỉ có FIRST thì dùng hướng dẫn giới hạn cho tới khi duyệt thẻ. NO_AUDIO cần trạng thái thiếu kênh có căn cứ. SYNC không đủ điều kiện cho K02 nếu thiếu DUBBED.

Mẫu crawl dành cho giai đoạn sau thử nghiệm nền, chỉ ghi kỳ vọng theo sự kiện tổng hợp, không chạy mạng. Khi triển khai phải ghi source, URL chuẩn, thời gian kiểm, HTTP status, hash và ref trước/sau, phiên bản parser, quyền và lý do chuyển trạng thái. TEST_R3–R7 chỉ mô phỏng quyền nội bộ. Tất cả nguồn ở đây là REFERENCE_ONLY, mọi thẻ DRAFT, không chuyển nhà cung cấp.

## Thẻ trả về khi chạy local

API chiếu `id`, `version`, `title`, `guidance` và `references[]` từ chính bản TEST_R8 đã ghim. Mỗi phần tử `references` có `id`, `publisher`, `title` và `url` HTTPS của bài gốc. Khi một nguồn mẫu bị thu hồi, các thẻ phụ thuộc và toàn bộ link của chúng bị ẩn. [Hợp đồng và ví dụ](sample-integration.md).

## Cặp mẫu và JSON Schema 2020-12

| Tập | Số dòng | Hợp đồng |
|---|---:|---|
| [claims](samples/claims.json) | 40 | [claims.schema.json](contracts/claims.schema.json) |
| [sources](samples/sources.json) | 80 | [sources.schema.json](contracts/sources.schema.json) |
| [cards](samples/cards.json) | 40 | [cards.schema.json](contracts/cards.schema.json) |
| [intake](samples/intake.json) | 7 | [intake.schema.json](contracts/intake.schema.json) |
| [crawl](samples/crawl.json) | 8 | [crawl.schema.json](contracts/crawl.schema.json) |
| [release](samples/release.json) | 6 | [release.schema.json](contracts/release.schema.json) |
| [review_register](samples/review_register.json) | 40 | [review_register.schema.json](contracts/review_register.schema.json) |
| [gap_intake](samples/gap_intake.json) | 27 | [gap_intake.schema.json](contracts/gap_intake.schema.json) |
| [gap_queue](samples/gap_queue.json) | 6 | [gap_queue.schema.json](contracts/gap_queue.schema.json) |

Gói vee-review/0.4 chỉ dùng duyệt nội bộ. Không đưa trực tiếp vào API. Kiểm thêm điều kiện liên tệp, tính duy nhất và nguồn tại [bộ kiểm tĩnh](../validate_review.py).

## Bảng trạng thái và lưu vết

| Sự kiện | Kết quả | Khi nào được dùng |
|---|---|---|
| NEW, CHANGED | QUARANTINE rồi REVIEW khi kiểm được quyền | Chỉ được tra cứu sau khi bản mới qua kiểm và phát hành |
| UNCHANGED | NOOP, cập nhật lần kiểm | Giữ giới hạn hiệu lực cũ, không tự gia hạn |
| REMOVED, REVOKED | HOLD hoặc PURGE khẩn cấp | Chặn ngay nguồn và các câu phụ thuộc, chỉ dùng thẻ thay thế đã duyệt |
| DENIED, INJECTION | SKIP hoặc QUARANTINE | Không đưa vào truy hồi hoặc câu lệnh mô hình |
| TRANSIENT | BACKOFF | Bản cũ chỉ dùng trong hạn còn quyền |
| FEEDBACK | GRANTED mới cho rà chủ đề | Chỉ dùng chung sau đối chiếu nguồn khác và duyệt như DOCUMENT |

Khóa nội dung là (source_id, canonical_url, body_hash, parser_version). Mỗi mệnh đề có source_ref, locator, valid_from, valid_until, locale, scope, allow_display, allow_provider và release_id. Theo dõi quan hệ từ mệnh đề đến bản thẻ, chỉ mục, bản trả lời và cache để thu hồi có chọn lọc. Dòng thiếu trường quyền mặc định bị từ chối. TEST_R4 chỉ cho kiểm logic chọn thẻ. Tham chiếu [quản lý tri thức backend](../../backend/README.md) trước khi triển khai.

**Ví dụ xuyên suốt**. Trong kịch bản lịch sử TEST_R4 đã có RECOVER, một người chọn DEPOSIT. Ghi FIRST vào đúng yêu cầu và tra K05 của bản ghim mà không gọi LLM. Nếu họ đồng ý đóng góp, chỉ gửi mã chủ đề về phí trả trước để người biên tập xét. Khi nguồn HELP01 thay đổi, tạo bản chênh lệch. Nếu không còn hỗ trợ khẳng định cũ, tạm khóa K05, rút câu dẫn và dùng mẫu VERIFY nếu không còn căn cứ phù hợp khác. Kiểm nguồn mới và duyệt thẻ sửa trước khi phát hành. TEST_R7 vẫn chặn K05. Nếu người dùng rút DEPOSIT, tính lại FIRST trong hồ sơ, giữ nguyên P1 và ngân sách đã dùng.

## Vòng kiểm chứng ngày 21/12

Mọi thẻ có một claims khớp ID và version. revision_note ghi thay đổi, references liên kết từng nguồn tới ngày đăng nếu có và nhóm phát ngôn. checked_on trong claims là ngày rà nội dung cho thẻ. checked_on của sổ nguồn có thể mới hơn nếu tài liệu được dùng lại. Nhóm trùng phải đếm một lần. Không coi hai đường dẫn là hai phép xác thực độc lập.

R7 là bản đối chứng của R8. K01–K16 dùng phiên bản 6 trong bộ soạn. Các bản TEST_R3–R6 là tập quyền giả lập chạy hồi quy trên dữ liệu hiện hành, không phải kho bản phát hành bất biến. Trong môi trường thật phải ghim cả (id, version) cùng hash. Không dùng R4 để vượt sổ thu hồi của R7.

NO_AUDIO cần NO_TRACK thực sự. AUDIO_PRESENT hoặc AUDIO_UNREADABLE loại K12. SYNC_INVALID, NO_AUDIO hoặc CHANNEL_MISSING đều chặn K02 và K13. K02 ưu tiên khi có xác nhận thay giọng, K13 không suy ra lồng tiếng. MONEY_SENT chặn hướng dẫn trước chuyển. SECRET_SHARED chặn K06 và ưu tiên K15. Khi biết đã làm một việc thì loại bước lặp ở cả lời dẫn, thẻ bổ trợ và bản diễn giải.

## Liên kết QB-C.2

Sổ nền gồm 53 nguồn, trong đó có hai tài liệu tham khảo thêm cho Q15, NEWS19 và US06. Hai mục này không tạo thẻ KB mới. Q16 cần K17 hoặc K22, Q17 cần K21, Q19 cần K18. So thẻ thắng theo toàn bộ tín hiệu và quy tắc chặn trong cùng phiên bản. Khi K21 đã thắng, không hỏi Q19 chỉ để thêm K18 có ưu tiên thấp hơn. Không tự thêm một thẻ vào bản phát hành khi người dùng bổ sung ngữ cảnh.

## Áp dụng theo nghĩa sự kiện ENG03

Kiểm đích và loại thao tác trước khi nhận thẻ. APP chỉ do chia sẻ màn hình không đủ điều kiện dùng K07, K19 hoặc K20 về cài đặt. Khác tên ở Q04 không tự chứng minh sai bên nhận. Chỉ dùng K08 theo nội dung đã biên tập nếu có căn cứ độc lập đúng tình huống của thẻ. Khi thiếu, giữ hành động của 003 và dùng mẫu trung tính. Kiểm thử riêng bản nền và bộ cũ QB-C.2.

### Tình huống kiểm thẻ theo phạm vi

[TEST_R7 trong 33 ca dựng](../acceptance44.md) chỉ chấm thẻ chính. EXPECTED_RECIPIENT_DIFF là cờ thử về căn cứ độc lập cho khác bên nhận dự kiến, không phải HINT hay sự kiện mới của policy. Q04 YES đơn độc không được tạo cờ này. Kiểm cài đặt trước K07, K19 và K20 kể cả khi có tên dịch vụ. Không trộn thẻ từ hành động khác. Quyền nguồn, khớp đoạn trích và tính tương thích thẻ bổ trợ vẫn phải kiểm riêng.

## R8 · Phân quyền

`review_register` ghép từng phiên bản thẻ với claims và họ nguồn. Thu hồi luôn thắng bản ghim. [Điều kiện và thứ tự chọn thẻ](release-r8.md).

`gap_intake` là luồng sự kiện mô phỏng trước lọc, chỉ để kiểm. `gap_queue` biểu diễn trạng thái nội bộ theo chủ đề, mốc sự kiện và cửa sổ 30 ngày. Không lấy trường kỳ vọng làm đầu vào bộ lọc. [Quyền, ngưỡng và cách tính lại](gaps.md).

## Bằng chứng tra cứu

[D08 đã duyệt](retrieval-contract.md) · [Bộ đọc dùng cho AUTO_MISS](../../../backend/app/vee/retrieval.py) áp dụng hợp đồng dưới đây trên dữ kiện giả lập. Không thêm trường công khai. Không lưu bản sao tài liệu trong hồ sơ.

Trong bản thử, `ReleaseProof.digest` định danh năm tệp mẫu và `lineage` nối ý với mã, họ nguồn, vị trí, ngày kiểm và hash **bản ghi nguồn mẫu**. Chưa có byte gốc, hash đoạn gốc hay chứng từ cấp quyền thật. Mỗi biến thể dùng `sample_kb_digest` riêng, tính từ bản danh mục, phạm vi TEST, ngôn ngữ vi, mã biến thể và danh sách thẻ được loại từ đầu. Phiên V2 cũ dùng định danh cũ.

Khi lưu phiên mới, `state.auto.lookup` chỉ giữ biên nhận đủ điều kiện trong `vee_session_versions`. Biên nhận có hash phạm vi, mã trạng thái và lý do, mã các thẻ đã chọn, số liệu đối chiếu, mốc kiểm và hash nội dung biên nhận. Không lưu thân thẻ. Mỗi giao dịch kiểm lại quyền và thu hồi trên bản ghim trước khi dùng lại. Biên nhận hỏng hoặc thiếu chỉ dẫn tới tra lại nếu còn quyền. Lỗi đọc và trạng thái chặn không được dùng lại.

| Trường | Ràng buộc |
|---|---|
| ReleaseProof.digest | Hash bản phát hành đã duyệt, gồm phiên bản thẻ, điều kiện, phạm vi và liên kết nguồn. Ghim theo phiên, không thay giá trị khi rút quyền |
| ReleaseProof.lineage | Mỗi ý trỏ đến ít nhất một bản nguồn, họ nguồn, vị trí, hash đoạn, điều kiện quyền và thời hạn theo chính sách. Không để trống căn cứ duyệt |
| LookupProof.scope | Khóa nội bộ gồm tổ chức, hồ sơ gốc, action_ref, hành động, luật, bản KB, ngôn ngữ, mục đích, tiến độ, bản dữ kiện liên quan và phiên bản hiệu lực quyền |
| LookupProof.audit | Bằng chứng nội bộ theo bản ghim. Ghi số ứng viên dự kiến, đã xét, dấu kết thúc đọc, kết quả so tập khóa và phân bố lý do. Không biết số dự kiến thì để thiếu và chặn NO_CARD |
| LookupProof.complete | Boolean. Chỉ đúng khi tập dự kiến và tập đọc khớp cả khóa lẫn phiên bản, không trùng, không thiếu, kết thúc đọc thành công. Điều kiện cần của NO_CARD |
| LookupProof.checked_at | Mốc UTC kiểm quyền và danh sách thu hồi gần nhất. Mỗi lần sử dụng phải kiểm lại. Không suy quyền từ tuổi cache |
| LookupProof.reused | Boolean. Chỉ đúng khi có kết quả còn hiệu lực cùng khóa và đã kiểm lại. Không gán đúng cho thử trên bản sao hoặc lỗi |

Giữ [Lookup.status và Lookup.reason của 001](../001-agent-orchestration/data-model.md#ràng-buộc-điều-phối-lần-3). Thiếu bằng chứng của phiên cũ không tự nâng thành NO_CARD. Không đưa các trường trên vào trace công khai.
