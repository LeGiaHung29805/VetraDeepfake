# Vee · Đối thoại về ngữ cảnh video

17/12/2026 · frontend/001 · Bản mẫu US3–US4. Thay thứ tự hiển thị kết quả cũ của UI 02–03 trong [thiết kế](ui.md) theo yêu cầu mới.

## Căn cứ

[Đối chiếu FIN‑19 trong ENG03, mục 2](../../../docs/design/DOI_CHIEU_ENG02_FIN19.md) tách xử lý ban đầu, chọn câu hỏi, ra quyết định và ghi vết. Dừng khi đủ căn cứ. Giữ điểm kỹ thuật của video độc lập. [Microsoft HAX G11](https://www.microsoft.com/en-us/haxtoolkit/guideline/make-clear-why-the-system-did-what-it-did/) hướng dẫn cho phép người dùng tìm hiểu lý do. Dùng thẻ Vì sao, Thay đổi và nguồn. Vee là linh miêu kiểm chứng của VETRA, sử dụng bộ 12 ảnh WebP do người dùng cung cấp. Slogan “Kiểm chứng trước khi tin.”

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

Giữ Vee giữa khung tròn của bước 2–4. Vee dùng 12 ảnh WebP 512 × 512 và chuyển động CSS trên chân dung, huy hiệu. Không bật microphone. Nút tạm dừng giữ lựa chọn trong lần mở chat. Khi hệ điều hành yêu cầu giảm chuyển động, ảnh đứng yên và ẩn nút phát.

[Đối chiếu luồng dịch vụ](vee-live-states.md) và [bảng ánh xạ](../../../frontend/src/features/verification/veeStates.ts) ghi đủ 36 trạng thái trình bày từ VETRA Vee Design System v1.0. Chạy Vite và mở `/vee-preview.html` để duyệt tất cả hoặc chọn xem toàn thân. Trang thử nằm ngoài bản build ứng dụng.

| Sự kiện | Cách hiển thị |
|---|---|
| Mở, hỏi, nhập, xác nhận | READY, ASK_CONTEXT, WAITING, VERIFY |
| Nhận câu trả lời, xem căn cứ, tính khuyến cáo | CONTEXT_ACK, EXPLAIN_EVIDENCE, RECOMPUTE_ADVICE |
| Chọn ảnh, tiếng, nội dung hoặc đồng bộ | Đổi tư thế trong 2,6 giây khi hỏi hoặc giải thích. Không suy ra tiến trình xử lý. |
| Dịch vụ đang xếp hàng, chạy hoặc hủy | QUEUED, AWAITING_RESULT, CANCELLED |
| Kết quả dịch vụ | Giữ PAUSE, VERIFY hoặc NO_MATCH theo quyết định. Nếu không rõ thì INCONCLUSIVE. NO_MATCH không bảo đảm an toàn. |
| Mất căn cứ, phiên hết hạn | EVIDENCE_UNAVAILABLE hoặc STALE_RESPONSE khi chưa có quyết định. |

Chỉ dùng sự kiện có sẵn ở mỗi luồng. Các trạng thái còn lại dùng để xem thử cho đến khi có hợp đồng dịch vụ tương ứng. Kết quả và hướng dẫn vẫn ở dạng chữ độc lập với hình ảnh.
