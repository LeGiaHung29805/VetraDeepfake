# Phân tích vùng mặt và quản trị · 17/12/2026

## Tổng quan và đối chiếu theo thời gian · 17/12/2026

#admin mở Tổng quan. Số liệu được tính từ hồ sơ trong bộ nhớ, mỗi hồ sơ đã chốt tính một lần theo quyết định cuối. Chọn Giữ vai trò để thử chặn truy cập khi chuyển mục. Tắt tùy chọn này để tự đổi vai theo mục. Quyền thực cần backend/003. Phiên và AgentOps lọc theo mã phiên, ca, thẻ. Mô hình hiển thị lịch sử loss và AP xác thực của báo cáo mẫu hoặc JSON nhập, chưa kết nối job.

Trong Phân tích video, chọn một trong 8 vùng ở khung đỉnh rồi xem Đối chiếu theo thời gian. Danh sách phóng to có thêm hai chân mày, răng và hai viền mặt. Các vị trí bổ sung chỉ là điểm quan sát. Dạng sóng lấy đỉnh biên độ trong 160 khoảng, mỗi khoảng 500 mẫu mono ở 16 kHz. Thanh tua liên kết ảnh với các mốc tiếng và che âm gần nhất. Mỗi kênh giữ thời điểm đo riêng.

Tái tạo bằng frontend/scripts/probe.py với OpenCV 4, NumPy và FFmpeg. Trích 10 ảnh, ước lượng dịch chuyển từ khung đỉnh bằng trung vị luồng quang học Farnebäck trên lân cận 15 × 15. Ở độ phân giải 256, sau làm tròn không có dịch chuyển tại các tâm đã chọn trong clip này. Không kiểm chứng khả năng theo dõi trên video chuyển động, không tạo thêm Grad-CAM.

Đối chiếu [Workbench](../../../docs/prototypes/ENG03_Workbench_v4.4.html). Chạy npm run dev trong frontend. Mở #phan-tich cho người dùng và #admin cho quản trị trong cùng tab. Tải lại sẽ xóa trạng thái thử nghiệm.

## Đọc bằng chứng

Chọn một trong tám vùng trên ảnh hoặc trong danh sách. Trái và phải tính theo phía người xem. Kéo vạch để so ảnh gốc với lưới, Grad-CAM hoặc cường độ. Người dùng xem giải thích bằng lời. Quản trị xem thêm giá trị trung bình 0–255 trong mỗi elip từ intensity.png.

Ảnh ở giây 2 của probe.mp4 cố định khi tua video. Các mốc hình, cửa sổ tiếng và đoạn che âm cho phép tìm đến thời điểm tương ứng. Chỉ khung đỉnh có bản đồ. Lớp đích REAL cho biết mô hình dựa vào vùng nào để nghiêng về ảnh gốc. Không suy ra xác suất giả mạo từng bộ phận. Lưới và ranh giới được đặt tay riêng cho mẫu. Video riêng chỉ xem trước. Báo cáo kỹ thuật kiểm SHA-256 trước khi ghép video.

## Quy trình thử trong Admin

| Mục | Thao tác |
| --- | --- |
| Nguồn thu thập | Đăng ký nguồn, quét S03 hai lần để thử phát hiện trùng. S04 bị chặn. |
| Kho tri thức | Mở K05, sửa nội dung, chạy ví dụ đúng và phản ví dụ, đối chiếu nguồn rồi duyệt hoặc từ chối. |
| Phát hành | Mở ca 14 trước khi phát hành. Xuất bản K05 rồi mở ca mới và đối chiếu phiên bản. Thử thu hồi và quay lui. |
| Phản hồi | Kiểm tra phản hồi từ hồ sơ trong cùng tab. |
| Phiên và AgentOps | Đối chiếu diễn biến phiên và thử trường hợp hết thời gian diễn giải. |
| Mô hình | Xem kết quả đối chứng, đọc JSON, thử thiếu kênh và đổi gói mô phỏng. |
| Nhật ký | Đối chiếu các thay đổi sau thao tác. |

Phiên ghim bản phát hành và gói mô hình khi mở. Thu hồi có hiệu lực cả trên phiên cũ và vẫn có hiệu lực sau quay lui. Thử K02 với ca 10 và K05 với ca 14. Chuyển vai trò chỉ minh họa điều hướng. Quét nguồn, duyệt, phát hành, diễn giải và đổi gói đều trong bộ nhớ. Chưa có xác thực máy chủ, lưu trữ liên phiên, suy luận video mới hoặc triển khai mô hình.

[Xem kiểm thử](../../../frontend/tests/frontend.mjs) · [Kết quả](../../../reports/acceptance.md)
