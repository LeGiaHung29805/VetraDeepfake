# Hồ sơ thiết kế ENG03 v4.4

| Mục tiêu | Tài liệu theo thứ tự đọc |
|---|---|
| Chốt phạm vi và mốc nghiên cứu | [01 PRD](design/ENG03_01_PRD_v4.4.docx) → [02 PID](design/ENG03_02_PID_v4.4.docx) |
| Thiết kế dịch vụ | [03 Protocol](design/ENG03_03_Core_Features_and_Protocol_v4.4.docx) → [04 Kiến trúc](prototypes/ENG03_04_Architecture_v4.4.html) → [Explorer](prototypes/ENG03_04_Architecture_Explorer_v4.4.html) → [OpenAPI](../contracts/ENG03_OpenAPI_v4.4.json) |
| Dựng trải nghiệm người dùng | [05 Workflow](prototypes/ENG03_05_UI_Workflow_v4.4.html) → [07 XAI](design/ENG03_07_XAI_and_Evidence_v4.4.docx) → [08 Điều phối](design/ENG03_08_Agent_and_Orchestrator_v4.4.docx) |
| Huấn luyện và đo sai số | [06 Data and ML](design/ENG03_06_Data_and_ML_Experiment_v4.4.docx) → [sổ tay thực nghiệm](../training/README.md) → [notebook Kaggle](../training/ENG03_Kaggle_v4.4.ipynb) |
| Phát hành và kiểm thử | [09 MLOps](design/ENG03_09_MLOps_and_Monitoring_v4.4.docx) → [10 AgentOps](design/ENG03_10_AgentOps_and_Evaluation_v4.4.docx) → [11 Nghiệm thu](design/ENG03_11_Testing_and_Acceptance_v4.4.docx) → [12 Tri thức](design/ENG03_12_Knowledge_Update_v4.4.docx) |

[Manifest nguồn](source-manifest.json) ánh xạ từng tệp ZIP sang vị trí mới và lưu SHA-256. Khi mở liên kết nội bộ của tài liệu gốc hoặc chạy lệnh ví dụ, dùng bản dựng qua `python scripts/reference.py --assemble` theo [README dự án](../README.md).

## Áp dụng FIN-19/P-031

VetraDeepfake dùng cách tách frontend React/Vite, tài liệu, test và script của FIN-19. ENG03 ghim kết quả kỹ thuật trước hội thoại, cho phép sửa dữ kiện theo revision và phát hành tri thức riêng. Phạm vi nghiệp vụ là xác minh video. Xem [bảng đối chiếu ENG02/FIN-19](design/DOI_CHIEU_ENG02_FIN19.md).

## Đường đi của một hồ sơ

Trong bản đang chạy, pipeline Python xuất clip.json và giao diện đọc tệp cục bộ. Theo thiết kế đích, API nhận video → worker kiểm tra chất lượng từng kênh → mô hình trả bằng chứng và P1 nếu có hiệu chuẩn → policy dùng sự kiện đã xác nhận để đưa hướng dẫn. Mỗi assessment ghim phiên bản mô hình, hiệu chuẩn và tri thức để tái hiện lịch sử. Nội dung mới từ quản trị qua kiểm thử và duyệt trước khi dùng cho lần kiểm tra kế tiếp.

Bốn script nghiên cứu gốc được giữ tại [baseline ENG03 v4.4](baseline/eng03-v4.4/README.md) với SHA-256 ban đầu. Mã hiện hành ở training/ tiếp tục dùng cho phát triển. Lệnh reference --assemble dựng lại đường dẫn gốc bên trong artifacts/eng03-v4.4.
