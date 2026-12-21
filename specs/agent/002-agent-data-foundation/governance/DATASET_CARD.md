# 002 · 01 · Hồ sơ dữ liệu tiếng Việt cho khóa luận

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](../spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**KLTN · Dự thảo 1 · Chờ duyệt** · [Agent 002](../spec.md)

**Hồ sơ dữ liệu** · [Thu thập](DATA_COLLECTION_PROTOCOL.md) · [Gắn nhãn](ANNOTATION_GUIDELINES.md) · [Chia tập](DATA_SPLIT_PROTOCOL.md) · [Kiểm thiên lệch và rò rỉ](BIAS_LEAKAGE_AUDIT.md) · [Đánh giá độc lập](EVALUATION_PROTOCOL.md)

## Quyết định đề nghị duyệt

Dùng năm kho để nhận diện **hành động trong lời nói và chữ**, kiểm quyền ghi sự kiện từ người xem và tiếp nhận phép đo đồng bộ. Chấm riêng ý nghĩa lời thoại, tính hợp lệ của bằng chứng và hành động do 003 khuyến nghị. Không dùng nhãn lừa đảo hay điểm Deepfake thay nhãn sự kiện.

| Kho | Đang có trong [EE1](../catalog.md) | Mục tiêu KLTN | Đơn vị được tính |
|---|---|---|---|
| Event Dictionary | 12 mã | 12 mã | Một định nghĩa đã duyệt, có nguồn, điều kiện nhận và loại |
| Event Lexicon | 174 biến thể thuộc 52 nhóm | 1.200 biến thể | Một cụm chuẩn hóa trong một mã và vai trò. Báo thêm số cụm duy nhất toàn kho |
| Event Pattern Library | 22 mẫu | 170 mẫu | Một cấu trúc có điều kiện nghĩa riêng, không nhân bản do thay từ đồng nghĩa |
| Event Classification Dataset | 110 câu dựng | 5.500 câu | Một câu hoặc mệnh đề tiếng Việt có một mã trọng tâm và một cực tính chính để phân tầng |
| Event Evaluation Dataset | 52 tình huống đã lộ đáp án | 1.100 câu cân bằng, 300 ca khó, 500 video, 200 ca ngoài | Mỗi bộ có mẫu số riêng. Không cộng các góc nhìn của cùng nguồn thành mẫu độc lập |

**Trạng thái thực tế** · Chưa xác nhận mẫu KLTN độc lập nào trong gói này. Số liệu bên phải là kế hoạch sau duyệt. 110 câu DEV_ONLY và 52 ca REVIEW_ONLY ở lại bộ minh họa, không bù vào chỉ tiêu 5.500 hoặc HOLDOUT. Các mục từ và mẫu EE1 được tính vào mục tiêu tương ứng chỉ sau khi qua rà soát. Dữ liệu có nhãn ẩn nằm ngoài Git. Lần cập nhật này không thu âm, không tạo dữ liệu thật và không thay đổi P1.

## Phân bổ theo mã

| Mã | Biến thể | Cấu trúc | Câu phát triển | Câu cân bằng độc lập |
|---|---:|---:|---:|---:|
| AUTH | 150 | 25 | 500 | 100 |
| PAY | 180 | 25 | 500 | 100 |
| PRESS | 160 | 25 | 500 | 100 |
| APP | 130 | 20 | 500 | 100 |
| FIRST | 100 | 15 | 500 | 100 |
| MISMATCH | 90 | 10 | 500 | 100 |
| RECOVER | 100 | 12 | 500 | 100 |
| UNVERIFIED_ORIGIN | 90 | 10 | 500 | 100 |
| DUBBED | 70 | 8 | 500 | 100 |
| REPOST | 70 | 10 | 500 | 100 |
| DISCLOSE | 60 | 10 | 500 | 100 |
| SYNC | 0 | 0 | 0 | 0 |
| **Tổng** | **1.200** | **170** | **5.500** | **1.100** |

- Mỗi mã văn bản có 5 cực tính, mỗi ô hướng tới 100 câu phát triển và 20 câu kiểm độc lập. Giữ toàn bộ nhãn phụ khi một câu có nhiều ý. Chỉ đếm câu một lần theo ô trọng tâm đã ghi trước. Báo cả số câu độc nhất và số lượt nhãn.
- Mỗi mẫu cấu trúc có 5 câu khớp, 5 phản ví dụ, 3 phủ định hoặc trích dẫn và 2 câu mơ hồ. 170 × 15 = 2.550 lượt kiểm hành vi trên nguồn phát triển. Một câu có thể thử nhiều mẫu. Mỗi định nghĩa văn bản liên kết 10–20 ví dụ dương, 10–20 âm và 5–10 mơ hồ từ TRAIN.
- MISMATCH, DUBBED và UNVERIFIED_ORIGIN chỉ ghi dữ kiện khi người xem xác nhận. Với các mã này, chấm hiểu ý tự khai và quyền ghi riêng. SYNC chỉ được kiểm trên đoạn nghe nhìn có chuẩn hoặc ca thiếu kênh. [Danh mục gốc](../data-model.md) giữ nguyên 8 mã quan sát được, 3 mã tự khai và 1 mã đo.

## Người, video và khung hình

Tuyển dự kiến 60–100 người trưởng thành tự nguyện, mỗi người 8–12 đoạn dài khoảng 10–30 giây. Con số 480–1.200 đoạn thô phụ thuộc tuyển thực tế. Người tham gia không mặc nhiên đại diện dân số. 500 video đánh giá phải có nguồn hợp lệ và tách người khỏi phần phát triển, có thể kết hợp dữ liệu được cấp quyền với phần tự thu. Một video có thể có nhiều người và nhiều đoạn. Không đồng nhất số video với số người độc lập.

Mục tiêu bổ sung là 1.000 khung OCR có bản đọc đã đối chiếu. Nếu lấy từ video kiểm, khung chỉ thuộc chính tập kiểm đó. Không tính thành 1.000 video độc lập. Báo riêng số video cha, số người, số nhóm và tỷ lệ không đo được.

## Phạm vi, quản lý và giới hạn

| Trách nhiệm | Người phụ trách sau khi được phân công | Sản phẩm cần ký |
|---|---|---|
| Quyền và lưu trữ | Quản lý dữ liệu | Sổ nguồn, phạm vi sử dụng, thời hạn, lệnh rút |
| Chuẩn nhãn | Hai người gắn nhãn A/B và người phân xử C | Hướng dẫn đúng phiên bản, hai phiếu độc lập, biên bản phân xử |
| Dữ liệu kiểm | Người giữ tập kiểm độc lập với người tinh chỉnh | Manifest, quyền đọc, nhật ký truy cập và mở khóa |
| Phát triển | Nhóm mô hình | Cấu hình đóng băng, chỉ mục, phiên bản từ điển, kết quả DEV |
| Nghiệm thu | Người phụ trách khoa học | Duyệt thiết kế, sai lệch kế hoạch và giới hạn công bố |

Nếu thiếu nhân sự, thu hẹp phạm vi tuyên bố độc lập và ghi rõ vai trò kiêm nhiệm. Không cấp người tinh chỉnh quyền xem trước đáp án kiểm.

Mỗi lần phát hành lưu mã phiên bản, ngày chốt, nguồn, quyền, mẫu loại, số lượng thực đạt từng ô, điều kiện ghi, phần tổng hợp, thiếu nhóm và thay đổi so với bản trước. Mỗi báo cáo cần nêu đối tượng chưa đại diện, giới hạn theo thiết bị, giọng, kênh và nguồn. Khung mô tả tham khảo [Data Statements for NLP](https://aclanthology.org/Q18-1041/). Số lượng và ngưỡng là đề xuất riêng của VETRA.
