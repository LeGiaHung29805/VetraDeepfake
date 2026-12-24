# Phiếu duyệt M01 · Vì sao Vee dừng hỏi khi P1 còn chờ?

**Đã duyệt và có [bản chạy lại ops-v3](../../../reports/vee-monitoring.md).** Mở **Sức khỏe dịch vụ → Ca mẫu → Vee V2 → Truy vết hồ sơ**, rồi chọn hồ sơ Vee đã chốt. Đối chiếu bảy câu dưới đây.

**Đối chứng localhost ngày 24/12/2026 với mã `f9b21e0`.** Vee trả PAUSE trước khi có kết quả kỹ thuật. Người xem chốt một lần. Cùng lúc, dashboard gốc đếm 0 lần chốt. Đây là sai lệch phạm vi nguồn, lệnh chốt đã được lưu.

[Đặc tả](spec.md) · [Cách đếm](data-model.md) · [Hợp đồng đề xuất](contracts/monitoring.md) · [Công việc sau duyệt](tasks.md)

## 1. Một hồ sơ, hai cách đọc

M01 là bí danh dùng trong tài liệu. Chạy bằng HTTP TestClient, PostgreSQL `vetra_test` với schema tạm, worker fixture và tài khoản operator thử riêng. Đã dọn schema sau phép thử. Không có đường dẫn mở lại hồ sơ sống. Không gọi dịch vụ ngoài. Không chạy mô hình, nhận dạng tiếng nói hoặc đọc chữ trên hình.

| Đối chiếu sau khi gửi lại lệnh chốt | Kết quả thực trên mã hiện tại | Trang 008 sau tích hợp cần thể hiện |
|---|---|---|
| Vòng đời | 1 hồ sơ, 1 COMPLETE. Trace 008 chỉ có ACCEPTED → START → COMPLETE | Giữ ba mốc trên, xen các bước Vee theo thứ tự quan sát |
| Chốt | Phiên FINALIZED v2. 008 trả `finalizations=0`, `finalized_cases=0`, `unfinalized_cases=1` | Trong nhóm Vee có 1/1 từng chốt, 1 hiện đã chốt (FINALIZED), 1 lượt chốt, 0 chưa từng chốt |
| Hội thoại | 1 lần phát Q01 và 1 câu trả lời được nhận | Chủ động 1/3, trả lời 1/1, bỏ qua 0, tự mở 0. PAUSE dừng hỏi |
| Kho | GET bổ sung trả K06. 008 trả `kb_matches=0` | 1 lần khớp trong lượt đọc bổ sung, 1 hồ sơ nhận thẻ. Không coi các lần hoãn là trượt |
| Shadow | Hai dòng đã lưu, revision 0 là NA và 1 là RANGE | 1 hồ sơ, 2 revision, 2 bản ghi, 1 bản có khoảng điểm. Không hiện trị số |
| EXPLAIN | Bảng lượt trống. 008 trả `explain_calls=0` cố định cho mẫu | Phiên này không thuộc thử nghiệm thanh toán. 0 đặt, 0 giao giả lập, 0 gọi ngoài theo điều kiện thử |
| Sức khỏe | `missing_sources=["api","worker"]` vì phép thử không phát heartbeat định kỳ | Hiện thiếu heartbeat riêng. Không kết luận worker chết hoặc phủ nhận COMPLETE |

## 2. Dòng thời gian để duyệt

**Sức khỏe dịch vụ → Ca mẫu → Vee V2 → M01** · Đã chốt · PAUSE · P1 đã gắn · Hỏi 1/3 · Thẻ gần nhất K06 · Có bản Shadow · Không đặt EXPLAIN.

Cột giữa là quan sát từ API và kho lưu hiện có. Cột phải là lời dự kiến trên màn hình operator. Số thứ tự mô tả thao tác thử, không phải thời gian đo. Không giả định thứ tự đồng hồ của các tác vụ nền. Các giá trị nhập trong hướng dẫn thử chỉ dành cho fixture.

