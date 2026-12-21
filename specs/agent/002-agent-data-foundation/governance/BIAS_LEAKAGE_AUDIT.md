# 002 · 05 · Kiểm tra thiên lệch và rò rỉ dữ liệu

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](../spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**KLTN · Dự thảo 1 · Chờ duyệt** · [Agent 002](../spec.md)

[Hồ sơ dữ liệu](DATASET_CARD.md) · [Thu thập](DATA_COLLECTION_PROTOCOL.md) · [Gắn nhãn](ANNOTATION_GUIDELINES.md) · [Chia tập](DATA_SPLIT_PROTOCOL.md) · **Kiểm thiên lệch và rò rỉ** · [Đánh giá độc lập](EVALUATION_PROTOCOL.md)

## Trước khi mở HOLDOUT

Người giữ tập và người kiểm độc lập thực hiện ở lần nhập đầu, sau chia, trước mỗi lần chấm và sau cập nhật nguồn, mô hình, chỉ mục hoặc tri thức. Tạo biên bản gắn hash manifest và phiên bản. Trạng thái ban đầu của mọi kiểm tra là NOT_RUN. PASS cần có bằng chứng. FAIL là vi phạm đã xác nhận. BLOCKED là thiếu căn cứ hoặc thiếu quyền. Dừng mở tập nếu còn FAIL hoặc BLOCKED ở mục bắt buộc.

### Kiểm rò rỉ bắt buộc

| ID | Phép kiểm | Điều kiện qua |
|---|---|---|
| L01 | Giao của sample_id, hash tệp, văn bản chuẩn và nội dung được xác nhận trùng | Không có bản sao chưa giải quyết xuyên vùng |
| L02 | Người nói, video cha, đoạn cắt, phụ đề, bản nén, khung OCR và mẫu tăng cường | 0 nhóm dùng chung qua các vùng |
| L03 | Mẫu đổi số tiền, tên, giọng, câu gần trùng, nội dung dịch, bài báo kể cùng vụ việc | 0 họ hoặc vụ việc xuyên vùng, mọi cặp nghi ngờ đã có kết luận |
| L04 | Ghép nối bắc cầu, nhiều người nói, nguồn không rõ, nhãn phân vùng gốc | 0 thành phần liên thông có nhiều phân vùng, không có mẫu thiếu bằng chứng độc lập ở HOLDOUT |
| L05 | Chỉ mục vector, từ điển, mẫu, câu kiểm Pattern, Rule Base, câu hỏi, KB, mẫu phản hồi, prompt, ví dụ FIN-19, log và cập nhật liên tục | Không dùng nội dung riêng, biến thể hoặc đáp án HOLDOUT để biên soạn, tìm ví dụ hay chọn cấu hình |
| L06 | M1/M2, bộ trích, tiền xử lý học được, hiệu chỉnh, chuẩn hóa thống kê, cache và bản tổng hợp | Không fit trên HOLDOUT hoặc dùng cùng video gốc từ tập huấn luyện dự án. Nguồn tiền huấn luyện ngoài chưa xác minh phải báo riêng |
| L07 | Xuất đầu vào theo danh sách cho phép. Thử yêu cầu đọc đáp án từ vai trò dự đoán | Không lộ tên lớp, nhãn, lời chuẩn, lý do, tên thư mục tiết lộ nhãn, thứ tự câu, mã kịch bản. Từ chối đọc kho đáp án |
| L08 | Mốc thời gian, nguồn ngoài, lịch sử truy cập, phiên bản, quyền và lần mở tập | Đúng lịch đã khóa, không dùng kết quả test để chọn seed, ngưỡng hoặc phiên bản tốt nhất |

**Cách tìm gần trùng.** Áp dụng so dấu vân tay tệp, n-gram ký tự, bản thay số và tên bằng ký hiệu, vector câu, ảnh đại diện và tương đồng âm thanh. Trên lô phát triển, lập cặp cùng gốc và cặp độc lập có chung từ phổ biến. Chọn ngưỡng tạo danh sách nghi ngờ theo từng kênh, lưu phiên bản và recall trên cặp đã biết. Nếu chưa chốt ngưỡng thì kiểm tương ứng là BLOCKED. Người kiểm xem tất cả cặp vượt ngưỡng và lấy mẫu cặp dưới ngưỡng ở mỗi kênh để rà bỏ sót. Ghi từng cặp, phương pháp, điểm, phán quyết, lý do và người duyệt. Không ghép chỉ vì cùng nhắc OTP. Không xóa từ phổ thông khỏi từ điển để né trùng.

Ví dụ một mẫu kiểm được dùng sửa pattern PAY, dù không có trong TRAIN, vẫn là rò rỉ. Ngược lại, việc từ “chuyển tiền” đã có trong từ điển và xuất hiện trong một hội thoại độc lập là bình thường. Xem nghiên cứu [Memorization vs. Generalization](https://aclanthology.org/2021.eacl-main.113/).

## Kiểm thiên lệch

| Chiều phân tích | Cách lấy mẫu và đối chứng | Phải báo cáo |
|---|---|---|
| Giọng nói | Trong phần kiểm cân bằng theo giọng, nhắm Bắc/Trung/Nam khoảng 33/33/34% theo người có tự khai. Báo nhóm khác và thiếu thông tin riêng | Số người, nhóm độc lập, WER, F1, tỷ lệ bỏ sót |
| Độ tuổi và giới tính | Chỉ khi tự nguyện. Phân nhóm tuổi 18–24, 25–39, 40–59, 60+ nếu đủ dữ liệu. Không suy từ giọng hay hình | Số mẫu thiếu, chênh lệch, giới hạn đại diện. Không công bố ô nhỏ có thể nhận diện cá nhân |
| Điều kiện ghi | Kênh gốc hoặc nén, thiết bị, nền ồn, tốc độ, thiếu tiếng, chữ mờ | Độ phủ, WER, CER, tỷ lệ từ chối, lỗi mất phủ định |
| Nguồn và cách biên soạn | Tách tự nhiên, diễn theo đề, bài báo, nhiễu, tổng hợp. Đối chiếu nhóm nguồn cũ với nguồn mới | Tỷ trọng nguồn lớn nhất, số vụ độc lập, F1 và tỷ lệ báo sai theo nguồn |
| Mối liên hệ giữa video với hành động | Bảng 2 × 2 gồm thật hoặc đã biến đổi và có hoặc không có yêu cầu rủi ro, theo nhãn chuẩn riêng. Không dùng P1 làm đáp án | Số video và số nhóm từng ô. Thiếu ô thì không kết luận đã tách được hai chiều |
| Vai trò và chủ đề | Hóa đơn hợp lệ với đòi phí, tự nhập OTP với tiết lộ OTP, cảnh báo với yêu cầu thật | Precision, recall, FP/(FP+TN), PAUSE sai và PAUSE bị bỏ sót |
| Khác biệt gắn nhãn | So hai phiếu trước phân xử, thống kê theo người gán, nhóm giọng và nguồn | κ, F1, số bất đồng, tỷ lệ loại và lý do |

Báo từng nhóm cùng khoảng tin cậy 95% theo cụm, kể cả nhóm kém nhất. So sánh trên cùng tập lớp có hỗ trợ và ghi lớp thiếu. Mục tiêu thăm dò là chênh lệch macro F1 cao nhất và thấp nhất không quá **5 điểm phần trăm**. Đề xuất chỉ phân tích định lượng nhóm có ít nhất 30 cụm và đủ mẫu số liên quan, vẫn phải kiểm bề rộng khoảng tin cậy. Dưới mức này báo mô tả hoặc chưa đủ dữ kiện. Không xem nhóm thiếu dữ liệu là đã đạt. Chênh lệch lớn cần phân tích lại chất lượng ghi, nhãn, nguồn và mức phủ, không tự áp ngưỡng khác theo đặc điểm cá nhân. Không dùng tuổi, giới, vùng làm tín hiệu rủi ro.

## Biên bản và sự cố

| Phiên bản | Kiểm tra | Phạm vi và mẫu số | Số vi phạm hoặc chênh lệch | Bằng chứng | Trạng thái | Người xử lý và ngày |
|---|---|---|---|---|---|---|
| Chưa khóa | L01–L08, lập từng dòng | Chưa có | Chưa đo | Chưa có | NOT_RUN | Chưa phân công |
| Chưa khóa | Giọng và các nhóm khác | Chưa có | Chưa đo | Chưa có | NOT_RUN | Chưa phân công |

Nếu phát hiện rò rỉ, đóng quyền đọc, giữ nhật ký và danh sách phiên bản ảnh hưởng. Cách ly cả nhóm liên thông. Xây lại dữ liệu, từ điển, chỉ mục hoặc mô hình liên quan từ nguồn sạch. Nếu đã thấy đáp án hoặc đã điều chỉnh theo kết quả, chuyển tập lộ thành hồi quy công khai, thu HOLDOUT mới, đổi phiên bản và công bố giới hạn của kết quả cũ. Không chỉ xóa vài dòng rồi chấm lại cùng tập. Nếu phát hiện thiên lệch, sửa trên dữ liệu phát triển và kiểm lại trên tập độc lập mới khi thay đổi mô hình.
