# Tích hợp các nhánh vào develop

Người dùng yêu cầu đẩy toàn bộ nhánh và hợp nhất vào develop. Có 22 nhánh local ban đầu, đều tại commit 165d326. Remote origin trỏ tới repository GitHub LeGiaHung29805/VetraDeepfake. main giữ nguyên.

## Nội dung đã lưu

415 tệp thay đổi so với main được lưu trong commit cf56e78 trên develop, từ 429 mục trạng thái của thư mục làm việc chung. Git nhận diện 13 tệp đổi tên cùng các thay đổi khác. Đây là commit tổng hợp của mã backend, frontend, specs và mã nghiên cứu hiện có. Các nhánh tính năng chưa có commit riêng để phục dựng lịch sử theo từng mốc.

Toàn bộ nhánh cũ đã được push, kiểm bằng merge-base xác nhận đều là tổ tiên của develop. Lệnh merge trả Already up to date. Không cần tạo merge commit giả. Sau khi thêm develop, remote có 23 nhánh. Không force-push hoặc xóa nhánh.

Worktree develop nằm tại C:/Users/Acer/.codex/worktrees/develop-integration/VetraDeepfake và đã được gắn vào chat. Thư mục E:/NCKH 2026-2027/VetraDeepfake giữ nguyên nhánh và thay đổi chưa commit. So sánh cây dữ liệu cho thấy nội dung thư mục gốc trùng bản snapshot, index gốc không đổi.

Kiểm nội dung nguồn không phát hiện mẫu khóa truy cập thực. Các trường hợp khớp là biến tạo bí mật lúc chạy hoặc cấu hình thử. Dữ liệu riêng, khóa, môi trường cục bộ, cache, trọng số và run trong artifacts/ vẫn bị Git bỏ qua.

## Sửa kiểm tra đóng gói

CI đầu tiên dừng vì bốn script đã phát triển khác bản ENG03 trong manifest nguồn. Commit f73aaad giữ bản gốc của evaluate.py, fusion.py, pipeline.py và train.py tại docs/baseline/eng03-v4.4/. Đối chiếu byte với commit 165d326 và giữ nguyên toàn bộ SHA-256. Cập nhật đường dẫn manifest, lệnh assemble vẫn xuất đúng training/ trong bộ gốc. Mã nghiên cứu hiện hành không bị thay đổi.

## Kiểm chứng

- Build TypeScript và Vite, kiểm thử frontend ở 360/768/1440 px và Ruff đã qua.
- scripts/reference.py --assemble xác nhận đủ 42 tệp gốc. Git blob của tất cả tệp cũng khớp SHA-256.
- Bộ kiểm thử CPU nghiên cứu đã chạy 30 ca với 29 đạt, một ca cần nguồn Xception ghim đã đạt khi chạy riêng với nguồn có sẵn trong artifacts/arch-source của thư mục gốc. Tổng cộng cả 30 ca đều được kiểm thành công.
- Backend và hợp đồng qua 88/88 trong 401,81 giây với VETRA_BROWSER_TEST=1, gồm Chromium HTTPS cho chủ hồ sơ và vận hành.
- GitHub Actions đã qua ở commit f73aaad sau sửa checksum. Báo cáo và bàn giao được đẩy tiếp trong commit tài liệu.
- PostgreSQL Vetra đã được khởi động lại bằng local_db.py start sau khi lượt kiểm đầu không kết nối được cụm đang tắt.

## Các nhánh ban đầu

| Nhánh | Commit lúc tiếp nhận |
|---|---|
| `001-agent-orchestration` | `165d326` |
| `001-analysis-api` | `165d326` |
| `001-frontend-experience` | `165d326` |
| `002-data-protocol` | `165d326` |
| `002-otp-exception` | `165d326` |
| `002-verification-policy` | `165d326` |
| `003-early-stopping` | `165d326` |
| `003-m1-architecture` | `165d326` |
| `003-m1-experiments` | `165d326` |
| `003-m1-frequency` | `165d326` |
| `003-media-branches` | `165d326` |
| `003-sea-spoof-vi` | `165d326` |
| `003-single-channel-training` | `165d326` |
| `004-fusion-evaluation` | `165d326` |
| `004-mozaic` | `165d326` |
| `004-radar-vi` | `165d326` |
| `005-media-evidence` | `165d326` |
| `006-case-investigation` | `165d326` |
| `009-backend-foundation` | `165d326` |
| `010-frontend-experience` | `165d326` |
| `010-inference-integration` | `165d326` |
| `main` | `165d326` |
