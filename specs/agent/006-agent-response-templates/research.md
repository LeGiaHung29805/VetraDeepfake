# Vee · Module 006 · Căn cứ và quyết định

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m006)

## Quyết định đề xuất

Giữ câu cơ bản luôn có sẵn ngay cả khi tắt diễn giải. Không đo chất lượng bằng độ dài hay mức độ người dùng tin tưởng. Cần kiểm khả năng hiểu và sửa.

**Mốc so sánh** · Bốn câu ADVICE cố định của backend/002. Mẫu gốc và mẫu bổ sung đều được viết thủ công. Ngôn ngữ khác và dịch vụ sinh thật ngoài mốc. Không thể dựng mẫu cùng hành động thì trả mã hành động hợp lệ và giới hạn hiển thị. Không bù bằng thông điệp của hành động khác.

## Tài liệu dùng để biên soạn

- HAX01 · [HAX · Support efficient correction](https://www.microsoft.com/en-us/haxtoolkit/guideline/support-efficient-correction/) · G9. Sửa nhận định và thu hồi thuận tiện. Hiệu quả với người dùng Việt cần đo riêng.
- HAX02 · [HAX · Make clear why the system did what it did](https://www.microsoft.com/en-us/haxtoolkit/guideline/make-clear-why-the-system-did-what-it-did/) · G11. Giải thích lý do, tránh tạo tin tưởng quá mức. Không dùng độ hài lòng làm nhãn đúng.
- A11Y01 · [Understanding SC 4.1.3 Status Messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) · WCAG 2.2. Thông báo thay đổi cho công nghệ hỗ trợ, không tự nhận chứng nhận tuân thủ.
- A11Y02 · [Understanding SC 3.3.3 Error Suggestion](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html) · WCAG 2.2. Chỉ ra cách sửa lỗi đầu vào an toàn. Không nhắc lại dữ liệu nhạy cảm.
- AU01 · [Scammers impersonating banks](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · Stop, Check, Protect. So yêu cầu mã, thao tác ngân hàng và kiểm tra qua kênh độc lập. Không áp quy trình pháp lý Úc.
- US01 · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc.

Đối chiếu với [phạm vi ENG03 và quyền](../sources.md) cùng [căn cứ của 001](../001-agent-orchestration/research.md). Các nguồn gợi ý tình huống hoặc phương pháp. Nhóm dự án tự đặt điều kiện và nhãn mẫu để duyệt.

## Bằng chứng cần có trước khi thay mốc gốc

- US1 · OTP_1 cần AUTH_NOW, MEDIA_5 cần BASE_INSUFFICIENT và giới hạn kênh. Không điền P1=0.
- US2 · Mô phỏng PROPOSE với nhãn PRESS đã duyệt rồi RETRACT. Thử chèn biến ngoài danh sách, phải bỏ thông báo đó. Kiểm CHANGE trước và sau.
- US3 · Ép TIMEOUT, REVOKED và STALE riêng. Tải lại bằng bàn phím, xác nhận thông báo chỉ đọc một lần. Mất quyền hoàn toàn phải chặn đọc.

Ghi riêng sai lệch trên phản ví dụ và lát cắt thiếu mẫu. Không đổi hành động, không có phát biểu sai nguồn hoặc biến chứa thông tin riêng. Bốn hành động đều có đường dự phòng. Chủ trì rà lại khi thay dữ liệu, quyền hoặc định nghĩa là biên tập trải nghiệm và kiểm thử tiếp cận.

## Quyết định sau phản biện · 0.2

Đo khả năng người xem phân biệt căn cứ qua bài đọc và thao tác. Không dùng độ trôi chảy thay thế độ đúng của giải thích. [Đối chiếu hiện trạng](../integration.md#m006). [Phạm vi tiếp thu](../decisions.md).
