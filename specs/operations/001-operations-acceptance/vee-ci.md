# D10 · CI cần chứng minh điều gì cho Vee V2?

**D10 đã duyệt ngày 27/12/2026** · [Quyết định D08–D10](../../agent/review-rag-llm-ci.md) · [Ma trận OR-A01–28](../../agent/001-agent-orchestration/contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất) · [Quy trình đo local D07](local-review.md)

[Project checks](../../../.github/workflows/check.yml) chạy trên push và pull_request với quyền đọc nội dung. Giữ kiểm tham chiếu, biên dịch Python, typecheck và build Vite. Bổ sung nhóm kiểm theo phạm vi, PostgreSQL thử và bản kê giới hạn. Chưa thay quyền nhánh hay triển khai dịch vụ.

## Bằng chứng triển khai

| Phạm vi | Đường kiểm và giới hạn |
|---|---|
| G1 | Kiểm tài liệu 001, bảng OR-A01–28, đáp án 24 ca theo digest từ `b93113c`, tham chiếu gốc, schema, Ruff, CG01–08, build frontend và bốn bộ Node. Xuất lại OpenAPI trong thư mục tạm, so nội dung JSON kể cả tệp thiếu hoặc mới, bỏ qua thứ tự khóa |
| G2 | [Danh sách kiểm](../../../scripts/ci_vee.py) gồm tests/contracts, migration, danh tính, nền HTTP, quyền, kho và thời hạn lưu. Chạy tuần tự với schema riêng. Phạm vi chưa bao gồm toàn bộ test backend hoặc trình chạy riêng của Windows |
| G3 | Chạy các tệp `test_vee*.py` trừ `*_benchmark.py` và [kiểm C04–C05](../../../scripts/vee_context/) bằng `test_*.py` cục bộ. CI không cấp khóa hay gọi Gemini. Kiểm đủ A1–F4 theo khóa. Phân biệt E2/E4 tầng luật, C4 tầng hợp đồng và các ca HTTP. Việc chặn C4 ở HTTP/UI phải được ghi riêng. F4 đạt khi chặn đúng lời sai |
| G4 | Chạy [test_browser.py](../../../backend/tests/test_browser.py) với máy chủ HTTPS thử, Playwright và Chromium do phiên bản khóa cài. Không suy kết quả của mọi thiết bị chỉ từ một trình duyệt |

**Kiểm cục bộ** · Ngày 27/12/2026, `python -m unittest scripts.ci_test` đạt 8/8 [ca tự kiểm](../../../scripts/ci_test.py), gồm đổi phạm vi, mất hoặc lặp ca, sai vai trò, sai đáp án hoặc SHA, lọc dữ liệu cấm, biên P95, kỳ vọng F4 và đảo nguồn D2 bằng bộ kiểm thật. Đã kiểm Ruff, phân tích YAML, cú pháp Bash và so OpenAPI tạm. CG06 dùng mẫu dựng để kiểm ngưỡng. Chưa dùng kết quả này làm số đo độ trễ hay thử lỗi toàn bộ GitHub Actions.

**Phạm vi C04–C05** · Giữ 900 ca từ mốc C01–C03, bổ sung 14 ca căn cứ và 42 ca thử cục bộ vào G3. Bản đối soát hạn mức bổ sung [13 ca](../../../scripts/vee_context/test_project_usage.py), giữ đủ 956 ca trước. [CI của bản gốc](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52253656244) trên `c11987f` có 969 ca, gồm 52 G2, 907 G3 và 10 G4. [Bản kê](../../../scripts/ci_cases.json) giữ nguyên 969 ca, bổ sung [19 ca](../../../scripts/vee_context/test_lite.py) vào G3. Tổng 988 ca, gồm 52 G2, 926 G3 và 10 G4. Dấu mã phòng thử gồm cả tệp liên kết bản nâng cấp sổ và mã Python dưới `scripts/vee_context/lite/`. CI chỉ dùng dữ liệu dựng cục bộ để thử chuyển lượt, chặn trùng, khóa lại sau lỗi và đối chiếu biên nhận. Cần rà độc lập thay đổi phạm vi và đối chiếu từng mã kiểm với artifact của đúng SHA.

