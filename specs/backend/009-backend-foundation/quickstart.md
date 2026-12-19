# Kiểm thiết kế và nghiệm thu sau triển khai

18/12/2026 · [Plan](plan.md) · [19 ca 004–008](../contract-tests.md) · [Bộ ENG03](../../../tests/README.md). DB01–DB12 và CT01–CT09 là tiêu chí đích. Xem [phạm vi đã kiểm và các phần còn chờ](../../../reports/backend-009-004.md).

## Kiểm tài liệu ngay bây giờ

**T021–T024** · [Tích hợp và giới hạn](integration.md) · [Báo cáo kiểm thử](../../../reports/backend-009-completion.md). Chạy từ gốc bằng Python backend hiện có: `python -m pytest backend/tests tests/contracts -p backend.tests.contract_probe -q`. Bật `VETRA_BROWSER_TEST=1`, `VETRA_DEV_BROWSER_TEST=1` và đặt `CHROMIUM_PATH` để chạy thêm các luồng Chromium. Build frontend trước khi kiểm HTTPS. Plugin ghi kiểm kê HTTP không chứa payload vào `artifacts/backend-009/contract-coverage.json`; số thao tác được gọi không đồng nghĩa tất cả chức năng đã được cấp phép mở. Không chạy Alembic hoặc các lượt DB test đồng thời.

Chạy từ gốc repo bằng PowerShell 7. Script kiểm vị trí và tệp đầu vào. Kết quả không xác nhận hành vi DB hay HTTP.

```powershell
$env:SPECIFY_FEATURE_DIRECTORY = 'specs/backend/009-backend-foundation'
./.specify/scripts/powershell/check-prerequisites.ps1 -RequireSpec -RequireTasks -Json
```

## Chuẩn bị bộ thử

Dùng riêng PostgreSQL thử nghiệm trống, kho tạm không chia sẻ, đồng hồ giả và worker có điểm dừng trước commit. Chạy migration từ rỗng và từ bản cũ dựng sẵn. Hai kết nối độc lập đồng bộ tại điểm tranh chấp. Tắt mạng tới provider, đo số kết nối ra ngoài. Không lấy clip cá nhân. Dùng mẫu A, B cùng tổ chức, C tổ chức khác, O vận hành, R và S chuyên viên, K duyệt tri thức.

Thiết lập theo [runbook](../../../backend/RUNBOOK.md). Các lệnh sau kiểm một phần T001–T020. Bộ thử phải tự tạo namespace riêng và từ chối DSN ngoài môi trường test.

```powershell
python -m pytest -q backend/tests/test_foundation.py
python -m pytest -q backend/tests/test_context_store.py backend/tests/test_retention.py
python -m pytest -q tests/contracts
```

## Ma trận lưu trữ

| Ca | Thao tác và điểm gây lỗi | Điều kiện đạt |
|---|---|---|
| DB01 · SC-01 | A gửi hai lần cùng khóa, một lần khóa mới, B gửi cùng byte. Dùng khóa cũ với byte khác. Thử chèn FK bằng chứng của B vào A. | 3 hồ sơ, 3 ghim, 3 job. Khác nội dung 409. DB chặn FK chéo. B và C không thấy hồ sơ A. |
| DB02 · SC-01 | Dừng worker 1 sau suy luận. Cho hết lease, worker 2 hoàn tất. Khởi động lại worker 1, thử sửa điểm bằng tài khoản ứng dụng. | Một P1, một kết quả cuối, ghi trễ và UPDATE bị chặn. B1/B2 thiếu hiệu chuẩn cho điểm null. NONE/ABSTAIN vẫn mở xác minh được. FAILED không mở. |
| DB03 · SC-02 | Chạy từng hàng [ca 01](contracts/context.md), đóng kết nối và đọc lại sau mỗi hàng. Thử chèn dữ kiện vào lúc PENDING. | version 6, revision 4, chốt 2 và 4. P1 mẫu 0,79 giữ nguyên, 0 gọi ra ngoài, không ghi khi pending. |
| DB04 · SC-02 | Ca 10 xác nhận DUBBED rồi sửa UNKNOWN. Dựng F1 → F2 → F3 và F4 độc lập, rút F1. Thử phụ thuộc vòng. | UNKNOWN khác NO, không hạ điểm. F2 và F3 mất hiệu lực cùng F1, F4 giữ. Một snapshot mới, không có chu trình. |
| DB05 · SC-03 | Hai tab gửi khác mã cùng version. Dừng sau ghi lượt trước commit, thử lại cùng mã, thử đổi payload, lặp finalize sau mất phản hồi. | Một bên thắng, bên kia 409. Không sót lượt khi rollback. Gửi lại đúng không thêm hiệu ứng, sai payload 409. Chỉ một chốt và một sự kiện chốt. |
| DB06 · SC-04 | A mở ca 14 trên R1. Bật R2 có K05 và đổi gói riêng. Mở ca mới, rút K05, rollback. Thử mở lại cả hai. | Bản cũ giữ pin. Ca mới lấy trọn bộ mới. Không áp lại thẻ, câu hay alias đã rút, cả khi replay. |
| DB07 · SC-04 | Cho từng scope riêng, hai reviewer cùng claim, rút media giữa Range, sửa sau chốt lúc resolve. | Chỉ người được giao đọc phần còn quyền. Tối đa một kết quả. Thao tác thua không thể ghi lên bản mới. |
| DB08 · SC-05 | DELETE trong khi worker chạy. Làm kho tạm mất kết nối, phát lại event, khôi phục backup trước xóa rồi thử mở. | Kiểm thông báo hạn trước gửi. Khóa đọc ngay. Phân biệt 202 với VERIFIED. Chủ thấy trạng thái dọn bị chặn, B không thấy biên nhận. Dọn lỗi có cảnh báo. Dọn xong không còn đối tượng của A, B nguyên vẹn. Môi trường phục hồi bị khóa đến khi đối soát. |
| DB09 · SC-05 | Tiến đồng hồ qua hạn tệp, phiên rồi hồ sơ. Thử cấp lại quyền, gửi lại thao tác, truy vấn trước hạn và đúng tại hạn. | Hết hạn tệp không mất tóm tắt. Phiên hết hạn không nối lại. Hết hạn hồ sơ chặn đọc và lên lịch dọn. Không gia hạn ngầm. |
| DB10 · SC-06 | Gửi 3 hồ sơ, 4 lần chốt, 2 timeout cùng một hồ sơ, lặp một event_id. Cài chuỗi đánh dấu riêng vào tên tệp, văn bản, cookie thử. | Đúng 3/4/2/1 ca ảnh hưởng, không trùng. Không tìm thấy chuỗi trong log, outbox, trace, bản xuất hoặc biên nhận. |
| DB11 · SC-01 | Worker outbox chết sau giao trước đánh dấu. Phát lại cùng event_id. Chèn lỗi giữa lưu R và lưu outbox. | Consumer chỉ tạo một hiệu ứng. Không có job mồ côi hoặc thông báo cho giao dịch rollback. |
| DB12 · SC-01, SC-05 | Ngắt migration giữa lô, chạy lại hai lần. Có hồ sơ cũ thiếu chủ và bản đã xóa. Thử quay lại adapter trước. | Đủ dữ liệu hợp lệ, không nhân đôi, không đổi P1, quyền thiếu bị từ chối. Không hồi sinh dữ liệu đã xóa. |

