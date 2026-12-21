# Căn cứ thiết kế và giới hạn sử dụng

[Hồ sơ duyệt](README.md) · [Sổ nguồn](005-agent-knowledge-base/samples/sources.json) · [Điều kiện phát hành](005-agent-knowledge-base/data-model.md)

## Phạm vi nội bộ

[01 PRD](../../docs/design/ENG03_01_PRD_v4.4.docx) và [02 PID](../../docs/design/ENG03_02_PID_v4.4.docx) giới hạn phạm vi. [03 Protocol](../../docs/design/ENG03_03_Core_Features_and_Protocol_v4.4.docx) và [08 Agent](../../docs/design/ENG03_08_Agent_and_Orchestrator_v4.4.docx) định hướng bốn hành động, hai cổng, ba lớp hỗ trợ. Đối chiếu [10 AgentOps](../../docs/design/ENG03_10_AgentOps_and_Evaluation_v4.4.docx), [11 Testing](../../docs/design/ENG03_11_Testing_and_Acceptance_v4.4.docx) cho V0–V3 và [12 Knowledge](../../docs/design/ENG03_12_Knowledge_Update_v4.4.docx) cho K02, K05. Nếu nguồn ngoài gợi ý hành động khác thì ghi vấn đề để duyệt chính sách riêng.

## Sổ tham khảo ngoài dự án

Ngày đối chiếu 19/12/2026. Mã trong `sources` của mẫu trỏ đến tài liệu nền về **tình huống hoặc phương pháp**. Câu tiếng Việt, mã luật, thứ tự, điều kiện, số mẫu và ngưỡng đo do nhóm dự án đề xuất. Không quy các quyết định này cho tác giả tài liệu.