**Kiểm câu hỏi nối tiếp** · [CI bản Lite](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52260222020) đã qua 988 ca ở `87d114b`. Mốc `a8c0e6b` giữ đủ các ca đó và thêm [66 ca M2](../../../backend/tests/test_vee_followup.py) cùng [20 ca bộ chạy dev](../../../scripts/vee_context/test_followup.py) vào G3. Mốc này có 1.074 ca, gồm 52 G2, 1.012 G3 và 10 G4. Bản sửa sau khi đọc lỗi thêm 83 ca M2 cùng 13 ca phòng thử. Hai tệp tương ứng có 149 và 33 ca. [Lượt CI ở `2e9f94c`](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52299460902) ghi một lỗi CT07 trong 1.170 ca. Giữ nguyên các ca cũ và thêm [30 ca về chủ thể và lời trích](../../../backend/tests/test_vee_followup_clauses.py). Bản kê mới có 1.200 ca, gồm 52 G2, 1.138 G3 và 10 G4. Dấu `context_lab` bao gồm cả mã Python trong `scripts/vee_context/followup/`. CI không có quyền gửi dữ liệu lên Gemini.

**Kết quả runner** · Đối chiếu G1–G4 trên đúng SHA sau khi push. [Bản kê](../../../scripts/ci_cases.json) ghi số ca và hash tập khóa từng tệp. Đối chiếu bằng `python -m scripts.ci_vee inventory` tại gốc repo trong môi trường backend đã khóa. Lệnh chỉ thu danh sách, không chạy ca. Ghi nhận khác biệt trước khi xét cập nhật chuẩn độc lập.

**Môi trường runner** · Ubuntu 24.04, Python 3.12, uv 0.12.5, Node 22.19.0. Tải phụ thuộc trước. [Script tạo DB tạm](../../../scripts/ci_test_cluster.sh) chạy bằng người dùng runner trong namespace mạng chỉ có loopback, PostgreSQL 16 ở 127.0.0.1 cổng 55432, bốn tài khoản thử và mật khẩu dùng một lượt. Nếu không tạo được môi trường thì chặn thay vì hạ mức kiểm. Không chạy script này trên DB dùng chung.

**Giới hạn kết luận** · Nhánh công việc so từ điểm tách develop, PR so với SHA nền và bản ghép thử. Chỉ sửa Markdown thì G2–G4 ghi NOT_RUN. Các thay đổi vào tiêu chí, workflow hoặc ca chuẩn vẫn cần người rà độc lập. Mọi lần thử có tên artifact riêng theo run và attempt, tối đa 14 ngày và 10 MiB. Chỉ xuất mã, hash, mức kiểm và số đo, không tải log thô. Biên bản hiệu năng thực và bằng chứng đóng OR-T4 nằm ngoài kết luận tự động của runner.

## CI-01 · Chọn phạm vi trước khi chạy

Giữ Project checks. Thêm một kết luận tổng hợp luôn xuất hiện, kể cả khi bước trước lỗi hoặc một nhóm không áp dụng. Chọn nhóm theo toàn bộ chênh lệch từ bản gốc đến commit cần kiểm, gồm cả đường cũ và mới khi đổi tên. Nếu thiếu lịch sử hoặc không phân loại được thì yêu cầu đủ nhóm. Phân loại hỗn hợp lấy hợp các yêu cầu.

| Thay đổi | Nhóm phải chạy | Giới hạn kết luận |
|---|---|---|
| Chỉ Markdown giải thích, không đổi đáp án hay hợp đồng | G1 | Chỉ kết luận tài liệu và build. Hành vi ghi NOT_RUN |
| Đổi yêu cầu, đáp án hoặc ngưỡng trong specs trước code | G1 và so thay đổi với chuẩn đang duyệt, ghi rõ phần còn chờ ký | Không tự dùng đáp án mới làm chuẩn. Chưa nghiệm thu OR |
| Hợp đồng máy đọc, KB, prompt, Rule, backend, frontend, migration, lockfile, test hoặc công cụ kiểm | G1–G4 | Phải có bằng chứng đúng bản cho từng nhóm |
| Chính workflow, bộ chọn nhóm, chuẩn hoặc danh sách ca thay đổi cùng mã | G1–G4 và rà độc lập thay đổi tiêu chí | Không cho bản đang xét tự loại ca, đổi ngưỡng hay tự duyệt chuẩn |
| Đề nghị đóng OR-T4 | G1–G4 và biên bản riêng trên máy đo theo CI-05 | Phân biệt đạt kỹ thuật local, thẩm định độc lập và phần chờ |

