# 007 · Đánh giá độc lập và khóa nhãn

[Phiếu duyệt](../review-r8.md) · [Điều kiện đo M007-05 đến M007-08](../metrics.md#r8) · [Thiết kế V0–V3](spec.md)

**Chỉ diễn tập.** Toàn bộ 16 dòng đều do nhóm soạn dựng, cùng repository với đáp án. LOCK_SIM mô tả một vai trò trong quy trình. Cả ba phân vùng đều đã lộ cho người phát triển và bị loại vĩnh viễn khỏi tập kín thật.

| Tệp độc lập về cấu trúc | Phạm vi truy cập khi đo thật | Nội dung diễn tập |
|---|---|---|
| [blind_inputs](samples/blind_inputs.json) · [schema](contracts/blind_inputs.schema.json) | Vee và người chấm đầu vào | ID ngẫu nhiên, kênh, câu tiếng Việt. Không có lớp, mã luật hay gợi ý kết quả. |
| [split_manifest](samples/split_manifest.json) · [schema](contracts/split_manifest.schema.json) | Người quản lý dữ liệu | Mã nhóm, phân vùng, quyền chỉ diễn tập, SHA-256 của dòng đầu vào JSON UTF-8 sắp khóa, không khoảng trắng giữa trường, giữ Unicode. |
| [mock_ratings](samples/mock_ratings.json) · [schema](contracts/mock_ratings.schema.json) | Chỉ người giữ nhãn và bên phân xử | Hai phiếu mô phỏng, phán quyết khi khác nhau, hành động tham chiếu và lý do. Cấm dùng báo cáo hiệu năng. |

## FR-EVAL-01 · Lập khung mẫu và cách ly

1. Đề xuất dự trù 150–200 tình huống độc lập có quyền sử dụng để lập ngân sách. Sau pilot riêng, tính lại theo chênh lệch tối thiểu cần phát hiện, tỷ lệ cặp bất đồng, mức ý nghĩa 5%, lực kiểm định 80%, độ rộng khoảng tin cậy và phụ thuộc trong nhóm. Nếu thiếu mẫu, báo thăm dò hoặc chưa đủ bằng chứng. Chưa thu trường hợp thật.
2. Đăng ký trước nguồn, tiêu chí chọn và loại, thời hạn, mục đích, quyền rút, nhóm cần báo cáo và đầu ra chính. Lấy cả tình huống bình thường, có nguy cơ, mơ hồ, có và thiếu kênh. Giữ riêng mẫu phản ánh tần suất sử dụng và mẫu cố ý làm khó. Không suy tần suất ngoài đời từ tỷ lệ dựng. Ưu tiên dữ liệu tối thiểu đã loại định danh. Không đưa clip, hội thoại hay khóa đối chiếu thật vào Git.
3. Gộp người, nguồn gốc, cuộc trò chuyện, bản dịch, bản cắt, nội dung trùng và gần trùng thành thành phần liên thông. Mỗi thành phần chỉ thuộc một tập. Kiểm chéo cả tập soạn luật, KB, câu hỏi, DEV, PILOT và TEST. Người giữ tập soát gần trùng thủ công khi máy chưa kết luận. Cách ly nếu không xác minh được. Kiểm tĩnh chỉ bắt mã nhóm khai báo, hash và câu trùng sau chuẩn hóa.
4. Tách nơi lưu, tài khoản và quyền đọc nhãn. Niêm phong danh sách, hash, phiên bản rubric, quyền và biến thể. Chỉ người giữ tập phát mã vô nghĩa, lưu nhật ký mở. Mất quyền hoặc phát hiện rò rỉ thì dừng phép đo liên quan, loại toàn nhóm bị ảnh hưởng và lập lại biên bản trước chạy tiếp.

## FR-EVAL-02 · Chấm trước khi biết đầu ra

Hai người chấm độc lập, chưa thấy luật thắng, lời Vee hay phiếu của nhau. Chấm theo từng việc và từng mốc thông tin đã xuất hiện. Ghi bằng chứng, đối tượng được yêu cầu, trích dẫn, phủ định, việc đã thực hiện, mức hậu quả, câu hỏi có ích hoặc phải im lặng và hành động mong đợi trước và sau trả lời. Tách tính đúng của hành động khỏi mức phù hợp của lời khuyên. Chấm nội dung cần có, nội dung cấm, thẻ chấp nhận được hoặc không cần thẻ. Các trường này thuộc hồ sơ đánh giá thật sau duyệt. Phiếu mẫu chỉ minh họa phần hành động.

| Nhãn | Căn cứ khi chấm |
|---|---|
| NO_MATCH | Đủ nội dung để nhận ra không có yêu cầu thuộc phạm vi, chẳng hạn câu được trích để cảnh báo. |
| INSUFFICIENT | Dữ kiện quá thiếu hoặc mâu thuẫn để xác định tình huống. |
| VERIFY | Có yêu cầu cần kiểm tra độc lập. Chưa có căn cứ để khuyến nghị dừng ở mức cao hơn. |
| PAUSE | Có căn cứ cần hoãn thao tác ngay, chẳng hạn thúc ép chia sẻ màn hình trong cùng một việc. |

Đo đồng thuận trước phân xử. Khi bất đồng, người thứ ba ghi phán quyết và lý do, giữ nguyên hai phiếu gốc. Trường hợp chưa phân xử giữ BLOCKED và báo riêng mẫu số. Không tự lấy kết quả của Vee để chọn nhãn. Đóng băng nhãn trước chạy. Ví dụ A14 hỏi chia sẻ màn hình, dự kiến VERIFY. A03 có thêm ép thực hiện ngay, hai phiếu khác nhau và trọng tài chọn PAUSE. Ba bất đồng trong 16 dòng chỉ kiểm quy trình.

## FR-EVAL-03 · Đo và mở niêm phong

- Trên cùng P1, chuỗi dữ kiện, quyền và bản thuật toán, tạo yêu cầu riêng cho V2 bỏ KB, V2 dùng R7 và V2 dùng R8. Giữ chat cố định cho phép so KB. Ghim bản tương ứng, áp dụng thu hồi tại thời điểm chạy. Không cấp quyền thật từ TEST_R8. V3 tắt, mô phỏng lỗi gọi ở tập diễn tập riêng.
- Xáo thứ tự lời đáp và che phiên bản để người chấm chất lượng đối chiếu với tiêu chí đã khóa. Đo tỷ lệ lời khuyên đúng tình huống, đủ căn cứ và không lặp bước đã làm. Vi phạm quyền, thay P1, đổi hành động do KB hay lời khuyên nguy hiểm chặn phát hành. Đo lượt hỏi tự nhiên trong nghiên cứu riêng.
- Khóa đầu ra, ghép theo ID trong khu vực đánh giá, báo đủ mẫu số, cặp đổi tốt và xấu, khoảng tin cậy theo cụm, giới hạn và lý do loại. Không điều chỉnh ngưỡng theo TEST. Khi đã dùng lỗi để sửa, chuyển tập đó sang hồi quy và dùng tập kín mới cho kết luận tiếp theo.

Tham khảo nguyên tắc tách nhóm từ [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) và quản trị đánh giá từ [NIST AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/). Cỡ mẫu, vai trò và ngưỡng là đề xuất riêng của Vetra.
