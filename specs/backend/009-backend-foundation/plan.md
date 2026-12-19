# Kế hoạch backend 009 · Nền lưu trữ và giao dịch

`009-backend-foundation` · 18/12/2026 · [Yêu cầu](spec.md) · [Căn cứ](research.md) · [Công việc](tasks.md)

## Summary

T021–T024 bổ sung [hợp đồng API/web, thông báo hạn lưu, receipt và phục hồi cô lập](integration.md). Migration m11 cộng hai bảng điều khiển policy/recovery, snapshot bất biến và metadata xóa; backfill theo lô có thể tiếp tục. Giữ nguyên ENG03 v4.4 và các migrations cũ. Chỉ nghiệm thu trên dữ liệu tổng hợp; không triển khai agent, training hoặc phát hành model.

Bắt đầu bằng một luồng xuyên suốt với hai tài khoản thử, một clip dựng, lưu kết quả một lần, đọc lịch sử và xóa. Đưa quyền sở hữu vào trước upload. Chuẩn bị hợp đồng phiên và thử bằng chuỗi sự kiện cố định. Không phụ thuộc vào agent, nhà cung cấp diễn giải hoặc đợt huấn luyện đang chạy.

## Technical Context

- Bản đã kiểm theo [runbook](../../../backend/RUNBOOK.md) dùng Python 3.12, FastAPI với Pydantic, SQLAlchemy 2, Alembic, PostgreSQL 15.14, pytest và httpx2 theo backend/uv.lock. Dùng PostgreSQL thật trong kiểm đồng thời. Không suy hành vi khóa từ cơ sở dữ liệu giả.
- Trên mẫu, một luồng nền chạy worker và dọn trong tiến trình API. Khi nối 010 tách worker suy luận khỏi HTTP. Kho tệp riêng ngoài web root, khóa tệp ngẫu nhiên, lưu ID nội bộ. Có thể thay thư mục riêng bằng kho đối tượng qua giao diện put/read_range/delete/stat. Chỉ giữ metadata và tham chiếu trong DB.
- Trên mẫu, hàng chờ 16, probe tối đa 5 giây và decode 10 giây. Mục tiêu thử 3.000 ms theo 03 cần kiểm riêng khi có gói 010. Bắt đầu với một worker trên thiết bị đích. Đo tải 1/2/4 worker trên cùng fixture, báo p50/p95 từ tiếp nhận đến kết thúc, thời gian chờ, lỗi và dung lượng đỉnh. Chỉ tăng số worker khi đủ bộ nhớ và phép đo cho thấy cải thiện. Đây là cấu hình thử.
- Kiểm đầu vào MP4/MOV/WebM, ≤31.457.280 byte, ≤30.000 ms, diện tích ≤4096 × 2304 pixel. Cô lập decode, có giới hạn thời gian, bộ nhớ và dung lượng tạm. Không đưa tệp thật vào thử trước khi có cơ chế dọn đã được kiểm.

## Constitution Check

| Nguyên tắc | Kiểm trước thiết kế | Điều kiện nghiệm thu sau thiết kế |
|---|---|---|
| Quyền dữ liệu | Mẫu có quyền, nhận diện tách khỏi Git | [Quyền và xóa](lifecycle.md), DB07–09 |
| P1 độc lập | Chỉ nhận đối thoại sau kết quả cuối | Ghi một lần, kiểm hai worker, replay và sửa sau chốt, DB02–05 |
| Tái lập | Định danh gói và cờ synthetic | Đối chiếu tất cả pin khi đổi gói hoặc KB, DB06 |
| Hợp đồng và quyền | [HTTP](contracts/http.md) giữ v4.4 | Kiểm quyền đối tượng và CT01–09 trước bật phần mở rộng |
| Nghiệm thu theo bước | Chia nền, tích hợp, thí điểm | Ghi kết quả từng ca, không dùng fixture thay bằng chứng thật |

Đối chiếu sau thiết kế không cần ngoại lệ hiến chương. Xem [bằng chứng theo từng lớp](../contract-tests.md).

## Project Structure

Đặt mã trong [backend/app](../../../backend/README.md), giữ các module hiện hữu. HTTP chuyển schema sang lệnh nghiệp vụ. Module phụ trách nghiệp vụ xác định quyền và ranh giới giao dịch. Lớp lưu trữ nhận khóa và ghi trong giao dịch đó. Adapter inference chỉ nhận tệp và bundle đã kiểm. Không truyền phiên, quyền hoặc tự khai sang adapter.

