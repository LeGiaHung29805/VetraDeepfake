# Ma trận nghiệm thu dịch vụ 004–008

**003 T001–T006** · SC-01–05 đã kiểm bằng PostgreSQL và HTTPS với nguồn tổng hợp: scan/dedupe/lease, duyệt độc lập/version/test, publish cạnh tranh/quyền bị rút, pin/thu hồi/rollback và 100 đóng góp không tự xuất. [Bằng chứng](../../reports/knowledge-management-workflow.md), test_knowledge_workflow.py và test_release_integrity.py; chưa nghiệm thu nguồn thật/chỉ mục ngữ nghĩa/tải lớn.

[Hợp đồng](contracts-v2.md) · [Kiểm thêm 12 ca lưu trữ và 9 ca hợp đồng](009-backend-foundation/quickstart.md) · ID01–05 đã kiểm qua FastAPI với PostgreSQL. Các ca còn lại mới kiểm một phần ở tầng lưu trữ. Xem [biên bản](../../reports/backend-009-004.md). Kiểm từng nhóm trước khi mở chức năng tương ứng. Không bắt các luồng mẫu độc lập chờ đủ 19 ca. Dùng người dùng A và B, người vận hành O, chuyên viên R và S, người duyệt tri thức K. Tạo hai hồ sơ khác chủ cùng digest và một phiên đã hết hạn. Mỗi hàng phải lưu trace_id đã lược, trạng thái thực và so sánh với mong đợi.

| Mã | Chuẩn bị và thao tác | Kết quả cần kiểm |
|---|---|---|
| ID01 | Đăng ký tên trùng sau chuẩn hóa, thử gửi role=operator | Từ chối, không tạo vai trò đặc quyền |
| ID02 | Đăng xuất rồi dùng cookie cũ, thử gọi chéo miền nhân viên | Phiên cũ 401. Không mở dữ liệu nhân viên |
| ID03 | B đọc hoặc ghi quyền hồ sơ A bằng mã chính xác | 404, không sinh biên nhận |
| ID04 | A chỉ cấp training, sau đó cấp media hai lần với cùng khóa | Training không mở media. Chỉ một biên nhận cho lần cấp media |
| ID05 | Hai cửa sổ gửi thay đổi khác nhau cùng expected_version | Một bản ghi thắng, bản còn lại 409, không ghi đè |
| EV01 | Đổi asset_id giữa hai hồ sơ cùng tệp, yêu cầu ảnh hoặc Range | 404. Kiểm liên kết hồ sơ, không dựa vào digest duy nhất |
| EV02 | R đọc video khi đã nhận ca, A rút media giữa hai Range | Hủy luồng, không cấp thêm byte. Chat chỉ đọc được nếu có quyền riêng |
| EV03 | Tệp dị bản, thiếu tiếng, sync_valid=false, đoạn vượt biên | Từ chối ghép sai, trả lý do thiếu kênh, không sinh đoạn giả |
| EV04 | Đọc 1 byte đầu rồi yêu cầu byte quá cuối | 206 đúng Content-Range, sau đó 416 |
| OP01 | O tìm theo mã người dùng và xuất JSON sau hai lần chốt | Một hồ sơ có hai revision. Chỉ các trường cho phép, không lộ đường dẫn hay lời thoại |
| OP02 | Duyệt trang tiếp theo sau khi phát sinh ca mới cùng thời điểm | Cursor cùng snapshot không bỏ sót, không lặp ca. Không dùng lại cho tổ chức khác |
| RV01 | Tạo trùng cùng revision, R và S cùng nhận | Một ca đang mở, một chuyên viên thắng, bên thua 409 hoặc 404 theo phạm vi |
| RV02 | R đang xử lý, K và O thử tải video, S thử ghi kết luận | Không ai trong ba người này đọc được nội dung hoặc ghi thay R |
| RV03 | R gửi kết quả hợp lệ rồi gửi lại cùng khóa | Một phản hồi và một thông báo. Không đổi P1, trạng thái CLOSED, không đọc lại media |
| RV04 | A sửa câu trả lời hoặc xóa khi R đang viết nhận định | Hủy yêu cầu cũ. Không cập nhật revision mới từ yêu cầu cũ. Ca xóa không còn trong danh sách |
| RV05 | Chủ rút chat nhưng còn media rồi rút media cuối cùng | Chat đóng ngay, media ban đầu còn mở, sau đó yêu cầu bị hủy bất kể training |
| MO01 | 3 ca, 4 lượt chốt, 2 timeout cùng ca, phát lại một event_id | 3 ca, 4 lượt chốt, 2 timeout, 1 ca ảnh hưởng, không cộng sự kiện lặp vào mẫu số |
| MO02 | Độ trễ 100, 200, 600 ms và một bản thiếu | P95 = 600 ms, n = 3. Khi không còn số đo thì trả null |
| MO03 | Ngắt heartbeat, gửi sự kiện synthetic vào cửa sổ thật | Đánh dấu partial, giữ mốc quan sát cuối, loại synthetic, không tự đổi gói |

