# 007 · Công việc sau duyệt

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
