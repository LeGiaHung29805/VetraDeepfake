# Dữ liệu trình bày và chuyển trạng thái

| Đối tượng | Nguồn và ràng buộc |
|---|---|
| Phiên xem | Phân biệt local, demo và service. Khóa theo nguồn, chủ và mã hồ sơ. Tệp cục bộ dùng mã tạm trong bộ nhớ. Khi đổi chủ, xóa dữ liệu phiên, hủy yêu cầu đọc và thu hồi URL tệp. |
| Báo cáo trên máy | Giữ kiểm tra của workspace/001. JSON ≤16 MiB, schema eng03.clip.4.4, duration hữu hạn dương tính bằng giây, pipeline_id khác rỗng, p1 null hoặc số trong [0,1]. Dữ liệu bổ sung hỏng chỉ khóa phần liên quan. |
| Tác vụ | Accepted → Assessment theo request_id. QUEUED → RUNNING → COMPLETED, FAILED hoặc CANCELLED. Chấp nhận lần đọc đầu đã ở trạng thái cuối. Dừng poll khi kết thúc, đổi hồ sơ hoặc nhận yêu cầu xóa thành công. Bỏ phản hồi khác mã hoặc thuộc lượt xem cũ. |
| Kỹ thuật | technical có thể chưa về. PENDING đang chờ, OK đã đo, DEGRADED nêu hạn chế, ABSTAIN chưa đủ căn cứ, FAILED lỗi xử lý. B1 chỉ hình, B2 chỉ tiếng, B3 cả hai, NONE không có kênh hợp lệ. Hiện reason khi có. Không suy category từ kênh thiếu. |
| Căn cứ | Mỗi Evidence có id, nguồn, nhãn và các trường tùy chọn theo schema. ASR/OCR giữ ngữ cảnh trực tiếp, phủ định, trích dẫn hoặc chưa rõ. MANUAL chỉ lời khai nếu thiếu mốc. VISUAL/AUDIO/SYNC chỉ hiện bằng chứng tương ứng. |
| Quyết định | Giữ request_id, release_id và thông tin model/calibration khi có. Nhận P1 hoàn tất một lần. Gắn action, reasons, policy với revision. Không lấy số từ Session ghi đè technical. |
| Xác minh | Theo session_id và version. ACTIVE cho sửa. COMPLETED, EARLY_STOPPED và EXPIRED chỉ đọc, chỉ mời bắt đầu lại khi phù hợp. version dùng kiểm soát ghi, revision chỉ phiên bản hướng dẫn. Không suy trường tùy chọn từ số lượt. |
| Quản trị | Nguồn → lần quét → đề xuất → báo cáo kiểm thử → duyệt → bản tri thức. Thu hồi có hiệu lực cả bản cũ. Thay gói model độc lập. Trace chỉ dùng mã và thông tin được phép. |

## Quy tắc hiển thị

1. P1 rỗng ở mẫu clip.json ghi “Chưa có điểm đã hiệu chuẩn”. Ở dịch vụ dùng trạng thái thực. Giá trị 0 hợp lệ. Theo ENG03 03, so điểm gốc trước khi định dạng vi-VN. Thấp dưới 0,35, trung bình từ 0,35 đến dưới 0,65, cao từ 0,65 đến dưới 0,85, rất cao từ 0,85. Gần ranh giới tăng chữ số để tránh mâu thuẫn. Không dùng dải này đổi hướng dẫn.
2. Chỉ ghép khi SHA-256 byte video khớp. Khoảng [start_ms,end_ms) cần 0 ≤ start < end ≤ duration × 1000. Chọn đặt currentTime = start_ms / 1000. Mốc đơn times_ms chỉ đánh dấu điểm. Nếu sync_valid=false, giữ các mốc từng kênh truy được, tắt kết luận đồng bộ. Không tự dựng đoạn từ chỉ số frame.
3. Grad-CAM ghi gradcam_target, có thể là REAL. Chỉ phủ khi đủ ánh xạ khung và vùng mặt, nếu thiếu thì xem ảnh riêng. Che âm ghi chênh lệch theo cửa sổ 200 ms khi có mốc và dữ liệu. Không nội suy từ logit thành P1.
4. Bản JSON xuất dùng danh sách cho phép gồm cờ mô phỏng, thời lượng, P1, phiên bản đã kiểm định và mã hành động khi có. Loại tệp, ảnh, transcript, lời tự khai, tên tệp, mã chủ và mọi văn bản tự do. Xem trước chính dữ liệu sẽ tải. Không lưu tệp, nháp hay phản hồi vào log, URL hoặc bộ nhớ bền của trình duyệt.
