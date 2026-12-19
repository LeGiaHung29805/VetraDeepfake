# Bàn giao specs Agent và nhánh review

19/12/2026 · Nhánh `feature/agent-specs-handoff` · [Specs](../specs/agent/README.md)

Cây gốc `E:/NCKH 2026-2027/VetraDeepfake` ở `003-m1-lr-shap`, HEAD `165d326`, có 439 tệp thay đổi hoặc chưa theo dõi tại thời điểm kiểm. Commit specs `5d769d0` tạo trên nền develop `742ca0d`.

## Tệp trùng với phần specs

Có 12 đường dẫn trùng với 82 tệp của commit specs. Trùng đường dẫn chưa đồng nghĩa với xung đột nội dung.

| Trạng thái ổ E | Đường dẫn |
|---|---|
| M | `specs/README.md` |
| ?? | `docs/next_turn/README.md` |
| ?? | `docs/rut_kinh_nghiem/README.md` |
| ?? | `specs/agent/001-agent-orchestration/checklists/requirements.md` |
| ?? | `specs/agent/001-agent-orchestration/contracts/orchestration.md` |
| ?? | `specs/agent/001-agent-orchestration/data-model.md` |
| ?? | `specs/agent/001-agent-orchestration/plan.md` |
| ?? | `specs/agent/001-agent-orchestration/quickstart.md` |
| ?? | `specs/agent/001-agent-orchestration/research.md` |
| ?? | `specs/agent/001-agent-orchestration/spec.md` |
| ?? | `specs/agent/001-agent-orchestration/tasks.md` |
| ?? | `specs/agent/README.md` |

## Phạm vi checkout thực tế

Khi chuyển từ nhánh hiện tại ở ổ E sang nhánh specs, có 417 đường dẫn giao với thay đổi cục bộ. [Danh sách đầy đủ](agent-checkout-overlap.txt) ghi trạng thái từng tệp. Không chạy force checkout, reset hoặc clean trên cây này.

Bản sao lưu tại `C:/Users/Acer/.codex/backups/vetra-agent-integration-20261219-143735/` gồm ZIP các tệp đang có, hai bản diff binary cho index và working tree, trạng thái Git và SHA-256 từng tệp. ZIP đã được kiểm đọc lại. Nội dung sao lưu nằm ngoài Git.

## Xem specs mà giữ nguyên thay đổi hiện tại

Cây review được tạo tại `E:/NCKH 2026-2027/VetraDeepfake-agent-review`, ở detached HEAD tại commit specs. Nhánh `feature/002-agent-specs` vẫn trống. File Agent 001–007 nằm dưới `specs/agent/` trong cây review.

Để checkout ngay tại cây E gốc sau này, trước tiên lưu công việc hiện tại trên nhánh riêng sau khi rà nội dung, hoặc stash cả tracked và untracked rồi giữ stash đến khi đối chiếu hoàn tất. Chỉ chuyển khi git status xác nhận sạch. Không áp stash hàng loạt sang nhánh specs vì chênh lệch nền lớn. Lượt này giữ nguyên nhánh và các thay đổi ở cây E gốc, cập nhật riêng quy tắc bàn giao trong Agent.md theo yêu cầu.

## Quy tắc bàn giao

Agent.md, CONTRIBUTING.md và skill vetra-feature-branch thống nhất việc kiểm tra, commit và push nhánh sau mỗi lượt theo ủy quyền thường trực. Xác minh remote rồi nhả nhánh bằng detached HEAD. Merge develop cần yêu cầu. Merge main cần review và đồng ý rõ ràng.

Người dùng đã yêu cầu tích hợp specs vào develop và push. Specs vẫn là dự thảo chờ duyệt, chưa triển khai tính năng Agent.
