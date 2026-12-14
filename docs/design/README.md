# Vệt · ENG03 v4.4 · Người dùng và quản trị

**Nghiên cứu và phát triển hệ thống phát hiện Deepfake đa mô thức có khả năng giải thích nhằm hỗ trợ cảnh báo nguy cơ giả mạo trên mạng xã hội**

Giải nén cùng một thư mục, mở [Workbench](ENG03_Workbench_v4.4.html) bằng Edge hoặc Chrome. Không cần server, khóa API hay kết nối mạng để chạy demo. Các liên kết đọc thêm có thể mở trang ngoài. Chỉ dùng dữ liệu thử. Tải lại trang sẽ xóa trạng thái trong tab. JSON đã tải về vẫn còn trên thiết bị.

## Bắt đầu với bản 4.4

1. **Xem kết quả chạy thật trên clip dựng.** Chọn Kết quả video → Mở clip.json → [example/clip.json](example/clip.json) → Ghép video gốc → [example/probe.mp4](example/probe.mp4). Xem khung đỉnh, lớp đích của Grad-CAM và thay đổi điểm giọng khi che 200 ms. Video 5 giây từ ảnh minh họa và giọng máy có 10 khung, 2 cửa sổ tiếng và 29 phép che. Hai mạng thực sự chạy trên CPU. P1 để trống do chưa có Fusion được học trên nhãn thực.
2. **Xem huấn luyện.** Quản trị → Mô hình → Tự huấn luyện. Mở lần lượt các file có đuôi _train_report.json trong example. Mục Kết quả chạy nhận [báo cáo Fusion minh họa](training/demo/fusion_report.json). Xem riêng [so sánh 6 phương án](example/paired_test.json). Tất cả chỉ số học ở đây dùng dữ liệu tổng hợp. Không đưa vào bảng kết quả nghiên cứu.
3. **Tự chạy video.** Xem [sổ tay thực nghiệm](training/README.md) hoặc [notebook Kaggle](training/ENG03_Kaggle_v4.4.ipynb). Từ training, sau khi chuẩn bị môi trường và thư mục models bằng assets.py, có thể chạy `.\Analyze.ps1 -Clip 'D:\data\clip.mp4'`. Đưa tệp kết quả vào Workbench. PowerShell chỉ gọi mã Python. Có thể chạy thẳng pipeline.py.
4. **Bảo vệ phần tự làm.** Đọc tài liệu 06 trang 14–22. Lập nhóm theo người và nguồn, tự train CNN hình, CNN tiếng, mô hình kiểm tra lệch dữ liệu và hai lớp hợp nhất. Đối chiếu với Xception, AASIST-L đóng băng. Hiệu chuẩn và đo sai số theo trường hợp chỉ hình, chỉ giọng hoặc cả hai bị sửa. Tách nhận diện yêu cầu đáng ngờ khỏi chấm điểm giả mạo.

## Phạm vi bản giao

- 10 tài liệu Word, 89 trang. Hồ sơ kiến trúc, OpenAPI, Agent, 18 HAX và vận hành có cả yêu cầu phát triển tiếp. Python và HTML trao đổi qua tệp cục bộ. Chưa có backend HTTP, tài khoản thật, nhận dạng lời, OCR hay tự động thu thập nguồn.
- Đã chạy thử cục bộ đường tiền xử lý, nạp mô hình, XAI, chế độ thiếu tiếng, train, fit, đọc lại checkpoint và notebook ở cấu hình mặc định. Kiểm thử đường học dùng 16 biến thể **cùng nguồn**, gán nhãn và nhóm giả lập để thử mã. Mẫu riêng 240 dòng dùng thử công thức Fusion. Không phát hành trọng số tự học từ các mẫu này.
- Tập dữ liệu nghiên cứu, quyền khai thác và đánh giá độc lập còn cần được chuẩn bị. Chưa đo VRAM 4 GB hay chạy trên hạ tầng Kaggle. Các KPI là mục tiêu. Trọng số bên thứ ba nằm ngoài ZIP, mã tải có kiểm tra SHA-256 trong [assets.py](training/assets.py).
- Trình duyệt chỉ đọc tệp do bạn chọn. Clip kết quả lưu ảnh vùng mặt trong JSON nếu bật Grad-CAM. Giữ tệp, báo cáo và cache nội bộ. Dùng dữ liệu có quyền. Đọc [đối chiếu ENG02 và FIN-19](DOI_CHIEU_ENG02_FIN19.md) để xem các luồng liên quan.

