# Chạy pipeline nghiên cứu training/001–004

Các lệnh PowerShell dưới đây chạy từ **gốc repository**, với Python có các thư viện trong `training/requirements.txt`, FFmpeg và FFprobe trên PATH. Dùng thư mục đầu ra mới cho mỗi run. Mã nguồn để phát triển tiếp đặt trong [ml/](../ml/README.md) và [dl/](../dl/README.md).

## 1. Khóa dữ liệu

Chuẩn bị `data/private/inventory.csv` theo [mẫu](../training/inventory.example.csv). Đặt đường dẫn clip tương đối với vị trí CSV. Sau khi xác nhận quyền sử dụng, chạy:

```powershell
python training/split.py --inventory data/private/inventory.csv --out data/private/manifest.csv --seed 44
Get-FileHash data/private/manifest.csv -Algorithm SHA256
```

Đối chiếu người và nguồn giữa bốn split theo spec training/001. Ghi hash, số nhóm và số clip trước khi tiếp tục.

## 2. Trích xuất hai kênh

```powershell
python training/assets.py --dir artifacts/models
python training/pipeline.py extract --manifest data/private/manifest.csv --models artifacts/models --out artifacts/cache --fps 2 --batch 1
```

Kiểm `artifacts/cache/index.json`, hash manifest và số hàng đủ hai kênh trong `scores.csv`. Ghi riêng các clip mất mặt hoặc mất giọng.

## 3. Huấn luyện kênh đơn

**Chọn cấu hình mới** · Dùng [giao thức AP](training/early-stopping.md) và [hướng dẫn chạy, tiếp tục và kiểm kết quả](../training/AP-RUNS.md). Mỗi seed có checkpoint và lịch dừng riêng.

Các lệnh M1A và M2A dưới đây chỉ tái lập lịch cũ. Không đưa các kết quả này vào bảng chọn theo giao thức mới.

```powershell
python training/train.py --cache artifacts/cache --model M0 --out artifacts/M0
python training/train.py --cache artifacts/cache --model M1A --epochs 25 --patience 5 --batch 2 --accumulate 4 --seed 44 --out artifacts/M1A
python training/train.py --cache artifacts/cache --model M2A --epochs 25 --patience 5 --batch 2 --accumulate 4 --seed 44 --out artifacts/M2A
python training/predict.py --run artifacts/M1A --clip tests/fixtures/example/probe.mp4 --fps 2 --out artifacts/m1a_probe.json
```

So digest checkpoint với train report. Fixture cuối kiểm tra khả năng nạp lại mô hình. Khi đánh giá học chuyển giao M1B, dùng cấu hình tinh chỉnh trong [sổ tay](../training/README.md).

## 4. Fit Fusion đối chứng V1/V2

Các lệnh dưới đây dùng M1C + M2B đóng băng và đọc cả test của cache. Chỉ dùng cho đối chứng trên tập phát triển. Với kiến trúc mục tiêu, thực hiện [chọn M1 và M2](training/model-selection.md) rồi [tạo điểm ngoài fold và train lại M3, M4](training/004-fusion-evaluation/plan.md). Cần bổ sung chế độ chạy tách split và nạp đúng cặp trước khi dùng quy trình mới.

```powershell
python training/pipeline.py fit --cache artifacts/cache --out artifacts/fusion
python training/evaluate.py --cache artifacts/cache --report artifacts/fusion/fusion_report.json --out artifacts/paired_test.json
```

Lệnh fit gắn pipeline_id và manifest_sha256 từ cache vào report. Đối chiếu coverage, số nhóm test và cờ synthetic trước khi dùng báo cáo. Giữ nguyên cache và báo cáo cũ khi tạo run mới.

## 5. Xuất hồ sơ cho frontend

```powershell
python training/pipeline.py analyze --clip tests/fixtures/example/probe.mp4 --models artifacts/models --report artifacts/fusion/fusion_report.json --fps 2 --batch 1 --xai --out artifacts/probe-result
```

Mở `artifacts/probe-result/clip.json` trong màn hình nhập kết quả. Trước khi tích hợp API ở mốc backend/001, đối chiếu mã pipeline với report, điều kiện trả P1 và lý do khi thiếu kênh. Nếu chưa có dataset nghiên cứu, nhóm frontend dùng [clip.json bàn giao](../tests/fixtures/example/clip.json) để phát triển độc lập.
