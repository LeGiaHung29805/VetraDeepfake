# Vee · Module 003 · Căn cứ và quyết định

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m003)

## Quyết định đề xuất

Cố định luật có thể giải trình. Đặt sự linh hoạt ở nhận diện nguồn và câu hỏi. Điểm tổng hợp P2 hoặc cộng từ khóa sẽ làm mất khả năng giải thích tác động của từng lớp.

**Mốc so sánh** · policy-4.4 trên cùng tập mã đã chuẩn hóa. Giữ policy-4.4 cho hành động. Cơ chế dừng mới thuộc 001. Mọi thay đổi ngưỡng nghiệp vụ cần phiên bản riêng và phép thử ghép cặp. Có nhiều luật đúng thì chọn theo thứ tự đã chốt. Nếu mất bộ luật tương thích, dừng ghi và nêu lỗi. Không tự trả Chưa khớp.

## Tài liệu dùng để biên soạn

- VN01 · [Cẩm nang nhận diện và phòng tránh lừa đảo trực tuyến](https://vkist.mst.gov.vn/vkist-media/2023/t7/20/cam_nang_nhan_dien_va_phong_tranh_ldtt_7493280830.pdf) · Mục III.2 và III.21. Tạo tình huống gọi video và mạo danh dịch vụ lấy lại tài khoản. Không suy mọi dịch vụ hỗ trợ đều gian lận.
- US01 · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc.
- AU01 · [Scammers impersonating banks](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · Stop, Check, Protect. So yêu cầu mã, thao tác ngân hàng và kiểm tra qua kênh độc lập. Không áp quy trình pháp lý Úc.
- GOV01 · [AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) · GOVERN, MAP, MEASURE, MANAGE. Giao trách nhiệm và đánh giá theo bối cảnh. NIST không quy định ngưỡng riêng cho Vee.
- NLP01 · [CheckList](https://aclanthology.org/2020.acl-main.442/) · ACL 2020, abstract. Thiết kế cặp câu bất biến, phủ định và thay một ý. Không cung cấp nhãn tiếng Việt.

Đối chiếu với [phạm vi ENG03 và quyền](../sources.md) cùng [căn cứ của 001](../001-agent-orchestration/research.md). Các nguồn gợi ý tình huống hoặc phương pháp. Nhóm dự án tự đặt điều kiện và nhãn mẫu để duyệt.

## Bằng chứng cần có trước khi thay mốc gốc

- US1 · OTP_1 khớp R01. OTP_2 không khớp R01. REVIEW_1 giữ R01 và CONFLICT. Thử thêm PAY+MISMATCH, APP+PRESS và ADVANCE_FEE_REQUIRED+PRESS.
- US2 · TRANSFER_1 mở R06 rồi R02. Rút PRESS còn R06. MEDIA_5 mở R13, MEDIA_1 mở R14.
- US3 · Với PAY đơn lẻ, A và C trả VERIFY, B trả PAUSE. Thêm PRESS thì A và B trả PAUSE, C trả VERIFY. Giữ riêng số câu đã phát.

Ghi riêng sai lệch trên phản ví dụ và lát cắt thiếu mẫu. Mọi hàng của bảng quyết định chuẩn và phản ví dụ bắt buộc đều khớp. Không đổi hành động theo P1 hoặc câu chữ của mẫu. Chủ trì rà lại khi thay dữ liệu, quyền hoặc định nghĩa là chủ chính sách và qa độc lập.

## Quyết định sau phản biện · 0.2

Giữ 14 hàng làm mốc so sánh. Tách lỗi liên kết và lỗi quyết định. Bổ sung mã phạm vi thay vì điều chỉnh số lượng cảnh báo bằng ngưỡng P1. [Đối chiếu hiện trạng](../integration.md#m003). [Phạm vi tiếp thu](../decisions.md).
