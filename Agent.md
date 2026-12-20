# VetraDeepfake · bắt đầu mỗi phiên

1. Đọc [bàn giao](docs/next_turn/README.md) và [kinh nghiệm](docs/rut_kinh_nghiem/README.md) trước khi sửa hoặc chạy lệnh train. Kiểm tra trạng thái thật bằng `git status -sb`, đối chiếu artifact và task còn mở. Giữ nguyên thay đổi của người dùng.
2. Đọc [hiến chương](.specify/memory/constitution.md), [quy trình Git](CONTRIBUTING.md), [danh mục specs](specs/README.md) và spec.md, plan.md, tasks.md của mốc liên quan. Với dữ liệu, train hoặc đánh giá, dùng [$vetra-training](.agents/skills/vetra-training/SKILL.md). Không dùng p031-ml-training cho dự án này, kể cả khi skill đó xuất hiện trong danh sách chung.
3. Với mỗi yêu cầu có thay đổi, dùng [$vetra-feature-branch](.agents/skills/vetra-feature-branch/SKILL.md) để tạo nhánh trước khi sửa theo [quy ước đặt tên](#quy-ước-đặt-tên-nhánh). Khi tiếp tục cùng yêu cầu, dùng nhánh đã tạo. Với công việc chỉ đọc hoặc chạy kiểm thử hiện có, theo nhánh trong bảng bàn giao. Trước khi chuyển nhánh, kiểm tra `git status -sb`, `git branch --list` và các phụ thuộc. Giữ nguyên thay đổi đang có. Khi hoàn thành, bàn giao theo mục 5.
4. Khi kết thúc, cập nhật trạng thái, bằng chứng và việc tiếp theo trong docs/next_turn. Ghi lỗi, cách kiểm chứng và biện pháp đã thử vào docs/rut_kinh_nghiem. Chỉ đánh dấu task có bằng chứng. Không đưa dữ liệu riêng, token, cache hoặc trọng số vào Git.
5. Chủ dự án ủy quyền thường trực cho việc commit đúng phạm vi và push nhánh công việc lên origin sau mỗi lượt đã kiểm tra. Xác minh mã commit trên remote rồi chuyển worktree Codex sang detached HEAD tại commit bàn giao để nhả nhánh cho người dùng checkout. Giữ tên và con trỏ nhánh local, remote để review. Không tự chuyển nhánh hoặc bỏ thay đổi trong cây làm việc của người dùng. Nếu push lỗi, bảo toàn commit cục bộ, báo nguyên nhân và nhả nhánh. Chỉ merge vào develop khi người dùng yêu cầu. Merge vào main vẫn cần người dùng review và đồng ý rõ ràng.

## Quy ước đặt tên nhánh

| Tiền tố | Mục đích |
| --- | --- |
| `feature/` | Phát triển chức năng mới |
| `fix/` | Sửa lỗi |
| `hotfix/` | Sửa lỗi khẩn cấp trên `main` |
| `refactor/` | Tái cấu trúc code |
| `experiment/` | Thử nghiệm mô hình, tính năng hoặc thuật toán |
| `docs/` | Cập nhật tài liệu |
| `test/` | Bổ sung kiểm thử |
| `chore/` | Cập nhật cấu hình, dependency hoặc môi trường |
| `release/` | Chuẩn bị phát hành |

Dùng dạng `<loại>/<tên-ngắn>`. Viết chữ thường, có thể kèm mã spec hoặc phiên bản, ví dụ `feature/001-vee-integration`, `experiment/m1-loss-ablation` và `release/v1.2.0`. Chọn loại theo mục đích chính của yêu cầu. Dùng `hotfix/` từ `main` cho lỗi khẩn cấp và làm theo quy trình review ở mục 5 khi hợp nhất. Giữ tên nhánh hiện hữu và tên người dùng chỉ định. Dùng các tiền tố trong bảng cho nhánh mới, không thêm `codex/`.
