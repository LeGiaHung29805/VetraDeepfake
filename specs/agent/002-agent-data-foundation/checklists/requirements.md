# 002 · Duyệt Dữ kiện và ngữ cảnh người xem

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](../spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

- [ ] Nền xử lý được lời nhập và dữ kiện có nguồn khi chưa có ASR/OCR, bỏ qua câu trích và phủ định, giữ UNKNOWN, không bịa phép đo.
- [ ] Sửa và rút đúng phạm vi, không phát sinh lượt LLM hoặc thay điểm kỹ thuật.

## Kế hoạch mở rộng lưu để duyệt

- [ ] Đồng ý với [yêu cầu](../spec.md) và ý nghĩa [dữ liệu](../data-model.md).
- [ ] Xử lý được tình huống sau. So sánh “Đọc mã cho tôi”, “Đừng đọc mã cho ai” và câu trích trong bài học. Chỉ câu đầu tạo AUTH dương khi có đủ ngữ cảnh mã đăng nhập. Rút CTX2 chỉ loại CONTACT. CHECK đã sửa vẫn còn.
- [ ] Kiểm phản ví dụ. Đổi vai người yêu cầu, thiếu đoạn, phủ định xa, sai dấu, nhãn thuyết minh và hai giao dịch cùng người.
- [ ] Duyệt [ngưỡng đo](../../metrics.md#m002) trước khi mở tập độc lập.


### Duyệt EE1

- [ ] Duyệt [12 mã và phản ví dụ](../catalog.md), 8 mã quan sát được, 3 mã chỉ xác nhận và 1 mã đo.
- [ ] Kiểm đủ [năm kho](../data-model.md) và xác nhận thay đổi nghĩa của lexicon.json.
- [ ] Duyệt cách xử lý câu mơ hồ, lời phụ đề lặp, sai kênh, thiếu quyền, ASR mất phủ định và đổi vai.
- [ ] Đối chiếu [nguồn](../research.md), quyền sử dụng và mức đại diện tiếng Việt. Không lấy nhãn tự soạn thay kết quả độc lập.
- [ ] Duyệt tiêu chí chọn E1 hoặc E2, giới hạn chi phí, dữ liệu hiệu chỉnh, độ phủ và điều kiện dừng.
- [ ] Xác nhận 002 không gọi LLM sinh văn bản, không sửa P1 và không dùng nhãn thô từ client để quyết định.

### Phiếu duyệt trước khi thu dữ liệu khóa luận

- [ ] [Hồ sơ dữ liệu](../governance/DATASET_CARD.md) · Đồng ý số lượng, cách đếm và phạm vi của các nguồn bên ngoài.
- [ ] [Thu thập](../governance/DATA_COLLECTION_PROTOCOL.md) · Xác nhận người phụ trách, ngày xóa, quyền và phương án bù mẫu.
- [ ] [Gắn nhãn](../governance/ANNOTATION_GUIDELINES.md) · Chọn A/B/C, pilot và ngưỡng nhất trí.
- [ ] [Chia tập](../governance/DATA_SPLIT_PROTOCOL.md) · Chọn người giữ tập, quy tắc nhóm, seed và chính sách truy cập.
- [ ] [Thiên lệch và rò rỉ](../governance/BIAS_LEAKAGE_AUDIT.md) · Chốt L01–L08, phạm vi theo nhóm, người xác minh và xử lý sự cố.
- [ ] [Đánh giá](../governance/EVALUATION_PROTOCOL.md) · Duyệt quy trình bốn bộ, G0–G4, tiêu chí cần đo thử và cách công bố.

Người duyệt ________ · Ngày ________ · Phiên bản ________ · Quyết định ________ · Mục cần chỉnh ________

- [ ] Đối chiếu [ca nền ENG03_44](../../acceptance44.md) và [giới hạn kiểm tĩnh](../../validation.md). Ghi người duyệt, phiên bản và ngoại lệ của module.
