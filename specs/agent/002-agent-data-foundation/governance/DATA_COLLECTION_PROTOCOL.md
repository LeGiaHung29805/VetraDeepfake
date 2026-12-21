# 002 · 02 · Quy trình thu thập và quản lý quyền

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](../spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**KLTN · Dự thảo 1 · Chờ duyệt** · [Agent 002](../spec.md)

[Hồ sơ dữ liệu](DATASET_CARD.md) · **Thu thập** · [Gắn nhãn](ANNOTATION_GUIDELINES.md) · [Chia tập](DATA_SPLIT_PROTOCOL.md) · [Kiểm thiên lệch và rò rỉ](BIAS_LEAKAGE_AUDIT.md) · [Đánh giá độc lập](EVALUATION_PROTOCOL.md)

## 1. Lập hạn ngạch trước khi thu

Bảng dưới là một phân bổ khả thi theo nguồn chính, chưa phải số thu được. Nếu một mẫu được sửa từ bản thu, lưu cả nguồn cha nhưng chỉ đếm theo một hàng. Ghi riêng các cờ dùng AI, nhiễu và người xác minh.

| Nguồn chính | TRAIN | DEV | CALIBRATION | Tổng |
|---|---:|---:|---:|---:|
| Hội thoại tự nhiên có quyền | 900 | 425 | 600 | 1.925 |
| Người biên soạn dựa trên tình huống có căn cứ | 600 | 250 | 250 | 1.100 |
| Người tham gia tự diễn đạt | 850 | 275 | 250 | 1.375 |
| Câu tổng hợp ngoại tuyến, nếu được duyệt | 740 | 85 | 0 | 825 |
| Biến thể lỗi ASR, OCR hoặc nhiễu có kiểm soát | 210 | 65 | 0 | 275 |
| **Tổng** | **3.300** | **1.100** | **1.100** | **5.500** |

Tỷ lệ tương ứng 35%, 20%, 25%, 15% và 5%. Đề xuất trần câu có LLM hỗ trợ là 25% TRAIN, 10% DEV, 0% CALIBRATION và toàn bộ HOLDOUT. Kiểm cả nguồn tổ tiên để không che biến thể tổng hợp dưới nhãn nhiễu. Nếu không dùng LLM, thay phần này bằng câu tự nhiên hoặc người tự diễn đạt đúng quyền, lưu thay đổi. Giới hạn gọi LLM khi chạy Agent 002 vẫn bằng 0.

## 2. Xét nguồn trước khi nhập

| Nguồn ứng viên | Công dụng | Việc phải làm trước khi dùng |
|---|---|---|
| [ViMD](https://aclanthology.org/2024.emnlp-main.426/) và [thẻ dữ liệu](https://huggingface.co/datasets/nguyendv02/ViMD_Dataset) | Khảo sát lỗi ASR theo giọng | Kiểm điều khoản tại phiên bản tải, phạm vi tạo bản dẫn xuất, người trùng và split công bố |
| [VietSuperSpeech](https://arxiv.org/abs/2603.01894) | Khẩu ngữ và lỗi chép lời | Bài báo mô tả nhãn tự động. Nghe lại và ghi bản chuẩn riêng nếu đủ quyền. Giữ nguyên kênh gốc để tách nguồn |
| [VinText](https://github.com/VinAIResearch/dict-guided) | Thử OCR chữ trong cảnh | Kiểm giấy phép dữ liệu riêng với mã nguồn. Bổ sung chữ chạy và phụ đề từ video có quyền |
| [Nguồn chính thống và báo chí đã đối chiếu](../research.md) | Thiết kế cả ca rủi ro và giao dịch hợp lệ | Ghi bài gốc, vụ việc, bản đăng lại. Biên soạn mới. Không nhập bài báo như hội thoại thật |
| Thu có đồng ý hoặc đối tác cấp quyền | Hội thoại thật, video tự diễn đạt và đối chứng | Định danh giả, kiểm quyền từng người, phương tiện, lưu trữ, chia sẻ và khả năng thu hồi |

Một URL công khai không tự chứng minh quyền sử dụng. Đưa nguồn chưa rõ quyền vào QUARANTINE. Mỗi lần lấy dữ liệu cần bản ghi nguồn, phiên bản, ngày truy cập, mục đích cho phép, hạn lưu, nơi cất bằng chứng quyền, giới hạn chuyển giao, đầu mối rút và người duyệt. Không lấy tin riêng, video upload của người dùng hoặc bản ghi cuộc gọi chỉ vì nhóm có thể truy cập. Không gửi chúng tới dịch vụ sinh văn bản.

## 3. Thu video và lời thoại

1. **Trước tuyển**. Phê duyệt phiếu thông tin nghiên cứu, đầu mối liên hệ, nơi lưu, mốc xóa cụ thể và thủ tục rút. Tách lựa chọn thu tiếng, thu hình, chép lời, gắn nhãn, đào tạo, đánh giá và công bố trích đoạn. Chỉ đưa vào mục đích được chấp nhận. Không dùng mặc định đồng ý. Loại cảnh có người ngoài chưa được phép.
2. **Phân người theo nhóm trước khi giao đề**. Dành người và họ kịch bản riêng cho phát triển, hiệu chỉnh và kiểm. Dự trù 60–100 người, 8–12 đoạn/người. Ví dụ 100 người × 10 đoạn cho 1.000 đoạn trước lọc. Nếu lấy 50 người cho video kiểm thì chỉ đạt 500 khi tất cả đoạn đủ chuẩn và có thể tính là video riêng. Bù thiếu bằng video khác có quyền hoặc tuyển bổ sung sau duyệt. Không cắt đoạn, đổi tốc độ hay nhân bản để đủ chỉ tiêu.
3. **Giao mục tiêu, tránh đọc thuộc**. Ví dụ yêu cầu người tham gia tự diễn đạt việc nhờ người thân thanh toán hộ. Nhóm khác kể lại một cảnh báo, giải thích hóa đơn hợp lệ hoặc mô tả ứng dụng. Không tiết lộ mã cần chấm. Đổi thứ tự chủ đề và thiết bị giữa người tham gia, không giao mọi ca nguy cơ cho một giọng. Dùng thông tin hư cấu, không chuyển tiền thật, không dùng thông tin tài khoản hoặc mã thật.
4. **Tiếp nhận**. Gán mã ngẫu nhiên, ghi người, ngôn ngữ, phương thức thu, bối cảnh, thiết bị, tiếng ồn, tình trạng kênh và nguồn cha. Tách dữ liệu liên hệ khỏi mẫu. Nội dung nói theo đề là ELICITED, không ghi NATURAL. Mỗi mệnh đề cần span và câu gốc. Có thể mời thêm người diễn đạt bằng chữ nếu thiếu 1.375 câu. Không tái dùng người kiểm cho phát triển.
5. **Kiểm chất lượng**. Đánh dấu kênh OK, LOW hoặc MISSING. Giữ ca khó đúng thiết kế, không loại vì mô hình đoán sai. Cách ly tệp hỏng không thể giải mã, không có quyền hoặc lộ thông tin. Tách lời chuẩn do người nghe lại khỏi ASR dự đoán. Chọn khung khi nội dung đổi, gộp khung gần trùng theo video. Kiểm chéo nguồn trước gán nhãn.
6. **Bàn giao**. Chuyển bản đã giảm nhận diện vào vùng hạn quyền. Ghi hash, người bàn giao, ngày, số nhận, số duyệt, lý do loại và nhóm thiếu. Giữ nguồn cha và mọi dẫn xuất cùng tập. Kiểm lại hiệu lực quyền trước lập chỉ mục, đào tạo và chấm.

## 4. Mục tiêu 1.000 khung OCR

| Nhóm chính | Khung |
|---|---:|
| Phụ đề | 300 |
| Tin nhắn dựng với thông tin giả | 200 |
| Thông báo giao dịch mô phỏng | 150 |
| Chữ chạy | 100 |
| Mờ, nén hoặc thiếu sáng | 150 |
| Nhãn AI, lồng tiếng, bản dịch | 100 |

Chọn một nhóm chính, lưu các nhãn phụ. Khung mô phỏng phải có nhãn mô phỏng và báo riêng. Không đưa màn hình dựng vào phần báo cáo tự nhiên. Mỗi khung cần video cha, mốc thời gian, vùng chữ và bản đọc đối chiếu. Nếu dùng một phần cho phát triển, báo số khung kiểm thật còn lại.

## 5. Biểu mẫu và xử lý rút quyền

| Phiếu nội bộ | Trường phải hoàn thành |
|---|---|
| Nguồn | source_id, source_version, evidence_ref, allowed_uses, allowed_storage, expires_at, reviewer, status |
| Đồng ý | consent_ref, participant_alias, từng mục đã chọn, ngày, thông tin người nhận yêu cầu rút, ngày xóa. Giữ tách riêng |
| Mẫu | sample_id, source_id, parent_ids, original_video_id, speaker_ids, scenario_family, origin_type, channel, quality, hash, rights_ref |
| Nhật ký thu hồi | ticket_id, scope, blocked_at, affected_versions, deletion_or_rebuild, verified_by, closed_at |

Người quản lý khóa ngay mẫu hết hạn hoặc bị rút và truy phụ đề, khung, vector, chỉ mục, cache, bản sao và lần chạy liên quan. Xóa hoặc ngừng sử dụng theo cam kết, kiểm bản sao lưu và ghi xác nhận. Xem xét lại mô hình và báo cáo đã phụ thuộc, xây lại nếu cần. Không hứa xóa khỏi trọng số chỉ bằng xóa tệp. Đánh dấu phiên bản cũ không còn đủ căn cứ nếu tập thay đổi. Không tự thay ca kiểm sau khi thấy kết quả.

**Đầu ra chờ duyệt** · Sổ nguồn đã ký, phiếu đồng ý, lô giảm nhận diện, báo cáo loại và liên kết cha con. Không đặt media, danh tính, biểu mẫu đã điền hay đáp án ẩn trong Git.