| Điểm đặt dự kiến | Trách nhiệm ghi | Phụ thuộc cho phép |
|---|---|---|
| access, analysis, history, jobs | Danh tính, intent gửi, R, lease, biên nhận, lịch sử | Quyền, kho tệp và metadata bản ghim |
| inference, evidence | Kết quả kỹ thuật và xuất xứ đoạn | Tệp đúng R, gói đã ghim, lease hiện hành |
| content_events, verification, decision_policy | Sự kiện có nguồn, phiên, fact, quyết định và chốt | Đọc P1, phiên bản ghim và quyền hiện hành |
| feedback, feedback_review | Phản hồi mã, đóng góp và review theo revision | Chốt, phân công, quyền. Tách reviewer tri thức khỏi case_reviewer |
| knowledge_sources, knowledge_review, knowledge_releases | Nguồn, kiểm thử, duyệt, xuất và thu hồi | Mã theo nhóm, tài liệu được phép. Không truy cập phiên cá nhân |
| model_registry, monitoring | Gói, sự kiện và tổng hợp | Đọc bản chiếu đã lọc, không sửa kết quả cũ |
| storage, migrations, tests | Giao dịch, kho tệp, migration, kiểm tích hợp | Dùng chung hạ tầng, không sao chép quy tắc quyết định |

## Thứ tự phát triển

| Đợt | Mốc và ranh giới | Cần chứng minh trước khi nối tiếp |
|---|---|---|
| A · Nền | 009 + 004 + 001 trên mẫu | Kiểm quyền, ghim, ghi một lần, lịch sử và xóa. |
| B · Mẫu | 002 dùng nguồn dựng, 005 ghép tại máy, 008 thu số đo | Ca 03 bỏ hỏi, timeline thống nhất, đo riêng synthetic. |
| C · Suy luận | 010 + 001 T003, sau đó 005 và 002 theo nguồn hỗ trợ | Đối chiếu trên clip có quyền. Không mở upload cá nhân chỉ vì đã tái lập điểm. |
| D · Mở rộng | 003 thủ công, 006 nội bộ, 007 khi có chuyên viên | Kiểm thu hồi, hạn, bản ghim và quyền theo từng chức năng được mở. |
| E · Thí điểm | 008 và operations/001 | Đối soát số liệu, tải, phục hồi, hồi quy và điều kiện dừng. |

Xem [thứ tự và điều kiện](../README.md). Có thể kiểm 005 bằng fixture trong lúc chờ training. 002 dùng bản mặc định có phiên bản trước 003.

## Giao dịch, đồng thời và khôi phục

1. **Nhận tệp** · Cấp trace_id trước tiếp nhận. Kiểm danh tính, stream vào vùng tạm có hạn, tính hash, kiểm container thật, PTS, thời lượng, diện tích. Dành R trước decode của worker. Không giữ giao dịch khi tải lên. Từ chối thì dọn tạm, không xếp việc.
2. **Chấp nhận** · Kiểm trùng trước kiểm đầy hàng. Khóa bộ đếm dung lượng hàng chờ theo pool, giữ chỗ và ghi R, chủ, pin, manifest tệp, biên nhận, outbox trong cùng giao dịch. Đọc gói và KB từ cùng ảnh nhất quán. Cạnh tranh khóa unique thì rollback bên thua, đọc lại biên nhận, thu hồi tệp tạm thừa. 202 sau commit. Nếu crash sau ghi object trước commit, bộ quét mồ côi dọn theo hạn.
3. **Worker** · Claim lô nhỏ theo tuổi bằng khóa dòng và SKIP LOCKED, ghi generation và lease rồi commit. Heartbeat chỉ gia hạn lease hợp lệ. Chạy inference ngoài giao dịch. Hoàn tất khóa lại R, kiểm generation, hạn, state, deleted_at và hash gói. Ghi predictions, P1, căn cứ, trạng thái, outbox nguyên tử. Bên thua không được cập nhật P1. Không công bố kết quả trước commit.
4. **Cập nhật hồ sơ** · Thứ tự khóa chung R → S nếu cần → consent_heads → review → nhóm đóng góp theo ID. Thao tác bỏ qua khóa không cần dùng vẫn giữ thứ tự. Kiểm phiên bản sau chống trùng. Thực hiện [quy tắc phiên](contracts/context.md). Luồng KB khóa con trỏ theo môi trường và locale, kiểm lại quyền nguồn trước đổi bản. Không giữ khóa khi gọi mạng hoặc dựng index.
5. **Outbox** · Worker nền nhận sự kiện sau commit, giao ít nhất một lần. Consumer ghi consumer_receipts cùng thay đổi nội bộ. Với tác dụng bên ngoài dùng khóa sự kiện ở bên đích hoặc đối soát trước thử lại. Lỗi tạm thử lại có giới hạn và tăng thời gian chờ, lỗi vĩnh viễn cô lập, báo số lần và tuổi sự kiện. Worker đọc lại trạng thái nguồn trước tác động. Không dùng outbox thử lại EXPLAIN.
6. **Theo dõi** · Tách trace từng attempt khỏi R. Theo dõi tuổi job cũ nhất, lease mất, retry, bản ghi trùng, hàng xóa quá hạn, tỷ lệ lỗi theo gói và tỷ lệ thiếu kênh. Không ghi nội dung riêng. Dừng nhận thật khi không thể bảo đảm kiểm quyền hoặc dọn đúng hạn.

