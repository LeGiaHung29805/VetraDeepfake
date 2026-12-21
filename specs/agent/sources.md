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

## Sổ tham khảo bổ sung TEST_R8

Ngày đối chiếu 21/12/2026. Chỉ lưu liên kết và nội dung biên soạn. Nguồn phương pháp G01, G02, G04 phục vụ chia nhóm, giảm dữ liệu và truy vết. [Giới hạn theo từng thẻ](005-agent-knowledge-base/verification.md#k23).

- T01 · [NIST AI 100-4 · Reducing Risks Posed by Synthetic Content](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-4.pdf#page=33) · NIST · Đọc điểm theo kênh và điều kiện. Không chuyển kết quả sang ngưỡng Vetra.
- T02 · [FaceForensics++](https://arxiv.org/abs/1901.08971) · Rössler và cộng sự · Biến thiên chất lượng video. Không nhận dạng cá nhân.
- T03 · [FATE Quality](https://pages.nist.gov/frvt/html/frvt_quality.html) · NIST · Căn cứ chọn ca chất lượng mặt. Đây không phải kiểm định Deepfake.
- T04 · [Toward Noise-Aware Audio Deepfake Detection](https://arxiv.org/abs/2512.13744) · Nhóm tác giả arXiv 2512.13744 · Bản thảo về nhiễu. Không dùng kết quả làm ngưỡng cho tiếng Việt.
- T05 · [A Unified Framework for Modality-Agnostic Deepfakes Detection](https://arxiv.org/abs/2307.14491) · Nhóm tác giả arXiv 2307.14491 · Phân biệt kênh bị tác động. Không xác nhận kênh nào đúng trong một clip.
- T06 · [Speaker recognition-assisted robust audio deepfake detection](https://www.isca-archive.org/interspeech_2022/pan22_interspeech.html) · Pan và cộng sự · ISCA · Kiểm độ nhạy với tiếng nền, không lấy kết quả thay cho đánh giá trên Vetra.
- T07 · [MIS-AVoiDD](https://arxiv.org/abs/2310.02234) · Nhóm tác giả arXiv 2310.02234 · Giới hạn tổng hợp tín hiệu âm thanh và hình ảnh.
- T08 · [Face Detector](https://ai.google.dev/edge/mediapipe/solutions/vision/face_detector) · Google AI Edge · Định vị mặt là bước riêng. Không sao chép ngưỡng mặc định.
- V01 · [Phát biểu bị tách khỏi ngữ cảnh tại Ethiopia](https://factcheck.afp.com/doc.afp.com.36JN9JC) · AFP Fact Check · Ví dụ về tác động của việc cắt đoạn. Không gán động cơ.
- V02 · [Phụ đề gắn sai vào phát biểu của thủ tướng Thái Lan](https://factcheck.afp.com/doc.afp.com.36X39BM) · AFP Fact Check · Minh họa sai lệch phụ đề, không khái quát theo ngôn ngữ.
- V03 · [Video cũ bị gắn với sự kiện U20](https://factcheck.afp.com/doc.afp.com.33DR3EP) · AFP Fact Check · Ngày đăng lại khác ngày ghi hình.
- V04 · [Phần đính chính bị cắt khỏi phát biểu của Sadiq Khan](https://fullfact.org/politics/sadiq-khan-labour-antisemitic/) · Full Fact · Kiểm phần trước và sau phát biểu.
- V05 · [Video châm biếm tại Diễn đàn Kinh tế Thế giới](https://fullfact.org/online/satirical-video-wef-davos-swearing/) · Full Fact · Phân biệt minh họa với ghi hình sự kiện.
- V06 · [Did a celebrity really endorse THAT? Maybe not](https://consumer.ftc.gov/consumer-alerts/2024/04/did-celebrity-really-endorse-maybe-not) · FTC · Kiểm chứng tuyên bố bảo trợ trong quảng cáo.
- V07 · [Điểm tin tuần 09–15/09/2024](https://naict.tttt.nghean.gov.vn/attt/series-diem-tin-tuan-09-09-15-09-2024-lua-dao-chiem-doat-tai-san-ngay-cang-tinh-vi-1190.html) · Cổng thông tin an toàn thông tin Nghệ An · Tình huống quảng cáo mạo danh tại Việt Nam. Không xác minh chuyên môn.
- D01 · [Cảnh giác với thủ đoạn lừa đảo, mạo danh Công an yêu cầu chuyển tiền](https://congan.hatinh.gov.vn/tin-tuc-su-kien/an-ninh-trat-tu/canh-giac-voi-thu-doan-lua-dao-mao-danh-cong-an-yeu-cau-chuyen-tien-1745490536.caht) · Công an Hà Tĩnh · Ví dụ cô lập kết hợp yêu cầu hành động. Không coi bảo mật thông thường là gian lận.
- D02 · [Screen sharing scams](https://www.fca.org.uk/consumers/screen-sharing-scams) · Financial Conduct Authority · Rủi ro lộ thông tin trong cuộc gọi bất ngờ. Không dùng thủ tục tố cáo của Anh ở Việt Nam.
- D03 · [Australian businesses targeted with fake IT support calls](https://www.cyber.gov.au/alert/australian-businesses-targeted-with-fake-it-support-calls) · Australian Signals Directorate · ACSC · Ca tổ chức tại Úc. Không đồng nhất chia sẻ màn hình với quyền điều khiển.
- D04 · [Relationship scams](https://www.scamwatch.gov.au/types-of-scams/relationship-scams) · Scamwatch · Tình huống đặc thù quan hệ trực tuyến. Chuyển kênh riêng lẻ chưa đủ kết luận.
- D05 · [How To Avoid a Government Impersonation Scam](https://consumer.ftc.gov/articles/how-avoid-government-impersonation-scam) · FTC · Nguyên tắc đối chiếu, không suy quy trình pháp lý Việt Nam.
- D06 · [Remove malware or unsafe software](https://support.google.com/accounts/answer/9924802?hl=en) · Google Account Help · Chỉ tham khảo theo nền tảng phù hợp. Không tự kết luận ứng dụng độc hại.
- D07 · [Stop. Check. Protect.](https://www.scamwatch.gov.au/stop-check-protect) · Scamwatch · Xác minh qua kênh độc lập trước hành động. Không sử dụng số nóng nước ngoài.
- D08 · [Cảnh báo thủ đoạn lừa đảo bắt cóc online nhằm vào người trẻ](https://www.mps.gov.vn/bai-viet/canh-bao-thu-doan-lua-dao-bat-coc-online-nham-vao-nguoi-tre-1793524412) · Bộ Công an · Phân biệt chỉ dẫn cắt liên lạc với bảo vệ thông tin riêng tư.
- D09 · [Cảnh báo thủ đoạn lừa đảo qua cuộc gọi giả giọng bằng AI](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-bao-thu-doan-lua-dao-qua-cuoc-goi-gia-giong-bang-ai-7254.html) · Công an Vĩnh Long · Kiểm tra người gửi qua kênh đã biết. Không suy danh tính từ giọng nói.
- G01 · [GroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) · scikit-learn · Tham khảo kiểm rò nhóm. Không thay thế kiểm độc lập.
- G02 · [Privacy Framework](https://www.nist.gov/privacy-framework) · NIST · Giảm dữ liệu khi tổng hợp chủ đề. Thời hạn và cỡ nhóm là đề xuất dự án.
- G04 · [PROV-DM](https://www.w3.org/TR/prov-dm/) · W3C · Theo dõi xuất xứ và quan hệ dẫn xuất. Không tuyên bố tương thích PROV.
