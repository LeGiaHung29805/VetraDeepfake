# Vệt · 18 tình huống HAX · 17/12/2026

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
