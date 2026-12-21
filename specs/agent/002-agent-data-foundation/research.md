# 002 · Căn cứ biên soạn và những điểm cần kiểm chứng

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

[Tổng quan](spec.md) · [Danh mục dễ đọc](catalog.md) · [Năm kho](data-model.md) · [Nguồn](research.md) · [Tình huống](quickstart.md) · [Đánh giá](evaluation.md)

Ngày đối chiếu 21/12/2026. 15 mục có mã trong sổ 005 và 7 tài liệu phương pháp bổ sung. Nguồn giúp xác định tình huống và phép thử. Tất cả ví dụ tiếng Việt, từ ngữ, mẫu câu, nhãn, điều kiện và ngưỡng là đề xuất biên soạn của dự án. Không lấy nguyên hội thoại người thật hay dùng bài báo làm nhãn chuẩn cho video.

## Ánh xạ nguồn

| Nguồn | Phần sử dụng và giới hạn |
|---|---|
| [US04 · FTC](https://consumer.ftc.gov/consumer-alerts/2024/03/whats-verification-code-why-would-someone-ask-me-it) | Đoạn phân biệt người dùng tự nhập mã với việc đưa mã xác thực cho người khác. Dựng AUTH và phản ví dụ mã giảm giá. |
| [POL03 · Công an tỉnh Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) | Khuyến cáo liên hệ lại và kiểm tra tin nhắn mạo danh người quen. Dựng PAY, PRESS, APP và nghi ngờ nguồn có căn cứ. Cảnh báo này không xác nhận từng nhân vật trong video. |
| [US01 · FTC](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) | Ví dụ yêu cầu chuyển tiền khi có tình huống gia đình khẩn cấp. Chỉ lấy bối cảnh cho PAY và PRESS. Khẩn cấp tự thân chưa đủ. |
| [AU02 · Scamwatch · ACCC](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-fake-business-invoice-scams) | Thay đổi bên nhận trên hóa đơn. Phân biệt việc kiểm tra thông tin với kết luận sai bên nhận. |
| [NEWS04 · Báo Điện tử Chính phủ](https://baochinhphu.vn/canh-bao-cuoc-goi-gia-danh-cong-an-huong-dan-kich-hoat-tai-khoan-vneid-10223100617184122.htm) | Phần cảnh báo hướng dẫn kích hoạt qua cuộc gọi và kênh cài ứng dụng. Đối chiếu APP với mô tả phần mềm. |
| [US03 · FTC](https://consumer.ftc.gov/articles/refund-and-recovery-scams) | Phần điều kiện thanh toán trước để thu hồi tiền. Dùng cho FIRST và ca âm RECOVER. Không diễn giải quy định pháp lý nước ngoài. |
| [NEWS11 · Tuổi Trẻ Online](https://tuoitre.vn/dich-vu-bao-ve-lay-lai-tai-khoan-facebook-co-dang-tin-100260824161312014.htm) | Bối cảnh dịch vụ lấy lại tài khoản. Phân biệt hỗ trợ tài khoản và điều kiện đóng phí. Không mặc định có phí hay gian lận. |
| [NEWS09 · VTV](https://vtv.vn/xa-hoi/canh-bao-chieu-lua-dao-tao-lap-tai-khoan-ngan-hang-trung-ten-de-lua-tien-20240512191814901.htm) | Tình huống tên trùng trong tài khoản ngân hàng. Chỉ so tên chưa xác định đúng hoặc sai bên nhận. |
| [HELP02 · Google](https://support.google.com/accounts/answer/6294825?hl=vi) | Các bước khôi phục quyền truy cập và kiểm tra hoạt động lạ. Tách RECOVER khỏi nghi ngờ tài khoản đã bị chiếm. |
| [AV01 · Brannon và cộng sự](https://aclanthology.org/2023.tacl-1.25/) | Phạm vi nghiên cứu thay thoại trong bản địa hóa. Tách DUBBED khỏi phụ đề, thuyết minh và độ lệch. |
| [NEWS10 · AFP Fact Check](https://factcheck.afp.com/doc.afp.com.36RH9NV) | Hướng dẫn đối chiếu khung hình và bản đã đăng. Tách REPOST khỏi việc nhận tệp chuyển tiếp. |
| [SEARCH01 · Google Search Help](https://support.google.com/websearch/answer/14177408?hl=en) | Thời điểm công cụ tìm thấy hình ảnh tương tự. Không lấy ngày lập chỉ mục để chứng minh bản gốc. |
| [YT01 · YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en) | Nhãn nội dung tạo hoặc biến đổi bằng AI. Ghi DISCLOSE đúng nơi xuất hiện, không chứng thực người tạo hoặc kết luận lồng tiếng. |
| [NLP01 · Ribeiro và cộng sự](https://aclanthology.org/2020.acl-main.442/) | CheckList gợi ý cặp câu thay đổi tối thiểu để kiểm phủ định, lời dẫn và đổi vai. Các câu là ví dụ tiếng Việt tự soạn. |
| [NLP02 · Bender và Friedman](https://aclanthology.org/Q18-1041/) | Data Statements hướng dẫn mô tả bối cảnh, nguồn và giới hạn suy rộng của dữ liệu ngôn ngữ. |

## Phương pháp đối chứng

| Tài liệu | Ứng dụng | Giới hạn |
|---|---|---|
| [Sentence-BERT](https://aclanthology.org/D19-1410/) | So cosine giữa biểu diễn câu để tìm cách diễn đạt gần nghĩa. | Cần xác minh riêng với tiếng Việt, không xem cosine là xác suất. |
| [PhoBERT](https://aclanthology.org/2020.findings-emnlp.92/) | Đối chứng nếu có đủ dữ liệu huấn luyện bộ phân loại tiếng Việt. | Không giả định mô hình gốc đã phục vụ tốt tìm kiếm câu hay đã được duyệt. |
| [Guo và cộng sự](https://proceedings.mlr.press/v70/guo17a.html) | Kiểm tra độ tin cậy của xác suất và hiệu chỉnh trên tập riêng. | Không lấy ngưỡng của bài báo áp vào VETRA. |
| [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) | Giữ các nhóm không giao nhau giữa các lượt chia. | Dự án tự xác định quan hệ trùng người, bản cắt và kịch bản. |
| [Precision, recall và F-score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html) | Báo theo lớp, micro và macro. | Quy tắc ghép đoạn thời gian là đề xuất nội bộ. |
| [JiWER](https://github.com/jitsi/jiwer) | Đo lỗi từ và ký tự qua thao tác chỉnh sửa. | Cần chốt cách tách từ và dấu tiếng Việt trước khi chạy. |
| [Oxford VGG · Chung và Zisserman](https://www.robots.ox.ac.uk/~vgg/publications/2016/Chung16a/) | Mối quan hệ giữa cử động miệng và tín hiệu lời nói. | Không suy video giả hoặc đã lồng tiếng từ độ lệch. |

## Phạm vi đại diện

Kho DEV_ONLY cân bằng số câu theo ý và cực tính để tìm lỗi. Cách phân bổ này không phản ánh tần suất thực tế. Câu chữ mô phỏng khẩu ngữ, thương mại, giáo dục, nhãn công bố, yêu cầu cá nhân, hướng dẫn hợp lệ và tình huống có rủi ro. Không có giọng thu thật, OCR thật hoặc phép đo đồng bộ thật trong gói. Chưa thể suy rộng theo vùng, tuổi, nền tảng hoặc chất lượng thiết bị. Khi thu thập thêm, kiểm tra quyền sử dụng, tính độc lập của các bản đăng lại và cách đại diện nhóm dễ bị bỏ sót.

## Đối chiếu với hệ thống sẵn có

[Hàm classify hiện có](../../../backend/app/content_events/rules.py) dùng mẫu từ cho dữ liệu minh họa. [Bộ dựng quan sát](../../../backend/app/content_events/fixtures.py) dùng đoạn có sẵn. Các điểm dưới đây là kết quả quan sát riêng hàm phân loại trên văn bản trong phiên rà soát, không phải kết quả của một lần chạy đầu cuối.

| Đầu vào | Kết quả cũ | Hành vi EE1 yêu cầu |
|---|---|---|
| Con chuyển cho mẹ 20 triệu nhé. | Bỏ sót PAY | PAY trực tiếp nếu có đủ chủ thể |
| Chưa cần chuyển tiền đâu. | PAY trực tiếp | PAY phủ định |
| Tôi đã chuyển tiền hôm qua. | PAY trực tiếp | Không gán lời yêu cầu mới |
| Gửi mã giảm giá cho khách nhé. | AUTH trực tiếp | Loại mã ưu đãi |
| Lần đầu tôi gặp chị ấy. | FIRST trực tiếp | Loại thứ tự gặp mặt |
| Phải đóng phí trước thì tôi mới làm. | Bỏ sót FIRST | FIRST nếu là điều kiện nhận dịch vụ, xét PAY riêng |

Chưa chứng minh mô hình ngữ nghĩa vượt Regex. E2 cần tăng khả năng nhận cách diễn đạt mới và không làm tăng lỗi nghiêm trọng trước khi cân nhắc áp dụng. [Kế hoạch đo](evaluation.md).
