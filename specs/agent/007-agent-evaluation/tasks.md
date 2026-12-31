# 007 · Công việc sau duyệt

<a id="eval-v2"></a>

## Eval V2 · Thứ tự thực hiện sau duyệt

**Đã duyệt phạm vi.** [Đợt 1 trên localhost](../../../reports/vee-007-wave1.md) đã kiểm phần cục bộ của VT01–VT04, VT07 và VT09. Đã rà diff bằng hai giám khảo Codex, sửa hai lỗi VT02, qua CI rồi tích hợp vào develop tại `33d958e`. Còn chờ pilot, tập kín được chấm độc lập và các phần chưa đo ghi trong báo cáo. Giữ nguyên 12 ô gốc bên dưới, không cộng lần hai vào tiến độ. Xem [kế hoạch](plan.md#eval-v2), [trường cần kiểm](data-model.md#eval-v2) và [H01–H16](quickstart.md#eval-v2).

### Đợt 1 · Chuẩn bị và kiểm tại máy

| Gói | Phụ trách, phụ thuộc | Bằng chứng để xét xong |
|---|---|---|
| VT01 · EV2-01 | Người giữ tập và QA, T007-1, T007-R8-1/2. Khóa tiêu chí, quyền và cách chia trước xem kết quả. | Giao thức đăng ký, kiểm trùng `Split.cluster_id`, `Split.case_id` và `Input.case_id`, hai phiếu mù và phân xử cho `Gold.action`, bảng κ và cỡ mẫu. H03–H04. Diễn tập trên mẫu chỉ xác nhận bộ kiểm. Phần độc lập chờ đủ người và quyền. |
| VT02 · EV2-02 | QA, T007-5 và phần đo T007-3. Dùng hợp đồng VT01. Không sửa cách tính của báo cáo gốc. | Schema có phiên bản và kiểm ghép `Run.run_id`, `Run.cohort`, `Gold.rag_expectation`, `Gold.support_sets` với Observation và Result. Tách thô, giao và đủ ý. Tính lại mốc FA–FC ngoại tuyến và bắt lỗi H02, H10, H12–H14. |
| VT03 · EV2-03 | 001, 002 và 004, T007-5. Sau bộ chấm VT02. | Ghép `Observation.run_id` và `Observation.case_id` theo [dữ liệu](data-model.md#eval-v2). Bảng so M0/M1/M2 theo từng lượt và từng cặp. Trạng thái trước/sau xác nhận, sửa, rút, tải lại, giản lược câu và fallback M2. H01, H05, H09. Tách tỷ lệ tự đúng khỏi có trợ giúp. |
| VT04 · EV2-04 | 005 và 006, T007-6, T005-R8-2. Sau VT02, dùng ảnh chuẩn của VT03 cho hồi quy. | Kiểm từng ý và sáu nhóm KB1–KB6, sáu ca đổi K35 theo bản, R7/R8 và thu hồi. H02, H06–H07, H10–H11. Báo nhóm chưa đủ quyền, không xuất bản thẻ tự động. |
| VT07 · EV2-07 | 001, 003, 004, 006, T007-R8-3 và OR-T4. Cần ảnh và điều kiện VT03–04. | Ma trận bốn hành động, cơ hội đầu, PAUSE khi P1 chờ, câu hoặc im lặng, bất biến P1, Shadow, quyền và dự phòng. H07–H09. Đối chiếu OR-A01–28 theo tầng, ghi C4 bị chặn nếu chưa có dữ kiện hợp lệ qua phiên. |
| VT09 · EV2-09 | Chủ kiểm thử và người rà độc lập, D10 CI-T1–T4. Khởi tạo cùng VT02, rà lại sau mỗi thay đổi. | G1–G4 theo phạm vi, thử CG01–08, H13–H16. Thử lỗi trên dữ liệu dựng, đối chiếu OR-A01–28 và báo riêng ca chưa đo được. Kiểm diff bản kê, SHA, hợp đồng, che dữ liệu và chặn mạng. Biên bản nêu bằng chứng cũ nào hết hiệu lực. |

### Đợt 2 · Chứng minh trên dữ liệu mới

[Bằng chứng localhost đợt 2](../../../reports/vee-007-wave2.md) trên `feature/agent-007-eval-wave2`, phạm vi DEV_ONLY.

- VT05 đã khóa và đóng một đợt 54/54. Đạt ba ngưỡng, RG08 và kiểm từng giai đoạn Q11. V8 cùng đề xuất 53/54, V9 54/54. Đã đối chiếu 54 trace và 162 biên nhận. Không phát lại.
- VT06 đã so R0–R5 trên 16 câu riêng với 72 đầu vào nhúng thật. R4 đủ nguồn 14/14 nhưng chỉ hòa R0 khi áp cùng lọc. Chưa đủ điều kiện thay cấu hình phục vụ.
- VT08 đã đo 5.040 hồ sơ tải, kiểm hai nhóm sự cố và chạy 18 phép M11. Chưa đạt M11 do 3 lần tăng P95 quá 10%. Còn thiếu đo UI, đỉnh hàng DB, EXPLAIN thật và kiểm độc lập khi máy rảnh. VT10 vẫn mở.

| Gói | Phụ trách, phụ thuộc | Bằng chứng để xét xong |
|---|---|---|
| VT05 · EV2-05 | 001 và 007. Sau kiểm P0 cục bộ, G1–G4 của ứng viên, khóa biên đo VT08 và quyền chạy riêng. | Một kế hoạch V9 khóa trước, H02/H12/H14/H15. Sổ `Receipt`, đối chiếu 54 dòng với trace và biên nhận theo VT08, so V8 cục bộ, kết luận riêng ba ngưỡng, RG08 và từng giai đoạn. Giữ mọi lượt lỗi. |
| VT06 · EV2-06 | 005 và 007, RAG-T4 và T007-2. Dùng VT04, tập riêng và quyền tương ứng. | Bảng ghép R0–R5, so Q0/Q1 và K0–K2 lần lượt. Thử H06, H10–H11. Tách công bố chất lượng R4 so R0 trên tập kín khỏi việc chỉnh cấu hình trên dev. |
| VT08 · EV2-08 | 008 và Operations 001, D07, CI-05. Khóa máy, tải và quy tắc đối soát trước VT05. | H08–H09, H14–H16. Báo riêng kiểm 008 của VT05, M11, tải 2/4 worker và sự cố. So số gửi với biên nhận, thời gian UI với mốc server và `Receipt` với phí. Kiểm tải có thể làm tại máy trước khi có quyền LIVE. |

### Đợt 3 · Nghiệm thu độc lập

| Gói | Phụ trách, phụ thuộc | Bằng chứng để xét xong |
|---|---|---|
| VT10 · EV2-10 | Người giữ tập, người xem, hai người chấm và người phân xử. T007-2/3/7, T007-R8-3, T004-2/3, T006-3. | Pilot có quyền trước khi khóa cỡ mẫu VT01. Sau khi đủ điều kiện, thử trên HOLDOUT mới, so mù, tính CI theo cụm và báo theo nhóm. Đối chiếu 73 mã bằng T007-8, kèm phần thiếu, lỗi chặn, chi phí và quyết định. Mục ENG03 v4.4 chỉ xét khi đủ các nhánh đã duyệt. |

**Thứ tự phụ thuộc** · VT01 có hai mốc. Khóa bản thiết kế để viết bộ chấm trước. Sau pilot của VT10 mới khóa tập kín và cỡ mẫu cuối. Tương tự, VT08 khóa phép đo trước VT05 và đối soát sau khi có đầu ra. Không cần đợi thử nghiệm Gemini để kiểm bộ chấm, hội thoại, luật, quyền hoặc tải cục bộ.

**Khi bàn giao** · Đề xuất thư mục riêng `artifacts/vee-eval-v2/<run_id>/` cho bằng chứng được phép lưu, tách kho nhãn khỏi nơi chạy. Chỉ đưa bảng tổng hợp đã lược và phương pháp kiểm lại vào `reports/` sau khi có số đo. Đánh dấu task gốc theo đúng bằng chứng của task đó. Kết quả DEV_ONLY, công việc chỉ có thiết kế hoặc lượt gián đoạn không đóng mục độc lập.

---

### Tiến độ và các ô gốc

**29/12/2026 · T007-1/2/3 và T007-8, DEV_ONLY.** [Đối chiếu M010, M089 và hồ sơ V2](../../../reports/vee-007-screen.md). Trên Q, từ chối đúng 44/46 lần không đưa thẻ và 44/45 câu thiếu căn cứ. Trả đúng 70/72 câu đủ nguồn, P95 1,562 giây. Biến thể M010 đạt 9/9, M089 đạt 8/9. Ba quyết định sửa sau Q chỉ có kiểm tra ngoại tuyến. Không cộng 18 ca dừng vào mẫu số. Giữ nguyên lỗi P081. Cần nhãn độc lập, bộ kín và đo ích lợi trên luồng hồ sơ trước khi nghiệm thu.

**29/12/2026 · T007-1/2/3 và T007-8, DEV_ONLY.** [Đối chiếu 2.025 tình huống](../../../reports/vee-007-evidence.md) và [CSV](../../../reports/vee-007-evidence.csv). Tập M gồm 117 câu tra cứu và 18 ca dừng trước API. Trả đúng toàn bộ nguồn cho 70/70 lần có trích thẻ và 70/72 câu đủ căn cứ, P95 1,517 giây. Từ chối hợp lệ trên 45/45 câu thiếu căn cứ và 45/47 lượt không trả thẻ. Đã đối chiếu số đếm, nguồn và thời gian với sổ API. Việc chấm kín độc lập, cấp quyền phát hành và kiểm chứng ích lợi còn mở. Giữ nguyên các ô nghiệm thu.

**29/12/2026 · Tiến độ T007-1/2/3, DEV_ONLY.** [Hai phép thử mới trên 72 và 36 tình huống](../../../reports/vee-007-paired.md) đã khóa đầu vào, nguồn, nhãn tác giả, 175 yêu cầu và đầu ra theo cặp. [CSV kiểm lại](../../../reports/vee-007-paired.csv) và `python -m scripts.vee_context.paired007` đều không gọi model. Bản giữ dấu chỉ thử trong bộ đánh giá. Còn thiếu bộ kín do bên độc lập quản lý, chấm mù, phân xử, đo ích lợi và review trước phát hành. Các ô nghiệm thu tương ứng giữ mở.

**Bổ sung T007-3 và T007-8** · [Bảng quyết định và thời gian](../../../reports/vee-v1.md) tách 16 lần chọn với vector lưu sẵn và 8 lần có nhúng trực tiếp. Tập độc lập, quyền nguồn và độ trễ tới màn hình vẫn mở.

**Đọc trước [tổng hợp Gemini](spec.md#vee-và-gemini) và [kế hoạch đo](plan.md#đối-chứng-gemini)** · Ba lượt hiện có thuộc DEV_ONLY. T007-1 và T007-R8-2 còn thiếu tập nguồn độc lập, ca phải từ chối và nhãn đã khóa. T007-2 và T007-7 cần so mù với bản cục bộ. T007-3 và T007-8 phải báo đầy đủ số ca lỗi, đến muộn, không có số token và kết quả theo nhóm. Không đổi trạng thái các mục này từ kết quả demo.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M007](../metrics.md#m007) · [60 ca](../examples.md)

- [ ] T007-1 · Khóa kịch bản, nhãn độc lập, phiên bản và tiêu chí chặn.
- [ ] T007-2 · Chạy đối chứng ghép cặp, phân nhóm và chấm mù.
- [ ] T007-3 · Xuất báo cáo lỗi, chi phí, CI và quyết định tiếp tục hoặc quay về cục bộ.
- [x] T007-4 · Chỉ trên bộ phát triển. Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M007](../metrics.md#m007).

**Thử lỗi** · Cặp khác quyền, ca không có mẫu số, trùng nhóm và chênh lệch kết quả giữa hai người chấm.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [ ] ENG03 v4.4 · So V0–V3 theo tài liệu 10. Chạy kb_replay và đo trên cùng nhóm, công bố số hồ sơ 0 lượt, 1 lượt và số vi phạm. Tách các phép thử EE1 sau phần nền.

[Nghiệm thu cục bộ T007-4](local-regression.md) ghi số quan sát, sai khác và mã cấu hình. Các mục chấm mù thật, tổng hợp và đánh giá nhóm độc lập vẫn mở.

[Lượt phát lại ngữ cảnh T007-4](../../../reports/vee-007-labeled-context.md) chạy 33 ca qua phiên Vee, ghi từng câu hỏi, thẻ chính, quyết định và kết quả trước/sau trả lời. Đối chiếu thêm 20 cặp R7/R8 và 100 ca mức cảnh báo. Chỉ số chấm với người xem và trên tập kín còn mở.

## R8 · Sau khi duyệt thiết kế

- [ ] T007-R8-1 · Rà 20 họ với QA và người dùng tiếng Việt, tách lỗi nhận dạng khỏi lỗi hành động.
- [ ] T007-R8-2 · Khóa kế hoạch đo, lấy quyền, chia tập theo cụm, chấm hai vòng độc lập và phân xử trước khi chạy.
- [ ] T007-R8-3 · Đo M003-05 đến M003-08, M007-05 đến M007-08 và kiểm tra ngưỡng chặn theo nhóm cùng các chỉ số M005.

## Việc bổ sung đề xuất theo [bảng bằng chứng](../metric-review.md)

- [ ] T007-5 · Cùng T007-1, lập bảng cơ hội theo việc và mốc trước/sau trả lời, nhãn PAUSE đầu tiên, im lặng, câu được phép và đáp án theo bản kho. Kiểm hai ca lỗi cố ý gồm dự đoán thiếu và câu sai phạm vi. Giữ nguyên mẫu số đăng ký.
- [ ] T007-6 · Cùng T005-R8-2, so lại phiên theo kỳ vọng riêng đã duyệt cho R7/R8. Kiểm sáu [ca đổi thẻ K35](local-regression.md), thu hồi và điều kiện chặn. Không dùng kết quả thăm dò làm nhãn kín. Ghi hash riêng cho từng bộ.
- [ ] T007-7 · Cùng T004-2/3 và T006-3, thử phiếu người xem trên pilot có quyền. Ghi câu phát theo phiên, câu tự mở, khả năng trả lời, thông tin hữu ích, bước tiếp theo do người xem nêu và điểm 1–5. Tách riêng người chấm và người xem. Báo phiếu thiếu trước khi khóa giao thức.
- [x] T007-8 · Cùng T007-3, đối chiếu 73 mã với [scorecard](data-model.md). Kiểm duy nhất theo run_id, metric, component, cohort và nhóm báo cáo. Thử từ chối dòng MEASURED có mẫu số 0, trùng kết quả hoặc sai manifest. Ghi NOT_RUN hoặc BLOCKED kèm lý do ở phần thiếu. Tách bảng DEV_ONLY, PILOT và HOLDOUT.

[Đối chiếu 73 mã](../../../scripts/vee_context/grounding/scorecard.py) và [kiểm lỗi chủ động](../../../scripts/vee_context/test_grounding.py) chỉ hoàn thành phần kiểm định dạng và tính toàn vẹn T007-8. [Bảng cơ hội theo điểm mở và sau trả lời](../../../scripts/vee_context/grounding/opportunities.py) có 33 ca mỗi bản, tách nhãn R7 khỏi R8 sau khi xem kết quả. T007-5/6 vẫn cần đủ từng việc và nhãn duyệt độc lập. [Kết quả](../../../reports/vee-grounding.md).