Đối chiếu với bản chuẩn đã duyệt lấy từ commit gốc tin cậy. Đóng băng danh sách ca, tầng, nhãn và ngưỡng trước khi chạy. Nếu cần sửa đáp án, ghi lý do và quyết định độc lập, lưu cả kết quả theo chuẩn cũ. Khi chưa có chuẩn cho hành vi mới, đánh dấu BLOCKED phần đó. Kết quả trên SHA cha không thay cho kết quả sau cập nhật nhánh.

## CI-02 · Môi trường có thể dựng lại

- Ghi SHA thực sự checkout, SHA đầu nhánh, SHA nền và loại sự kiện. Phân biệt kết quả trên commit ghép thử với commit nhánh. Ghi hệ điều hành, phiên bản runner, Python, uv, Node, npm, PostgreSQL và trình duyệt. Cố định phiên bản công cụ, tham chiếu action đã duyệt theo SHA khi triển khai.
- Dùng [backend/uv.lock](../../../backend/uv.lock) ở chế độ khóa với nhóm dev và [frontend/package-lock.json](../../../frontend/package-lock.json) qua npm ci. Không tự sửa khóa. Cache chỉ chứa phụ thuộc theo hệ điều hành, công cụ và hash khóa. Không dùng chung DB, biên bản, bản build hoặc cache dữ liệu Vee giữa nhánh. Thiếu cache phải dựng lại được.
- PostgreSQL tạm chỉ trên loopback. Kiểm [quy tắc DSN](../../../backend/app/storage/db.py) trước migration. DB vetra_test, bốn vai trò vetra_test_migrate, vetra_test_app, vetra_test_worker, vetra_test_purge với biến VETRA_TEST_MIGRATE_URL, VETRA_TEST_APP_URL, VETRA_TEST_WORKER_URL, VETRA_TEST_PURGE_URL tương ứng. Cấm dùng DB dùng chung, tài khoản thật hay mặc định dự phòng. Không in URL.
- Kiểm sẵn sàng có giới hạn thời gian. Theo [fixture backend](../../../backend/tests/conftest.py), schema riêng từng ca, migration từ rỗng, kiểm quyền từng vai trò, dọn kể cả khi lỗi. Tuần tự hóa khởi tạo hoặc dùng DB tách biệt. Thiếu vai trò hoặc sai đích phải dừng trước ghi.
- Tách tải phụ thuộc khỏi lúc chạy thử. Chỉ dùng dữ kiện dựng, chặn mạng ngoài khi thử cả API và trình duyệt. Công việc đọc mã PR không nhận bí mật, không ghi vào kho, không lấy artifact chưa kiểm làm lệnh thực thi. Xác nhận tương thích giữa máy local và Ubuntu bằng cùng ca trước khi coi runner thay được phép thử local.

## CI-03 · Bốn nhóm kiểm và trách nhiệm

