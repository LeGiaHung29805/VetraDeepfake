# Thử một cấu hình M1 hoặc M2 theo AP validation

[Giao thức](../specs/training/early-stopping.md) · [Checklist 003](../specs/training/003-single-channel-training/tasks.md) · [Cache](../docs/next_turn/cache-kaggle.md) · [Báo cáo M1](../reports/m1-comparison.md)

Dùng `train_ap.py` cho lượt chọn cấu hình. Các script cũ và `--screen` phục vụ kiểm kỹ thuật và tái lập lịch sử. Không trộn hai loại kết quả. Mỗi seed của mỗi cấu hình nằm trong thư mục mới.

| Mã thử | Mô hình | Đầu vào |
|---|---|---|
| E01, E02, E03, E03-W, E04 | M1A SmallCNN | RGB, lần lượt thêm FFT, DCT, Haar hoặc SRM |
| A02-0.001, B02, B03 và các mã trong [RECIPES](m1_recipes.py) | M1A SmallCNN | RGB, đổi riêng optimizer hoặc loss |
| E-A / E-B, R-A / R-B | M1A và M1B | EfficientNet-B0 hoặc ResNet18, khởi tạo ngẫu nhiên hoặc ImageNet |
| X-A | M1A Xception original | RGB 256, học từ đầu với head hai lớp |
| M2A, M2A-balanced | M2A SmallCNN | Log-Mel với BCE hoặc BCE cân lớp theo train |

Chưa hỗ trợ dữ liệu tiếng Việt rời, Xception ImageNet, mốc mặt hoặc chuỗi chuyển động trong lệnh này. Nhánh đóng băng giữ quy trình chấm riêng. Gói cần Python, NumPy, PyTorch, scikit-learn, OpenCV 4, FFmpeg và FFprobe. Với nhánh E-A/B và R-A/B dùng thêm torchvision khớp PyTorch. Khi so cùng hàng, chạy cả hai nhánh ở mỗi LR 0,001 và 0,0001. Chỉ xác nhận theo seed 44, 45, 46 sau khi khóa LR chung.

## Chạy cục bộ

Đầu vào là ba phần cache 2 FPS v1 đã ghim, cần cả khối nén. `artifacts/cache-verified` chỉ có chỉ mục cho khâu đối chiếu. Thay đường dẫn minh họa bằng thư mục chứa các khối. Kiểm tài nguyên, quyền và phiên trước khi chạy.

```powershell
python training/train_ap.py --root artifacts/packed --stage artifacts/stage-rgb --out artifacts/run-rgb --trial E01 --seed 44 --device cuda
python -m unittest discover -s training -p "test_*.py" -v
```

## Gói Kaggle riêng tư

```powershell
python training/package_ap.py rgb44 E01 --seed 44
python training/package_ap.py fft44 E02 --seed 44
python training/package_ap.py dct44 E03 --seed 44
python training/package_ap.py haar44 E03-W --seed 44
python training/package_ap.py srm44 E04 --seed 44
```

Lệnh chỉ đóng gói. Kiểm tên chưa có trên Kaggle, metadata riêng tư, ba nguồn cache, GPU và thời gian khả dụng. Chỉ M1B mới cần Internet để lấy trọng số đã ghim. Gói mặc định dành 10.200 giây cho train gồm chuẩn bị, đặt timeout bên ngoài cao hơn để kịp lưu. Không gửi lại tên đã có kết quả.

```powershell
kaggle kernels push -p artifacts/vetra-ap-rgb44 -t 10800
kaggle kernels status legiahung2908/vetra-ap-rgb44
kaggle kernels output legiahung2908/vetra-ap-rgb44/1 -p artifacts/ap-runs/rgb44-v1
python training/review_ap.py artifacts/ap-runs/rgb44-v1/ap --out artifacts/ap-runs/verified-rgb44.json
```

Truyền nhiều thư mục `ap` vào cùng lệnh kiểm để ghép kết quả. Dùng các run cùng kênh, cùng lịch mẫu cho cùng seed và cùng phiên bản mã. Lệnh kiểm lại lịch LR, AP, hash, điểm từng clip, thứ tự mẫu, ngưỡng và probe. Báo Recall, FPR và số đếm trên validation. Với chế độ A/B, chỉ tính LR chung khi có đủ bốn lượt hợp lệ cùng kiến trúc ở seed 44.

## So sánh FFT, DCT và Haar với RGB và SRM

Sau khi tải đủ năm phiên v1, chạy từ thư mục gốc với chỉ mục cache đã kiểm và video probe. Chọn thư mục đầu ra mới mỗi lần đối chiếu.

```powershell
python training/m1_frequency.py artifacts/ap-runs/rgb44-v1/ap artifacts/ap-runs/fft44-v1/ap artifacts/ap-runs/dct44-v1/ap artifacts/ap-runs/haar44-v1/ap artifacts/ap-runs/srm44-v1/ap --out artifacts/ap-runs/frequency44
```

