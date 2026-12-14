# VetraDeepfake

VetraDeepfake nghiên cứu dấu hiệu can thiệp vào khuôn mặt và giọng nói trong video. Hệ thống phân biệt điểm kỹ thuật P1, căn cứ theo đoạn và hướng dẫn xử lý yêu cầu đáng ngờ. Thiết kế gốc mang mã ENG03 v4.4.

## Chạy frontend

Dùng Node.js 22.12+ thuộc dòng 22 hoặc Node.js 24 LTS. Từ gốc repo, mở PowerShell:

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
cd frontend
npm ci
npm run dev
```

Mở [ứng dụng local](http://127.0.0.1:5173) và chọn [clip.json mẫu](tests/fixtures/example/clip.json). Hồ sơ hiển thị thời lượng 5 giây và P1 chưa hiệu chuẩn. Trang React xử lý tệp ngay trong trình duyệt. Backend HTTP, tài khoản và tích hợp inference nằm trong [lộ trình triển khai](specs/README.md).

## Mở bản demo đầy đủ

Từ gốc repo, dùng Python 3.11+:

```powershell
python scripts/reference.py --assemble
Invoke-Item ./artifacts/eng03-v4.4/ENG03_Workbench_v4.4.html
```

Lệnh kiểm SHA-256 và dựng lại bố cục của ZIP. Trong Workbench chọn **Kết quả video → Mở clip.json → Ghép video gốc**, rồi chọn `example/clip.json` và `example/probe.mp4` trong bản vừa dựng. Để chạy pipeline Python, đọc `training/README.md` trong cùng bản dựng. Thư mục `artifacts/` có thể tái tạo từ Git.

## Bản đồ dự án

**Bắt đầu chia việc tại [pipeline theo chức năng](specs/PIPELINE.md).** Mỗi hàng chỉ rõ thư mục viết code, đầu vào, phần xử lý và ca kiểm tra để bàn giao sang bước sau.

| Vị trí | Nội dung |
|---|---|
| [frontend/](frontend/README.md) | Ứng dụng React, TypeScript và Vite |
| [ml/](ml/README.md) | Dữ liệu, baseline metadata M0, hợp nhất điểm và đánh giá |
| [dl/](dl/README.md) | Tiền xử lý audio/video, mạng hình M1, mạng âm M2, giải thích theo đoạn |
| [backend/](backend/README.md) · [contracts/](contracts/) | Phạm vi dịch vụ và hợp đồng OpenAPI |
| [training/](training/) · [data/](data/README.md) | Pipeline, notebook Kaggle và quy trình chuẩn bị dữ liệu |
| [tests/fixtures/example/](tests/fixtures/example/) | Video dựng, căn cứ XAI và báo cáo mẫu |
| [docs/](docs/README.md) | Tài liệu nguồn và đường dẫn đọc theo vai trò |
| [specs/](specs/README.md) | Chín bước, mỗi bước có spec, plan và tasks |
| [scripts/](scripts/) · [.github/](.github/) | Kiểm tra nguồn, CI và mẫu pull request |

Thành viên mới đọc [quy trình đóng góp](CONTRIBUTING.md) và [bước 002 về dữ liệu](specs/002-data-protocol/spec.md). Các số liệu huấn luyện mẫu dùng dữ liệu tổng hợp. Đánh giá chất lượng mô hình cần tập nghiên cứu độc lập.