## Cách đọc trạng thái

Ô [x] xác nhận đúng phần việc ghi trong task. Dùng PLANNED cho kế hoạch, IMPLEMENTED khi có mã, TESTED_SYNTHETIC khi đã kiểm bằng mẫu, TESTED_INTEGRATION cho luồng tích hợp đã kiểm có ghi rõ nguồn, VALIDATED_REAL cho phép đo trên dữ liệu thật được phép trong phạm vi công bố. Với từng ca ghi PASS, FAIL, NOT_RUN hoặc BLOCKED kèm lý do. Không cộng các đợt chạy hồi quy thành số ca khác nhau.

| Phạm vi | Đã có bằng chứng | Phần còn mở và chủ trì |
|---|---|---|
| 009 + 004 | [36 ca nền](../../reports/backend-009-004.md), ID01–05, quyền và lưu trữ trên PostgreSQL | DB08–09 và DB12 đầy đủ, HTTP01–03, CT08, khôi phục ngoài bộ ba bảng thử. 009 T021–T024 |
| 001 + 004 | [45 ca đợt 001](../../reports/acceptance.md), biên MP4, hàng đầy, job và quyền qua HTTPS | 001 T003, T008–T009. A03 trên đường thật, A20 tải 1/2/4 và mất DB |
| 002 | [58 ca đợt 002](../../reports/acceptance.md), luật, phiên, sửa và chốt trên mẫu. A04 đã kiểm PAUSE | [T007 và CT03 đã kiểm trên mẫu](../../reports/acceptance.md). T008 chờ nguồn thật. A15 hoãn |
| EV01–04 | [005](../../reports/acceptance.md) đã kiểm EV01 phần metadata, EV03, A06 và ghép cục bộ qua HTTPS | EV01 phần đọc byte, EV02, EV04 và hủy luồng chờ quyết định lưu media. Đo thật chờ 010 |
| OP01–02 | [006 T001–T006](../../reports/backend-006-pagination.md): snapshot trùng mốc/backdate, keyset, cursor ràng buộc quyền/bộ lọc, xuất chín trường và frontend HTTPS | TESTED_SYNTHETIC; SC03–04/A21/CT05/CT09, giới hạn và vai trò kép. Chưa đo tải sản xuất |
| RV01–05 | [007 đã kiểm bằng PostgreSQL và HTTPS](../../reports/backend-007.md): chủ, chuyên viên, cạnh tranh, outbox và bản chốt | Triển khai dùng chat đã xác nhận; RV05 dùng adapter media dựng. Byte EV02/EV04 vẫn theo 005 |
| MO01–03 | [008 qua dịch vụ và Chromium](../../reports/backend-008.md): 3 ca/4 chốt/2 timeout/1 ca lỗi; nearest-rank, thiếu nguồn và tách synthetic | A20 2/4 worker, mất DB dưới tải, IN07 và operations/001 đầy đủ chưa chạy |
| IN01–07 | PLANNED | [010](010-inference-integration/quickstart.md) chờ gói và tập đối chiếu. Tách kiểm kỹ thuật khỏi cho phép thí điểm |

Ghi theo mã mốc, task, SC và mã ca, phiên bản, môi trường, thiết bị, nguồn hoặc hash được phép, vai, kỳ vọng, kết quả, trạng thái và bằng chứng đã lược vào reports/acceptance.md. Trace chỉ áp dụng khi có yêu cầu dịch vụ. Danh mục [DB/CT](009-backend-foundation/quickstart.md), [HTTP](009-backend-foundation/contracts/http.md) và [ENG03](../../tests/README.md) là các bộ riêng.

### 003 US3 · Bộ thủ công

[Báo cáo lịch sử US3](../../reports/backend-003.md): A09/A12–14, DB06 và SC-06 qua nguồn tổng hợp, pin R1/R2, P1=0,62 không đổi, thu hồi thẻ/nguồn, quyền/tổ chức, ca dương/âm, lỗi hash/nguồn và hai publisher đua head. UI người dùng/vận hành qua HTTPS và kiểm mất nội dung sau thu hồi. Scan/proposal/publish trực tuyến đã được kiểm thêm trong [đợt US1/US2](../../reports/knowledge-management-workflow.md); index bên ngoài và dữ liệu thật còn NOT_RUN.