| ID | Đơn vị và tài liệu | Vị trí | Cách áp dụng và giới hạn |
|---|---|---|---|
| VN01 | Cục An toàn thông tin · [Cẩm nang nhận diện và phòng tránh lừa đảo trực tuyến](https://vkist.mst.gov.vn/vkist-media/2023/t7/20/cam_nang_nhan_dien_va_phong_tranh_ldtt_7493280830.pdf) | Mục III.2 và III.21 | Tạo tình huống gọi video và mạo danh dịch vụ lấy lại tài khoản. Không suy mọi dịch vụ hỗ trợ đều gian lận. |
| NLP01 | Ribeiro và cộng sự · [CheckList](https://aclanthology.org/2020.acl-main.442/) | ACL 2020, abstract | Thiết kế cặp câu bất biến, phủ định và thay một ý. Không cung cấp nhãn tiếng Việt. |
| AV01 | Brannon và cộng sự · [Dubbing in Practice](https://aclanthology.org/2023.tacl-1.25/) | TACL 2023, abstract | Lồng tiếng có các ràng buộc thời gian. Không quy mọi độ lệch cho biên dịch hoặc giả mạo. |
| HAX01 | Microsoft Research · [HAX · Support efficient correction](https://www.microsoft.com/en-us/haxtoolkit/guideline/support-efficient-correction/) | G9 | Sửa nhận định và thu hồi thuận tiện. Hiệu quả với người dùng Việt cần đo riêng. |
| HAX02 | Microsoft Research · [HAX · Make clear why the system did what it did](https://www.microsoft.com/en-us/haxtoolkit/guideline/make-clear-why-the-system-did-what-it-did/) | G11 | Giải thích lý do, tránh tạo tin tưởng quá mức. Không dùng độ hài lòng làm nhãn đúng. |
| GOV01 | NIST · [AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) | GOVERN, MAP, MEASURE, MANAGE | Giao trách nhiệm và đánh giá theo bối cảnh. NIST không quy định ngưỡng riêng cho Vee. |
| A11Y01 | W3C · [Understanding SC 4.1.3 Status Messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) | WCAG 2.2 | Thông báo thay đổi cho công nghệ hỗ trợ, không tự nhận chứng nhận tuân thủ. |
| HELP01 | Google Account Help · [Cách khôi phục Tài khoản Google hoặc Gmail](https://support.google.com/accounts/answer/7682439?hl=vi) | Khôi phục tài khoản và giới hạn hỗ trợ | Mô phỏng đường hỗ trợ chính thức, không khái quát quy trình Google cho mọi nền tảng. |
| PROV01 | C2PA · [C2PA Explainer 1.4](https://spec.c2pa.org/specifications/specifications/1.4/explainer/Explainer.html) | mục 3.3 | Tách bằng chứng xuất xứ và tính đúng của nội dung. Vee không xác minh chữ ký trong mốc này. |
| AU01 | National Anti-Scam Centre · Scamwatch · [Scammers impersonating banks](https://www.scamwatch.gov.au/about-us/news-and-alerts/scam-alert-scammers-impersonating-banks-in-text-messages-phone-calls-and-emails) | Stop, Check, Protect | So yêu cầu mã, thao tác ngân hàng và kiểm tra qua kênh độc lập. Không áp quy trình pháp lý Úc. |
| VN02 | Công an tỉnh Phú Thọ · [Cảnh báo chiêu thức lừa đảo cài đặt ứng dụng VNeID giả mạo](https://congan.phutho.gov.vn/article/CANH-BAO-CHIEU-THUC-LUA-DAO-CAI-DAT-UNG-DUNG-4059-34) | Mô tả yêu cầu cài đặt | Tạo đối chứng giữa lời dụ cài ứng dụng và lời cảnh báo. Không gán rủi ro theo tên ứng dụng. |
| US01 | FTC · [Scammers use AI to enhance their family emergency schemes](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) | Khuyến cáo trong bài gốc | Tình huống nhờ tiền khẩn và kiểm qua số đã biết. Không dùng bình luận người đọc. |
| NLP02 | Bender và Friedman · [Data Statements for Natural Language Processing](https://aclanthology.org/Q18-1041/) | TACL 2018, abstract | Ghi giới hạn ngôn ngữ và nhóm người nói. Dữ liệu dựng không đại diện dân số. |
| A11Y02 | W3C · [Understanding SC 3.3.3 Error Suggestion](https://www.w3.org/WAI/WCAG22/Understanding/error-suggestion.html) | WCAG 2.2 | Chỉ ra cách sửa lỗi đầu vào an toàn. Không nhắc lại dữ liệu nhạy cảm. |

## Cách giảm thiên lệch và kiểm nguồn

- Ghép cảnh báo trong nước với tình huống ở thị trường khác, hướng dẫn hỗ trợ chính chủ và tình huống lành tính. Cảnh báo công khai chọn lọc sự cố nên không dùng để ước lượng tần suất, hiệu chỉnh xác suất hoặc áp quy trình nước ngoài.
- Tách nguồn mô tả tình huống, nguồn phương pháp và nguồn được phép trích trong sản phẩm. Hai trang cùng tổ chức hoặc hai bài đăng lại một thông báo chỉ tính một nguồn độc lập cho cùng khẳng định. Khi bất đồng, ghi cả hai lập luận, giới hạn khu vực và thời điểm, bỏ phần chưa xác minh. Chặn phát hành nếu bất đồng ảnh hưởng hành động.
- Giữ nguyên ý khi thay tên giả, vai người thân, cách xưng hô, vùng từ vựng hoặc tổ chức. Thay lần lượt cực tính, chủ thể và điều kiện để kiểm thay đổi đúng chỗ. Có cặp AI công khai, lồng tiếng, hỗ trợ hợp lệ, trích lời cảnh báo và thiếu tín hiệu. Chưa đánh giá đại diện vùng miền, người dùng thật hay sai số ASR đời thực.
- Chỉ lưu mô tả tự biên soạn và URL tham chiếu. Mặc định `REFERENCE_ONLY`, chưa duyệt và cấm chuyển cho nhà cung cấp. Trước khi dùng thật cần người kiểm độc lập rà quyền, ngôn ngữ, hiệu lực, lịch sử cập nhật và phạm vi trích dẫn. Kiểm lại trước mỗi bản phát hành hoặc ngay khi có báo lỗi/thu hồi. Không tự tải URL trong phiên.
- Chỉ số chi tiết và cách xử lý mẫu ít ở [giao thức đo](metrics.md). Số nguồn lớn không thay thế kiểm định độc lập.

## Nguồn bổ sung cho bộ mẫu

- US02 · [FTC, xử lý sau giao dịch](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) hỗ trợ ví dụ K14. Không đưa quy định hoàn tiền của Mỹ vào hướng dẫn tại Việt Nam.
- HELP02 · [Google, kiểm tra hoạt động tài khoản](https://support.google.com/accounts/answer/6294825?hl=vi) là ví dụ cho K15. Cần đối chiếu theo từng dịch vụ trước khi phát hành.
- RFC01 · [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html) cho quy trình robots. Phải kiểm quyền dùng và chuyển nội dung riêng.

Các nguồn được dùng để biên soạn ví dụ. Chưa có thẻ được cấp quyền chuyển cho bộ sinh bên ngoài.

## Đối chiếu kho dữ liệu

[10 tài liệu về chuẩn và phương pháp](standards.md) · [Từng bài báo, nguồn chính thức, ngày và phạm vi áp dụng](005-agent-knowledge-base/verification.md)
