# Vee · Module 004 · Căn cứ và quyết định

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m004)

## Quyết định đề xuất

Dùng thứ tự công khai và ý định có phiên bản. Câu tự sinh hoặc tối ưu số lượt trả lời có thể làm tăng câu dẫn dắt. Đo phù hợp và thay đổi có ích trước khi thử xếp hạng học được.

**Mốc so sánh** · SCRIPTS mặc định trên sáu ca dựng. Ngân hàng dựng dùng được cho kiểm bộ chọn. Chỉ dùng ngân hàng đã duyệt và ghim khi tích hợp thật. Khi còn đề xuất chờ, không mở ý khác. Nếu chốt ngay với câu đang chờ, đóng câu như bỏ qua. Hết lượt không tự ghi người dùng đã dừng.

## Tài liệu dùng để biên soạn

- HAX01 · [HAX · Support efficient correction](https://www.microsoft.com/en-us/haxtoolkit/guideline/support-efficient-correction/) · G9. Sửa nhận định và thu hồi thuận tiện. Hiệu quả với người dùng Việt cần đo riêng.
- HAX02 · [HAX · Make clear why the system did what it did](https://www.microsoft.com/en-us/haxtoolkit/guideline/make-clear-why-the-system-did-what-it-did/) · G11. Giải thích lý do, tránh tạo tin tưởng quá mức. Không dùng độ hài lòng làm nhãn đúng.
- US01 · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc.
- VN01 · [Cẩm nang nhận diện và phòng tránh lừa đảo trực tuyến](https://vkist.mst.gov.vn/vkist-media/2023/t7/20/cam_nang_nhan_dien_va_phong_tranh_ldtt_7493280830.pdf) · Mục III.2 và III.21. Tạo tình huống gọi video và mạo danh dịch vụ lấy lại tài khoản. Không suy mọi dịch vụ hỗ trợ đều gian lận.
- AV01 · [Dubbing in Practice](https://aclanthology.org/2023.tacl-1.25/) · TACL 2023, abstract. Lồng tiếng có các ràng buộc thời gian. Không quy mọi độ lệch cho biên dịch hoặc giả mạo.

Đối chiếu với [phạm vi ENG03 và quyền](../sources.md) cùng [căn cứ của 001](../001-agent-orchestration/research.md). Các nguồn gợi ý tình huống hoặc phương pháp. Nhóm dự án tự đặt điều kiện và nhãn mẫu để duyệt.

## Bằng chứng cần có trước khi thay mốc gốc

- US1 · TRANSFER_3 cần Q03, UNKNOWN mở Q04. Đổi prompt thành alternate không đổi thứ tự. OTP_1 không phát Q01.
- US2 · DEVICE_4 bỏ Q03, tải lại không hỏi PRESS. REVIEW_2 và REVIEW_6 không phát câu mới. Thử bốn ứng viên cùng hợp lệ.
- US3 · Dựng SYNC + SOURCE_CHECK. YES ở Q06, Q07 mở Q08. Rút DUBBED đóng nhánh, DISCLOSE quan sát độc lập vẫn còn.

Ghi riêng sai lệch trên phản ví dụ và lát cắt thiếu mẫu. Không có câu thứ tư, câu lặp ý hoặc câu mới khi đã PAUSE. Tất cả câu có lý do, ba lựa chọn trả lời và thao tác bỏ qua. Chủ trì rà lại khi thay dữ liệu, quyền hoặc định nghĩa là thiết kế hội thoại và qa.

## Quyết định sau phản biện · 0.2

Ưu tiên thứ tự cố định để tái lập. So chọn PRESS với MISMATCH khi cả hai hợp lệ, không dùng nhãn tương lai để chọn câu. [Đối chiếu hiện trạng](../integration.md#m004). [Phạm vi tiếp thu](../decisions.md).
