# 006 · Công việc sau duyệt

**Bổ sung T006-2/3/4** · [29 bản ghi, 24 lần gọi](../../../reports/vee-v1-generation.csv) kiểm chọn mã với ba ứng viên. Giữ mã lỗi và hạn nhận kết quả. Chưa hoàn thành phép so trích câu với chọn mã trên cùng K07 hay chấm độc lập M006.

**T006-2/3/4** · [Ba lần thử Gemini](../../../reports/vee-gemini.md) đã có kết quả theo câu. [Phép so đề xuất](plan.md#so-sánh-cách-trả-lời) cần xác định lỗi K07, tỷ lệ trả đúng kịp thời, chi phí thiếu và ích lợi so với hướng dẫn cục bộ. Xem [đợt kiểm hợp đồng phiên](../../../reports/vee-grounding.md). FX-T3 và LLM-T4 còn phần đo toàn luồng.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M006](../metrics.md#m006) · [Đọc 29 mẫu](catalog.md)

- [ ] T006-1 · Duyệt lời dẫn, thư viện mệnh đề, giới hạn và thứ tự theo action.
- [ ] T006-2 · Kiểm phản hồi đầu ra sai nghĩa, mất nguồn, hỏng schema, timeout và mất quyền.
- [ ] T006-3 · Thử ẩn tên với V2, báo chất lượng bản cục bộ riêng trước khi bật phần sinh.
- [ ] T006-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M006](../metrics.md#m006).

- [x] T006-EX-1 · Sau duyệt, khóa danh mục mã câu và hợp đồng chọn mã theo [EX006-01–03](explain.md#nội-dung-hiển-thị).
- [x] T006-EX-2 · Kiểm JSON đóng, tập refs và nghĩa, render câu có căn cứ, lỗi về V2 và mất quyền theo [EX006-04–05](explain.md#nội-dung-hiển-thị).
- [x] T006-EX-3 · Chạy [ca nghiệm thu](../review-explain.md#ca-nghiệm-thu), báo M006 cho fixture và ghi NOT_RUN cho chỉ số chưa đo.

Đã hồi quy mẫu trước/sau thao tác trong [ca Q11](../../../backend/tests/test_vee_local_context.py) và [biên bản](../007-agent-evaluation/local-regression.md). Các điều kiện EXPLAIN vẫn thuộc phần thử riêng.

**Thử lỗi** · Thay ý mà giữ trích dẫn, thêm URL, tự đổi hành động, lặp lời khuyên, xóa hồ sơ trong lúc chờ.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [ ] ENG03 v4.4 · Kiểm 21 nhánh phản hồi. MATCH có trích dẫn và 0 lượt mới. VERIFY + MISS trả mẫu khi tắt EXPLAIN. Timeout hoặc sai căn cứ mất lượt. Mất quyền thì từ chối.

[Biên bản chạy thử EXPLAIN](../../../reports/vee-explain-local.md) ghi bốn ca yêu cầu và các ca hồi quy đã chạy. [Đối chiếu đủ 14 nhóm ca và số đo local](../../../reports/vee-explain-acceptance.md) ghi rõ ca kiểm qua runtime, ca tiêm lỗi và ca mới có ở hợp đồng. Mở rộng dữ liệu hoặc chế độ thật cần vòng duyệt riêng.

## FLEX_V1 · Phạm vi local thuộc OR-T3 và OR-T4

[Bằng chứng local](flex-review.md#bằng-chứng-local) · D03 và D09 đã duyệt. Các phần cần nghiệm thu liên tầng có biên bản riêng của 001.

- [x] FX-T1 · FX-01/02. Khóa [FlexInput.format, FlexInput.action, FlexInput.clauses, Clause.ref, Clause.kind, Clause.meaning, Clause.required](data-model.md#flex_v1) theo phiên. Kiểm rút gọn, bí danh và nguồn.
- [x] FX-T2 · FX-02/03/04. Kiểm [FlexOutput.format, FlexOutput.sentences, Sentence.text, Sentence.refs](data-model.md#flex_v1), từng vế và tương thích pilot. Trả V2 khi không chứng minh được nghĩa.
- [ ] FX-T3 · FX-04/05. Kiểm lưu, đọc lại, thu hồi và xóa cùng OR-T3. Chạy OR-A23–28 cùng OR-T4 và công bố mẫu số, sai lệch, M006 cùng giới hạn bằng chứng.

## Bổ sung D09

[LLM-01 đến LLM-06](generation-contract.md) · Đã duyệt ngày 27/12/2026. Ghép vào từng bước [OR-T1–OR-T4](../review-rag-llm-ci.md).

- [x] LLM-T1 · OR-T1 · LLM-01 · Kiểm [GenerationBundle.digest, GenerationBundle.format, GenerationBundle.compatibility](data-model.md#gói-diễn-đạt), V2 và pilot. OR-A07/10/22/27.
- [x] LLM-T2 · OR-T2 · LLM-02, LLM-03 · Khóa [GroundingBinding.source, GroundingBinding.required](data-model.md#gói-diễn-đạt) và [FlexInput.format, FlexInput.action, FlexInput.clauses, Clause.ref, Clause.kind, Clause.meaning, Clause.required](data-model.md#flex_v1) trước đặt. OR-A13–17/21, LG01.
- [x] LLM-T3 · OR-T3 · LLM-04, LLM-05 · Kiểm [FlexOutput.format, FlexOutput.sentences, Sentence.text, Sentence.refs](data-model.md#flex_v1), quyền giao một lần, hạn ở cả lúc nhận và ghi, chốt và rút. Đối chiếu PAUSE đến trong lúc kiểm. OR-A08/18–20/25/27, LG02–06.
- [ ] LLM-T4 · OR-T4 · LLM-06 · Báo LG01–06 và OR-A23–25/28, 16 đúng và 16 sai theo nguồn. Đối chiếu M006-01/02/04/05, tách M006-03 chưa đo.

[Kiểm tương thích và nghĩa từng vế](../../../backend/tests/test_vee_flex.py), [một lần giao, chốt và rút](../../../backend/tests/test_vee_auto_miss.py), [PAUSE trong lúc kiểm và hạn ở lần ghi](../../../backend/tests/test_vee_grounding_races.py) thuộc adapter cục bộ. Không cấp quyền sinh trên hồ sơ thật.
