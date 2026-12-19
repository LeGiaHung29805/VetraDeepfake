# Vệt · 18 tình huống HAX · 17/12/2026

## Kiểm trực tiếp các bước 2–4 với Vee

Đối chiếu Prototype ENG03, đặc tả frontend và [18 hướng dẫn HAX của Microsoft](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/). Bảng bên dưới ghi phạm vi toàn giao diện User. Lần rà này tập trung vào các hành vi sau trên bản HTTPS dùng video mẫu.

| Màn hình | Thay đổi và hành vi kiểm lại | HAX |
|---|---|---|
| Bổ sung | Một câu hỏi đang xét, nút trả lời nhanh, ô gõ và mốc mở lời nhắn. Lý do hỏi mở theo yêu cầu. Enter gửi, Shift+Enter xuống dòng và Enter khi đang chọn chữ bằng bộ gõ được giữ cho bộ gõ. Dữ kiện trước đó mở rộng khi cần. | G3, G4, G7, G8, G10, G11, G12 |
| Xác nhận | Một danh sách dữ kiện, thao tác rút ngay cạnh mục. Bổ sung mở hộp nhập riêng, giữ bản nháp sau khi từ chối đề xuất. Với ca OTP trực tiếp, cảnh báo xuất hiện ngay. | G3, G5, G8, G9, G10, G16 |
| Kết quả | Đưa hành động và lý do lên đầu. Nguồn hướng dẫn, dữ kiện đã xác nhận và tùy chọn hồ sơ mở khi cần. Có đường quay về lịch sử hoặc sửa ngữ cảnh. | G2, G4, G9, G11, G14, G15, G16, G18 |
| Xuyên suốt | Kiểm khung video và hành động chính ở 320 × 640, 360 × 667, 768 × 850, 1280 × 720 và 1440 × 900 bằng Chromium. Kiểm luồng bàn phím, hoạt họa khi bật và chế độ giảm chuyển động. Kiểm sáu video mẫu và điều hướng User. | G1, G4, G7, G12, G13, G17 |

[Kịch bản kiểm HTTPS](../frontend/tests/server.mjs). Phạm vi là dữ liệu mẫu trên Chromium. Mức hiểu, độ tin cậy thực tế, công bằng thống kê và trải nghiệm với trình đọc màn hình vẫn cần đánh giá riêng.

## Rà soát giao diện User trên HTTPS

