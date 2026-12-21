---
name: vetra-feature-branch
description: Tạo nhánh riêng theo nhóm trước khi thay đổi VetraDeepfake, kiểm tra và bàn giao đúng chính sách tích hợp.
---

# Nhánh công việc Vetra

1. Đọc Agent.md và tài liệu theo thứ tự dự án. Kiểm tra trạng thái Git, worktree, nhánh từ xa và các commit phụ thuộc trước khi sửa. Báo nhánh nguồn, đích và phần công việc.
2. Dùng tên `<type>/<scope>-<description>` đã mô tả trong CONTRIBUTING.md. Ví dụ `python .agents/skills/vetra-feature-branch/scripts/start.py feature/agent-001-vee-session-api --base develop`. Script chọn develop khi có, nếu repo chỉ có main thì dùng main. Khi mốc phụ thuộc nhánh chưa vào develop, chỉ rõ nhánh gốc bằng `--base`. Tên trùng tự thêm hậu tố -02, -03.
3. Chỉ tạo một lần cho mỗi công việc. Khi tiếp tục, xác minh nhánh hiện tại và giữ thay đổi của người dùng. Dùng worktree riêng nếu cây làm việc bận. Với việc đổi tên, kiểm tra nhánh đang checkout, đầu commit và các liên kết GitHub trước khi chuyển.
4. Kiểm đúng phần thay đổi, ghi kết quả vào bàn giao, rồi commit và push nhánh theo Agent.md. Xác minh SHA trên origin, chuyển worktree Codex sang detached HEAD để nhả nhánh.
5. Xét merge develop theo CONTRIBUTING.md. Chờ duyệt đối với specs mới hoặc đổi phạm vi. Training cần đạt chỉ tiêu của dự án và có bằng chứng đúng split. Các phần còn lại được tích hợp khi vượt kiểm tra cần thiết. Kiểm lại bản tích hợp. Chỉ merge vào main từ develop sau khi có xác nhận riêng.
