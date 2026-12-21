# Làm việc cùng nhóm

Sau mỗi lượt đã kiểm tra, commit đúng phần công việc và push nhánh lên origin theo ủy quyền thường trực trong Agent.md. Xác minh commit trên remote, rồi chuyển worktree Codex sang detached HEAD tại commit bàn giao để nhả nhánh. Giữ nguyên cây làm việc đang có thay đổi của người dùng. Nếu push lỗi, giữ commit cục bộ, báo nguyên nhân và nhả nhánh. Xét merge theo loại công việc và nhánh đích bên dưới.

1. Mở [danh sách mốc](specs/README.md), kiểm tra đầu ra bước trước và chọn task đầu tiên còn mở. Trong PR ghi đường dẫn và mã task, ví dụ `training/001-data-protocol/T001`.
2. Chọn nhánh theo [bảng bàn giao](docs/next_turn/README.md). Giữ tên nhánh hiện hữu khi số thứ tự thư mục thay đổi. Đọc [hiến chương](.specify/memory/constitution.md), spec, plan, tasks và tài liệu thiết kế được dẫn trong spec.
3. Để chọn một mốc đã có, chạy hai dòng sau từ gốc repo bằng PowerShell 7. Script lưu con trỏ feature riêng trên máy để Codex tiếp tục đúng mốc.

```powershell
$env:SPECIFY_FEATURE_DIRECTORY = 'specs/training/001-data-protocol'
./.specify/scripts/powershell/check-prerequisites.ps1 -RequireSpec -RequireTasks -Json
```

4. Mở Codex ở gốc repo. Với spec đã chọn, dùng `$speckit-analyze` để rà hoặc `$speckit-implement` kèm mã task. Với tính năng mới, đặt SPECIFY_FEATURE_DIRECTORY theo mẫu `specs/<mảng>/<NNN>-<tên>` với số kế tiếp trong mảng, rồi dùng lần lượt `$speckit-specify`, `$speckit-plan`, `$speckit-tasks`, đọc kết quả từng bước trước khi tiếp tục. Phiên bản CLI đã dùng là 1.5.0. [Hướng dẫn GitHub Spec Kit](https://github.com/github/spec-kit)
5. Kiểm tra bản bàn giao bằng các lệnh dưới đây và chạy các ca SC của task.

```powershell
python scripts/reference.py
python -m compileall -q training
cd frontend
npm ci
npm run build
```

6. Trong PR ghi kết quả quan sát. Với UI ghi thiết bị và fixture. Với ML ghi manifest hash, seed, pipeline_id, số nhóm và cờ synthetic. Đánh dấu task hoàn tất sau khi có bằng chứng.

## Cấu hình và dữ liệu

`.env` ở gốc repo dành cho máy cá nhân. Các biến `VITE_*` được đưa vào client bundle nên chỉ dùng giá trị công khai. Cập nhật `.env.example` khi bổ sung cấu hình. Dữ liệu riêng đặt trong `data/private/`, run thử trong `artifacts/`. Giữ các tệp đã ghi hash làm baseline v4.4. Phát triển adapter mới ngoài baseline. Nếu tiếp nhận bản bàn giao mới, review nội dung, manifest và các spec chịu ảnh hưởng cùng nhau.

## Đưa lên GitHub

Chủ repo chọn tổ chức, quyền truy cập và phạm vi chia sẻ tài liệu thiết kế. Với repository trống tên VetraDeepfake, sau khi kiểm tra commit trên main, dùng `git remote add origin <URL-repository>` rồi `git push -u origin main`. GitHub Actions kiểm tra bundle và build frontend trên Ubuntu.

## Đặt tên nhánh

Dùng `<type>/<scope>-<description>` bằng chữ thường, không dấu. Phạm vi thường dùng gồm agent, frontend, backend, ml, rag, db, ci và repo. Mã mốc có thể đặt sau phạm vi.

| Loại | Ví dụ |
|---|---|
| feature | `feature/agent-001-vee-session-api` |
| experiment | `experiment/ml-m1-lr-shap` |
| fix, hotfix | `fix/backend-010-worker-retry`, `hotfix/backend-auth-session` |
| docs | `docs/frontend-007-vee-v2-session` |
| refactor, test | `refactor/agent-session-storage`, `test/agent-session-race` |
| chore, release | `chore/ci-python-lock`, `release/repo-v0.2` |

Dùng skill vetra-feature-branch với `--base develop` hoặc nhánh phụ thuộc đã xác minh. Không thêm tiền tố của công cụ. [Bảng tra tên nhánh](docs/branch-map.md) ghi tên mới và tên cũ còn dùng cho liên kết.

## Duyệt và tích hợp

| Loại công việc | Điều kiện merge vào develop |
|---|---|
| Specs mới hoặc đổi phạm vi, hành vi đã duyệt | Push dự thảo để chủ dự án duyệt. Bắt đầu triển khai theo bản đã duyệt. |
| Training và thí nghiệm mô hình | Đối chiếu chỉ tiêu của đúng spec ENG03, bộ dữ liệu và split đã ghi, run ID, hash, seed, ngưỡng đã khóa và kiểm thử/CI áp dụng. Mô hình đạt thì merge phần đã kiểm. Lượt đang chạy, bị gián đoạn hoặc thiếu bằng chứng tiếp tục ở nhánh thí nghiệm. |
| Triển khai specs đã duyệt, sửa lỗi, tài liệu vận hành và phần còn lại | Kiểm diff, xung đột, hồi quy và điều kiện bắt buộc của GitHub rồi merge. Chủ dự án đã cho phép thực hiện trực tiếp phần này. |

Quyền tích hợp training không mở tập test trước thời điểm đã quy định trong spec, không đổi ngưỡng theo kết quả test và không kích hoạt mô hình. Chỉ đưa `develop` vào `main` sau khi bản tích hợp đã kiểm lại và chủ dự án đồng ý riêng.