| Nhóm | Điểm vào đã có | Phần phải bổ sung và người xử lý khi lỗi |
|---|---|---|
| G1 · Tài liệu và hợp đồng | Project checks, [validate_review.py](../../agent/validate_review.py), [xuất hợp đồng](../../../scripts/export_backend_contracts.py) | Kiểm liên kết, mã yêu cầu, schema và đáp án. Xuất trong bản sao tạm, so diff cả tệp mới, mất và đổi. Chủ hợp đồng giải thích mọi khác biệt |
| G2 · Backend và dữ liệu | pytest theo [pyproject](../../../backend/pyproject.toml), backend/tests và tests/contracts | Chủ backend đối chiếu migration, web/bearer, quyền, idempotency, xóa và thu hồi, lỗi DB và đua hai tiến trình. Phân biệt lỗi hạ tầng với lỗi quyết định |
| G3 · Quyết định Vee | test_vee_session_api, early_pause, protocol, context_retrieval, card_probes, explain, explain_acceptance, risk_shadow, monitoring_counts và monitoring_access trong [backend/tests](../../../backend/tests) | Chủ 001/005/006/007 khóa fixture, thêm RG01–07, LG01–06, 24 ca và đối chứng âm. 008 khớp trace với giao dịch theo từng hồ sơ và cửa sổ |
| G4 · Giao diện | [Scripts npm](../../../frontend/package.json) test:api-errors, test:inference-status, test:inference-signals, test:local-config. Build rồi chạy [test_browser.py](../../../backend/tests/test_browser.py) và [test_context_browser.py](../../../backend/tests/test_context_browser.py) với VETRA_BROWSER_TEST=1 và Playwright | Chủ frontend kiểm V2 trước, chốt khi PENDING, READY không bị ghi đè, tab cũ sau rút, operator không thấy dữ liệu riêng, tiếng Việt dài ở 360 và 1280 px, phóng 200%, không cắt nút hoặc tràn chữ |

**Thứ tự đưa vào kiểm sau duyệt** · Ưu tiên G1 với Ruff trên mã backend, kiểm OpenAPI trong môi trường test và bốn bộ test Node nhẹ của G4 cho mọi lần tích hợp. G4 đầy đủ thêm trình duyệt. Chạy hồi quy backend hiện có ngay khi dựng được DB riêng. Khi chưa có đường chạy AUTO_MISS, nhóm tương ứng còn NOT_RUN hoặc BLOCKED. Không đợi đủ 24 ca mới kiểm V2.

Không coi tên một tệp là bằng chứng đã chạy mọi ca trong đó. G2 và G3 có thể dùng chung kết quả nếu cùng mã test, cấu hình và commit, chỉ đếm một lần. Trình duyệt cần máy chủ thử, bản build và fixture. Không chạy tệp hỗ trợ UI như test đơn độc. Nếu phải tách G4 sang máy local, nhánh có thể có kết quả các nhóm khác nhưng G4 còn BLOCKED tới khi có bằng chứng tương ứng.

## CI-04 · Biên bản và cách kết luận

Đề nghị một bản kê nội bộ có phiên bản cho từng lần chạy, không đổi API.

| Nhóm trường | Bắt buộc lưu |
|---|---|
| Run | Mã lượt, số lần chạy lại, thời gian UTC, SHA nền, đầu nhánh và bản chạy, sự kiện, môi trường, hash khóa và chính sách kiểm |
| Inputs | Hash fixture, đáp án, Rule, KB, gói diễn đạt, schema, cấu hình yêu cầu và có hiệu lực, seed và thứ tự chạy |
| Case | ID yêu cầu và ca, tầng, biến thể, nhóm, kỳ vọng, thực tế dạng mã, lý do, thời lượng và tham chiếu bằng chứng đã lọc |
| Summary | Danh sách bắt buộc, đã chạy, đạt, trượt, thiếu, bỏ qua có lý do, lỗi môi trường, liên kết lần trước và người rà |

Phát triển, QA và đánh giá dùng cùng danh mục ca, phiên bản và mã tầng. Cấm đưa nhãn, mã đáp án hoặc kết quả kỳ vọng vào logic chọn nhánh của ứng dụng. Chỉ bộ chấm đọc đáp án sau khi thu kết quả.

Đối chiếu tập khóa (ca, biến thể, tầng, cấu hình) với chuẩn. Không chỉ so tổng. Mỗi khóa có đúng một kết quả cuối trong một lượt. Chạy lại tạo lượt mới, giữ lượt trượt để điều tra. Báo lỗi theo nhóm và ca đầu tiên sai, kể cả khi tiến trình trả mã 0.

