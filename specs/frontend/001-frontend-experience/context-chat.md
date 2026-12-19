# Vee · Đối thoại về ngữ cảnh video

17/12/2026 · frontend/001 · Bản mẫu US3–US4. Thay thứ tự hiển thị kết quả cũ của UI 02–03 trong [thiết kế](ui.md) theo yêu cầu mới.

## Căn cứ

[Đối chiếu FIN‑19 trong ENG03, mục 2](../../../docs/design/DOI_CHIEU_ENG02_FIN19.md) tách xử lý ban đầu, chọn câu hỏi, ra quyết định và ghi vết. Dừng khi đủ căn cứ. Giữ điểm kỹ thuật của video độc lập. [Microsoft HAX G11](https://www.microsoft.com/en-us/haxtoolkit/guideline/make-clear-why-the-system-did-what-it-did/) hướng dẫn cho phép người dùng tìm hiểu lý do. Dùng thẻ Vì sao, Thay đổi và nguồn. Vee là linh miêu kiểm chứng của VETRA, vẽ lại bằng SVG theo bảng concept của người dùng. Slogan “Kiểm chứng trước khi tin.”

## Bốn giai đoạn

| Bước | Trải nghiệm | Điều kiện chuyển |
|---|---|---|
| 1. Mở video | Trái là MP4 minh họa và lời dẫn có mốc. Phải là Vee chào. Không tự phát. | Khi mở xong tình huống, hiện câu hỏi đầu hoặc chuyển thẳng đến xác nhận. Người xem có thể phát lại bất cứ lúc nào. |
| 2. Bổ sung | Video, câu hỏi hiện tại và ô trả lời cùng nằm trong tầm nhìn. Vee nằm giữa phần đầu khung chat. Lịch sử cuộn riêng. Khi chọn câu trả lời và sang xác nhận, video giữ nguyên vị trí, nút xem kết quả nằm ngoài vùng cuộn dữ kiện. Quyền riêng tư, thay đổi và phản hồi nằm trong Tùy chọn hồ sơ. Mở “Vì sao Vee hỏi?” ngay dưới câu hỏi để xem lý do của lượt hiện tại. Chọn Có, Không, Chưa rõ hoặc gõ câu ngắn. Vee nghiêng đầu và hiện ba chấm khi chuyển lượt. | Tối đa ba câu theo mỗi lượt. Câu gõ cần xác nhận. Nếu không hiểu thì hỏi lại. Dừng hỏi bỏ qua phần còn thiếu. |
| 3. Xác nhận | Giữ video và Vee ở vị trí bước 2. Dữ kiện và tùy chọn cuộn riêng, nút Xem kết quả luôn hiện. Khi trợ lý bật, Tùy chọn hồ sơ cho xem lại hội thoại đã xác nhận. Thu hồi một câu sẽ gỡ cả các câu phụ thuộc sau đó. Có thể mở lại phần hỏi. | Chưa hiện mức rủi ro. Chỉ nút Xem kết quả chuyển sang bước 4. |
| 4. Kết quả | Vee chuyển biểu cảm, hiện biểu tượng phù hợp, mức rủi ro khi làm theo yêu cầu, khuyến cáo và lý do. Giữ mức rủi ro và hai nút thao tác trong tầm nhìn khi cuộn phần giải thích hoặc mở bản rút gọn. Quyền riêng tư và kiểm tra lại mở trong hộp thoại. | Xem lại để sửa. Ghi thay đổi trong tab. Giảm chuyển động bỏ hoạt họa và thời gian chờ. |

## Quy tắc minh họa cần kiểm định trước khi dùng thật

- 01 · Hỏi thúc ép, tên người nhận khác, gọi lại. Có thúc ép hoặc sai tên thì cao. Trường hợp còn lại giữ trung bình vì chưa kiểm chứng được giao dịch.
- 14 · Hỏi phí trước rồi thúc ép. Có một trong hai thì cao. Còn lại trung bình.
- 03 · Xin OTP. Nhắc không chia sẻ mã ngay. Bỏ qua hỏi thêm. Chỉ hiện cao sau khi người dùng chọn xem kết quả.
- 02 và 10 · Hỏi về nguồn, riêng 10 hỏi lồng tiếng trước. Đã tìm thấy nguồn và mẫu không có yêu cầu giao dịch thì thấp. Chưa xác minh nguồn thì chưa đủ dữ kiện.
- 08 · Không đủ tín hiệu. Không tự thêm câu thoại, không gán điểm.

Các mức này là quy ước của sáu kịch bản, chưa đo xác suất lừa đảo. Không áp dụng cho video riêng. Phần nhập tự do chỉ đối chiếu mẫu câu tiếng Việt giới hạn, không gọi mô hình ngôn ngữ. Lưu câu trả lời chuẩn hóa sau xác nhận trong bộ nhớ tab. Không giữ nguyên văn lời nhập trong hồ sơ. Không đổi hợp đồng dịch vụ.

[Luật](../../../frontend/src/features/verification/flow.ts) · [Giao diện](../../../frontend/src/features/verification/Review.tsx) · [Nhân vật](../../../frontend/src/features/verification/Vee.tsx) · [Kiểm thử](../../../frontend/tests/frontend.mjs)


## Nhận diện Vee trong chat

Khung tròn hiển thị chân dung Vee ở mọi giai đoạn. Các lớp tai, mắt, lông mày, miệng, đầu, chân trước, ngực và khăn có chuyển động riêng. Kích thước tối đa 188 px trên máy tính. Vùng hội thoại cao tối đa 405 px hoặc 340 px ở màn hình nhỏ.

| Trạng thái | Chuyển động chính |
|---|---|
| Mở tình huống | Chào bằng chân trước |
| Hỏi | Nghiêng đầu và hé miệng |
| Người dùng nhập | Nhìn xuống và di chuyển mắt |
| Xác nhận câu gõ | Nghiêng đầu chờ xác nhận |
| Đối chiếu | Nhìn qua lại và đưa chân gần cằm |
| Rà lại dữ kiện | Gật nhẹ và giơ chân |
| Rủi ro cao | Giơ chân ra hiệu dừng |
| Trung bình | Nghiêng đầu thận trọng |
| Thấp | Thả lỏng và mỉm cười |
| Thiếu căn cứ | Nghiêng đầu hai bên, kèm dấu hỏi |

Các vòng lặp độc lập, không bật microphone. Nút tạm dừng và phát lại giữ lựa chọn qua các trạng thái trong lần mở chat. Khi hệ điều hành bật giảm chuyển động, giữ chân dung tĩnh, không hiển thị nút phát. Nhãn trạng thái và nội dung hướng dẫn luôn đọc được bằng chữ.
