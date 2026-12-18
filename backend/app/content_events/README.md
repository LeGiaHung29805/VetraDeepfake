# Trích sự kiện nội dung

[Bộ mẫu](fixtures.py) · [Luật đối chiếu](rules.py) · [Đặc tả 002-verification-policy](../../../specs/backend/002-verification-policy/spec.md).

- **Đầu vào:** Đoạn ASR/OCR hoặc câu nhập tay có provenance.
- **Xử lý:** Chuẩn hóa tiếng Việt, đối chiếu từ điển của release đang ghim, ghi polarity và evidence ID. Tách câu phủ định, trích dẫn khỏi yêu cầu trực tiếp.
- **Đầu ra:** Sự kiện ứng viên cho policy và phiên xác minh.
- **Nghiệm thu:** Câu “không đọc mã” giữ NEGATED; nội dung nhập tay có thể thiếu timestamp.
