# Bảng tra nhánh VetraDeepfake

Tên nhánh công việc theo dạng `feature/<mảng>-<mốc>-<chức-năng>` hoặc `fix/<mảng>-<mốc>-<lỗi>`. Có thể bỏ mã mốc khi công việc liên quan nhiều mốc.

`main` là nhánh mặc định trên GitHub. `develop` là nhánh tích hợp. Hai nhánh này giữ nguyên tên và commit.

Đã đối chiếu mã commit trước và sau khi đổi tên cho 32 nhánh local và 27 nhánh GitHub. Năm nhánh còn lại đã được xuất bản. Cột **Commit** ghi phiên bản trên GitHub. Bốn worktree chuyên viên, giám sát và RAG giữ các thay đổi local, nên nhánh local theo dõi bản đã xuất bản và có thể đứng sau.

## Frontend

| Tên mới | Tên cũ | Commit | Nơi có nhánh |
|---|---|---|---|
| `feature/frontend-001-experience` | `001-frontend-experience` | `165d326` | Local và GitHub |
| `feature/frontend-001-vee-36-states` | `feature/001-vee-36-states` | `d6644d1` | Local và GitHub |
| `feature/frontend-001-vee-backend-integration` | `001-vee-integration` | `1e36535` | Local và GitHub |
| `feature/frontend-010-experience` | `010-frontend-experience` | `165d326` | Local và GitHub |

## Backend

| Tên mới | Tên cũ | Commit | Nơi có nhánh |
|---|---|---|---|
| `feature/backend-001-analysis-api` | `001-analysis-api` | `165d326` | Local và GitHub |
| `feature/backend-002-verification-policy` | `002-verification-policy` | `165d326` | Local và GitHub |
| `feature/backend-005-media-evidence` | `005-media-evidence` | `165d326` | Local và GitHub |
| `feature/backend-006-case-investigation` | `006-case-investigation` | `165d326` | Local và GitHub |
| `feature/backend-007-human-review` | `feature/007-human-review` | `0d8d389` | Local và GitHub |
| `feature/backend-008-system-monitoring` | `feature/008-system-monitoring` | `7a5b6a5` | Local và GitHub |
| `feature/backend-009-foundation` | `009-backend-foundation` | `165d326` | Local và GitHub |
| `feature/backend-010-model-inference-integration` | `010-inference-integration` | `165d326` | Local và GitHub |
| `fix/backend-002-otp-exception` | `002-otp-exception` | `165d326` | Local và GitHub |
| `fix/backend-local-https-certificate` | `fix/local-https-certificate` | `742ca0d` | Local và GitHub |

## Agent

| Tên mới | Tên cũ | Commit | Nơi có nhánh |
|---|---|---|---|
| `feature/agent-001-orchestration` | `001-agent-orchestration` | `165d326` | Local và GitHub |
| `feature/agent-001-vee-live-frontend-backend` | `feature/001-vee-live-states` | `0f49193` | Local và GitHub |
| `feature/agent-002-specs` | `feature/002-agent-specs` | `5d769d0` | Local và GitHub |
| `feature/agent-specs-review-handoff` | `feature/agent-specs-handoff` | `037ae11` | Local và GitHub |

## RAG và quản lý tri thức

| Tên mới | Tên cũ | Commit | Nơi có nhánh |
|---|---|---|---|
| `feature/rag-003-knowledge-release` | `feature/003-knowledge-release` | `c79042c` | Local và GitHub |
| `feature/rag-knowledge-management-workflow` | `feature/knowledge-management-workflow` | `91dba9c` | Local và GitHub |

## Huấn luyện và đánh giá mô hình

| Tên mới | Tên cũ | Commit | Nơi có nhánh |
|---|---|---|---|
| `feature/training-002-data-protocol` | `002-data-protocol` | `165d326` | Local và GitHub |
| `feature/training-003-early-stopping` | `003-early-stopping` | `165d326` | Local và GitHub |
| `feature/training-003-m1-architecture` | `003-m1-architecture` | `165d326` | Local và GitHub |
| `feature/training-003-m1-experiments` | `003-m1-experiments` | `165d326` | Local và GitHub |
| `feature/training-003-m1-frequency` | `003-m1-frequency` | `165d326` | Local và GitHub |
| `feature/training-003-m1-lr-shap` | `003-m1-lr-shap` | `d5b9003` | Local và GitHub |
| `feature/training-003-media-branches` | `003-media-branches` | `165d326` | Local và GitHub |
| `feature/training-003-sea-spoof-vi` | `003-sea-spoof-vi` | `165d326` | Local và GitHub |
| `feature/training-003-single-channel` | `003-single-channel-training` | `165d326` | Local và GitHub |
| `feature/training-004-fusion-evaluation` | `004-fusion-evaluation` | `165d326` | Local và GitHub |
| `feature/training-004-mozaic` | `004-mozaic` | `165d326` | Local và GitHub |
| `feature/training-004-radar-vi` | `004-radar-vi` | `165d326` | Local và GitHub |

[Danh sách nhánh trên GitHub](https://github.com/LeGiaHung29805/VetraDeepfake/branches)
