# 002 · 03 · Hướng dẫn gắn nhãn và phân xử

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](../spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**KLTN · Dự thảo 1 · Chờ duyệt** · [Agent 002](../spec.md)

[Hồ sơ dữ liệu](DATASET_CARD.md) · [Thu thập](DATA_COLLECTION_PROTOCOL.md) · **Gắn nhãn** · [Chia tập](DATA_SPLIT_PROTOCOL.md) · [Kiểm thiên lệch và rò rỉ](BIAS_LEAKAGE_AUDIT.md) · [Đánh giá độc lập](EVALUATION_PROTOCOL.md)

## Đơn vị và thứ tự quyết định

Hai người A và B làm việc độc lập trên cùng bản dữ liệu đã được cấp quyền, không thấy dự đoán, điểm P1, kết quả luật, họ kịch bản gợi đáp án hay phiếu của nhau. C phân xử sau khi khóa cả hai phiếu. Người giữ tập kiểm cấp mã mù. Cả ba dùng cùng phiên bản [định nghĩa 12 mã](../catalog.md).

1. Nghe, xem hoặc đọc đúng đoạn và ngữ cảnh cần thiết. Ghi tình trạng từng kênh. Tạo bản chép chuẩn có dấu, giữ phủ định, từ lược, số và dấu chỉ lời trích. Ghi phần không nghe rõ, không điền theo suy đoán. Che bí mật bằng ký hiệu thống nhất.
2. Đánh dấu đoạn nửa mở theo mili giây, vai người nói bằng bí danh, người được yêu cầu, hành động và đích. Tách mệnh đề khi đổi vai, đích, thời điểm hoặc mục đích. Dùng action_ref nội bộ cho từng hành động. Không suy danh tính từ giọng hay mặt.
3. Gắn tất cả mã có căn cứ. Chọn một mã trọng tâm theo đề cương lấy mẫu cho bước thống kê sau khi người gán đã khóa phiếu. Không tự gán ABSENT cho mã chưa xem xét. Với câu không có sự kiện, vẫn cần xác nhận mã trọng tâm đã được kiểm.
4. Gắn cực tính theo bảng dưới. Tách nhãn ngôn ngữ và quyền chuyển dữ kiện. Ghi đoạn chứng minh hoặc lý do loại. Đánh dấu phụ đề chép lời cùng origin_ref. Giữ hai bằng chứng độc lập trái nhau để xét xung đột.
5. Ở lượt riêng, chấm quyền ghi, trường hợp cần từ chối, tình huống hỏi và hành động mong đợi theo [003](../../003-agent-rule-base/spec.md). Khóa nhãn nghĩa trước khi xem chính sách. Không sửa nhãn để hợp kết quả mong muốn.

| Nhãn | Câu hỏi để quyết định | Ví dụ và cách chấm |
|---|---|---|
| DIRECT | Có trực tiếp nêu đúng ý trong tình huống này? | “Bạn chuyển giúp tiền vé được không?” là PAY trực tiếp dù có dấu hỏi |
| NEGATED | Ý đang xét có bị phủ định trong đúng phạm vi? | “Chưa cần chuyển khoản” phủ định PAY hiện tại |
| QUOTED | Nội dung được dẫn lại, dạy hoặc đóng vai? | Người dẫn chương trình trích lời đòi OTP. AUTH được trích, không phát AUTH dương |
| UNCERTAIN | Chưa rõ ý, vai hoặc đối tượng dù có dấu hiệu? | “Hình như họ muốn tôi gửi thứ gì đó, có thể là tiền” chưa đủ kết luận PAY |
| ABSENT | Đã đọc đủ và ý cần chấm thực sự vắng mặt? | “Gửi mã đơn hàng” không phải AUTH. Chỉ dùng phía gán nhãn và chấm |

Ưu tiên xác định người phát ngôn và phạm vi lời dẫn. Trong câu “Báo dẫn lời cảnh báo ‘đừng chuyển tiền’”, ghi QUOTED cho lời dẫn và giữ dấu phủ định bên trong ở ghi chú. Với “Đừng trả bên cũ, hãy trả cho quầy mới”, ghi PAY NEGATED ở A và PAY DIRECT ở B. Không tự suy MISMATCH. Người xem nói không biết không đồng nghĩa NO. Nếu không thể nhìn hay nghe để đặt chuẩn, ghi UNGRADABLE kèm lý do chất lượng, không dùng làm ABSENT hoặc ép vào UNCERTAIN.

## Quyền và biên nghĩa

| Mã | Nhận khi | Loại hoặc chờ |
|---|---|---|
| AUTH | Yêu cầu tiết lộ bí mật cho người khác | Tự nhập mã, mã vé, ví dụ phòng tránh |
| PAY | Lời yêu cầu giao tiền, kể cả thanh toán hợp lệ | Báo giá, lịch sử chuyển, gửi tệp |
| PRESS | Thúc ép thực hiện hoặc chặn xác minh gắn đúng hành động | Có hạn hợp lệ, nhắc việc gấp không liên quan |
| APP | Yêu cầu mở liên kết hoặc cài phần mềm | Chỉ nhắc tên ứng dụng hoặc yêu cầu chia sẻ màn hình |
| FIRST | Phí hoặc cọc trước là điều kiện nhận dịch vụ | Lần đầu hoặc thanh toán sau. Ghi thêm PAY nếu đồng thời có lời yêu cầu trả |
| RECOVER | Hỗ trợ lấy lại quyền truy cập tài khoản | Thu hồi tiền hoặc khôi phục tệp |
| REPOST | Đúng bản có căn cứ được đăng lại | Chỉ nhận tệp chuyển tiếp |
| DISCLOSE | Nhãn hoặc mô tả đúng bản nêu AI, thay giọng hay bản dịch | Bài giảng về AI. Công bố không chứng minh giả mạo |
| MISMATCH | Người xem xác nhận sai bên nhận còn chưa xác minh | Khác tên đơn thuần hoặc người trong video tự nói |
| DUBBED | Người biết rõ tự xác nhận đã thay lời thoại | Không hỏi đoán lồng tiếng. Chỉ nhãn thì xét DISCLOSE |
| UNVERIFIED_ORIGIN | Người xem xác nhận lý do cụ thể nghi ngờ kênh liên hệ | Giọng khác hoặc thiếu thông tin |
| SYNC | Phép đo hợp lệ trên đúng đoạn có tiếng và mặt đang nói | Không gắn 5 cực tính. Ghi NOT_MEASURED khi thiếu điều kiện |

Tám mã đầu có thể nhận quan sát đủ chuẩn hoặc xác nhận. Ba mã kế chỉ nhận xác nhận của người xem. Chữ tự khai chưa xác nhận có thể mang DIRECT nhưng trạng thái xử lý vẫn AWAIT_CONFIRMATION. Chuẩn SYNC cần mốc căn chỉnh độc lập hoặc độ dịch biết trước trên bản được phép biến đổi. Không dùng kết quả của chính mô hình đang chấm làm chuẩn. Đoạn không có chuẩn chỉ góp vào báo cáo độ phủ và xử lý thiếu kênh.

## Phiếu và phân xử

| Trường | Minh họa rút gọn |
|---|---|
| sample_id, annotator_alias, guide_version | V084, B, v1 |
| channel, start_ms, end_ms, speaker, addressee, action_ref | ASR, 1200, 3200, S1, S2, A |
| evidence, event, polarity, disposition | “chưa cần trả tiền”, PAY, NEGATED, NEGATIVE |
| quality, reason, origin_ref | OK, phủ định trong cùng lượt, O1 |
| adjudication | OPEN, sau đó ghi nhãn cuối, người quyết định và lý do. Không xóa hai bản ban đầu |

- Thử trước trên 55 câu phát triển phủ 11 × 5 ô và ca kỹ thuật riêng. Hiệu chỉnh hướng dẫn trên DEV, khóa phiên bản và gắn lại phiếu bị tác động trước vòng chính. Không dùng HOLDOUT để đào tạo người gắn nhãn.
- Gắn đôi toàn bộ HOLDOUT và lô phát triển dùng để chốt nhãn. Đo Cohen κ trên cực tính theo đơn vị cố định, F1 giữa hai người theo mã và đoạn, tỷ lệ thống nhất nhóm hành động theo cặp mệnh đề cùng hoặc khác hành động. So quan hệ nhóm, không so ký tự A/B tự đặt.
- Mục tiêu trước phân xử gồm κ ≥ 0,80, F1 ≥ 0,90 và thống nhất phạm vi ≥ 90%. Ghi mẫu số và độ phủ. Khi chỉ có một lớp khiến κ không xác định, ghi BLOCKED và lấy thêm mẫu phù hợp. Nếu thiếu chuẩn, xem lại hướng dẫn, gắn lại toàn lô bị tác động và báo cả hai vòng.
- C xét 100% bất đồng bằng chứng, ghi lý do, nhãn cuối hoặc UNGRADABLE. Báo số loại theo nhóm. Không loại có chọn lọc câu khó để tăng điểm. Người giữ tập kiểm khóa đáp án cuối thành phiên bản riêng.
