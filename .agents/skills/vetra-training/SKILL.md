---
name: vetra-training
description: Dùng riêng trong VetraDeepfake để chuẩn bị LAV-DF, tiếp tục train ENG03 trên Kaggle hoặc local, kiểm tra M0–M4, SEA-Spoof VI và đánh giá MOZAIC, RADAR theo specs training/001–004.
---

# Tiếp tục thực nghiệm VetraDeepfake

Trước khi chạy extract hoặc train, đọc docs/next_turn/cache-kaggle.md, kiểm trạng thái từng output và đối chiếu manifest. Ưu tiên dùng lại các phần hợp lệ, ghi kết quả mỗi run vào docs/rut_kinh_nghiem.

- Từ gốc repo đọc Agent.md, docs/next_turn/README.md và docs/rut_kinh_nghiem/README.md. Xác định nhánh, task, phiên bản dữ liệu và bằng chứng gần nhất. Đối chiếu specs/research-runbook.md với CLI trong training/ trước khi chạy.
- Với training/001, đọc data/DATASETS.md và data/LAV-DF-KAGGLE-AUDIT.md. Phân biệt split công bố với chia mới. Kiểm tra quyền, đường dẫn, hai nhãn, trùng người/nguồn và hash. Nếu thiếu ánh xạ, ghi giới hạn và tách kết quả thử nghiệm.
- Với training/002 và training/003, kiểm tra tài nguyên và thử probe. Xác minh manifest, FPS, pipeline_id và coverage trước khi tái dùng cache. Tách checkpoint tự học khỏi điểm đóng băng. Khi thiếu bộ đọc audio rời, nêu phần cần triển khai trước khi đưa lệnh.
- Với training/004, xác nhận test chính thức chưa dùng để chọn cấu hình. Kiểm tra nguồn scores.csv, calibration và nhóm test. Báo riêng demo, nội bộ và đánh giá ngoài.
- Bàn giao mã task, lệnh đã chạy, đầu ra kiểm được, thiếu sót và bước tiếp theo. Không suy ra train thành công từ notebook hoặc báo cáo demo.