## Migration theo khả năng

[Mô hình đích](data-model.md) mô tả toàn bộ vòng đời. Không cần tạo mọi bảng ở lần khởi tạo đầu.

| Bước | Thêm và kiểm |
|---|---|
| M01 | Chủ, phiên đăng nhập, vai trò, cấu hình hạn, registry, bản ghim mặc định, R, receipt và outbox. Đủ quan hệ tối thiểu cho release mặc định. |
| M02 | Lease, tài sản, stream, prediction, P1, bằng chứng, audit, xóa. Kiểm từ CSDL rỗng đến US1 và xóa. |
| M03 | Consent theo từng mục đích, phiên xác minh, câu đã hỏi, lượt, proposal, fact, quan hệ phụ thuộc, snapshot, chốt, phản hồi, góp mã. Chỉ kiểm bằng dữ kiện dựng. |
| M04 | Nguồn, duyệt, thành phần release, kiểm thu hồi, review và chỉ mục tra cứu. Bổ sung bảng ngân sách khi có mốc diễn giải. Không cấp quyền công cụ agent. |
| M05 | Siết quyền ghi, quan hệ cùng chủ và chống vòng phụ thuộc. |
| M06 | Kiểm hạn tài sản, trạng thái, nguồn đồng ý và chỉ mục. Đây là mốc đã kiểm cục bộ. |

Với CSDL cũ, kiểm kê phiên bản và số dòng trước khi chuyển. Thêm cột cho phép rỗng, backfill theo lô có checkpoint từ nguồn có bằng chứng. Thiếu chủ, phiên bản hoặc quyền thì cô lập, không suy từ hash, không cấp đồng ý và không gán KB hiện tại cho dữ liệu cũ. Đọc song song, so số hồ sơ từng chủ, P1, revision, khóa ngoại mồ côi và thu hồi. Khi sai khác bằng 0 trên tập đủ điều kiện mới siết ràng buộc rồi chuyển adapter. Giữ schema cũ qua cửa sổ quay lui đã thỏa thuận. Khi lỗi, ngừng ghi mới, quay lại bản đọc tương thích, đối soát sổ xóa. Không đảo migration bằng cách xóa lịch sử. Thử nâng cấp lần hai, ngắt giữa lô và khôi phục bản sao trước khi nghiệm thu.

## Phần còn mở sau m06

- US4 · So schema sinh từ app với bản gốc và [hợp đồng bổ sung](contracts/http.md). Kiểm request lẫn response thực tế, gồm xác thực và lỗi. Không suy hành vi từ phép so tĩnh.
- US3 · [Vòng đời](lifecycle.md) quy định thông báo, trạng thái dọn và phục hồi. Kiểm thất bại kho thật trong môi trường cô lập. Giữ chứng từ ngoài bản sao đem phục hồi.
- Dùng migration mới khi cần. Xác nhận riêng phạm vi nền đã đo và phần đọc ghi dịch vụ ở mốc chủ trì.
