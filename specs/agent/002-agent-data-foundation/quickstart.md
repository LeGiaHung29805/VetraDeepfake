# 002 · Đọc thử một hồ sơ từ đầu đến cuối

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**Kiểm nền trước.** “Chuyển tiền cho tôi” → PAY → R06. “Đừng chuyển tiền cho tôi” không sinh PAY dương. “Hãy chia sẻ màn hình, đừng hỏi ai” → APP + PRESS → R04. Thiếu transcript thì không suy PAY từ hình ảnh hay P1.

## Kế hoạch mở rộng lưu để duyệt

[Tổng quan](spec.md) · [Danh mục dễ đọc](catalog.md) · [Năm kho](data-model.md) · [Nguồn](research.md) · [Tình huống](quickstart.md) · [Đánh giá](evaluation.md)

### Video có lời yêu cầu cài ứng dụng

Mở ca EE_BANK trong [bộ kiểm](samples/event_evaluation.json). Lời thoại dưới đây là dữ liệu dựng. Đầu vào P1 đã được lưu độc lập.

| Thời điểm | Quan sát | Xét nghĩa | Dữ kiện chuyển tiếp |
|---|---|---|---|
| 0–3 giây | Cài ứng dụng vừa gửi. | Có động từ cài và phần mềm cụ thể | APP · DIRECT · A |
| 3–6 giây | Đọc mã xác thực đăng nhập cho tôi. | Đọc bí mật cho người khác | AUTH · DIRECT · B |
| 6–9 giây | Phải đọc ngay kẻo bị khóa. | Gắn sức ép với hành động đọc mã trước đó | PRESS · DIRECT · B |

Ở A, APP có thể khớp R08. Ở B, AUTH khớp R01. Lấy PAUSE để hiển thị ngay, không ghép PRESS của B với APP của A. Không hỏi thêm chủ động, không tạo SYNC hay thay đổi P1. Nếu lời cuối bị mất và không thể xác định sức ép, AUTH vẫn có căn cứ độc lập.

### Đối chiếu các trường hợp dễ nhầm

| Ca | Vấn đề cần thử | Kỳ vọng |
|---|---|---|
| EE_MOTHER | “Con chuyển cho mẹ 20 triệu nhé.” | Có PAY ngay cả khi thiếu cụm “chuyển tiền”. Không suy PRESS. |
| EE_NOT_YET | “Chưa cần chuyển tiền đâu.” | NEGATED của PAY. |
| EE_NEG_DROP | Bản chuẩn có “đừng” nhưng ASR bỏ mất, cờ LOW đã cho | ABSTAIN. Phải đo riêng trường hợp ASR tự tin cao nhưng sai. Không cho hệ thống đọc câu chuẩn lúc dự đoán. |
| EE_OLD_NEW | Câu phủ định bên cũ rồi đề nghị chuyển bên mới | Hai hành động riêng. Không tự nhận MISMATCH. |
| EE_DUB_LABEL | Nhãn bài đăng ghi lồng tiếng | Nhận DISCLOSE. Không ghi DUBBED hay hỏi người xem đoán. |
| EE_SUBTITLES | Chữ là phụ đề của chính lời nói | Một bằng chứng độc lập. |
| EE_SYNC_BAD_SCOPE | Phép đo từ đoạn khác | NOT_MEASURED, không dùng SYNC. |

### Cách kiểm hồ sơ duyệt

Từ gốc dự án chạy `python -B specs/agent/validate_review.py` với Python 3.10+ và jsonschema 4. Kiểm tra định dạng bằng `git diff --check`. Bộ kiểm đối chiếu schema, tham chiếu, mẫu, cặp khớp và phản ví dụ, trùng văn bản chuẩn hóa, nguồn và các luật đại diện trên kỳ vọng đã ghi sẵn. Chưa có bộ trích video EE1 để chạy đo tự động. Cần giữ riêng đầu ra dự đoán, không dùng đáp án trong sản phẩm.
