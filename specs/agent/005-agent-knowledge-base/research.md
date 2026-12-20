# Vee · Module 005 · Căn cứ và quyết định

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m005)

## Quyết định đề xuất

Ưu tiên biên tập thủ công có phản ví dụ và đối chiếu nhiều loại nguồn. Chỉ mục theo mã đủ để đối chứng. Chưa cần tìm kiếm vector hay thu thập tự động.

**Mốc so sánh** · Mẫu cố định và tra từ khóa trên cùng bộ ca đủ quyền. Mẫu là bản biên tập ngoài luồng. Backend/003 sở hữu phát hành và kiểm quyền. Chưa tự động quét web. Hai nguồn mâu thuẫn thì cách ly nội dung tranh chấp, ghi nguyên nhân và yêu cầu biên tập viên rà lại. Không lấy số lượt lặp làm bằng chứng.

## Tài liệu dùng để biên soạn

- VN01 · [Cẩm nang nhận diện và phòng tránh lừa đảo trực tuyến](https://vkist.mst.gov.vn/vkist-media/2023/t7/20/cam_nang_nhan_dien_va_phong_tranh_ldtt_7493280830.pdf) · Mục III.2 và III.21. Tạo tình huống gọi video và mạo danh dịch vụ lấy lại tài khoản. Không suy mọi dịch vụ hỗ trợ đều gian lận.
- VN02 · [Cảnh báo chiêu thức lừa đảo cài đặt ứng dụng VNeID giả mạo](https://congan.phutho.gov.vn/article/CANH-BAO-CHIEU-THUC-LUA-DAO-CAI-DAT-UNG-DUNG-4059-34) · Mô tả yêu cầu cài đặt. Tạo đối chứng giữa lời dụ cài ứng dụng và lời cảnh báo. Không gán rủi ro theo tên ứng dụng.
- US01 · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) · Khuyến cáo trong bài gốc. Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc.
- AU01 · [Scammers impersonating banks](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) · Stop, Check, Protect. So yêu cầu mã, thao tác ngân hàng và kiểm tra qua kênh độc lập. Không áp quy trình pháp lý Úc.
- HELP01 · [Cách khôi phục Tài khoản Google hoặc Gmail](https://support.google.com/accounts/answer/7682439?hl=vi) · Khôi phục tài khoản và giới hạn hỗ trợ. Mô phỏng đường hỗ trợ chính thức, không khái quát quy trình Google cho mọi nền tảng.
- AV01 · [Dubbing in Practice](https://aclanthology.org/2023.tacl-1.25/) · TACL 2023, abstract. Lồng tiếng có các ràng buộc thời gian. Không quy mọi độ lệch cho biên dịch hoặc giả mạo.
- PROV01 · [C2PA Explainer 1.4](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) · mục 3.3. Tách bằng chứng xuất xứ và tính đúng của nội dung. Vee không xác minh chữ ký trong mốc này.

Đối chiếu với [phạm vi ENG03 và quyền](../sources.md) cùng [căn cứ của 001](../001-agent-orchestration/research.md). Các nguồn gợi ý tình huống hoặc phương pháp. Nhóm dự án tự đặt điều kiện và nhãn mẫu để duyệt.

## Bằng chứng cần có trước khi thay mốc gốc

- US1 · Thử trực tiếp sổ DRAFT, phải từ chối toàn bộ thẻ. Giả lập quyền trong bộ thử riêng rồi đưa K04 vào kết quả, phải chặn.
- US2 · MEDIA_2 trước YES là HINT, sau YES đủ K02. MEDIA_3 trả NO nên không khớp. Thử mất kênh, sai bản, thiếu quyền.
- US3 · ACCOUNT_1 cho cùng YES ở R1 và R2. Cả hai VERIFY, chỉ R2 đủ K05. Rút thẻ rồi đọc lại, vẫn giữ ADVANCE_FEE_REQUIRED đã xác nhận.

Ghi riêng sai lệch trên phản ví dụ và lát cắt thiếu mẫu. Không thẻ ngoài quyền, sai phiên bản hay đã rút xuất hiện. Mỗi thẻ đủ điều kiện phải trỏ được về đúng bản nguồn. Chủ trì rà lại khi thay dữ liệu, quyền hoặc định nghĩa là biên tập viên, người duyệt độc lập và người phát hành.

## Quyết định sau phản biện · 0.2

Tái sử dụng đường đọc nguồn sẵn có. Chỉ thêm hợp đồng có phiên bản cho dữ liệu còn thiếu. Không hiển thị thông tin nội bộ của người duyệt. [Đối chiếu hiện trạng](../integration.md#m005). [Phạm vi tiếp thu](../decisions.md).
