# Backend/003 · Quy trình quản trị tri thức US1–US2

19/12/2026 · Nhánh `feature/knowledge-management-workflow`, từ develop `742ca0d`. Yêu cầu triển khai T001–T006 lần này mở quy trình từng hoãn khi làm US3. [Báo cáo và kiểm thử](../../../reports/knowledge-management-workflow.md) · [OpenAPI đầy đủ của luồng](contracts/knowledge-workflow.openapi.json) · [Schema manifest](contracts/manual-manifest.schema.json). Phạm vi kiểm chứng là TESTED_SYNTHETIC; adapter nguồn thật chưa cấu hình.

## Phân quyền và hợp đồng

Giữ nguyên request, response và vai trò của 12 thao tác Knowledge/feedback trong ENG03 v4.4. Thêm bốn đường độc lập để giao diện có dữ liệu chi tiết và quá trình dựng có giới hạn rõ ràng:

| Thao tác mở rộng | Quyền | Ý nghĩa |
|---|---|---|
| GET A/knowledge/workspace | editor/reviewer/publisher/operator | Nguồn, thẻ, tài liệu đã lược theo quyền, báo cáo, scan, feedback, bản phát hành và head |
| PUT A/knowledge/sources/{source_id} | editor | Sửa quyền/hạn hoặc ngừng nguồn bằng expected_version |
| PUT A/knowledge/proposals/{card_id} | editor | Sửa bản nháp bằng expected_version; bắt buộc duyệt lại |
| POST A/knowledge/build | publisher | Dựng artifact ngắn hạn từ các thẻ đã được duyệt |

A là `/api/v1/admin`. Đường gốc dùng STAFF bearer; alias `/web` dùng cookie STAFF cùng nguồn, từ chối Authorization. Ghi qua web cần Origin hợp lệ, X-CSRF-Token và Idempotency-Key; bearer trực tiếp cho phép thiếu Origin nhưng từ chối Origin sai nếu được gửi. Kiểm lại phiên, tổ chức và vai trò ở mỗi lệnh, kể cả replay. Không nhận actor/org/role từ body. Kết quả riêng có Cache-Control private, no-store; lỗi dùng Error. Trả 404 khi tài nguyên thuộc tổ chức khác, 409 khi version/hash/head hoặc điều kiện duyệt đã đổi.

Editor và reviewer được đọc bản nháp/tài liệu chờ duyệt của tổ chức. Publisher/operator chỉ thấy nội dung thẻ APPROVED/PUBLISHED và tài liệu đã qua riêng tư; phần còn lại chỉ có metadata. Nguồn bị ngừng/hết hạn/thu hồi làm ẩn nội dung phụ thuộc; thẻ đã thu hồi không trả bản nháp. Quyền hiển thị được quyết định trên server; ẩn nút trên frontend chỉ hỗ trợ thao tác.

Mọi lệnh ghi có khóa chống lặp theo chủ thể, đường dẫn, phương thức và hash body. Cùng khóa/body trả receipt cũ; khác body trả 409. Sự kiện chỉ giữ kết quả nhỏ phục vụ replay, không lưu lời chat hoặc bản sao nội dung nguồn.

## Nguồn, quét và khử trùng

Registry bổ sung tổ chức và public_id cho ku_sources hiện có; ID lưu được đặt namespace theo tổ chức. Bắt buộc quyền dùng có tham chiếu, scope và hạn còn hiệu lực. Mỗi nguồn chọn feed_id đã đăng ký trong catalog, không nhận URL để tải tùy ý. Bản này chỉ có `fixture-guidance-v1` trên host tổng hợp `fixtures.vetra.invalid`, không mở mạng. Cờ provider_allowed được lưu nhưng không kích hoạt gọi nhà cung cấp.

Scan HTTP chỉ đưa job bền vào DB và trả 202. Worker claim bằng FOR UPDATE SKIP LOCKED, lease 60 giây, tối đa ba lần claim. Adapter chạy ngoài giao dịch. Khi lưu phải so generation/lease, actor editor hiện hành, version nguồn và checkpoint gốc. Document, proposal và checkpoint được commit cùng giao dịch; worker cũ không thể ghi sau khi mất lease. Thu hồi quyền giữa fetch và commit làm cả trang thất bại. Lỗi chỉ lưu mã, không lưu response nguồn hoặc exception riêng.

