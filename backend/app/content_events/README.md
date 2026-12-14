# Trích sự kiện nội dung

Phạm vi cần triển khai. [Đặc tả 007-verification-policy](../../../specs/007-verification-policy/spec.md).

- **Đầu vào:** Đoạn ASR/OCR hoặc câu nhập tay có provenance.
- **Xử lý:** Chuẩn hóa tiếng Việt, đối chiếu từ điển của release đang ghim, ghi polarity và evidence ID. Tách câu phủ định, trích dẫn khỏi yêu cầu trực tiếp.
- **Đầu ra:** Sự kiện ứng viên cho policy và phiên xác minh.
- **Nghiệm thu:** Câu “không đọc mã” giữ NEGATED; nội dung nhập tay có thể thiếu timestamp.