[Mã đối chiếu](m1_frequency.py) kiểm lại từng phiên bằng `review_ap.py`, kiểm thống kê BatchNorm và từ chối ghép khác seed, bộ dữ liệu, lịch lấy mẫu, mã nguồn, phiên bản PyTorch hoặc GPU. [Kiểm thử](test_m1_frequency.py) dùng NumPy, SciPy và công thức Haar để đối chiếu ba phép biến đổi.

- `metrics.csv` ghi kết quả từng cấu hình, kể cả lượt không đủ điều kiện và lý do. Các cột chênh lệch lấy E01 làm mốc.
- `epochs.csv` ghi từng lần đo AP và thay đổi LR. Giá trị `is_best` đánh dấu checkpoint đã khôi phục.
- `verified.json` giữ thứ tự trên một seed, các phép so theo cặp và khoảng bootstrap theo nhóm nguồn. Chỉ chia sẻ hai bảng tổng hợp sau khi kiểm tra.

## Vòng kiến trúc RGB

[Kế hoạch](../specs/training/models/M1/architecture.md) ưu tiên E-A, R-A, X-A. Gói X-A dùng định nghĩa Xception từ [assets.py](assets.py) đã kiểm SHA-256. Chỉ cần lấy tệp mã nguồn, không tải trọng số cho vòng này. Đặt tệp ở `artifacts/arch-source/vision.py`. [Bộ đóng gói](package_ap.py) kiểm lại digest trước khi nhúng vào gói riêng tư. Ba job không cần Internet trên Kaggle.

```powershell
python -c "import sys, urllib.request, pathlib, hashlib; sys.path.insert(0,'training'); import assets; u,h=assets.ASSETS['vision.py']; b=urllib.request.urlopen(u,timeout=30).read(); assert hashlib.sha256(b).hexdigest()==h; p=pathlib.Path('artifacts/arch-source'); p.mkdir(exist_ok=True,parents=True); (p/'vision.py').open('xb').write(b)"
python training/package_ap.py arch-e44 E-A --seconds 41600
python training/package_ap.py arch-r44 R-A --seconds 41600
python training/package_ap.py arch-x44 X-A --seconds 41600
```

Chạy bước lấy mã chỉ khi chưa có tệp. Các tên trên dành cho lần chạy đầu. Chọn tên mới khi cần thử lại, kiểm trạng thái Kaggle trước khi gửi. Giới hạn bên ngoài 43.200 giây. Kết quả `shap.json` riêng tư được tạo sau khi nạp checkpoint tốt nhất, không tác động đến dừng sớm.

```powershell
python training/review_arch.py artifacts/ap-runs/rgb44-v1/ap artifacts/ap-runs/arch-e44-v1/ap artifacts/ap-runs/arch-r44-v1/ap artifacts/ap-runs/arch-x44-v1/ap --out artifacts/ap-runs/architecture44
```

Lệnh kiểm bảng validation, hash, lịch học, probe CPU, 16 tổ hợp che ảnh trên từng clip đã chọn và sai lệch logit ảnh đầy đủ. Dùng E01 cùng một hoặc nhiều mạng mới để kiểm từng phần. `verified.json` ghi các ô còn thiếu. Giữ toàn bộ mã clip và checkpoint ngoài Git. Chỉ chia sẻ các CSV tổng hợp `metrics.csv`, `epochs.csv`, `shap.csv`.

## Dừng và tiếp tục

- `report.json` ghi lịch từng epoch, LR, bộ đếm, thời gian, dấu vết dữ liệu, lý do dừng và chỉ số. `best.pt` là bản có AP cao nhất. `latest.pt` giữ cả bản tốt nhất và trạng thái học gần nhất. `schedule.npy` khóa lịch mẫu. `validation.json` chỉ có sau khi chạy xong và kiểm checkpoint.
- `interrupted` là lượt chưa xong. Khi sắp hết ngân sách, chương trình chủ động trả kết quả sau một epoch hoàn chỉnh. Dùng `--resume artifacts/run-rgb` với thư mục stage và out mới trên máy. Trên Kaggle dùng tên mới như `python training/package_ap.py rgb44-part2 E01 --seed 44 --resume vetra-ap-rgb44`. Giữ nguyên mã, dữ liệu, cấu hình, seed và môi trường. Lệnh ghép thêm output của phiên trước. Nếu Kaggle ngắt cứng trước khi xuất trạng thái hoặc hash lệch thì cần chạy lại từ đầu.
- `early_stop` đủ điều kiện kiểm tiếp. `max_epochs` phải xem lại ngân sách trước khi kết luận. Chỉ nạp lại trọng số từ nguồn riêng đã xác minh. Giữ checkpoint, cache và điểm từng clip ngoài Git.