- PASS chỉ khi đủ mọi yêu cầu trong phạm vi khai báo, không sai kỳ vọng. Ca tiêm lỗi đạt nếu phản ứng dự phòng đúng. FAIL khi sai hành vi, trượt ngưỡng hoặc xuất dữ liệu cấm.
- BLOCKED khi không dựng được môi trường, thiếu bằng chứng, sai SHA, thiếu chuẩn, mất báo cáo hoặc nhóm bắt buộc chạy 0 ca. NOT_RUN là chưa chạy. Chỉ cho phép bỏ qua có lý do ngoài phạm vi đã chọn. Không quy đổi skip, timeout công việc, hủy hoặc lỗi bất ngờ thành PASS. Nếu vừa FAIL vừa BLOCKED phải báo cả hai và chặn.
- Đề xuất lưu tối đa 14 ngày báo cáo đã lọc, tối đa 10 MiB mỗi lượt. Vượt giới hạn phải báo thiếu và chặn thay vì cắt mất ca. Không đưa tệp thô, ảnh có dữ liệu riêng, prompt, refs, DSN, token hay log chứa nội dung hồ sơ lên artifact. Chỉ lưu mã tổng hợp và ID fixture giả. Chủ CI kiểm nội dung trước xuất.

### Kiểm giám sát ngay trong 001

