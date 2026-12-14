# ENG03 v4.4 · Sổ tay thực nghiệm

Câu hỏi cần kiểm chứng là khi nào hai kênh giúp phát hiện can thiệp tốt hơn kênh đơn trên cùng tập video, đặc biệt khi chỉ giọng hoặc chỉ hình bị sửa. Đọc [tài liệu 06](../ENG03_06_Data_and_ML_Experiment_v4.4.docx), trang 14–22, để chốt giao thức. Thiết kế nghiên cứu ở các trang trước bao gồm cả phương án mở rộng. Các lệnh bên dưới khớp bản mã bàn giao.

## 1. Chạy một clip trước khi thu thập dữ liệu

Dùng Python 3.10 trở lên, FFmpeg và FFprobe trên PATH. Chạy các lệnh PowerShell từ thư mục **training**. Bản đã thử cục bộ dùng Python 3.13.2, PyTorch 2.10.0 CPU, torchvision 0.25.0, NumPy 2.4.1, OpenCV 4.13 và scikit-learn 1.8. Máy đã có đủ thư viện có thể bỏ qua phần cài đặt. Dùng `py -3.13` thay `python` khi máy có nhiều bản.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
# Nếu dùng GPU, cài cặp torch và torchvision CUDA phù hợp trước bước dưới
python -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
python -c "import torch,torchvision,cv2,sklearn; print(torch.__version__,torch.cuda.is_available())"
```

Chọn bản [PyTorch](https://pytorch.org/get-started/locally/) tương ứng nền tảng. `False` nghĩa là mã tự dùng CPU. Trên Kaggle, ưu tiên kiểm tra thư viện có sẵn trước khi thay bất kỳ gói nào. OpenCV và OpenCV headless là hai cách cung cấp cv2, chỉ cần một.

```powershell
python assets.py --dir models
python pipeline.py analyze --models models --clip ../example/probe.mp4 --fps 2 --batch 1 --xai --out runs/preview
```

Nếu đã có cache, thay `models` bằng đường dẫn thư mục chứa đủ năm tệp. assets.py xác minh SHA-256 từng tệp, chỉ tải tệp chưa có, dừng khi sai hash. Đọc mã nguồn đã ghim trước khi chạy vì phần định nghĩa mạng được nạp vào Python. Mỗi lần analyze, train, fit hoặc demo chọn thư mục đầu ra **mới**. Chạy lại extract cùng thư mục được khi cùng dữ liệu và cấu hình. Không ghi song song.

**Xem kết quả** trong [Workbench](../ENG03_Workbench_v4.4.html) → Kết quả video → Mở clip.json từ runs/preview → Ghép video gốc. Chọn đúng probe.mp4 hoặc video bạn vừa phân tích. SHA-256 kiểm tra tệp khớp, không chứng thực người tạo JSON. Có thể xem ngay [kết quả đã chạy](../example/clip.json). Trình duyệt không chạy PyTorch.

## 2. Những gì đã có và phần cần tự học

| Mô hình | Đầu vào và nhãn | Việc cần làm |
|---|---|---|
| M0 | Thời lượng, kích thước, bitrate, yV OR yA | Logistic có chuẩn hóa để kiểm tra lệch nguồn. Không dùng khi cảnh báo. |
| M1A | Mặt RGB 128, yV | Tự học toàn bộ CNN 4 khối, AdamW 0,001. |
| M1B | RGB 224, yV | EfficientNet-B0 ImageNet. Học đầu mới 0,001, sau đó mở features[-1] với 0,00001. |
| M1C | RGB 256 | Xception của DeepfakeBench giữ nguyên. Trích 2.048 đặc trưng mỗi khung và logit giả trừ thật. |
| M2A | 16 kHz, 64 dải Log-Mel, yA | Tự học CNN âm từ đầu. Cửa sổ STFT 400 mẫu, bước 160, FFT 512. |
| M2B | Sóng âm 64.600 mẫu | AASIST-L giữ nguyên. Trích 160 đặc trưng và logit spoof trừ bona fide. |
| M3, M4 | Hai logit và hai chỉ số chất lượng từ M1C, M2B. Nhãn yV OR yA | Tự tối ưu trên CPU. M3 tuyến tính, M4 điều tiết trọng số theo chất lượng. Học nhiệt độ trên calibration. |

Nếu thiếu thời gian, ưu tiên M0, M1A, M2A, M3, M4. M1B bổ sung câu hỏi về học chuyển giao. Giữ nguyên hai bộ trích trong thí nghiệm chính. So sánh với CNN do mình huấn luyện ở thí nghiệm riêng. Fusion dùng **điểm** tổng hợp theo clip, không nối các embedding thành vector 2.208 chiều. Để thay bộ trích bằng CNN tự học, cần dự đoán ngoài fold theo nhóm, hiệu chuẩn lại, đổi mã phiên bản và thử lại toàn tuyến.

## 3. Chuẩn bị dataset

- [FakeAVCeleb](https://github.com/DASH-Lab/FakeAVCeleb) là ứng viên cho cặp hình và tiếng. Xin quyền và đối chiếu metadata trước khi tạo nhãn. Không suy nhãn từ tên tệp. [FaceForensics++](https://github.com/ondyari/FaceForensics) cung cấp đối chứng hình và [ASVspoof 2019](https://www.asvspoof.org/index2019.html) có giao thức riêng cho âm. Bản này đọc **video với hai nhãn đã biết**, chưa đọc FLAC rời hoặc tự chuyển các bộ trên. Không tự gán kênh chưa biết bằng 0.
- Tạo tập Việt có đồng thuận, giữ thông tin nguồn, công cụ, tư thế, tiếng nền, độ nén, người nói và mọi người cho mặt hoặc giọng bằng mã ẩn danh. Giữ riêng tập ngoài miền. Không dùng video có danh tính chưa được phép đưa lên Kaggle. Gói không có bộ dữ liệu huấn luyện nghiên cứu.
- Hai nhãn 0 gốc, 1 bị can thiệp. V0A0 gốc cả hai, V1A0 sửa hình, V0A1 sửa tiếng, V1A1 sửa cả hai. Nhãn toàn clip là max(yV,yA). Phim công khai dùng AI vẫn có thể có can thiệp. Không dùng nhãn này làm nhãn lừa đảo.
- Chỉ dùng MP4, MOV, WebM cục bộ, tối đa 30 MiB, 30 giây và 4096 × 2304 điểm ảnh tính theo tích. Ưu tiên clip một người nói nhìn thẳng. Tách video dài trước khi phân nhóm và giữ chung mã nguồn. Không tự động dùng dữ liệu thu thập không rõ nguồn.

**Cách A**. Nếu có giao thức chia sẵn, theo [manifest.example.csv](manifest.example.csv). Đường dẫn tương đối với thư mục chứa CSV. clip_id duy nhất, group_id không qua nhiều tập. Cả bốn split phải có hai lớp của đích sau khi loại mẫu thiếu kênh. Tên bắt đầu bằng `demo_` dành riêng cho dữ liệu giả lập. Các tệp ví dụ chỉ minh họa định dạng, không kèm 16 hoặc 80 clip.

**Cách B**. Khi chưa có giao thức, tạo data/inventory.csv theo [inventory.example.csv](inventory.example.csv). source_id chung cho mọi biến thể của bản gốc. person_ids là toàn bộ danh tính có liên quan, phân cách bằng dấu gạch đứng. Ví dụ `p001|p028`. ID dùng chữ Latin không dấu, số, dấu gạch ngang và gạch dưới.

```powershell
python split.py --inventory data/inventory.csv --out data/manifest.csv --seed 44
```

split.py nối nhóm bắc cầu theo người hoặc nguồn, thử 512 phép phân nhóm và chọn phân bố nhãn gần 60/15/10/15. Tỷ lệ nhóm chỉ gần đúng. Tối thiểu bốn nhóm là điều kiện kỹ thuật, chưa đủ để suy rộng. Kiểm tra thủ công trùng người, đa phiên bản, họ kịch bản và bản sao gần giống. Nếu xuất hiện một nhóm khổng lồ, xem lại nguồn hoặc bổ sung nhóm độc lập. Không phá nhóm chỉ để đủ lớp. Mã kiểm tra đường dẫn, trùng byte và ID khi extract. Khóa manifest trước khi chấm.

## 4. Tạo cache một lần và tự train

```powershell
python pipeline.py extract --manifest data/manifest.csv --models models --out runs/cache --fps 2 --batch 1
python train.py --cache runs/cache --model M0 --out runs/M0
python train.py --cache runs/cache --model M1A --epochs 25 --patience 5 --batch 2 --accumulate 4 --seed 44 --out runs/M1A
python train.py --cache runs/cache --model M2A --epochs 25 --patience 5 --batch 2 --accumulate 4 --seed 44 --out runs/M2A
python train.py --cache runs/cache --model M1B --epochs 10 --tune 5 --patience 5 --batch 2 --accumulate 4 --seed 44 --out runs/M1B
python predict.py --run runs/M1A --clip ../example/probe.mp4 --fps 2 --out runs/m1a_probe.json
```

Chưa có Xception hoặc AASIST-L có thể thay extract bằng `python pipeline.py prepare --manifest data/manifest.csv --out runs/scratch --fps 2` rồi đổi `--cache` sang runs/scratch. Cache này chỉ phục vụ train đơn kênh và M0. Khi đã chạy extract, dùng luôn cache đó. M1B tải trọng số ImageNet qua torchvision nếu chưa có. Bỏ M1B nếu đang ngoại tuyến và thiếu trọng số.

- features.npz có metadata, mẫu ảnh, mẫu sóng hợp lệ và embedding nếu chạy extract. clip.json ghi điểm, mốc, chất lượng và mã cấu hình. index.json ghi tổng số B1 chỉ hình, B2 chỉ tiếng, B3 cả hai, NONE thiếu cả hai. scores.csv dành cho B3. Lưu cache riêng tư và đổi thư mục khi sửa tiền xử lý, FPS hoặc dữ liệu. Không thay file thủ công.
- Huấn luyện lấy một mẫu ngẫu nhiên của mỗi clip mỗi epoch. Validation tính trên trung bình logit mọi mẫu hợp lệ. Chọn checkpoint theo AP validation, giữ best.pt và train_report.json cùng thư mục. M0 lưu tham số trong JSON. Không có phục hồi optimizer giữa epoch. M1B chọn tốt nhất qua cả hai giai đoạn. Muốn đo riêng đầu mới, chạy lần khác với `--tune 0`.
- Chọn trước seed 44, 45, 46 cho độ ổn định. Giữ nguyên split và báo cả kết quả kém. Mỗi lệnh học tự chấm test vào cuối, nên chỉ dùng manifest phát triển tạm khi chỉnh mã. Chỉ mở test chính thức sau khóa cấu hình. Không dùng các số từ clip dựng làm kết quả.
- Quản trị → Mô hình → Tự huấn luyện đọc từng train_report.json. So sánh cùng đích, cùng clip và cùng tiền xử lý. Nếu các bộ lọc loại clip khác nhau, cần chấm lại trên giao trước khi so.

## 5. Học Fusion và giải thích video mới

```powershell
python pipeline.py fit --cache runs/cache --out runs/fusion
python evaluate.py --cache runs/cache --report runs/fusion/fusion_report.json --out runs/paired_test.json
python pipeline.py analyze --clip data/new.mp4 --models models --report runs/fusion/fusion_report.json --fps 2 --batch 1 --xai --out runs/new
```

M3 và M4 học bằng gradient toàn tập 800 bước, tốc độ 0,08, L2 0,001. Chọn bước và họ theo NLL validation. Tìm T trên calibration, không dùng test để chọn. Xem fusion_report.json tại Quản trị → Mô hình → Kết quả chạy. Bộ phân tích từ chối báo cáo demo hoặc sai pipeline_id và không tính P1 khi thiếu kênh. Đây là điểm can thiệp thử nghiệm. Không dùng để xác minh danh tính hoặc buộc tội.

**Đọc paired_test.json**. per_channel_raw chấm M1C theo yV và M2B theo yA trên giao. paired_any_tampering chấm cả sáu phương án theo OR trên chính các clip đó. Điểm đơn kênh, trung bình và OR mềm dùng sigmoid thô, M3/M4 có hiệu chuẩn. Khi trình bày Brier, phải ghi sự khác biệt này. AP là average precision. EER được xấp xỉ theo điểm ROC gần giao nhất. coverage ghi tổng, số đủ cặp và lỗi theo từng tổ hợp, ngưỡng 0,5. Với ít nhất 10 nhóm test và dữ liệu không đánh dấu demo, lấy 2.000 mẫu bootstrap có hoàn lại theo nhóm, cùng chỉ số mẫu cho hai mô hình. Báo khoảng phân vị 95% của Macro-F1(M4) trừ Macro-F1(M3) nếu còn ít nhất 1.900 lượt có hai lớp. Quy tắc này chỉ hạn chế trường hợp ít mẫu, không đảm bảo đủ lực thống kê.

**XAI**. Grad-CAM tại khung có logit giả cao nhất lấy lớp dự đoán trên chính khung đó. Đọc gradcam_target trước khi diễn giải, đặc biệt khi là REAL. Ảnh đã chuẩn hóa để xem trên vùng mặt, không phải bản đồ pixel bị chỉnh sửa. Đối với giọng, giảm biên độ 200 ms bằng cửa sổ Hann, dịch 100 ms trong cửa sổ đỉnh, tính logit gốc trừ logit sau che. Dấu dương nghĩa là che làm giảm bằng chứng giả theo mạng. Mốc video theo nhịp sau resample. Để kiểm tra độ trung thực cần đối chứng vùng ngẫu nhiên cùng kích thước.

## 6. GPU 4 GB và Kaggle

1. Dùng [notebook](ENG03_Kaggle_v4.4.ipynb) và gắn gói mã riêng tư gồm training và example cạnh nhau. Dùng bộ dữ liệu riêng đã được phép, chứa manifest cùng các clip. Không nhập khóa tài khoản vào notebook. [Môi trường Kaggle](https://github.com/Kaggle/docker-python) có thể khác máy cục bộ.
2. Mặc định chạy clip dựng và Fusion tổng hợp. Khi có dữ liệu, đặt MANIFEST, RUN_TRAINING, RUN_FUSION và NEW_CLIP theo hướng dẫn đầu notebook. Tắt USE_PRETRAINED chỉ khi không cần Fusion thật. Tắt Internet thì cần cung cấp sẵn tài sản và trọng số ImageNet nếu dùng M1B. Ghi kết quả ra /kaggle/working và xem lại quyền riêng tư trước khi lưu phiên bản.
3. Bắt đầu ở 2 fps, batch trích 1. Mạng hình và âm lần lượt lên GPU, trả về CPU sau mỗi nhánh. Chạy học từng mô hình riêng, AMP trên CUDA, batch 2 tích lũy 4. Khi thiếu bộ nhớ, dùng batch 1 tích lũy 8. Tích lũy không làm thống kê BatchNorm tương đương lô 8. Có thể dùng `--device cpu`. Giảm FPS phải trích và học lại Fusion. Không chạy XAI cho cả tập.
4. Đo máy thực bằng nvidia-smi, thời gian và peak_mib của train_report. PyTorch báo bộ nhớ tensor đã cấp phát, không phải toàn bộ VRAM hệ thống. Ước lượng dung lượng cache trên vài chục clip trước khi chạy dài. Khi hết phiên, chỉ khôi phục cache nếu tệp và chỉ mục cùng phiên bản.

## 7. Nguồn, giới hạn và kiểm thử

- [DeepfakeBench](https://github.com/SCLBD/DeepfakeBench) và [xception_best.pth](https://github.com/SCLBD/DeepfakeBench/releases/tag/v1.0.1), [AASIST-L](https://github.com/clovaai/aasist) và [EfficientNet-B0](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.efficientnet_b0.html). Xem URL, commit và hash trong [assets.py](assets.py). Không đóng gói trọng số trong ZIP. Rà riêng điều kiện nghiên cứu phi thương mại và quyền dữ liệu trước triển khai.
- `python fusion.py --demo --out runs/demo` tạo 240 dòng tổng hợp bằng NumPy. Chỉ dùng để thử công thức, có cả nhánh sync mô phỏng. Đường video không có SyncNet. `fusion.py --input` chỉ phục vụ khảo sát CSV đúng header của [bảng ví dụ](demo/scores_demo.csv), không thay thế pipeline.py fit.
- Haar chỉ lấy khung có đúng một mặt và yêu cầu từ hai khung hợp lệ. Không theo vết danh tính. Sàng âm dựa năng lượng chưa phân biệt nhạc và lời. Chưa xác nhận độ phù hợp tiếng Việt, chưa đưa ASR/OCR vào Python. Chỉ chạy tệp tin cậy, không dùng trực tiếp như dịch vụ nhận tệp từ Internet.
- Bản kiểm thử chạy CPU với clip dựng 5 giây. 16 biến thể cùng nguồn mang nhãn và nhóm giả để thử lưu, nạp và báo cáo. Cờ synthetic là dấu hiệu từ tên hoặc chế độ chạy, không xác thực nguồn. Không có số liệu nghiên cứu trên tập độc lập, đo CUDA 4 GB hay phiên Kaggle thật.