Một trang tối đa 20 document; external_id tối đa 120 ký tự theo danh mục, text tối đa 4.000 ký tự, cursor tối đa 200. Hash revision tính trên nội dung đã lược. Dedupe cứng bằng (source_id, external_id, revision_hash); lần quét lại chỉ tăng duplicate. Fingerprint NFKC/casefold/bỏ dấu câu giúp nhận dạng gần trùng theo quy tắc xác định, chưa phải tìm tương đồng ngữ nghĩa. Nội dung có email/số điện thoại được thay bằng `[ĐÃ LƯỢC]` trước lưu và chuyển QUARANTINED, cũng như tài liệu gần trùng; không tự tạo thẻ từ phần cách ly. Regex này không thay thế kiểm riêng tư của reviewer.

Scan sạch tạo đề xuất PENDING_PRIVACY có provenance document/revision. Khuôn đề xuất hiện tại dùng bộ mã K05 tổng hợp để kiểm quy trình; cần biên tập và duyệt trước dùng. Đăng ký nguồn mới không tự thu thập hoặc phát hành. Quét lại cùng tài liệu không sinh thêm đề xuất.

## Biên tập, riêng tư và kiểm thử

Chuỗi trạng thái: PENDING_PRIVACY → DRAFT → APPROVED → PUBLISHED; reviewer có thể REJECT hoặc RETURN_DRAFT. PRIVACY_PASS xác nhận tài liệu đã lược và người duyệt độc lập. Người đang là editor của thẻ không được tự rà/duyệt, kể cả được cấp cả hai vai trò. Ghi editor_id/reviewer_id phía máy chủ; sửa nội dung đổi editor sang người sửa, tăng version, xóa privacy reviewer, test_ref và approval.

Test là logic xác định trên mã dữ kiện, ví dụ ca dương `FIRST,PRESS`, ca âm `FIRST` hoặc `NONE`. Kiểm required/excluded và bộ action cố định; không gọi model, không coi alias là fact. Báo cáo bất biến gắn card_id, version, hash nội dung và ca dương/âm. Chỉ báo cáo đạt của chính version đang duyệt mới được APPROVE; bản cũ, thiếu ca âm hoặc ca âm cũng khớp đều bị chặn. Sửa thẻ đã duyệt bắt đầu lại toàn bộ chu trình.

Nguồn/document của bản nháp phải khớp source_id/document_id/revision_hash hiện có. Không nhập tài liệu của tổ chức khác. Một nguồn có thể chứa nhiều document, mỗi thẻ giữ đúng provenance riêng; không lấy trích đoạn của document đầu tiên làm bằng chứng cho cả nguồn.

## Dựng và phát hành nguyên tử

1. Publisher chọn tối đa 100 card đã duyệt và expected_current (`NONE` khi chưa có head). Giao dịch ngắn chụp version thẻ/nguồn, test, người duyệt, pointer và head version.
2. Dựng manifest workflow-v1, question bank và alias index ngoài giao dịch. Đây là chỉ mục mã/alias xác định, không phải vector search. Artifact được lưu riêng, gắn publisher/tổ chức, hết hạn sau 15 phút. POST build trả ba hash và test_ref là ID artifact.
3. Publish nhận body gốc v4.4, dùng test_ref trỏ artifact. Lấy khóa theo thứ tự install → head → nguồn; so lại expected_current và head version để chặn cả trường hợp pointer đã đi rồi quay lại. Kiểm publisher, nguồn/quyền/hạn/thu hồi, actor editor/reviewer, document, nội dung/test/version và ba hash ngay trước ghi.
4. Ghi release, manifest, thẻ đã duyệt, bank/index và đổi pointer trong một giao dịch. Lỗi ở bất kỳ kiểm tra nào không tạo release dở hoặc đổi head. Cùng manifest đã tồn tại được dùng lại theo điều kiện head hiện hành. Hai publish cạnh tranh cùng head chỉ có một lệnh thắng.

workflow-v1 dùng reader chung với manual-v1, bổ sung danh sách document theo nguồn và tham chiếu document trên thẻ. Bản thủ công cũ vẫn hash đúng: canonical payload không chèn các trường tùy chọn null mới. Không đổi các schema ENG03 gốc. App được INSERT thành phần khi publish, không được UPDATE nội dung immutable đã phát hành hoặc điểm P1; CLI US3 vẫn hoạt động với quyền publisher riêng.

Mỗi hồ sơ ghim release/question_bank/index tại admission. R1 tiếp tục đọc R1 sau khi head sang R2; recheck tạo hồ sơ mới theo luồng hiện có. MATCH cần dữ kiện xác nhận thỏa điều kiện; alias chỉ là HINT. Không sửa P1 hoặc dùng P1 để chọn hướng dẫn. Reader kiểm hash, hạn, nguồn và revocation mỗi lần phục vụ; sai/thiếu dùng mẫu cơ bản.