## Ma trận hợp đồng bổ sung

| Ca | Thử | Kết quả cần kiểm |
|---|---|---|
| CT01 | Gọi trực tiếp bằng cookie vào API bearer, gửi sai realm hoặc thiếu CSRF ở lớp web | 401 hoặc 403 phù hợp. Health và ready cũng yêu cầu bearer và vai trò user |
| CT02 | Đọc Session gốc và context trong hai lần khác version, gửi quick bằng ID cũ | Schema gốc không thêm trường. Tải lại, không ghi câu sai |
| CT03 | Tạo phiên MANUAL_ONLY. Ở phiên khác skip câu 1, stop câu 2, tải lại, bổ sung thủ công. Thử vượt ngân sách ở phiên thứ ba | Phiên đầu chốt được với 0 câu. Stop khác skip, không hỏi thêm sau dừng, vẫn sửa được. Không có lượt chủ động thứ 4. Thử thêm AUTH trực tiếp, ca 03 mặc định có 0 câu và PAUSE |
| CT04 | Mở sửa đúng bản, lặp cùng khóa và gửi lại bằng revision cũ với khóa mới | Chỉ một lần mở sửa. Lệnh mới sai bản bị chặn. Lịch sử có đúng bản cha |
| CT05 | Tạo ca mới giữa hai trang. Dùng lại cursor với chủ hoặc bộ lọc khác | Thứ tự ổn định với tập ban đầu, cursor sai phạm vi bị từ chối |
| CT06 | Chốt góp mã hai lần, mở sửa, chốt lại, rút rồi phát lại chốt cũ | Tối đa một đóng góp. Sau rút số đóng góp bằng 0, không bật lại |
| CT07 | Rút ngay trước chốt có version quyền cũ và khi worker đang đọc. Thử chốt cũ không có header | 409 cho version cũ, không lộ mã. Client cũ chỉ chốt, không tự cấp quyền |
| CT08 | So application/json với định dạng ops-v2, thử mất heartbeat và cửa sổ trống | Bản gốc hợp schema, bản mở rộng có partial, mẫu số, số đo rỗng là null |
| CT09 | Gửi case_ref chứa chuỗi kiểm riêng, đọc danh sách và tải tóm tắt | Chỉ có alias server, không lộ đầu vào. Đổi alias không mở quyền |

Ghi từng dòng vào reports/acceptance.md khi chạy thật, kèm mã ca, commit, phiên bản migration, fixture hash, vai, thiết bị, thời gian, expected, actual, trace đã lược và trạng thái. Chặn tích hợp nếu truy cập chéo, thay P1, dữ liệu hồi sinh, nguồn bị rút vẫn dùng được hoặc có cuộc gọi sinh nội dung trong mốc nền.

## Bổ sung sau kiểm mẫu

Chạy [HTTP01–03](contracts/http.md) cho SC-07 của phần đã bật. Đối chiếu [tình trạng theo lớp](../contract-tests.md) trước khi ghi đạt. T021–T024 bổ sung DB12 với dữ liệu m10 theo lô/dừng/chạy lại, DB08–09 với pg_dump/restore cô lập và kho filesystem thật; CT08 kiểm JSON gốc, ops-v2 và 406. [Báo cáo](../../../reports/backend-009-completion.md) ghi các lượt kiểm và giới hạn. Không dùng kiểm kê schema thay cho hồi quy HTTP hoặc dùng diễn tập tổng hợp để kết luận production.
