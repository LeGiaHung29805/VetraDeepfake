# Kế hoạch · Bằng chứng hình, tiếng và lời thoại

## Summary

Chủ hồ sơ nghe lại đúng đoạn hoặc biết lý do thiếu kênh. Chuyên viên được phép đọc đúng phần được giao.

## Technical Context

[Hợp đồng dịch vụ](../contracts-v2.md) · Điểm triển khai dự kiến tại backend/app/evidence/media.py. Dịch vụ Python, PostgreSQL, kiểm quyền ở từng tài nguyên và kiểm thử hợp đồng độc lập với worker ML.

## Constitution Check

Giữ quyền nguồn, tách điểm kỹ thuật khỏi hướng dẫn, gắn phiên bản. Không ghi tệp hay transcript vào nhật ký. Mẫu không được dùng để báo cáo chất lượng mô hình.

## Project Structure

1. Dựa trên kết quả của 001, quyền của 004 và hợp đồng frontend/002–003. Đối chiếu ca dựng trước khi bật tệp thật.
2. Giữ liên kết digest giữa video, timeline, Grad-CAM, dạng sóng, transcript và phân đoạn. Kiểm quyền trên metadata. Khi bật đọc từ xa, kiểm lại trên mỗi yêu cầu byte. Từ chối khi không cùng nguồn hoặc ngoài thời lượng.
3. Kiểm phần tại máy ở backend/tests/test_media_evidence.py. Bản đồ khung đỉnh chỉ hiện tại 2000 ms của probe. Ca không tiếng trả trạng thái thiếu. Tua tới 6000 ms trên clip 5000 ms bị từ chối. Mất quyền không để lộ ảnh thu nhỏ.
4. Thử thêm đổi chủ và thu hồi giữa hai yêu cầu. Ghi kết quả thật riêng với dữ liệu mẫu.

[Đặc tả](spec.md) · [Công việc](tasks.md)

## Tích hợp US2 với nền lưu trữ

- Manifest có R, thời lượng, trạng thái kênh, nguyên nhân thiếu và evidence_id. Kiểm digest nguồn và dẫn xuất độc lập. Cùng R mới được nối. Ảnh Grad-CAM phải có frame_ms, vùng cắt, target_class, phiên bản mô hình và giới hạn phương pháp.
- Biên đoạn thời gian là [start_ms,end_ms). Range byte dùng đầu cuối bao gồm, độ dài end − start + 1. Kiểm truy cập trước Range. Với 416 chỉ trả kích thước cho người có quyền. Hủy đọc dài khi quyền hết hiệu lực.
- Dữ liệu lời trích thuộc media. Dạng sóng có sample_rate và kích thước bin. Transcript không tự chứng minh người nào phát ngôn. Nếu tài sản dọn rồi, giữ mã và lý do thiếu. Không dùng dữ liệu fixture bù chỗ trống.

Áp dụng [mô hình chung](../009-backend-foundation/data-model.md), [giới hạn quyền](../009-backend-foundation/lifecycle.md) và [hợp đồng HTTP](../009-backend-foundation/contracts/http.md). Nghiệm thu độc lập tại `backend/tests/test_evidence_boundaries.py` với EV01–04, A06, DB09. Ghi riêng phần chưa thể chạy.

## US3 · Nguồn thời gian và trách nhiệm

1. 005 sở hữu chuẩn hóa Evidence phía server, kể cả công việc backend được dẫn từ [frontend/002 T001](../../frontend/002-evidence-ui/tasks.md). 010 cung cấp kết quả đo và phiên bản. 002 chỉ tham chiếu đoạn. Frontend/002–003 kiểm digest, đổi ms sang giây và điều khiển trình phát. Không xây hai bộ ánh xạ.
2. Dùng một manifest mẫu có phiên bản cho cả hai phía, ánh xạ digest đã kiểm đến nguồn, khoảng của SC-05, trạng thái kênh và cờ minh họa. Mốc 0–1 giây hiện tại cần thay trong phiên bản mới. Không viết lại snapshot cũ. Hồ sơ thiếu đoạn khớp hiển thị NO_SEGMENT và tắt tua. Mốc Grad-CAM 2000 ms chỉ dành cho probe đúng hash, độc lập với các đoạn lời mẫu.
3. Vòng đầu chủ ghép tệp tại máy khi digest khớp, không tải lại để kéo dài hạn. Khi hết hạn tệp máy chủ, chỉ giữ tóm tắt và mốc được chính sách cho phép. Đường thật lấy mốc theo PTS và thời lượng thực, kể cả khi dùng cùng kịch bản. Kiểm giới hạn trước ghép. Không suy kết luận từ sóng âm hay mức chú ý.
4. Chỉ mở HTTP Range và màn hình chuyên viên khi có [quyết định lưu media](../009-backend-foundation/lifecycle.md). Có thể dựng phân công ở tầng 009 để kiểm EV02 mà không chờ hoàn tất toàn bộ 007.