| Mốc | Đã quan sát | Lời hiển thị đề xuất |
|---|---|---|
| 01 · Upload | Mẫu 01 được nhận, HTTP 202. Chưa chạy worker | Đã nhận hồ sơ mẫu. Đang chờ kết quả kỹ thuật |
| 02 · Mở phiên v0 | Chọn chủ đề AUTH. P1 PENDING, R13 → INSUFFICIENT, BASE_INSUFFICIENT | Chưa đủ căn cứ. Chọn chủ đề chưa xác nhận có yêu cầu chia sẻ bí mật |
| 03 · Hỏi | Q01, issue 0, chủ động 1/3. Chưa có thẻ trả về | Cần phân biệt tự nhập với chia sẻ. Chưa đủ căn cứ để kết luận kho thiếu thẻ |
| 04 · Shadow r0 | Có bản NA | Đã lưu. Chưa có điểm cho hành động này |
| 05 · Trả lời v1 | Lựa chọn mẫu READ được nhận. R01 → PAUSE, mẫu AUTH_NOW. P1 vẫn PENDING | Đủ căn cứ áp R01. Cảnh báo ngay, dừng hỏi chủ động. Đã dùng 1/3 |
| 06 · Hoãn tra | `knowledge_deferred=true`, chưa có thẻ trong phản hồi cảnh báo | Đã trả cảnh báo trước. Chờ đọc thẻ bổ sung |
| 07 · Shadow r1 | Có bản RANGE | Đã ghi khoảng điểm nội bộ. Hành động do R01 quyết định |
| 08 · Đọc bổ sung v1 | GET bổ sung trả K06, cờ hoãn về false. P1 còn chờ | Khớp K06 trên TEST_R8 theo điều kiện của việc đang xét. Không tạo câu hoặc phiên bản mới |
| 09 · Worker | START → COMPLETE. GET thường vẫn v1, ATTACHED, R01, cờ hoãn true | Đã gắn P1. Hướng dẫn giữ nguyên. GET thường chưa tra lại, không xóa lịch sử lần khớp |
| 10 · Chốt v2 | FINALIZED, revision Shadow vẫn 1. Cờ hoãn true. Không có bản m17 | Đã chốt lần 1. Phiên không ghim EXPLAIN_PAY_V1, hành động PAUSE. Không có đặt chỗ |
| 11 · Gửi lại | Cùng lệnh, cùng khóa. Vẫn FINALIZED v2. Chỉ có v0, v1, v2 | Dùng lại kết quả. Vẫn 1 lần chốt và 2 bản Shadow |

Không suy nguyên nhân của thẻ trống ở v0, thời điểm màn hình hiển thị, trạng thái cổng EXPLAIN đã chạy hay độ trễ từng bước từ những trường chưa có. Đặc biệt, ở M01 không có yêu cầu sinh. Không gán “lỗi sinh” cho phiên này.

### Bảy câu kiểm tra nhanh

| Câu hỏi | Đáp án đối chiếu |
|---|---|
| Khi cảnh báo, P1 đã về chưa? | Chưa. P1 gắn sau lượt tải K06 |
| Luật nào làm đổi hướng dẫn? | R13 sang R01 sau một câu trả lời |
| Vì sao hỏi rồi im lặng? | Q01 làm rõ ngữ cảnh. PAUSE chặn hỏi tiếp dù còn hai lượt |
| Kho có bị trượt khi cảnh báo không? | Chưa tra ở lượt cảnh báo. Lượt bổ sung khớp K06 |
| Shadow có điểm ở cả hai bản không? | Chỉ r1 có khoảng điểm. r0 là NA |
| EXPLAIN dừng ở đâu? | Ngoài phiên pilot, không đặt chỗ |
| Có bao nhiêu lần chốt? | Một lần ở v2. Gửi lại không tạo v3 |

**Đã duyệt** cách đọc trên, việc chỉ hiển thị trạng thái Shadow và cách tách nhóm Vee khỏi số cũ. Duyệt tài liệu không đồng nghĩa bật sinh tự động, phê duyệt phát hành hay gộp nhánh.

## 3. Tái lập bằng bộ kiểm hiện có

Theo [runbook](../../../backend/RUNBOOK.md), dùng môi trường backend có ffprobe, PostgreSQL thử cục bộ và bộ mẫu trong repo. Từ gốc dự án, chạy tuần tự trong terminal thử riêng. Không chạy Alembic khác đồng thời.

```powershell
$py = 'backend/.venv/Scripts/python.exe'
& $py -B -m pytest -p no:cacheprovider -q backend/tests/test_vee_early_pause.py backend/tests/test_vee_risk_shadow.py backend/tests/test_system_monitoring.py
```

Lệnh trên chạy các bộ đối chứng, không tự ghép M01. Để lặp M01, dùng chung **một** fixture `env` của [conftest](../../../backend/tests/conftest.py), giữ chặn mạng. Riêng M01 bật `VETRA_VEE_V2_SAMPLES`, `VETRA_VEE_V2_SAMPLE_KB`, `VETRA_VEE_RISK_SHADOW` và `VETRA_VEE_EXPLAIN_SIMULATION` bằng 1 trong tiến trình thử. Để `VETRA_VEE_PUBLISHED_KB` tắt. Trình tự đã dùng trong phiên kiểm độc lập như sau.