## Đọc theo mục tiêu

| Cần làm | Tài liệu |
|---|---|
| Chốt đề cương và phạm vi | [01 PRD](ENG03_01_PRD_v4.4.docx) và [02 PID](ENG03_02_PID_v4.4.docx) |
| Xây backend | [03 Protocol](ENG03_03_Core_Features_and_Protocol_v4.4.docx), [04 Kiến trúc](ENG03_04_Architecture_v4.4.html), [Explorer](ENG03_04_Architecture_Explorer_v4.4.html) và [OpenAPI](ENG03_OpenAPI_v4.4.json) |
| Thiết kế trải nghiệm | [05 UI Workflow và bảng 18 HAX](ENG03_05_UI_Workflow_v4.4.html) |
| Làm nghiên cứu cốt lõi | [06 Dữ liệu và ML](ENG03_06_Data_and_ML_Experiment_v4.4.docx), [07 XAI](ENG03_07_XAI_and_Evidence_v4.4.docx) |
| Điều phối và vận hành | [08 Agent](ENG03_08_Agent_and_Orchestrator_v4.4.docx), [09 MLOps](ENG03_09_MLOps_and_Monitoring_v4.4.docx), [10 AgentOps](ENG03_10_AgentOps_and_Evaluation_v4.4.docx) |
| Nghiệm thu và cập nhật | [11 Kiểm thử](ENG03_11_Testing_and_Acceptance_v4.4.docx), [12 Quản trị tri thức](ENG03_12_Knowledge_Update_v4.4.docx) |

## Trình diễn trong ba phút

1. Mở **Tình huống**, chọn **14 · Hỗ trợ lấy lại tài khoản**. Đọc câu “Bạn đặt phí giữ lượt để tôi xử lý nhé.” Ghi lại điểm kỹ thuật mẫu 0,62 và bản R1. Cụm này chưa được ánh xạ sang yêu cầu trả phí trước.
2. Chọn **Quản trị → Kho tri thức → Phí khôi phục tài khoản**. Mở **Kiểm thử và duyệt**, đọc cả câu khẳng định và câu phủ định, đánh dấu xác nhận và duyệt thẻ K05. Chọn **Xuất bản**, đọc rồi xác nhận. Nếu bắt đầu ở R1, bản mới là R2.
3. Chọn **Về người dùng**. Hồ sơ cũ vẫn giữ R1. Nhấn **Kiểm tra mới** để mở cùng nội dung với R2. Kiểm tra căn cứ K05. Dấu hiệu khôi phục tài khoản đi cùng phí trả trước làm xuất hiện hướng dẫn kiểm tra kênh hỗ trợ chính thức. Điểm kỹ thuật vẫn là 0,62.
4. Vào **Lịch sử** để so hai lần kiểm tra. Ở quản trị, thử thu hồi K05 và đổi bản tại **Phát hành**. Thẻ bị rút phải bị chặn kể cả khi bản cũ có chứa nó. Tải lại trang khi muốn khởi động lại hoàn toàn.

## Ba luồng nên thử thêm

- **Chat có thể sửa**. Mở ca 01, nhập “Họ giục chuyển ngay” và xác nhận. Kiểm tra khuyến nghị tạm dừng, sau đó gỡ dữ kiện thúc ép và xem thẻ Thay đổi. Điểm 0,79 giữ nguyên. Dùng ca 02 và 03 để so phim AI công bố nguồn với clip thật xin mã.
- **Duyệt nguồn**. Quét thử S03 hai lần trong Nguồn thu thập. Lượt lặp được đếm riêng. Xét riêng tư K03, kiểm thử, duyệt rồi xuất bản. Mở lần kiểm tra mới cho ca 01, xác nhận thúc ép và xem hướng dẫn. Kho đã có câu trả lời nên không cần lượt diễn giải. Thử đối chiếu với S04 thiếu quyền.
- **Lỗi và ngân sách**. Tải lại, bật diễn giải trong Tùy chọn, chọn Hết thời gian chờ trong Phiên và AgentOps. Trong ca 01 trả lời Có rồi xem hướng dẫn. Kiểm tra nhật ký phiên, sửa dữ kiện và chốt lại. Lượt đã dành cho lần thử đầu vẫn được tính.

