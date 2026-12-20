# Vee · Module 002 · Căn cứ và quyết định

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m002)

## Quyết định đề xuất

Giữ mã ổn định theo bộ ghim. Từ điển mô tả khái niệm và ví dụ, bộ trích mới có trách nhiệm phân giải nghĩa. So khớp chuỗi đơn lẻ đã bỏ sót “chuyển khoản” và nhận nhầm “mã giảm giá” ở bộ mẫu.

**Mốc so sánh** · PATTERNS trên 574729c. Có thể dùng bản chép tay dựng để tách lỗi hiểu ngôn ngữ khỏi lỗi nhận dạng tiếng nói. Không huấn luyện bộ nhận dạng trong mốc này. Câu kể lại có cả câu trích và lời yêu cầu mới cần tách mệnh đề. Mất âm thanh không được ghi nhận như một phủ định.

## Tài liệu dùng để biên soạn

- VN01 · [Cẩm nang nhận diện và phòng tránh lừa đảo trực tuyến](https://vkist.mst.gov.vn/vkist-media/2023/t7/20/cam_nang_nhan_dien_va_phong_tranh_ldtt_7493280830.pdf) · Mục III.2 và III.21. Tạo tình huống gọi video và mạo danh dịch vụ lấy lại tài khoản. Không suy mọi dịch vụ hỗ trợ đều gian lận.
- VN02 · [Cảnh báo chiêu thức lừa đảo cài đặt ứng dụng VNeID giả mạo](https://congan.phutho.gov.vn/article/CANH-BAO-CHIEU-THUC-LUA-DAO-CAI-DAT-UNG-DUNG-4059-34) · Mô tả yêu cầu cài đặt. Tạo đối chứng giữa lời dụ cài ứng dụng và lời cảnh báo. Không gán rủi ro theo tên ứng dụng.
- AU01 · [Scammers impersonating banks](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · Stop, Check, Protect. So yêu cầu mã, thao tác ngân hàng và kiểm tra qua kênh độc lập. Không áp quy trình pháp lý Úc.
- NLP01 · [CheckList](https://aclanthology.org/2020.acl-main.442/) · ACL 2020, abstract. Thiết kế cặp câu bất biến, phủ định và thay một ý. Không cung cấp nhãn tiếng Việt.
- NLP02 · [Data Statements for Natural Language Processing](https://aclanthology.org/Q18-1041/) · TACL 2018, abstract. Ghi giới hạn ngôn ngữ và nhóm người nói. Dữ liệu dựng không đại diện dân số.
- AV01 · [Dubbing in Practice](https://aclanthology.org/2023.tacl-1.25/) · TACL 2023, abstract. Lồng tiếng có các ràng buộc thời gian. Không quy mọi độ lệch cho biên dịch hoặc giả mạo.

Đối chiếu với [phạm vi ENG03 và quyền](../sources.md) cùng [căn cứ của 001](../001-agent-orchestration/research.md). Các nguồn gợi ý tình huống hoặc phương pháp. Nhóm dự án tự đặt điều kiện và nhãn mẫu để duyệt.

## Bằng chứng cần có trước khi thay mốc gốc

- US1 · EX_AUTH_1 và EX_AUTH_6 lần lượt cần DIRECT và ABSENT cho AUTH. EX_PRESS_6 không tạo yêu cầu gấp.
- US2 · Đổi cùng câu từ bản chép có nguồn sang tự khai. Giữ nhãn ngôn ngữ, chỉ bản chép được đi đường quan sát. Tự khai SYNC bị loại.
- US3 · EX_FIRST_1 có điều kiện nộp trước. EX_FIRST_6 chỉ là lần đầu. Đổi riêng bộ câu trong ghim cũ phải thất bại.

Ghi riêng sai lệch trên phản ví dụ và lát cắt thiếu mẫu. Tất cả cặp quan trọng về bí mật, phủ định và ADVANCE_FEE_REQUIRED qua kiểm duyệt hai người. Không có SYNC do người dùng tự khai. Chủ trì rà lại khi thay dữ liệu, quyền hoặc định nghĩa là biên tập ngôn ngữ và người rà nhãn độc lập.

## Quyết định sau phản biện · 0.2

Dùng trạng thái chất lượng có căn cứ. Điểm tin cậy số cần nghiên cứu hiệu chuẩn riêng. Vai nói chỉ có giá trị cục bộ, không suy danh tính thật. [Đối chiếu hiện trạng](../integration.md#m002). [Phạm vi tiếp thu](../decisions.md).