Đối chiếu [Microsoft HAX Design Library](https://www.microsoft.com/en-us/haxtoolkit/library/). Các màn hình nhân sự nằm ở `/staff/`. Giao diện User chỉ có lối vào kiểm chứng, lịch sử, tài khoản và trợ giúp. Quyền truy cập hồ sơ và thao tác nhân sự do backend kiểm tra.

| HAX | Hành vi trên giao diện User | Bằng chứng hoặc giới hạn |
|---|---|---|
| G1 · Năng lực | Trang chủ ghi phạm vi sáu tình huống mẫu. Hộp trợ giúp giải thích video riêng chỉ xem trước. | Trang chủ, trợ giúp, luồng mở hồ sơ. |
| G2 · Mức tin cậy | Hiện giới hạn xác minh danh tính và tín hiệu thiếu. Chỉ mở dữ liệu kỹ thuật chi tiết trong tùy chọn hồ sơ. | Ca thiếu âm thanh, hồ sơ mẫu. Chưa đo độ tin cậy trên video thật. |
| G3 · Đúng lúc | Vee hỏi sau khi mở hồ sơ. Cảnh báo OTP có căn cứ có thể xuất hiện trước, còn khuyến cáo công bố ở bước chốt. | Ca OTP và ca chuyển tiền. |
| G4 · Đúng ngữ cảnh | Bỏ điều hướng STAFF khỏi User. Nút mốc thời gian đặt cạnh video và hội thoại. | Kiểm tra guest/User, video và đoạn trích. |
| G5 · Giao tiếp phù hợp | Câu hỏi ngắn, có “Chưa rõ” và tránh quy kết người nói từ hình ảnh hay giọng. | Đối chiếu câu hỏi và khuyến cáo tiếng Việt. Chưa khảo sát mức hiểu. |
| G6 · Thiên kiến | Dựa vào hành vi và nguồn được ghi nhận. Tách nhận diện danh tính khỏi khuyến cáo. | Kiểm nội dung và nguồn. Chưa đo công bằng trên nhóm người. |
| G7 · Gọi nhanh | Link tới tình huống mẫu, nút xem đoạn và Trợ giúp ở thanh điều hướng. Có lối tắt bàn phím tới nội dung chính. | Kiểm tra Chromium theo chiều rộng. |
| G8 · Bỏ qua | Bỏ qua câu, dừng hỏi, đóng hộp trợ giúp bằng Escape. | Kiểm hội thoại và trả focus về nút Trợ giúp. |
| G9 · Sửa sai | Đề xuất từ câu gõ cần xác nhận. Có thể rút dữ kiện và mở lại ngữ cảnh. | Kiểm đề xuất, rút, chốt lại. |
| G10 · Khi không chắc | Chọn “Chưa rõ” hoặc tiếp tục với bằng chứng đang có. Gợi ý xin bản rõ hơn hoặc xác minh độc lập. | Ca thiếu tín hiệu và tình huống mơ hồ. |
| G11 · Giải thích | Có lý do Vee hỏi, khuyến cáo, bằng chứng và thông tin nguồn phù hợp với hồ sơ. | Kiểm câu hỏi, lý do kết quả và ghim phiên bản. |
| G12 · Nhớ tương tác gần | Tải lại hồ sơ giữ dữ kiện và quyết định của đúng chủ sở hữu. | Kiểm tải lại, lịch sử và đổi tài khoản. |
| G13 · Tùy biến có kiểm soát | Người dùng chọn ghi nhớ cài đặt trình duyệt. Lựa chọn không dùng làm tín hiệu rủi ro. | Kiểm ghi nhớ, tắt hỏi và hoạt họa. Chưa có cá nhân hóa tự học. |
| G14 · Cập nhật thận trọng | Hồ sơ giữ phiên bản tri thức đã ghim. Thu hồi nguồn loại hướng dẫn không còn hợp lệ. | Kiểm phát hành, quay lui và thu hồi R1/R2. |
| G15 · Phản hồi chi tiết | Góp ý theo đoạn, câu hỏi hoặc lời khuyên. | Kiểm payload phản hồi theo đoạn. |
| G16 · Hệ quả thao tác | Nêu phạm vi xóa, thu hồi quyền và lý do cần chốt lại sau khi sửa. | Kiểm xóa, rút quyền và sửa ngữ cảnh. |
| G17 · Điều khiển chung | Tắt hỏi trong hồ sơ mới, tắt hoạt họa. Quyền xem video và hội thoại nằm trong từng hồ sơ. | Kiểm header MANUAL_ONLY, hoạt họa và quyền theo hồ sơ. |
| G18 · Báo thay đổi | Báo khi tri thức có bản khác và hiển thị tiến độ biên nhận xóa. | Kiểm phiên bản ghim và trạng thái xóa. |

Chạy lại bằng `npm test` và bộ Chromium HTTPS trong `backend/tests/test_browser.py`. Các kiểm tra giao diện dùng dữ liệu mẫu. Đánh giá với người dùng thật, trình đọc màn hình và công bằng thống kê vẫn mở.


**Frontend 002–006 · Bản mẫu** · G1–G2 ghi rõ giọng tổng hợp, ca thiếu tiếng và giới hạn đo. G4/G11 ghép đoạn với lời thoại. G8–G9 hỗ trợ hủy và mở lại. G15 thêm báo lỗi theo kênh và thời điểm. G16–G18 tách quyền, ghi thay đổi và phản hồi theo revision. axe-core trên Chromium 1440 px giảm chuyển động không báo vi phạm tự động tại màn hình nghe lại và màn chuyên viên đã nhận ca. Chưa đánh giá với người dùng thật.

**17/12/2026 · Tài khoản và giám sát** · [Tài khoản và giám sát](../specs/frontend/001-frontend-experience/accounts-monitoring.md). G1–G2 phân biệt tệp riêng và số liệu mô phỏng. G3–G11 giữ hồi quy trợ lý, giới hạn và sửa thông tin. G12–G13 tách hồ sơ và tùy chọn theo người xem. G14–G18 kiểm quyền góp mã mặc định tắt, phản hồi, xóa theo chủ, thay đổi và thu hồi. Kiểm lại 18 tình huống tự động trên 3 chiều rộng. axe-core 1440 px giảm chuyển động không báo vi phạm tự động trên cổng Admin, giám sát, chi tiết, sức khỏe, người dùng và đăng ký. Chưa xác nhận độ công bằng, mức hiểu hoặc trình đọc màn hình thực.

**17/12/2026 · Kiểm bổ sung** · axe-core trên Chromium 1440 px, giảm chuyển động, không báo vi phạm tự động ở Tổng quan, Phân tích video, trang chủ, hỏi và kết quả ca 01. G2/G11 tách rủi ro hành động với tín hiệu video. G5/G6 có giải thích, phản hồi định kiến, chưa đo công bằng. G7–G9 có đường tắt đến đoạn trích, bỏ qua câu, từ chối gợi ý. G13 chỉ nhớ tùy chọn trong tab. Chưa xác nhận đầy đủ 18 hướng dẫn với người dùng thật.

**Kiểm lại 17/12/2026** · [Phân tích tám vùng mặt và bảy mục quản trị](../specs/frontend/001-frontend-experience/admin-evidence.md). Bộ kiểm tra tự động qua cả ba chiều rộng sau khi thay Admin. Chưa kiểm trình đọc màn hình hoặc khả năng hiểu với người dùng thực.

Codex kiểm frontend/001 trên nhánh 001-frontend-experience, nền 165d326, Windows và Chromium headless (Playwright 1255). Đối chiếu danh sách HAX trong [Workbench](../docs/prototypes/ENG03_Workbench_v4.4.html). Lệnh `npm test` từ frontend với CHROMIUM_PATH. [Kịch bản tái hiện](../frontend/tests/frontend.mjs) và [fixture](acceptance.md). Mỗi cột là chiều rộng viewport theo px, chiều cao 850 px, bật giảm chuyển động. Dấu ✓ chỉ xác nhận hành vi mẫu mô tả trong hàng đó.

| HAX | Thao tác và quan sát | 360 | 768 | 1440 |
|---|---|---|---|---|
| 01 Phạm vi | Mở probe.mp4. Chỉ xem trước, không xuất kết luận. Trang chủ không có thông số quản trị. | ✓ | ✓ | ✓ |
| 02 Độ tin cậy | Ca 08 thiếu cả hai kênh. Không hiện điểm hoặc mức giả. | ✓ | ✓ | ✓ |
| 03 Đúng thời điểm | Ca 03 nhắc không chia sẻ mã ngay. Chỉ công bố mức sau khi chốt. | ✓ | ✓ | ✓ |
| 04 Đúng ngữ cảnh | Ca 01 ghi mốc 00:06–00:12 và câu nhờ chuyển tiền trên cùng đoạn mô phỏng. | ✓ | ✓ | ✓ |
| 05 Tôn trọng | Chọn Chưa rõ, không tự xác nhận và cho dừng. | ✓ | ✓ | ✓ |
| 06 Giảm thiên kiến | Ca 02 đối chiếu nguồn phim. Ca 03 tập trung vào yêu cầu OTP. | ✓ | ✓ | ✓ |
| 07 Gọi trợ giúp | Hướng dẫn từ hồ sơ mở và đóng bằng Escape. | ✓ | ✓ | ✓ |
| 08 Bỏ qua | Dừng và mở lại câu hỏi trong ca 01. | ✓ | ✓ | ✓ |
| 09 Sửa | Sửa thành Có rồi thu hồi và trả lời lại. Kết quả chuyển từ cao sang trung bình sau khi chốt. | ✓ | ✓ | ✓ |
| 10 Mơ hồ | Câu trả lời chưa rõ không tự xác nhận thúc ép. Ca 08 đề nghị lấy bản rõ hơn. | ✓ | ✓ | ✓ |
| 11 Lý do | Phân biệt lời nói, thông tin xác nhận, nguồn hướng dẫn và thẻ Thay đổi. | ✓ | ✓ | ✓ |
| 12 Nhớ phiên | Sang #admin rồi Về Vệt trong cùng tab. Giữ quyết định cũ, phiên mới không có câu trả lời cũ. | ✓ | ✓ | ✓ |
| 13 Ghi nhớ có kiểm soát | Bật Nhớ cách xem, chọn Thay đổi. Hồ sơ kế tiếp mở đúng thẻ. Tắt để dùng mặc định. | ✓ | ✓ | ✓ |
| 14 Cập nhật thận trọng | Xuất bản R2. Phiên R1 không nhận gợi ý mới, phiên mới nhận. Thu hồi loại ngay gợi ý. | ✓ | ✓ | ✓ |
| 15 Phản hồi | Chọn Đoạn lời nói và Khó hiểu. Kiểm hai trường ở quản trị, không gửi mạng. | ✓ | ✓ | ✓ |
| 16 Hệ quả | Hộp thoại tạo lại và xóa nêu rõ phạm vi. Sau khi xóa một mục vẫn còn lịch sử. | ✓ | ✓ | ✓ |
| 17 Điều khiển chung | Tắt ba tùy chọn, ẩn hỏi và giải thích, xóa dữ liệu của tôi. Kiểm lịch sử, phản hồi đã xóa và phiên bản hướng dẫn chung được giữ. | ✓ | ✓ | ✓ |
| 18 Báo thay đổi | Thông báo khi quay về, phiên bản ở mục mở rộng, cho biết gợi ý đã bị rút. | ✓ | ✓ | ✓ |

## Giới hạn

TESTED_UI và TESTED_SYNTHETIC. Chưa khảo sát mức hiểu của người dùng, đánh giá công bằng thống kê, thử thiết bị thật hoặc trình đọc màn hình. Chat chỉ hiểu mẫu câu giới hạn. Chưa có suy luận, xác thực và phân quyền máy chủ. Chưa nghiệm thu SC06 đầy đủ. Thử phát hành bằng dữ liệu mẫu cho ca 01, 10 và 14. Dữ liệu tồn tại trong bộ nhớ tab đến khi xóa, tải lại hoặc đóng tab. Trang quản trị mẫu chỉ có trong Vite dev, không có quyền trên hệ thống thật.
