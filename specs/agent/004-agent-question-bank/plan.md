# 004 · Kế hoạch kiểm chứng

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M004](../metrics.md#m004) · [Đọc 18 câu nền](catalog44.md)

1. Duyệt từng câu và điều kiện trong catalog. Chốt đầu vào questions, answer và quyền truy cập với người phụ trách.
2. Thử mọi lựa chọn, bàn phím, đọc màn hình, bỏ qua, sửa và đóng câu cũ. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Đo câu bị hỏi thừa và cơ hội bị mất trên cùng đầu vào QB-B và QB-C. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

## Trước khi mở thử nghiệm

Chọn mã sai câu, chọn nhiều trái phép, tự mở sau PAUSE và thử lặp câu bằng diễn đạt khác. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M004](../metrics.md#m004), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.


## Thử QB-C.2

Đóng băng tập kiểm và giữ QB-C.1 làm đối chứng. Đánh giá độc lập tín hiệu có sẵn, bước chọn câu, ghi đáp án và giải thích. Chạy [49 đường đi](../007-agent-evaluation/samples/question_paths.json) trước, sau đó thử đọc hiểu với người xem tiếng Việt. Chỉ cân nhắc mở từng câu sau khi duyệt câu chữ, nguồn, điều kiện và số liệu thực nghiệm.

**Đối chiếu ENG03 v4.4.** Dùng questions44 thay trọn ba dòng của bộ thử, tách cách đọc theo phiên bản. Kiểm im lặng khi đã đủ căn cứ, cả khi có HINT. Không gọi LLM khi hỏi.
