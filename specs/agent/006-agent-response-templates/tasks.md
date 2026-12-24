# 006 · Công việc sau duyệt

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

[Chi tiết cần review](flex-review.md). Giữ các task mở đến khi có bằng chứng.

- [ ] FX-T1 · FX-01/02. Khóa [FlexInput.format, FlexInput.action, FlexInput.clauses, Clause.ref, Clause.kind, Clause.meaning, Clause.required](data-model.md#flex_v1) theo phiên. Kiểm rút gọn, bí danh và nguồn.
- [ ] FX-T2 · FX-02/03/04. Kiểm [FlexOutput.format, FlexOutput.sentences, Sentence.text, Sentence.refs](data-model.md#flex_v1), từng vế và tương thích pilot. Trả V2 khi không chứng minh được nghĩa.
- [ ] FX-T3 · FX-04/05. Kiểm lưu, đọc lại, thu hồi và xóa cùng OR-T3. Chạy OR-A23–28 cùng OR-T4 và công bố mẫu số, sai lệch, M006 cùng giới hạn bằng chứng.
