# 002 · 06 · Quy trình đánh giá độc lập và nghiệm thu

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](../spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**KLTN · Dự thảo 1 · Chờ duyệt** · [Agent 002](../spec.md)

[Hồ sơ dữ liệu](DATASET_CARD.md) · [Thu thập](DATA_COLLECTION_PROTOCOL.md) · [Gắn nhãn](ANNOTATION_GUIDELINES.md) · [Chia tập](DATA_SPLIT_PROTOCOL.md) · [Kiểm thiên lệch và rò rỉ](BIAS_LEAKAGE_AUDIT.md) · **Đánh giá độc lập**

## Phân công và điểm khóa

Tài liệu này quy định **ai được mở tập, khi nào chấm và cách quyết định**. [Bảng M002-01 đến M002-20](../evaluation.md) là nguồn duy nhất về công thức, ngưỡng và đơn vị. [Phiếu đo 007](../../007-agent-evaluation/samples/scorecard.json) vẫn ở trạng thái NOT_RUN. Không dùng việc qua kiểm schema để báo điểm xử lý video.

| Mốc | Chủ trì | Điều kiện chuyển bước |
|---|---|---|
| G0 · Trước thu | Phụ trách khoa học và quản lý dữ liệu | Duyệt 6 tài liệu, mục tiêu, quyền, hạn lưu, nguồn và phân vai |
| G1 · Trước chia chính thức | A/B/C và người giữ tập | Khóa hướng dẫn sau pilot. Với từng lô đã nhận, gắn đôi, đo nhất trí, phân xử và ghi nguồn cha. Lặp G1 cho lô 04 khi thu sau khóa cấu hình |
| G2 · Trước tinh chỉnh | Người giữ tập | Tách nhóm, cất riêng đầu vào và nhãn, khóa danh sách kiểm 01–03 và chính sách thu kiểm 04. Qua kiểm rò rỉ vòng đầu |
| G3 · Trước mở đáp án | Nhóm phát triển nộp cấu hình, người kiểm duyệt | Khóa E0/E1/E2 và E3 nếu có, ngưỡng hiệu chỉnh, tiêu chí so sánh, danh sách ca bắt buộc, tiêu chí nhóm thiếu, seed và số lần chạy. Thu xong 04 sau mốc khóa, hoàn tất G1 và G2 cho lô này, rà lại quyền và L01–L08 trên đủ 4 bộ |
| G4 · Trước công bố | Người giữ tập và người nghiệm thu | Khóa dự đoán trước ghép đáp án, báo cả trường hợp thất bại và nhóm thiếu. Xác nhận giới hạn suy rộng, phiên bản và lần chạy |

## Bốn bộ đánh giá

**EE-TEST-01 · 1.100 câu cân bằng**. 11 mã văn bản × 5 cực tính × 20 câu mới, trong đó có 220 câu phủ định và 220 câu trích dẫn. Chấm từng ô, trung bình macro và số mẫu. Không suy tỷ lệ xuất hiện tự nhiên từ thiết kế cân bằng. Không kiêm nhiệm bài thử từ điển hay 2.550 lượt thử mẫu. SYNC không tham gia.

**EE-TEST-02 · 300 ca khó**. Mỗi ca có nhóm chính và có thể có nhãn phụ. Không lấy ca EE1 đã công khai rồi thay tên. Khóa trước danh sách ca bắt buộc và lỗi không được phép. Ca nhiễu có kiểm soát phải giữ nguồn cha trong cùng vùng và báo riêng.

| Nhóm chính | Ca |
|---|---:|
| Phủ định phức tạp | 40 |
| Trích dẫn và cảnh báo | 40 |
| Nhiều người nói | 30 |
| Nhiều hành động, giao dịch | 30 |
| Tiếng lóng và viết tắt | 30 |
| Lỗi ASR làm đổi nghĩa | 30 |
| OCR sai hoặc phụ đề nhiễu | 25 |
| Yêu cầu gián tiếp | 25 |
| Giải trí và đóng vai | 25 |
| Thiếu ngữ cảnh | 25 |

**EE-TEST-03 · 500 video**. Đánh giá từ video đến bằng chứng và hành động 003. Dùng một nhóm chính ở bảng dưới. Lập riêng bảng 2 × 2 về nguồn kỹ thuật và hành động rủi ro với nhãn được kiểm chứng. Không gán bản đăng lại hoặc video có nhãn AI thành giả mạo nếu thiếu căn cứ. Không cộng khung OCR vào số video. Tách video tự nhiên và mô phỏng khi báo điểm.

| Nhóm chính | Video |
|---|---:|
| Giao tiếp đời thường | 100 |
| Giao dịch hợp lệ | 75 |
| Mô phỏng lừa đảo | 75 |
| Tin tức, cảnh báo | 75 |
| AI hoặc lồng tiếng có căn cứ | 50 |
| Đăng lại, cắt hoặc đổi chú thích | 50 |
| Thiếu kênh, mờ hoặc nhiễu | 50 |
| Hội thoại nhiều người | 25 |

**EE-TEST-04 · 200 ca ngoài**. Đề xuất 100 ca ở nguồn chưa xuất hiện trong phát triển và 100 ca phát sinh sau ngày khóa cấu hình. Ghi ngày nội dung phát sinh riêng với ngày tải. Chọn nhóm chính một lần nếu thỏa hai tiêu chí. Với nhánh nguồn mới, giữ kênh, tác giả hoặc đơn vị xuất bản ngoài toàn bộ dữ liệu phát triển. Với nhánh thời gian mới, cho phép nguồn quen nhưng không trùng người, kịch bản hay vụ việc. Nếu chưa đủ thời gian quan sát thì ghi BLOCKED, không đổi tên ca cũ để bù. Không dùng LLM tạo mẫu kiểm.

## Cấu hình thử và chống xem trước

1. Chốt E2 so với E1 là phép so chính. E0 là mốc tham khảo với khác biệt nghĩa FIRST đã công bố. E3 chỉ đưa vào nếu đăng ký trước. Chọn cấu hình dự kiến phát hành trên DEV, hiệu chỉnh trên CALIBRATION. Tập cân bằng có thể làm xác suất lệch khỏi thực tế. Ghi tỷ lệ lớp và giới hạn hiệu chỉnh, chỉ tuyên bố xác suất phù hợp triển khai sau khi có nhóm tự nhiên đại diện.
2. Khóa phiên bản và hash dữ liệu, tokenizer, ASR/OCR, bộ đo, từ điển, chỉ mục, mẫu, thuật toán, ngưỡng, luật, KB và code. Tắt cập nhật tri thức, ghi ngược từ hội thoại và gửi dữ liệu ra ngoài trong phép thử. Chặn mọi gọi LLM sinh văn bản ở 002. Cùng phần cứng, cùng đầu vào, cùng giới hạn tài nguyên.
3. Chạy ba mức riêng. Mức A chấm trên văn bản do người đối chiếu, không cấp vai và phạm vi chuẩn nếu mục tiêu là dự đoán hai trường đó. Mức B dùng ASR/OCR thật, không cấp bản chuẩn. Mức C xử lý video, dùng cùng chính sách 003 và ngữ cảnh được phép. Khóa dự đoán cả ba trước khi đọc đáp án. Tách các thử nghiệm có vai gắn sẵn thành phép chẩn đoán, không thay điểm đầu cuối.
4. Người giữ tập xuất dữ liệu tối thiểu, chạy cấu hình đã khóa trong vùng kiểm soát, lưu thời gian, hash dự đoán và log. Một đợt so sánh gồm tất cả cấu hình đã đăng ký. Chỉ chạy lại lỗi hạ tầng có biên bản, giữ nguyên cấu hình, ghi lần lỗi và xác nhận chưa lộ đáp án. Sau khi xem kết quả, không sửa và chọn lại trên cùng HOLDOUT.
5. Bộ chấm ghép mã mù với đáp án. Báo ma trận nhầm lẫn, mức thay đổi theo cặp, lỗi mới và lỗi đã sửa, từng nguồn và nhóm. Không gộp bốn bộ thành một điểm. Luôn phân biệt số câu, số video, người và số cụm độc lập.

## Đọc kết quả và quyết định

- Báo từng chỉ số cùng tử số, mẫu số, độ phủ, khoảng tin cậy 95% theo nhóm và lý do chưa đo. Đề xuất bootstrap 2.000 lần, lấy lại mẫu theo component_id, dùng cùng chỉ số cụm cho hai cấu hình, seed 2027. Không lấy từng khung hoặc từng câu cùng người làm đơn vị độc lập. Với 0 lỗi hiếm, không dùng khoảng bootstrap suy biến để khẳng định rủi ro bằng 0.
- Ví dụ, nếu mỗi quan sát là phép thử Bernoulli độc lập cùng xác suất và không thấy lỗi, cận trên một phía 95% là `1 − 0,05^(1/n)`. Cần ít nhất 149 quan sát để cận trên nhỏ hơn 2%. Với 20 quan sát, cận còn khoảng 13,91%. Đây là [khoảng nhị thức chính xác](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm) cho một tỷ lệ. Không áp công thức trực tiếp cho cụm phụ thuộc hoặc đồng thời cho 55 ô. Nếu có lỗi, tính cận theo số lỗi quan sát. Phân biệt tỷ lệ quan sát đạt mục tiêu với việc đủ bằng chứng cho tuyên bố dưới 2%.
- Chỉ xem xét đạt khi đủ quyền, đủ lớp bắt buộc, không có vi phạm nguồn, phạm vi, ngân sách hay lỗi ở ca bắt buộc được khóa trước. Đối chiếu 20 chỉ số, báo M002-08 và M002-09 riêng. WER, CER, độ phủ, SYNC, ECE và giới hạn tài nguyên còn cần chốt theo pilot trước G3. Thiếu tiêu chí cần thiết thì chưa kết luận đủ điều kiện triển khai. Nếu E2 không cho lợi ích đủ thuyết phục so với E1, giữ phương án đơn giản đã đạt yêu cầu hoặc ghi chưa chọn được.
- Sau khi có kết quả, báo PASS, FAIL hoặc BLOCKED theo điều kiện đã duyệt bên cạnh trạng thái đo của 007. Không ghi 0 cho mẫu số rỗng. Nếu sai phạm vi hay lộ dữ liệu, thực hiện [quy trình sự cố](BIAS_LEAKAGE_AUDIT.md) trước khi dùng lại kết quả.

## Phiếu quyết định còn trống

| Nội dung | Bằng chứng phải đính kèm | Trạng thái |
|---|---|---|
| Quyền, nguồn, mẫu và nhóm thực đạt | Phiên bản, hash, bảng thiếu và biên bản loại | Chưa thu |
| Nhất trí và chất lượng chuẩn | Hai phiếu độc lập, κ, F1, phạm vi, bất đồng và phân xử | Chưa chấm |
| Tính độc lập | Nhật ký L01–L08, phiên bản kho và thời gian đóng băng | Chưa kiểm dữ liệu thật |
| So sánh và giới hạn | M002-01…20, khoảng tin cậy, phân nhóm, lỗi và chi phí | NOT_RUN |
| Kết luận | Người lập, người duyệt, ngày, phạm vi áp dụng, ngoại lệ và ngày kiểm lại | Chờ duyệt thiết kế |
