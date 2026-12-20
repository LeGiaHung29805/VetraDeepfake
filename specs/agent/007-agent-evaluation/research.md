# Vee · Module 007 · Căn cứ và quyết định

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m007)

## Quyết định đề xuất

Dùng ca đối chứng ngắn để định vị lỗi, sau đó đánh giá giữ kín. Cùng một mẫu vừa soạn luật vừa chấm điểm sẽ đánh giá quá cao khả năng khái quát.

**Mốc so sánh** · V0, V1, V2, V3 và các lượt bỏ từng thành phần. Ca công khai chỉ để rà logic. Bộ giữ kín và khảo sát có đồng thuận cần thu nhận độc lập sau khi chốt giao thức. Khi một lớp không có ca dương hoặc chỉ có một nhóm nguồn, ghi không ước lượng được cho phép đo liên quan. Không gộp để che thiếu mẫu.

## Tài liệu dùng để biên soạn

- GOV01 · [AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) · GOVERN, MAP, MEASURE, MANAGE. Giao trách nhiệm và đánh giá theo bối cảnh. NIST không quy định ngưỡng riêng cho Vee.
- NLP01 · [CheckList](https://aclanthology.org/2020.acl-main.442/) · ACL 2020, abstract. Thiết kế cặp câu bất biến, phủ định và thay một ý. Không cung cấp nhãn tiếng Việt.
- NLP02 · [Data Statements for Natural Language Processing](https://aclanthology.org/Q18-1041/) · TACL 2018, abstract. Ghi giới hạn ngôn ngữ và nhóm người nói. Dữ liệu dựng không đại diện dân số.
- HAX01 · [HAX · Support efficient correction](https://www.microsoft.com/en-us/haxtoolkit/guideline/support-efficient-correction/) · G9. Sửa nhận định và thu hồi thuận tiện. Hiệu quả với người dùng Việt cần đo riêng.
- HAX02 · [HAX · Make clear why the system did what it did](https://www.microsoft.com/en-us/haxtoolkit/guideline/make-clear-why-the-system-did-what-it-did/) · G11. Giải thích lý do, tránh tạo tin tưởng quá mức. Không dùng độ hài lòng làm nhãn đúng.

Đối chiếu với [phạm vi ENG03 và quyền](../sources.md) cùng [căn cứ của 001](../001-agent-orchestration/research.md). Các nguồn gợi ý tình huống hoặc phương pháp. Nhóm dự án tự đặt điều kiện và nhãn mẫu để duyệt.

## Bằng chứng cần có trước khi thay mốc gốc

- US1 · Đặt hai biến thể TRANSFER_1 và TRANSFER_2 vào hai tập thử tạm. Phải phát hiện rò nhóm và hủy phép đo.
- US2 · Giữ OTP_1 và TRANSFER_1 cùng quyền ở V2/V3. Thử thay P1 riêng V3, kết quả kiểm phải thất bại. V0 bỏ trống chỉ số policy.
- US3 · Phiếu NOT_RUN có value=0 là sai. Thử MEASURED tử lớn hơn mẫu, thiếu hash, thiếu lượt và một ca lộ bí mật giả. Từng lỗi phải bị phát hiện.

Ghi riêng sai lệch trên phản ví dụ và lát cắt thiếu mẫu. Không có nhóm gốc xuất hiện ở nhiều tập, không có kết quả tự gán làm chuẩn, không trình bày số mô phỏng như số thực nghiệm. Chủ trì rà lại khi thay dữ liệu, quyền hoặc định nghĩa là phụ trách đánh giá độc lập và người duyệt nghiên cứu.

## Quyết định sau phản biện · 0.2

Giữ tách biệt tác dụng của hỏi, tri thức và diễn đạt. Đăng ký một chỉ số chính cho từng giả thuyết trước khi mở tập kín. [Đối chiếu hiện trạng](../integration.md#m007). [Phạm vi tiếp thu](../decisions.md).
