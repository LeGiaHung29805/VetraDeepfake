---
name: vetra-feature-branch
description: Tạo nhánh Git riêng trước khi triển khai, mở rộng hoặc bổ sung tính năng trong VetraDeepfake, kể cả khi mốc đã có nhánh. Không áp dụng cho chỉ đọc, hỏi đáp, review, chạy kiểm thử đơn thuần hoặc theo dõi công việc.
---

# Nhánh tính năng Vetra

1. Đọc Agent.md và tài liệu theo thứ tự dự án. Kiểm tra git status -sb, git branch -v và phụ thuộc. Chọn mã spec chính và tên chức năng ngắn bằng chữ thường, ví dụ 001-analysis-api. Một yêu cầu tích hợp nhiều mốc dùng chung một nhánh.
2. Từ gốc repo chạy `python .agents/skills/vetra-feature-branch/scripts/start.py 001-analysis-api` với tên đã chọn. Mặc định tạo từ main. Nếu cần commit của bước trước chưa gộp, dùng `--base tên-nhánh` với nhánh nguồn đã kiểm tra. Tên trùng tự tăng hậu tố -02, -03. Không thêm codex/. Nếu người dùng chỉ định nhánh cụ thể thì làm theo chỉ định.
3. Chỉ tạo một lần cho mỗi yêu cầu phát triển mới. Khi tiếp tục cùng yêu cầu sau lỗi, gián đoạn hoặc phản hồi review, xác minh nhánh đang làm. Nếu Git từ chối chuyển, giữ thay đổi và kiểm tra xung đột. Không tự stash, reset, commit hoặc ghi đè. Thay đổi chưa commit vẫn thuộc thư mục làm việc chung.
4. Kiểm tra lại nhánh trước khi ghi và khi bàn giao. Nếu có phiên khác đổi nhánh, tránh đưa thay đổi chéo vào commit. Ghi tên nhánh và kết quả trong docs/next_turn.
5. Khi làm xong, giữ nguyên nhánh tính năng, gửi người dùng tên nhánh, thay đổi cần review, kết quả kiểm thử và giới hạn còn lại. Chờ người dùng review và đồng ý rõ ràng cho phép merge phiên bản đó vào `main`. Chỉ sau khi có sự đồng ý này mới được merge. Không tự merge, bật auto-merge hay cập nhật trực tiếp `main`. Việc kiểm thử thành công, im lặng hay yêu cầu tiếp tục triển khai không phải là phê duyệt. Nếu sửa thêm sau review, bàn giao lại để người dùng review và đồng ý với thay đổi mới trước khi merge.
