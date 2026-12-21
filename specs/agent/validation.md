# Kiểm tra hồ sơ duyệt

[Hồ sơ](README.md) · [Bộ kiểm tĩnh](validate_review.py)

Dùng Python 3.10+ với jsonschema 4. Chạy từ thư mục gốc.

```powershell
python specs/agent/validate_review.py
git diff --check
```

Bộ kiểm đối chiếu JSON Schema 2020-12, tham chiếu, luật và bước chọn câu trên cờ đã gắn sẵn, thẻ chính TEST_R4, mã mẫu, giới hạn ngân sách trong vết dựng, ca âm và liên kết file Markdown. 34 cặp schema/mẫu, 30 cấu hình cổng LLM, 60 tình huống, 49 đường đi bổ sung, 18 câu, 49 chỉ số. Không đo độ chính xác mô hình, quyền thật, truy cập mạng, hành vi đồng thời, chất lượng ngôn ngữ hoặc tích hợp backend. Các trường hợp này vẫn cần chạy theo [007](007-agent-evaluation/spec.md).

## Kiểm bổ sung

257 đầu vào bảng quyết định, 14 hàng có thể thắng, 127 tập lựa chọn Q08, liên kết hai loại nguồn trên 22 thẻ, 65 ca kiểm K01–K16 và 24 ca kiểm K17–K22. Bộ kiểm chỉ xác nhận siêu dữ liệu. Vòng kiểm bài báo thực hiện riêng tại [sổ đối chiếu](005-agent-knowledge-base/verification.md). Không dùng lại đầu ra kiểm tĩnh để báo cáo chất lượng vận hành.

Kết quả kiểm tĩnh ngày 20/12/2026 đạt 25 cặp schema/mẫu, 257 đầu vào (7 sự kiện rủi ro và 1 cờ xung đột, cộng ca thiếu dữ kiện), 14 hàng có thể được chọn, 33/127 tập Q08 được chấp nhận đúng dự kiến và 24 ca truy hồi mới. Vẫn cần thử với dữ liệu thật sau duyệt.

Phạm vi bổ sung ngày 21/12/2026 gồm [bằng chứng biên soạn K01–K16](005-agent-knowledge-base/verification.md) và [65 ca kiểm điều kiện](007-agent-evaluation/samples/card_review.json). Kiểm tĩnh không chứng nhận nhà xuất bản, không xác nhận quyền thương mại và không đo hiệu năng trên video.

Kết quả ngày 21/12/2026 · 26 cặp schema/mẫu, 22 hồ sơ căn cứ, 89 ca điều kiện thẻ và 60 ca hội thoại qua kiểm tĩnh. Không gọi mô hình bên ngoài. Các nguồn không tải lại được được ghi riêng trong sổ đối chiếu.

## QB-C.2

Bổ sung 49 đường đi, trong đó 19 ca im lặng ngay và 35 lượt trả lời hoặc bỏ qua trên 30 ca còn lại. Kiểm cả 94 lựa chọn, đường SKIP, điều kiện thiếu, dữ kiện đã biết, chặn hỏi lại, giới hạn ba câu, ưu tiên thẻ và năm gợi ý cục bộ. Các cờ được gắn trước, quyền dùng thẻ và gợi ý là giả lập. Không dùng kết quả này để suy ra độ chính xác khi phân tích video thật.

## EE1 · Trích xuất sự kiện

[Danh mục](002-agent-data-foundation/catalog.md) có 12 mã, 52 nhóm từ với 174 biến thể, 22 mẫu cấu trúc, 110 ví dụ phát triển và 52 tình huống duyệt. Kiểm schema 5 kho, nguồn khai báo, điều kiện SELF_ONLY, phép đo SYNC, trùng câu sau chuẩn hóa, 22 cặp khớp và phản ví dụ cùng các luật mẫu. Đây là kiểm tĩnh trên nhãn dựng sẵn. Chưa kiểm chất lượng ASR, OCR, mô hình ngữ nghĩa hoặc phép đo SYNC trên dữ liệu thật.

## Kiểm bổ sung theo ENG03 v4.4

Bộ kiểm đảo kết quả ở cả 30 cấu hình, liên kết 21 nhánh phản hồi với 001, kiểm 18 bước ngân sách trên 4 hồ sơ, 3 câu có phiên bản ENG03_44 và 12 lệnh mới kiểm đáp án theo phiên bản, 10 ca chuyển từ câu trả lời sang luật và 3 ca trước, sau phát hành và thu hồi giả lập. Từ chối mẫu sinh khi MATCH, PAUSE hoặc gắn thẻ vào đầu ra MISS. Không gọi mạng. Phần QB-C.2 và EE1 được kiểm riêng để bảo toàn tài liệu thử nghiệm.