Revoke có CARD/SOURCE/RELEASE và expected_version. Overlay được áp dụng trên mọi release, kể cả alias và câu hỏi dẫn xuất. Rollback so expected_current và đổi head; không xóa revocation. FIRST tự khai độc lập vẫn tồn tại khi thu hồi thẻ gợi FIRST. UI đang mở tải lại định kỳ 15 giây/khi trở lại tab; server chặn nội dung ở lần đọc kế tiếp.

## Phản hồi và đóng góp

Reviewer xử lý feedback bằng event_id/expected_version/outcome, receipt chống lặp. Chỉ lấy metadata hợp lệ từ hồ sơ cùng tổ chức còn hạn; không nhân bản chat/media vào workflow. Editor thấy số nhóm chủ đề từ đóng góp còn đồng ý và còn hợp lệ qua bộ đọc consent hiện có. Cả 100 đóng góp cùng chủ đề vẫn chỉ là gợi ý nghiên cứu; candidate_id không phải card đã duyệt và không thể đưa thẳng vào build. Muốn dùng lại cần nguồn độc lập, riêng tư, test và reviewer khác editor.

## Database m10 và vận hành

Migration cộng thêm trên m09, tái dùng ku_sources/ku_documents/ku_cursors/ku_proposals/proposal_tests/knowledge_base/question_bank/ku_releases/ku_revocations và pin/head hiện có. Thêm năm bảng:

| Bảng | Mục đích và chỉ mục |
|---|---|
| knowledge_source_registry | Namespace tổ chức, public_id và connector; unique org/public_id, org/source_id |
| knowledge_scan_jobs | Hàng quét, lease/generation/attempt, checkpoint và số đếm; index queue/history/expiry |
| knowledge_workflow_cards | Bản nháp, provenance, privacy/test/published version; unique org/document, index history |
| knowledge_release_builds | Artifact tạm, hashes, captured references và head version; index expiry theo org |
| knowledge_workflow_events | Dấu vết thao tác và replay nhỏ, actor/aggregate/version; index history/expiry |

Tổng sau m10 là 68 bảng public, gồm 67 bảng ứng dụng và alembic_version. FK ghép registry bảo vệ nguồn trong tổ chức; actor lịch sử trỏ principal để không chặn chuyển tổ chức, còn quyền hiện hành được kiểm trong giao dịch. Hash DB lưu 32 byte. JSON có giới hạn kích thước; không lưu transcript, token, clip hoặc trọng số ở các bảng này.

Vai trò app chỉ cập nhật cột trạng thái/quyền/draft/head cần thiết. Worker chỉ được scan/document/proposal, đọc quyền hiện hành; không được cấp role hay publish. Purge dọn job sau 7 ngày, build sau 15 phút và event/replay workflow sau 8 ngày; manifest và provenance không bị dọn theo TTL job. Nâng tuần tự sau khi pytest DB kết thúc, sao lưu vetra ngoài Git và kiểm pg_restore --list trước nâng. Không tự seed STAFF, nguồn hoặc release trên database phát triển.

## Frontend và hướng mở rộng

`#tri-thuc` dùng KnowledgeDesk/knowledgeApi chung, đã nối HTTP thật qua cookie/CSRF: nguồn, scan/poll, sửa thẻ, riêng tư, ca dương/âm, duyệt, build/xác nhận publish, revoke, rollback, phản hồi và chủ đề. Khi 409 phải tải lại version; khi mất phiên xóa dữ liệu. Không lưu token/nội dung riêng trong localStorage. Các thư mục admin/sources/reviews/releases/feedback là ranh giới trách nhiệm; không nhân bản cùng workspace thành nhiều store.

Workspace dùng các truy vấn theo lô, REPEATABLE READ, tối đa 100 mục mỗi nhóm và 20 job gần nhất; trả truncated cho nhóm bị giới hạn. Chưa có cursor hay nghiệm thu tải corpus lớn. Giai đoạn tiếp theo thêm cursor ổn định và truy vấn phân trang theo chức năng, rồi tách worker scan theo tải mà giữ lease/generation/checkpoint và luật publish.

Adapter thật cần đăng ký riêng, quyền dùng hợp lệ, timeout/giới hạn tải, redaction và test theo nguồn. Chưa nghiệm thu crawl web, chỉ mục ngữ nghĩa, chất lượng hướng dẫn trên nguồn thật, vận hành đa worker hoặc external provider. Không triển khai agent và training trong thay đổi này. Giữ nhánh để người dùng review trước khi tích hợp; chưa commit/push/merge.
