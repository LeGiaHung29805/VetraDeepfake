# Đối chiếu chuẩn công khai và tiêu chí duyệt Vee

[Trở về hồ sơ](README.md) · [Đối chiếu các bài báo](005-agent-knowledge-base/verification.md) · [Kiểm tự động](validation.md)

Ngày rà 20/12/2026. Mỗi tài liệu bên dưới điều chỉnh một phần thiết kế. Vee dùng cấu trúc JSON riêng. Chưa kiểm trao đổi tệp DMN, RDF hoặc QTI với công cụ bên ngoài. Chưa có đánh giá tuân thủ ISO hoặc WCAG trên sản phẩm.

## 1. Rule Base

| Căn cứ | Khoảng trống tìm thấy | Áp dụng và kiểm chứng |
|---|---|---|
| [OMG DMN 1.5, decision table hit policies](https://www.omg.org/spec/DMN/1.5/PDF#page=126) | Nhiều luật cùng đúng như PAY, PRESS và AUTH. Thứ tự từng nằm ngầm trong danh sách. | Ghi rõ chính sách FIRST cho cả bảng. Dùng thứ hạng để chọn dòng đầu tiên, giữ mọi hàng trùng để kiểm toán. Kiểm hết 256 tổ hợp của 7 cờ rủi ro và CONFLICT, thêm một ca thiếu thông tin. |
| [JSON Schema Validation 2020-12](https://json-schema.org/draft/2020-12/json-schema-validation) | uniqueItems không bắt được hai đối tượng khác nội dung nhưng trùng mã. | Kiểm trường bắt buộc, enum, loại khóa lạ bằng schema. Kiểm liên tệp mã, thứ hạng, trường hợp không tới được và điều kiện trùng bằng Python. |

**Tiêu chí riêng của Vee** · R14 là mặc định duy nhất. FIRST của bảng nghĩa là chọn luật, khác với mã sự kiện FIRST về phí trả trước. Không coi hit policy là hướng dẫn chọn hành động cụ thể. [Xem bảng luật](003-agent-rule-base/data-model.md).

## 2. Knowledge Base

| Căn cứ | Khoảng trống tìm thấy | Áp dụng và kiểm chứng |
|---|---|---|
| [W3C SKOS Reference, S13–S14](https://www.w3.org/TR/skos-reference/) | Nhầm tên gọi với điều kiện đủ. | Dùng title là nhãn ưu tiên tiếng Việt theo mã và phiên bản. aliases chỉ hỗ trợ tìm ứng viên. Chuẩn hóa Unicode, loại trùng với nhãn chính, chặn lựa chọn chỉ dựa trên từ khóa. |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | Nhiều URL cùng dẫn một thông báo. | Gắn thẻ và phiên bản với nguồn, vị trí, bên công bố, ngày kiểm và nhóm phát ngôn. Quy trình biên soạn, duyệt và thu hồi có vai trò riêng. |
| [W3C DQV, Working Group Note](https://www.w3.org/TR/vocab-dqv/) | Đếm số thẻ chưa đo được chất lượng. | Đo phạm vi có nguồn, số nhóm độc lập, hạn dùng, độ chính xác và thu hồi. DQV là tài liệu hướng dẫn mô tả chất lượng. |

**Quyết định biên tập** · Thẻ tình huống bổ sung cần ít nhất một nguồn báo chí và một tài liệu chính thức đúng phạm vi. Khi cả hai cùng dẫn một đơn vị, ghi rõ giới hạn, không nhân đôi mức tin cậy. Chỉ dẫn có thể thay đổi theo nhà cung cấp phải kiểm lại hiệu lực trước khi phát hành. [Đọc từng cặp](005-agent-knowledge-base/verification.md).

## 3. Question Bank

| Căn cứ | Khoảng trống tìm thấy | Áp dụng và kiểm chứng |
|---|---|---|
| [UK Government Analysis Function, Questionnaire design guidance](https://analysisfunction.civilservice.gov.uk/policy-store/questionnaire-design-guidance/) và [Pew Research Center, Writing Survey Questions](https://www.pewresearch.org/writing-survey-questions/) | Câu gợi giả định, lựa chọn chồng nhau, người xem không biết phải chọn gì. | Q03 hỏi về thời gian, Q04 tách việc chỉ thấy tên và đã xác minh, Q05 xác định nguồn nhận trực tiếp. Mỗi câu có hướng dẫn xử lý trường hợp giao nhau. Chưa rõ và bỏ qua được giữ riêng. |
| [1EdTech QTI 3, Best Practices and Implementation Guide](https://www.imsglobal.org/spec/qti/v3p0/impl) | Giới hạn chọn chưa gắn với từng câu. | Dùng ý tưởng ID ổn định và số lựa chọn của choice interaction. Kiểm 127 tập con không rỗng của Q08, cho 31 tập công bố và 2 lựa chọn độc quyền. Không có đáp án đúng hoặc điểm thi cho người xem. |

Các hướng dẫn khảo sát giúp viết câu trung tính. Hiệu quả khi hội thoại vẫn cần phỏng vấn thử. Cho người xem diễn đạt lại câu hỏi và chỉ ra lựa chọn phù hợp trong tình huống vừa đọc. Nếu hai mục đều hợp lý, ghi lỗi và sửa trước khi đo chính thức.

## 4. Response Templates

| Căn cứ | Khoảng trống tìm thấy | Áp dụng và kiểm chứng |
|---|---|---|
| [ISO 24495-1:2023, phạm vi và tóm tắt công khai](https://www.iso.org/standard/78907.html) | Một mẫu thiếu thông tin luôn gợi ý xin video mới dù vấn đề nằm ở nguồn. | Rút ngắn câu nền. Chỉ gợi ý thêm bản có tiếng khi thực sự thiếu tiếng. Kiểm người xem có thể tìm, hiểu và dùng bước tiếp theo. Chưa đối chiếu toàn văn trả phí. |
| [WCAG 2.2, SC 3.3.1, 3.3.2, 3.3.3 và 4.1.3](https://www.w3.org/TR/WCAG22/) | Chưa tách thông báo trạng thái, cảnh báo khẩn và kết quả. | Phân delivery, nêu lỗi và cách sửa bằng chữ, gắn hướng dẫn với nhóm lựa chọn. Kiểm thủ công focus, bàn phím và trình đọc màn hình. |

## Trước khi duyệt

- [ ] Phê duyệt từng ngoại lệ, quyền sử dụng và phạm vi áp dụng ở Việt Nam.
- [ ] Thử cách hỏi bằng tiếng Việt trên nhóm độc lập, gồm người dùng chọn chưa rõ hoặc từ chối.
- [ ] Chấm lời dẫn, thẻ và câu do LLM viết lại trên cùng đầu vào. Kiểm cả khi thiếu nguồn và khi nguồn mới bị rút.
- [ ] Đối chiếu [chỉ số](metrics.md) và lưu bằng chứng trước khi bật cho người dùng.