[Quyết định kiến trúc của 001](../../agent/001-agent-orchestration/implementation-review.md#một-nơi-điều-phối) áp dụng cho G2–G4. CI chỉ đánh giá sau khi chạy. Không cần một Supervisor để cấp quyền cho Vee. Dùng lại các ca dưới đây trên từng hồ sơ thử độc lập, giữ nguyên danh sách OR-A, RG, LG và CG.

| Kiểm chéo | Nguồn chuẩn và kết quả phải giữ | Điều kiện chặn |
|---|---|---|
| G2 · OR-A08/18/27 và M03/07 | So biên nhận, phiên đã commit, lượt đã đặt, tiến trình thắng quyền giao và số lần bộ giả lập thực sự nhận. Thử dừng tiến trình sau khi đã ghi quyền giao | Ghi hai lần, giao lại khi chưa rõ lần trước, hoặc quy lần thắng quyền giao thành một lần gọi đã đo |
| G3 · OR-A01/06/17/21/26, RG02/05 và M04/05/11 | So hành động, P1, câu, kết quả kho và ngân sách giữa hai lần chỉ khác Shadow hoặc việc ghi 008. PAUSE vẫn đi trước kho. Dùng lỗi đọc dở để kiểm đối chứng NO_CARD | Thay hành động do quan sát, HINT lặp hoặc đặt sai lượt |
| G3 · OR-A19/20/24/25, LG02/06, CG08 | So kết quả ở lúc nhận với lúc chấp nhận. Thử đảo nguồn D2, F4 sai nghĩa, đúng hạn chót và PAUSE đến giữa hai mốc | Chữ sai lọt qua, cập nhật cũ ghi đè hoặc tự gọi lại |
| G4 · OR-A09/12/19 và M08–10 | Đọc trace nhiều lần rồi kiểm lại hồ sơ. Đổi quyền khi tab còn mở, thử phản hồi cũ đến sau. Đối chiếu giao diện chủ hồ sơ và operator riêng | Dữ liệu bị lộ, xuất hiện lại sau khi rút hoặc GET operator làm thay đổi lượt |

Đối chiếu [mẫu số 008](../../agent/008-vee-monitoring/data-model.md) với dữ liệu nghiệp vụ trong cùng phạm vi thử. Không cộng bản ghi quan sát với bản ghi gốc. Không suy lần hiển thị từ lần trả, số gọi từ số giữ hoặc chi phí từ lượt mô phỏng. Mã chưa có trong [ops-v3](../../agent/008-vee-monitoring/contracts/monitoring.md) phải ghi là chưa đối chiếu được trong biên bản, không tự mở rộng JSON hoặc gán nghĩa AUTO_MISS cho pilot m17. Khi cố ý ngắt nguồn quan sát, kiểm riêng việc báo thiếu đúng cách và kết quả nghiệp vụ. Nếu thiếu chứng cứ ở một mốc bắt buộc khác thì mốc đó vẫn BLOCKED.

## CI-05 · Đối chiếu OR-T4 trên máy đo

[24 tình huống](../../agent/001-agent-orchestration/review-24.md) là OR-A23. E2/E4 ở tầng luật. Các ca còn lại giữ đúng tầng đã ghi. Dự kiến 15 không giao, 9 giao giả lập, 8 chấp nhận và F4 bị loại. Tách OR-A24 với 16 đúng và 16 sai. Tách OR-A26 với B0–B3, RP01–36, H01–12. Ghi từng nhóm OR-A01–28 kể cả khi một ca làm bằng chứng cho nhiều nhóm. Đối chiếu số giữ lượt, giao và trả lần đầu bằng số đếm không lấy mẫu. Chạy đúng D08, D09 và phương án đã chốt cho D3.

So cùng bản mã và đầu vào, chỉ đổi yếu tố cần đo. Cố định máy, tải nền, trạng thái kho và quyền. [M11](../../../scripts/vee_pause_stability.py) kiểm bốn cấu hình cũ, đối chiếu Shadow và ghi quan sát. Không lấy 12/12 phép so trước đây làm kết quả AUTO_MISS. Theo [OPS-L2](local-review.md#ops-l2--đo-thời-gian-và-tải), thêm đối chứng V2 với AUTO_MISS cho hành động đầu và PAUSE, cả kết nối mới và dùng lại. Giữ Shadow và quan sát giống nhau giữa hai nhánh.

Mỗi phép so ba vòng, mỗi vòng năm cặp làm nóng rồi 160 cặp đảo thứ tự. P95 là mẫu thứ 152 sau sắp tăng từng nhánh. Mức tăng bằng 100 × (P95 mới / P95 chuẩn − 1), tối đa 10% từng phép so từng vòng. Thiếu mẫu hoặc chuẩn bằng 0 thì BLOCKED. Shadow P95 ≤ 50 ms. EXPLAIN từ giữ lượt P95 ≤ 3 giây kể cả timeout. Báo riêng UI, lỗi và lượt không có kết quả. Giữ mọi vòng vượt để điều tra thời gian lấy kết nối và xử lý trên cùng phản hồi. Không cộng phân vị. Tải 2/4 worker theo D07 có báo cáo riêng. Không lấy số trên runner dùng chung để đóng ngưỡng.

## CI-06 · Tự kiểm bộ kiểm

| Ca | Cố ý gây sai trên bản thử | Bằng chứng đúng |
|---|---|---|
| CG01 | Chỉ sửa Markdown rồi sửa kèm tệp backend | Lần sau bắt buộc G1–G4, không giữ phạm vi lần trước |
| CG02 | Xóa một ca, lặp ca khác cho đủ tổng hoặc bỏ cả nhóm bằng điều kiện | Phát hiện đúng khóa thiếu hoặc trùng, chặn kết luận |
| CG03 | Sai vai trò, thiếu DB thử hoặc trình duyệt | Dừng đúng nhóm, không truy cập DB khác, ghi BLOCKED |
| CG04 | Đổi đáp án cùng mã hoặc lấy báo cáo từ SHA cũ | Không nhận chuẩn tự sửa hoặc bằng chứng sai bản |
| CG05 | Chèn chuỗi giả đánh dấu dữ liệu cấm vào báo cáo | Chặn xuất artifact, báo FAIL bằng mã, không lặp lại chuỗi |
| CG06 | Một vòng P95 tăng 10,01% rồi chạy lại đạt | Giữ cả hai lượt, không đóng lần trượt bằng trung bình |
| CG07 | Bản đúng đủ bằng chứng, gồm F4 bị từ chối như dự kiến | PASS đúng phạm vi, không ghi nhận F4 là lời được nhận |
| CG08 | Giữ chuẩn D2 yêu cầu chấp nhận lời đúng, cố ý đảo refs trong đầu ra của bộ giả lập trên bản thử cô lập | Bộ kiểm nghĩa trả INVALID_GROUNDING. G3 phát hiện sai khác với chuẩn và phải báo lỗi dù frontend build thành công. Ca LG02 riêng vẫn đạt khi loại đúng lời sai |

[CI-T1–T4](tasks.md#bổ-sung-d10) thuộc phạm vi kiểm tích hợp liên tục. Kết luận này không cấp quyền phát hành hoặc triển khai.
