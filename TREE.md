# Cây thư mục VetraDeepfake

## Mở đúng chỗ để bắt đầu

| Việc cần làm | Mở ở đây |
|---|---|
| Chạy frontend và thử đọc `clip.json` | [README dự án](README.md) · [Frontend](frontend/README.md) · [Kết quả mẫu](tests/fixtures/example/clip.json) |
| Chọn bộ train/test và chuẩn bị Kaggle | [Danh mục dataset](data/DATASETS.md) · [Kiểm định LAV-DF Balanced](data/LAV-DF-KAGGLE-AUDIT.md) · [Notebook ENG03](training/ENG03_Kaggle_v4.4.ipynb) |
| Chạy pipeline nghiên cứu từ manifest đến báo cáo | [Lệnh thực thi](specs/research-runbook.md) · [Hướng dẫn mã huấn luyện](training/README.md) |
| Nhận việc và tìm tiêu chí bàn giao | [Lộ trình 9 mốc](specs/README.md) · [Pipeline theo chức năng](specs/PIPELINE.md) |
| Triển khai API hoặc kết nối frontend | [Backend](backend/README.md) · [Hợp đồng OpenAPI](contracts/ENG03_OpenAPI_v4.4.json) · [Frontend](frontend/README.md) |
| Tra thiết kế và ca nghiệm thu | [Chỉ mục hồ sơ ENG03](docs/README.md) · [Ma trận kiểm thử](tests/README.md) |
| Chuẩn bị pull request | [Quy trình đóng góp](CONTRIBUTING.md) · [CI](.github/workflows/check.yml) |

Frontend hiện có màn hình React đọc báo cáo cục bộ trong `frontend/src/features/report-import/`. `training/` chứa mã Python và notebook ENG03 có thể chạy khi đã chuẩn bị môi trường và dữ liệu. Các thư mục `backend/app/`, `ml/`, `dl/` và phần lớn `frontend/src/features/` hiện có README làm điểm vào cho từng chức năng cần triển khai.

## Toàn cảnh repository

Cây này liệt kê các đầu mối thường dùng. Mỗi thư mục mốc trong `specs/` có `spec.md`, `plan.md` và `tasks.md`.

```text
VetraDeepfake/
├── README.md
├── TREE.md
├── CONTRIBUTING.md
├── .env.example                      # Mẫu cấu hình cục bộ
├── data/
│   ├── README.md
│   ├── DATASETS.md                   # 2 bộ train, 2 bộ test và lịch chạy Kaggle
│   └── LAV-DF-KAGGLE-AUDIT.md         # Phân bố nhãn và kiểm tra bản Balanced
├── training/                         # Mã thực nghiệm ENG03 đang có
│   ├── ENG03_Kaggle_v4.4.ipynb
│   ├── requirements.txt
│   ├── inventory.example.csv         # Ví dụ danh mục dữ liệu
│   ├── manifest.example.csv          # Ví dụ dữ liệu sau khi chia tập
│   ├── split.py                       # Chia theo nguồn và danh tính
│   ├── assets.py                      # Chuẩn bị trọng số pretrained
│   ├── media.py                       # Giải mã, trích tín hiệu và XAI
│   ├── pipeline.py                    # prepare, extract, fit, analyze
│   ├── train.py                       # M0, M1A, M2A và M1B tùy chọn
│   ├── fusion.py                      # M3 và M4
│   ├── evaluate.py                    # So sánh trên cùng các clip test
│   ├── predict.py                     # Chạy lại mô hình đơn kênh đã lưu
│   └── demo/                          # Dữ liệu điểm và báo cáo Fusion minh họa
├── ml/
│   ├── datasets/                      # Inventory, manifest và chia tập
│   ├── baselines/                     # M0, kiểm tra thiên lệch metadata
│   ├── fusion/                        # M3/M4 và hiệu chuẩn
│   └── evaluation/                    # So sánh mô hình và báo cáo sai số
├── dl/
│   ├── preprocessing/                 # Chuẩn hóa video, frame và sóng âm
│   ├── vision/                        # M1A, M1B và Xception M1C
│   ├── audio/                         # M2A và AASIST-L M2B
│   └── explainability/                # Grad-CAM và che đoạn âm thanh
├── backend/
│   └── app/                          # Các module dịch vụ theo nghiệp vụ
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── main.tsx                   # Điểm vào React
│       ├── styles.css
│       └── features/                  # Các module giao diện theo chức năng
├── contracts/
│   └── ENG03_OpenAPI_v4.4.json         # Hợp đồng API mục tiêu
├── docs/
│   ├── design/                        # PRD, PID và hồ sơ thiết kế ENG03
│   ├── prototypes/                    # Workbench và nguyên mẫu HTML
│   └── source-manifest.json           # Vị trí và checksum tệp bàn giao
├── specs/
│   ├── README.md                     # Chỉ mục theo mảng
│   ├── PIPELINE.md
│   ├── research-runbook.md
│   ├── workspace/
│   │   └── 001-developer-workbench/
│   ├── training/
│   │   ├── 001-data-protocol/
│   │   ├── 002-media-branches/
│   │   ├── 003-single-channel-training/
│   │   └── 004-fusion-evaluation/
│   ├── frontend/
│   │   ├── 001-frontend-experience/
│   │   └── 002-evidence-ui/
│   ├── backend/
│   │   ├── 001-analysis-api/
│   │   ├── 002-verification-policy/
│   │   └── 003-knowledge-release/
│   └── operations/
│       └── 001-operations-acceptance/
├── tests/
│   ├── README.md                     # Ma trận ca nghiệm thu
│   └── fixtures/example/             # Video dựng, clip.json và kết quả mẫu
├── scripts/
│   └── reference.py                  # Kiểm checksum và dựng Workbench offline
└── .github/
    ├── pull_request_template.md
    └── workflows/check.yml           # Kiểm tệp nguồn, compile Python, build frontend
```