1. [new_uploaded_case](../../../backend/tests/test_vee_session_api.py) mặc định `01-voice.mp4`, rồi `open_session` với AUTH. Chưa gọi worker. [send](../../../backend/tests/test_vee_local_context.py) với `answer`, issue 0, lựa chọn mẫu READ. Không nhập mã bí mật.
2. Đọc cùng đường phiên thêm `?include_pause_knowledge=true` một lần. Gọi `run_once(env.worker)` một lần, GET thường, tạo `cmd_payload` cho finalize không kèm explain. POST hai lần **cùng** payload và headers đã tạo bằng `auth_headers`.
3. Kiểm phiên bản, cờ chốt, risk_revision, [history](../../../backend/tests/test_vee_risk_shadow.py) chỉ lấy revision và status, đếm m17. Dùng [staff và read](../../../backend/tests/test_system_monitoring.py) lấy overview với `synthetic=true` rồi lấy trace theo mã từ `case_traces`. Đối chiếu bảng 1. Sau triển khai lặp bằng hợp đồng mới. Không đưa cookie, ID thật hoặc snapshot vào biên bản.

**Hồi quy đối chứng ngày 24/12.** Ba tệp trên được chạy với cờ do fixture của từng bộ quản lý trong môi trường thử. Lần đầu 18 đạt, hai ca Shadow dừng ở bước tạo schema với lỗi PostgreSQL `tuple concurrently updated`. Chạy lại riêng `test_late_disabled_and_duplicate_callbacks` và `test_web_transaction_is_released_before_shadow` đạt 2/2. Đây là 20 ca hiện hữu, chưa kiểm ops-v3.

## 4. Ma trận sau duyệt · [Kết quả và giới hạn](../../../reports/vee-monitoring.md)

| Mã | Tác động thử | Kết quả yêu cầu |
|---|---|---|
| M02 | Hồ sơ cũ chốt 1, Vee chốt 2 lần có mở lại, Vee chưa chốt. Thử thêm ca chưa mở phiên | Đúng US2. Sau mở lại vẫn từng chốt, hiện chưa đóng. Thêm ca không tăng số phiên |
| M03 | Hai tab, stale 409, lặp POST, GET thường và GET bổ sung, Q07/Q11, SKIP, STOP, sửa và rút | Một lượt cho mỗi lần phát, không tăng khi sửa. Tách tự mở và chủ động. Không hoàn ngân sách |
| M04 | [OR-A01](../../../reports/vee-early-pause.md), giữ kho, P1 chờ/đã về/lỗi, căn cứ khẩn tới muộn | PAUSE trước nhả kho, không hỏi thêm, không sinh, P1 giữ nguyên. Đóng câu lỗi thời |
| M05 | Hoãn, MATCH, HINT, hai MISS, thu hồi, cách ly, hết hạn, sai pin, lỗi đọc, thiếu quan sát | Đúng từng dòng [hợp đồng kho](contracts/monitoring.md). Chỉ NO_CARD tính thiếu thẻ. K35 bị rút không thành NO_CARD |
| M06 | Tắt/bật Shadow, ghi muộn, hai việc, trùng, rút và mất m18 | Chỉ tính khóa đã lưu. Tách NA, BASE_ONLY, CONFLICT, RANGE, EXACT. Không dùng điểm cũ |
| M07 | [EX-01–14](../../../reports/vee-explain-acceptance.md), giữ trước giao, sai căn cứ, timeout, rút sau thành công | 1 đặt có thể 0 giao. Dự phòng đúng lý do. GET giám sát không cập nhật trạng thái, mốc dùng hoặc gọi ngoài |
| M08 | Khác tổ chức, hết phiên, mất vai trò, xóa, hết hạn, quyền thẻ thay đổi, phản hồi cũ đến trễ | Đúng mã lỗi, dữ liệu bị gỡ, 0 trường cấm. Sau purge không còn dòng con |
| M09 | Thiếu một nguồn, thiếu toàn DB, bản cũ, 201 dòng, trùng và lệch giờ, biên cửa sổ | Chỉ phần liên quan bị thiếu, DB mất trả 503. Có cờ cắt, thứ tự ổn định, không suy thời lượng |
| M10 | Đọc 10 lần, chuyển mẫu/thật, mất quyền giữa hai lần làm mới, so hợp đồng và giao diện cũ | Không đổi dữ liệu. Kiểm bàn phím, màn hình 360/768/1440 px, trạng thái cũ và fallback đúng phạm vi |
| M11 | Lỗi ghi quan sát, khôi phục giao diện cũ, đối chứng P95 ghép cặp | Không chậm PAUSE do chờ kho, không đổi nghiệp vụ. Đối chiếu riêng ngưỡng theo kế hoạch |

