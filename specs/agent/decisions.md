# Single Agent Vee · Phiếu duyệt thiết kế 0.2

[Hồ sơ](README.md) · [Đối chiếu hệ thống](integration.md) · [Ca nghiệm thu](acceptance.md) · [Phép đo](metrics.md)

**Đề nghị duyệt phạm vi thiết kế.** Một người xem tương tác với một Vee trong một phiên xác minh của hồ sơ. Backend sở hữu trạng thái và áp dụng chính sách. Vee chọn bước tiếp theo trong tập thao tác đã duyệt, giải thích kết quả và tiếp nhận sửa đổi. 002–007 là dữ liệu, hàm xử lý, mẫu và phép kiểm của cùng luồng. Không có agent con, bàn giao giữa các agent, hội đồng biểu quyết hay bộ nhớ dùng chung giữa người dùng.

## Những điểm cần chốt

1. **Phạm vi bản đầu** · 001 US1, US2 và US5 với 002–004, mẫu nền 006 và giao thức 007. Dùng hồ sơ dựng để duyệt. Chưa mở dịch vụ hoặc đưa dữ liệu vào sản xuất.
2. **Ngưỡng can thiệp** · Giữ bốn hành động, chỉ ghép chứng cứ cùng yêu cầu. Điểm P1 và công bố dùng AI không tự nâng hay hạ cảnh báo. Dừng hỏi khi PAUSE, tối đa ba ý chủ động toàn phiên. Theo dõi cả bỏ sót lẫn cảnh báo thừa.
3. **Tương thích** · Phiên mới chỉ bật trọn bộ `vi-2` sau khi kiểm lịch sử, phép chiếu API và quay lui. Phiên cũ tiếp tục đọc bằng bộ đã ghim. Không gán lại nghĩa FIRST.
4. **Thử nghiệm riêng** · 005 và 001 US3 chỉ mở khi có quyền và dẫn chứng kiểm được. US4 mặc định tắt. Đánh giá video thật cần riêng biên bản đầu vào, quyền và bằng chứng tích hợp.

## Xử lý 12 đề xuất của bản phản biện

Tóm lược theo mã VEE trong hồ sơ phản biện do chủ dự án cung cấp. Mức ưu tiên dưới đây được xếp lại theo rủi ro và thứ tự mở chức năng của dự án. P0 là điều kiện trước khi mở phần tương ứng. P1 trong cột ưu tiên là mức công việc tiếp theo, khác điểm kỹ thuật P1 của video.

| Mã | Mức và lựa chọn | Thay đổi cụ thể và lý do | Người kiểm và bằng chứng |
|---|---|---|---|
| VEE-001 | P0 · Nhận | Một máy trạng thái, một chủ quyết định, tách phiên, lần sửa và lần chốt. Chặn ghi từ màn hình cũ. | Backend · 001, X08–09 |
| VEE-002 | P0 · Nhận | Quan sát có vai, cực tính, đoạn, kênh, phiên bản và phạm vi yêu cầu. Ngăn ghép nhầm hai việc. | Dữ liệu và policy · 002–003, X03–04, X07 |
| VEE-003 | P0 · Nhận | Tách kỹ thuật và hướng xử lý. Giải thích căn cứ từng loại, kể cả khi thiếu kênh. | UX · 006, X01–02, X12 |
| VEE-004 | P0 · Điều chỉnh | Gắn lần phát câu với phạm vi, nội dung và phiên bản. Dựng lại phiên, dữ kiện và nguồn từ máy chủ. Tận dụng định danh câu hiện có nếu chứng minh được tính duy nhất. | Backend · 004, X08, X11 |
| VEE-005 | P0 trước tích hợp thật · Tách mốc | Kiểm từ tải tệp đến trả kết quả trên dữ liệu được phép. Ca dựng chỉ dùng để kiểm hợp đồng. | ML và QA · [điều kiện tích hợp](integration.md#media) |
| VEE-006 | P0 · Nhận có chuyển đổi | Dùng ADVANCE_FEE_REQUIRED cho điều kiện trả phí trước. Giữ FIRST cho phiên lịch sử. Từ mới cần duyệt riêng. | Dữ liệu · 002, X06, X10 |
| VEE-007 | P1 · Giữ mốc so | Xếp câu theo thứ tự cố định trước. Thử thay thứ tự ngoại tuyến khi có nhãn độc lập và đo được chi phí hỏi. | QA · 004, 007, X11 |
| VEE-008 | P0 trước mở KB · Điều chỉnh | Tái sử dụng đường đọc, bổ sung ràng buộc lần quyết định và dẫn chứng còn quyền. Không tạo kho hoặc API song song. | Người quản lý nguồn · 005, X06, X08 |
| VEE-009 | P0 · Nhận | Cô lập chủ hồ sơ, bỏ qua chỉ thị lẫn trong nội dung, giới hạn dữ liệu ghi vết và chặn ghi muộn. | Backend và QA · X08–09 |
| VEE-010 | P0 trước công bố số đo · Nhận | Khóa họ nguồn, nhãn mù, tiêu chí và tập kiểm độc lập. Chạy đối chứng tách tác dụng hỏi và KB. | Nghiên cứu · 007, M007 |
| VEE-011 | P1 · Nhận trong phạm vi | Thêm phim công bố AI, quảng cáo, phát ngôn gán sai và đăng lại sai ngữ cảnh. Vee chỉ nêu căn cứ kiểm nguồn, không xác định danh tính. | UX và QA · X01, X05, X12 |
| VEE-012 | Để sau · Giới hạn | V3 chỉ mô phỏng một lần giữ suất diễn giải. Khi lỗi dùng mẫu nền. Không nối nhà cung cấp. | Chủ sản phẩm · 001 US4, X09 |

## Giới hạn và cách duyệt

Không mở tìm kiếm web tự động, tự học từ hội thoại, truy vấn véc-tơ, suy đoán ý đồ, xác minh người thật hoặc sửa detector. Hoãn thay đổi trọng số và điều phối thích nghi cho đến khi phép so độc lập cho thấy lợi ích. Chưa có bằng chứng để đặt ngưỡng mới.

Nếu bác bỏ một thay đổi, ghi mã VEE, lý do, module ảnh hưởng và ca cần chạy lại. Giữ tắt chức năng phụ thuộc khi chưa đủ điều kiện. Ghi người duyệt, ngày, phiên bản, ngoại lệ và mốc xem xét lại tại [biên bản](README.md). Mọi mục hiện chờ duyệt.