## Tra cứu backend và frontend theo mốc

Các đường dẫn backend dưới đây tính từ `backend/app/`. Các đường dẫn frontend tính từ `frontend/src/features/`. README của từng khu vực dẫn tới tài liệu của từng module.

| Mốc | Backend | Frontend |
|---|---|---|
| workspace/001 · Workbench | — | `report-import/` |
| backend/001 · Tiếp nhận và phân tích | `access/`, `health/`, `analysis/`, `jobs/`, `inference/`, `history/` | `submission/`, `job-status/` |
| frontend/002 · Kết quả và bằng chứng | `evidence/` | `results/`, `evidence/`, `history/`, `scenarios/` |
| backend/002 · Xác minh và phản hồi | `content_events/`, `verification/`, `decision_policy/`, `feedback/` | `verification/`, `preferences/`, `feedback/` |
| backend/003 · Quản trị tri thức | `knowledge_sources/`, `knowledge_review/`, `knowledge_releases/`, `feedback_review/` | `admin/sources/`, `admin/reviews/`, `admin/releases/`, `admin/feedback/` |
| operations/001 · Vận hành | `model_registry/`, `monitoring/` | `admin/models/`, `admin/monitoring/` |

## Tệp cục bộ và đầu ra

| Vị trí | Nội dung |
|---|---|
| `.env` | Cấu hình cục bộ tạo từ `.env.example`. Git bỏ qua tệp này. |
| `data/private/` | Vị trí đặt dữ liệu nghiên cứu, inventory và manifest của nhóm. Có thể tạo thư mục khi bắt đầu chuẩn bị dữ liệu. |
| `artifacts/` | Cache, trọng số, báo cáo từng lần chạy và bản Workbench offline do script dựng. |
| `.specify/`, `.agents/skills/` | Cấu hình Spec Kit và skill cho Codex. Có thể mở khi cần thao tác với workflow. |

Luồng nghiên cứu dùng `data/private/manifest.csv` để tạo `features.npz`, `index.json` và `scores.csv` trong thư mục cache. Từ cache, mã huấn luyện tạo `train_report.json`, checkpoint và `fusion_report.json`. Báo cáo `clip.json` do pipeline phân tích xuất ra có thể mở bằng frontend. [Các bước và lệnh tương ứng](specs/research-runbook.md)
