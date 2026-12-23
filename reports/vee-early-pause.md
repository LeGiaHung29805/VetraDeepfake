# Vee · M001-04 sau khi tách cảnh báo và thẻ

**Đạt trên mẫu ngày 23/12/2026** · [T001-5 và T001-6](../specs/agent/001-agent-orchestration/tasks.md#or-a01), OR-A01. Nhánh `fix/agent-001-early-pause` từ `develop` tại `e31c518`. Hai điều kiện được kiểm riêng. Cảnh báo không phụ thuộc việc tra thẻ và P95 bật Shadow không tăng quá 10% so với V2 cùng bản mã.

## Độ trễ trả PAUSE khi P1 đang chờ

| Kết nối | Số cặp | V2 P50 / P95 (ms) | Shadow P50 / P95 (ms) | Chênh P95 | Kết luận |
|---|---:|---:|---:|---:|---|
| Mới | 160 | 102,164 / 210,509 | 100,833 / 220,657 | +4,82% | Đạt |
| Dùng lại | 160 | 16,982 / 21,242 | 16,860 / 19,806 | −6,76% | Đạt |

[Số liệu từng lượt](vee-early-pause.csv) · [8 thành phần M001-04 theo schema 007](vee-early-pause-scorecard.json) · [Lần đo trước](vee-risk-p95.md).

[Benchmark](../backend/tests/test_vee_risk_benchmark.py) chạy trên Windows, Python 3.12.14 và schema PostgreSQL thử riêng. Dùng hồ sơ OTP 03 mới cho mỗi POST, đã có căn cứ. Bỏ 5 cặp làm nóng mỗi cấu hình. Đảo thứ tự bật/tắt theo cặp. Đo từ lúc nhận POST tại ASGI tới gói thân đầu tiên. Lấy phần tử thứ 80 và 152 sau sắp tăng trong 160 lượt mỗi vế. Chênh bằng 100 × (P95 Shadow / P95 V2 − 1).

Cả 320 cặp khớp phản hồi sau khi bỏ mã hồ sơ. Trong 640 lượt tính điểm, PAUSE đi cùng 0 câu chủ động, 0 lần chọn thẻ qua kho mẫu, 0 lượt sinh, P1 PENDING. Mỗi POST dùng hai lần lấy kết nối. Shadow ghi một bản sau phản hồi khi bật và không ghi khi tắt. Chưa đo độ trễ đầu cuối qua mạng thực hay trên người dùng. Không suy ra thay đổi tốc độ do Shadow từ dấu của chênh lệch.

## Đọc lại phiên với cờ EXPLAIN giả lập

[Đối chứng GET](../backend/tests/test_vee_explain_benchmark.py) trên cùng hồ sơ OTP khi P1 chờ, 100 cặp sau 5 cặp làm nóng. V2 có P50/P95 là 86,454/196,424 ms. Bật EXPLAIN giả lập cho 87,448/203,581 ms, chênh P95 +3,64%. Cùng hành động, không có lời sinh hay bản ghi đặt chỗ. Tách kết quả này khỏi POST mở phiên trong CSV và phiếu Shadow.

Đối chứng riêng với phiên thanh toán VERIFY, 100 cặp GET, P50/P95 từ 105,915/268,528 ms ở V2 sang 100,355/225,464 ms khi bật giả lập. Kiểm thêm 18 cặp chốt gồm thành công, sai căn cứ và timeout, 0 lần gọi ngoài. Các phép đo này không thay thế đánh giá chất lượng giải thích trên người xem.

## Cảnh báo có còn chờ tra thẻ không?

- [Trước sửa](../specs/agent/007-agent-evaluation/local-regression.md#pause-kb), API chỉ trả PAUSE khi nhả hàm đọc kho. Ca kiểm mới thất bại trên mã cũ ở điều kiện `PAUSE waited for the card reader`.
- [HTTP sau sửa](../backend/tests/test_vee_early_pause.py) dùng sự kiện đồng bộ. Với P1 chờ và đã gắn, phản hồi đầu hoàn tất trước khi hàm đọc thẻ chạy. Chỉ GET bổ sung bị giữ. Sau khi nhả, quyết định, P1, phiên bản và số câu không đổi. Kiểm thêm câu trả lời dẫn đến PAUSE, lỗi đọc kho, chốt và rút K35.
- [Kho có quyền giả lập](../backend/tests/test_vee_published_knowledge.py) vẫn mở được PAUSE trong lúc giữ khóa phát hành. Phiên ghim ID của bản đã commit, kiểm quyền lại trước khi trả thẻ. Đổi bản không làm đổi bản ghim. Rút D03 thì ẩn K35. Khác chủ nhận 404.
- [Chromium qua HTTPS](../frontend/tests/vee-v2.mjs) qua cả hai chế độ kho. Giữ lượt đọc bổ sung ở trình duyệt, kiểm chính lời dẫn PAUSE của phiên, 0/3 câu, không có nút trả lời. Lỗi 503 vẫn giữ cảnh báo. Dùng phản hồi job điều khiển riêng để thử P1 chờ và đã gắn, bỏ sự kiện OTP ở job để tránh nhầm cảnh báo sẵn có với kết quả phiên. Mỗi trạng thái giữ vùng kỹ thuật qua lần đọc. Số đo P95 ở trên chỉ tính HTTP phía ứng dụng.

[Hợp đồng phiên](../specs/agent/001-agent-orchestration/contracts/session-api.md#cảnh-báo-pause-trước-khi-đọc-thẻ) mô tả cách đọc bổ sung. Client cũ chỉ nhận lời dẫn PAUSE cơ bản. Không đổi schema DB, luật, ngưỡng, quyền phát hành hay phiếu HOLDOUT.

## Tái lập

Từ gốc repo với môi trường backend đã cấu hình cho vetra_test. Đo riêng khi không chạy bộ kiểm khác.

```powershell
$py = 'backend/.venv/Scripts/python.exe'
$env:VETRA_RISK_BENCH = '1'
$env:VETRA_RISK_PAIRS = '160'
foreach ($mode in '0','1') {
    $env:VETRA_RISK_POOL = $mode
    & $py -B -m pytest -q -s backend/tests/test_vee_risk_benchmark.py::test_pending_pause
}
```

Trong terminal khác, sau khi đo, chạy riêng đối chứng GET rồi dùng Chromium của Playwright hoặc đặt CHROMIUM_PATH trỏ tới bản cài sẵn.

```powershell
$py = 'backend/.venv/Scripts/python.exe'
$env:VETRA_EXPLAIN_BENCH = '1'
& $py -B -m pytest -q -s backend/tests/test_vee_explain_benchmark.py::test_pause_first_action_with_p1_still_pending backend/tests/test_vee_explain_benchmark.py::test_paired_v2_and_explain_latency
& $py -B -m pytest -q backend/tests/test_vee_early_pause.py backend/tests/test_vee_published_knowledge.py
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
$env:VETRA_BROWSER_TEST = '1'
& $py -B -m pytest -q backend/tests/test_browser.py::test_vee_v2_website
```

Run `VEE_EARLY_PAUSE_20261223`. Manifest SHA-256 `a3e001dceb3c0453af397105383c49e6652445e726d38b254208a4e22df36c19` tính trên UTF-8, xuống dòng LF, nối lần lượt api.py, api_models.py, service.py, sample_knowledge.py, published_knowledge.py và explain.py trong backend/app/vee, sau đó backend/tests/test_vee_risk_benchmark.py, backend/app/content_events/fixtures.py và reports/vee-early-pause.csv. Không dùng CI quần thể cho một tình huống dựng lặp lại.