## Chạy lại T018–T023

Với Chromium, ffprobe và PostgreSQL thử theo runbook, dùng cùng một bản build trong suốt lần chạy HTTPS. Chạy từ gốc kho trong PowerShell. Các kiểm thử dùng schema tạm riêng và dọn sau khi trả kết quả. Không chạy song song với bộ tạo schema khác.

```powershell
$py = 'backend/.venv/Scripts/python.exe'
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
$env:VETRA_BROWSER_TEST = '1'
& $py -B -m pytest -p no:cacheprovider -q (Get-ChildItem backend/tests/test_vee_monitoring*.py).FullName backend/tests/test_vee_early_pause.py backend/tests/test_vee_session_api.py::test_two_tabs_only_one_command_and_duplicate_receipt backend/tests/test_vee_session_api.py::test_failed_job_has_no_p1 backend/tests/test_vee_local_context.py::test_q07_and_q11_do_not_displace_pause_or_consume_budget backend/tests/test_vee_risk_shadow.py backend/tests/test_vee_explain_acceptance.py backend/tests/test_vee_explain.py backend/tests/test_system_monitoring.py tests/contracts/test_monitoring_schema.py backend/tests/test_foundation_http.py backend/tests/test_browser.py::test_vee_monitoring_website backend/tests/test_browser.py::test_monitoring_website
$env:VETRA_RISK_BENCH = '1'
$env:VETRA_RISK_PAIRS = '160'
foreach ($pair in '00','01','10','11') {
    $env:VETRA_BENCH_OBSERVATIONS = $pair.Substring(0,1)
    $env:VETRA_RISK_POOL = $pair.Substring(1,1)
    & $py -B -m pytest -p no:cacheprovider -q -s backend/tests/test_vee_risk_benchmark.py::test_pending_pause
    if ($LASTEXITCODE) { throw "Kiểm tra lại cấu hình $pair" }
}
```

M09 dùng 5.001 hồ sơ và 50.001 quan sát trong PostgreSQL, kiểm lỗi mở kết nối bằng cách tiêm OperationalError vào ứng dụng thử. Không dừng PostgreSQL dùng chung. Ảnh chụp và kết quả tự động không phải số đo người duyệt của SC-01.

## Kiểm độ ổn định M11 sau T023

Cùng điều kiện với phần trên. Chạy tuần tự từ gốc kho, chọn tên đợt mới bằng chữ và số ASCII hoặc dấu gạch ngang. Dùng cùng máy và nguồn điện, giữ nguyên điều kiện chạy các vòng. Ghi lại mọi thay đổi tải nền. Không chạy thêm bộ tạo schema hoặc benchmark khi đang đo.

```powershell
$py = 'backend/.venv/Scripts/python.exe'
& $py -B scripts/vee_pause_stability.py stable --rounds 3
$gate = $LASTEXITCODE
& $py -B scripts/vee_pause_stability.py after --rounds 1 --probe
if ($gate -or $LASTEXITCODE) { throw "Đọc lại từng cấu hình, giữ cả kết quả vượt trần" }
```

Mỗi vòng chính gồm bốn phép so. Chữ số đầu của 00/01/10/11 là 0 khi so V2 với Shadow, 1 khi so tắt với bật ghi quan sát trên cùng Shadow. Chữ số cuối là 0 cho kết nối mới và 1 cho kết nối tái sử dụng. Xoay thứ tự cấu hình theo vòng. Trong mỗi phép so, dùng 5 cặp làm nóng và 160 cặp đo luân phiên thứ tự từng nhánh. Tiêu chí giữ nguyên mức tăng P95 tối đa 10% trên từng phép so. Bộ chạy tiếp tục ghi những cấu hình còn lại nếu có lượt vượt trần, kết thúc với mã khác 0 nếu có lỗi. Không dùng trung bình của các phân vị để xét đạt.

Kết quả ở `artifacts/vee-risk/<tên>/summary.json`, log từng lượt trong cùng thư mục và tệp cặp trong `artifacts/vee-risk/<tên>-<vòng>/`. Không ghi token, câu SQL hoặc tham số. Chế độ `--probe` chỉ chạy hai cấu hình kết nối mới, đếm lần đọc tệp cấu hình và thời gian SQL. Các phép đo có gắn thêm công cụ được báo riêng. Nếu cấp cấu hình bằng biến môi trường thì số lần đọc tệp có thể bằng 0.
