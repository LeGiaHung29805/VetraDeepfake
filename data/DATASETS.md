# Sổ tra cứu dataset và huấn luyện VetraDeepfake

Cập nhật theo kết quả đối chiếu ngày 16–17/12/2026. Các số liệu của LAV-DF Balanced Subset v1 và lát cắt RADAR tiếng Việt được kiểm đếm trực tiếp từ metadata. Các bộ còn lại dùng số liệu công bố, với đơn vị đếm ghi ở từng dòng. [Thiết kế thực nghiệm ENG03](../docs/design/ENG03_06_Data_and_ML_Experiment_v4.4.docx) · [Pipeline nghiên cứu](../specs/research-runbook.md)

Tra nhanh [dữ liệu đầu vào của từng model](#dữ-liệu-đầu-vào-của-từng-model) và [thứ tự train trên Kaggle](#thứ-tự-train-trên-kaggle).

## Bốn dataset chính · 2 train và 2 test

**Train:** LAV-DF cho cả hình, tiếng và Fusion. SEA-Spoof cho thí nghiệm bổ sung giọng Việt. **Test:** MOZAIC cho đánh giá chéo bộ đa mô thức. RADAR 2026 · VI cho đánh giá nhánh tiếng Việt. Giữ MOZAIC và RADAR ngoài quá trình huấn luyện, chọn model và chọn ngưỡng.

| Nguồn | Vai trò | Nền tảng và cách lấy |
|---|---|---|
| **LAV-DF** | **Train chính** M0, nhánh hình M1, nhánh tiếng M2 và Fusion M3/M4. Có nhãn can thiệp theo kênh và theo đoạn để kiểm XAI. | [Hugging Face · bản đầy đủ của tác giả](https://huggingface.co/datasets/ControlNet/LAV-DF) · [Kaggle · Balanced Subset v1](https://www.kaggle.com/datasets/sohailasaberi/lav-df-balanced-subset) |
| **SEA-Spoof · vi** | **Train bổ sung** nhánh tiếng M2. Tách thí nghiệm gốc trên LAV-DF và thí nghiệm bổ sung tiếng Việt để đo tác động của dữ liệu mới. | Tác giả yêu cầu liên hệ trước khi xin quyền nghiên cứu phi thương mại. [Hugging Face · SEA-Spoof](https://huggingface.co/datasets/Jack-ppkdczgx/SEA-Spoof) |
| **MOZAIC** | **Test đa mô thức** trên cả bốn tổ hợp nhãn. Kiểm tra trùng người và video nguồn với LAV-DF trước khi gọi đây là tập đánh giá độc lập. | Đăng nhập và chấp nhận điều kiện. [Hugging Face · Vector Institute](https://huggingface.co/datasets/vector-institute/Mozaic) · [Video mẫu](https://vectorinstitute.github.io/mozaic/) |
| **RADAR 2026 · VI** | **Test nhánh tiếng Việt** sau khi chốt model và ngưỡng. Dùng 13.438 câu tiếng Việt trong tập eval. | [Zenodo · bản chính thức](https://zenodo.org/records/22110815) · [Kaggle · bản cộng đồng](https://www.kaggle.com/datasets/llnhins/radar2026-all) |

AV-Deepfake1M, FakeAVCeleb và các bộ còn lại ở phần dưới là nguồn mở rộng hoặc đối chứng tùy chọn.

### Dùng hai bộ train trên cùng nền tảng

| Nhu cầu | Cách thực hiện |
|---|---|
| **Một nơi lưu cả hai bộ train** | **Hugging Face Hub có cả LAV-DF đầy đủ và SEA-Spoof.** LAV-DF dùng cơ chế cấp quyền tự động sau khi chấp nhận điều khoản. SEA-Spoof duyệt thủ công. Sau khi có quyền cho cả hai, có thể tải từ cùng tài khoản Hugging Face. [LAV-DF](https://huggingface.co/datasets/ControlNet/LAV-DF) · [SEA-Spoof](https://huggingface.co/datasets/Jack-ppkdczgx/SEA-Spoof) · [Cách truy cập dataset giới hạn](https://huggingface.co/docs/hub/datasets-gated) |
| **Một nơi chạy GPU cho cả hai** | **Có thể train cả hai trên Kaggle Notebook.** Gắn LAV-DF Balanced từ Kaggle bằng **Add Input**. Với SEA-Spoof, xin quyền Hugging Face, bật Internet trong notebook và dùng token đọc qua Kaggle Secrets. Tìm theo tên trên Kaggle API chưa thấy bản SEA-Spoof chính thức để gắn trực tiếp. [Kaggle Notebooks](https://www.kaggle.com/docs/notebooks) · [Xác thực Hugging Face từ notebook](https://huggingface.co/docs/hub/datasets-gated) |

Hugging Face Hub lưu dữ liệu. GPU do môi trường chạy cung cấp, chẳng hạn Kaggle Notebook. Với LAV-DF đầy đủ, kiểm dung lượng tải và giải nén của `LAV-DF.tar` trước khi chọn runtime. SEA-Spoof chứa audio rời, nên cần bộ đọc riêng cho M2. Pipeline ENG03 hiện nhận video MP4/MOV/WebM và hai nhãn. [Notebook Kaggle của dự án](../training/ENG03_Kaggle_v4.4.ipynb) · [Định dạng đầu vào](../training/pipeline.py)

### Chọn đúng bản LAV-DF

| Phiên bản | Dùng khi | Link |
|---|---|---|
| **Balanced Subset v1 · 18.212 clip, 3,23 GB nén** | Dùng cho vòng thử đầu trên Kaggle để kiểm tra đọc nhãn, trích xuất, train và fit Fusion. Cân 50/50 theo nhãn toàn clip, mỗi nhánh đơn vẫn có khoảng 33% mẫu bị sửa. | [Kaggle · sohailasaberi](https://www.kaggle.com/datasets/sohailasaberi/lav-df-balanced-subset) · [Kiểm định v1](LAV-DF-KAGGLE-AUDIT.md) |
| **LAV-DF đầy đủ · 136.304 clip** | Ưu tiên cho thí nghiệm chính và số liệu khóa luận nếu đủ dung lượng và thời gian xử lý. Dùng split tách danh tính do tác giả công bố, giữ test chính thức và chỉ cân lớp trong train. | [Hugging Face · ControlNet](https://huggingface.co/datasets/ControlNet/LAV-DF) · [GitHub · tài liệu chính thức](https://github.com/ControlNet/LAV-DF) |
| LAV-DF do elin75 đăng · khoảng 24,84 GB | Tra cứu bản Kaggle mà uploader của Balanced Subset dùng làm nguồn. Nội dung cần đối chiếu trước khi lấy làm benchmark. | [Kaggle · elin75](https://www.kaggle.com/datasets/elin75/localized-audio-visual-deepfake-dataset-lav-df) |
| LAV-DF Subset | Bản Kaggle rút gọn khác của cùng uploader. Dùng đường dẫn Balanced Subset v1 ở trên để tái lập các số liệu kiểm định trong tài liệu này. | [Kaggle · LAV-DF Subset](https://www.kaggle.com/datasets/sohailasaberi/lav-df-subset) |

### Số liệu đã kiểm của Balanced Subset v1

| Tập | V0A0 · gốc cả hai | V1A0 · chỉ sửa hình | V0A1 · chỉ sửa tiếng | V1A1 · sửa cả hai | Tổng |
|---|---:|---:|---:|---:|---:|
| Train | 5.313 | 1.747 | 1.800 | 1.766 | 10.626 |
| Dev | 2.067 | 653 | 681 | 733 | 4.134 |
| Test | 1.726 | 546 | 583 | 597 | 3.452 |
| **Tổng** | **9.106** | **2.946** | **3.064** | **3.096** | **18.212** |

- **Toàn clip** có 9.106 gốc và 9.106 có can thiệp, đúng 50/50 trong từng tập trước khi lọc chất lượng. **Nhánh hình** có 12.170 gốc và 6.042 sửa hình. **Nhánh tiếng** có 12.052 gốc và 6.160 sửa tiếng. Bốn ô chiếm lần lượt 50,0% / 16,2% / 16,8% / 17,0%.
- Đã khớp đủ 18.212 MP4 với metadata và giải mã thành công cả hai kênh trên **48 clip lấy mẫu**. Trường `original` và `file` không cho thấy nhóm nguồn trùng tập. Bản v1 thiếu mã người, nên tính độc lập theo danh tính cần xác minh thêm. Chỉ **13 nhóm nguồn** có đủ bốn biến thể, trong đó 8 nhóm thuộc train.
- **M1** cần kiểm độ phủ đoạn giả. Ở lưới 2 fps danh nghĩa, 798/6.042 clip sửa hình có thể bị bỏ lỡ toàn bộ đoạn can thiệp. Thử 5 fps hoặc lấy mẫu theo `fake_periods`. **M2** nên dùng mốc này để kiểm cửa sổ âm thanh. **M0** có thể học lệch theo thời lượng và kích thước tệp. **Fusion** cần đếm lại tỷ lệ sau khi lọc clip có đủ hai kênh.
- Kaggle ghi CC BY-ND 4.0 ở trường giấy phép và CC BY-NC 4.0 trong mô tả. Xem điều khoản của nhóm tác giả khi xác nhận quyền sử dụng và chia sẻ dữ liệu. [Báo cáo kiểm định và checksum](LAV-DF-KAGGLE-AUDIT.md) · [Điều khoản LAV-DF](https://github.com/ControlNet/LAV-DF/blob/master/TERMS_AND_CONDITIONS.md)

## Dữ liệu đầu vào của từng model

**5 cấu hình tự train hoặc fit, 1 cấu hình fine-tune tùy chọn và 2 bộ trích đặc trưng pretrained.** Một lần chạy lệnh `fit` của pipeline huấn luyện cả M3 và M4. [Hướng dẫn train](../training/README.md)

| Mã | Dữ liệu lấy từ LAV-DF | Dữ liệu lấy từ SEA-Spoof | Đích học và cách chạy |
|---|---|---|---|
| **M0** · Logistic Regression | `metadata` trong `features.npz` gồm thời lượng, chiều rộng, chiều cao và bitrate của video. | — | Fit CPU với `max(y_v, y_a)`. Kết quả cho biết metadata có dự đoán được nhãn hay không. |
| **M1A** · CNN khuôn mặt | `video_samples` chứa vùng mặt RGB, đổi kích thước thành 128 × 128 khi train. | — | Train từ đầu với `y_v = modify_video`. |
| **M1B** · EfficientNet-B0 | Cùng `video_samples` với M1A, dùng ảnh 224 × 224. | — | Fine-tune tùy chọn với cùng `y_v` để so sánh học chuyển giao với M1A. |
| **M1C** · Xception | Vùng mặt 256 × 256 để sinh logit hình `z_v` và chỉ số chất lượng hình `q_v`. | — | Chạy pretrained trong `extract`. Dùng `y_v` khi chấm riêng nhánh hình. |
| **M2A** · Log-Mel CNN | `audio_samples` là cửa sổ sóng mono 16 kHz từ video. Mã train chuyển cửa sổ thành phổ 64 dải Log-Mel. | Audio của mẫu có `language=vi`. Ánh xạ `label=bonafide` thành 0 và `label=spoof` thành 1. | Train baseline từ đầu với `y_a = modify_audio`. Dùng SEA-Spoof cho một run tiếng Việt riêng sau khi có bộ đọc audio rời. |
| **M2B** · AASIST-L | Cửa sổ sóng mono 16 kHz với 64.600 mẫu đầu vào để sinh logit âm thanh `z_a` và chỉ số chất lượng tiếng `q_a`. | Tùy chọn chạy suy luận đối chứng trên audio tiếng Việt khi có bộ đọc. | Chạy pretrained trong `extract`. Dùng `y_a` khi chấm riêng nhánh tiếng. |
| **M3** · Fusion tuyến tính | `scores.csv` có một dòng cho mỗi clip đủ hai kênh. M3 học từ `z_v` và `z_a`. | — | Fit CPU với `max(y_v, y_a)`. |
| **M4** · Fusion theo chất lượng | Cùng `scores.csv` và các clip với M3. M4 dùng thêm `q_v`, `q_a` để điều chỉnh trọng số kết hợp. | — | Fit CPU với `max(y_v, y_a)`. So sánh M4 với M3 và các baseline trên cùng test set. |

Ví dụ, clip V1A0 có nhãn 1 cho M1, nhãn 0 cho M2 và nhãn 1 cho M0/M3/M4. Chia clip nguồn và các biến thể vào cùng một tập trước khi tách hình, âm thanh và điểm. Trong luồng hiện tại, **M3/M4 học từ đầu ra của M1C/M2B**. Nếu đưa CNN tự học vào Fusion, cần tạo dự đoán ngoài fold theo nhóm và hiệu chuẩn lại. [Mã tạo cache và điểm](../training/pipeline.py) · [Mã huấn luyện từng nhánh](../training/train.py) · [Mã Fusion](../training/fusion.py)

## Video có cả hình và tiếng

| Bộ | Mức cân bằng của nguồn | Dùng thế nào và lấy ở đâu |
|---|---|---|
| LAV-DF · tiếng Anh | 136.304 video của 153 người. 36.431 gốc, 99.873 có can thiệp. Tác giả báo bốn nhóm gần đều. | Có mốc đoạn bị sửa và split tách người. Độ dài tối đa 20 giây. 89,26% đoạn bị sửa ngắn hơn 1 giây nên cần kiểm tra sai lệch khi gán nhãn toàn frame. Chấp nhận điều khoản trước khi tải. [Bài báo §3.3](https://arxiv.org/pdf/2305.01979#page=5) · [Kho chính thức](https://github.com/ControlNet/LAV-DF) |
| MOZAIC · VoxCeleb2 | Theo thứ tự V0A0 / V1A0 / V0A1 / V1A1 là 30.028 / 61.802 / 15.014 / 30.901. Tổng 137.745 clip. | Chọn một clip mỗi nhãn cho từng cặp đủ bốn biến thể, giữ nguyên split theo người. Phân biệt bản gốc và bản vocoder đối chứng. Small gồm 16.995 clip, dùng chung kho video của bộ đầy đủ khoảng 38 GB. Có điều kiện truy cập học thuật. [Thông số và quyền sử dụng](https://huggingface.co/datasets/vector-institute/Mozaic) |
| AV-Deepfake1M · mở rộng | 286.721 gốc và 860.039 có sửa, 2.068 người. Có bốn nhãn, cần đếm từng nhóm trong metadata nhận được. | Có trường `modify_type`, `original`, mốc sửa riêng hình và giọng. Phù hợp đánh giá định vị trên quy mô lớn. Cần ký EULA. [Bài báo](https://arxiv.org/html/2311.15308v2) · [Hướng dẫn](https://github.com/ControlNet/AV-Deepfake1M) |
| FakeAVCeleb · nguồn đề xuất trong ENG03 | 500 gốc và 19.500 giả theo bảng chính thức, tỷ lệ 1:39. | Dùng đối chiếu với thiết kế gốc hoặc kiểm thử ngoài miền sau khi kiểm trùng người và nguồn. Xin qua biểu mẫu của nhóm tác giả. [DASH Lab](https://github.com/DASH-Lab/FakeAVCeleb#access-request-form) |

LAV-DF, MOZAIC và AV-Deepfake1M đều liên quan tới VoxCeleb2. Khi đánh giá chéo bộ, đối chiếu mã người và clip nguồn để phát hiện trùng lặp trước khi gọi tập đánh giá là độc lập. [LAV-DF](https://arxiv.org/pdf/2305.01979) · [MOZAIC](https://vectorinstitute.github.io/mozaic/) · [AV-Deepfake1M](https://arxiv.org/html/2311.15308v2)

## Giọng Việt và đối chứng âm thanh

| Bộ | Số lượng và mức cân bằng | Quyết định sử dụng |
|---|---|---|
| RADAR 2026 · VI | **7.000 thật / 6.438 giả**, tổng 13.438 câu, 52,1% / 47,9%. Thời lượng tương ứng khoảng 8,06 và 8,98 giờ. | Giữ làm đánh giá tiếng Việt sau khi chốt mô hình. Bản phát hành công khai CC BY 4.0, gói FLAC eval đa ngôn ngữ 8,8 GB. Tập dev chỉ có tiếng Anh. [Zenodo](https://zenodo.org/records/22110815) |
| SEA-Spoof · vi | Thẻ dữ liệu ghi 81.020 câu tiếng Việt. Tỷ lệ 46,73% thật của toàn kho áp dụng cho mọi ngôn ngữ gộp chung. Bảng 1 VietPrism ước tính riêng tiếng Việt khoảng 26 nghìn thật và 55 nghìn giả. | Ưu tiên xin quyền để train M2, chọn số lượng mỗi lớp sau khi kiểm bản nhận được. Có transcript và âm thanh 16 kHz. Tác giả yêu cầu liên hệ trước khi đăng ký trên Hugging Face. [Thẻ dữ liệu](https://huggingface.co/datasets/Jack-ppkdczgx/SEA-Spoof) · [Thống kê chéo](https://arxiv.org/html/2609.30005v1) |
| VSASV · tiếng Việt | Bài báo ghi khoảng 164 nghìn thật và 174 nghìn spoof trên toàn bộ dữ liệu. Riêng phần train công bố có 132.424 thật, 37.292 đổi giọng và 23.320 phát lại. | Tác giả báo bản tải thiếu dữ liệu. Đếm lại sau khi chấp nhận điều kiện truy cập. Nếu đích là đổi giọng, tách replay và nhiễu đối kháng ra khỏi nhãn giả giọng. [HuSTeP](https://huggingface.co/datasets/hustep-lab/VSASV-Dataset) · [Bài báo, bảng 2](https://www.isca-archive.org/interspeech_2024/hoang24b_interspeech.pdf#page=3) |
| VoiceSpoof-VN | Hơn 71.000 câu, 262 người. Trang dự án chưa nêu tỷ lệ từng lớp. | Nguồn bổ sung có liên kết Drive, dùng cho nghiên cứu phi thương mại. Tách nhóm TTS, đổi giọng và biến đổi tín hiệu trước khi chọn mẫu. [Kho tác giả](https://github.com/coronatusvi/ASVspoof2025_VN) |
| VietPrism | 403.941 câu thật, khoảng 1,29 triệu câu tổng hợp. Có cặp cùng người và cùng lời. | Có thể chọn một bản giả cho mỗi câu gốc có đối ứng để đạt 1:1, phân tầng theo vùng giọng và hệ tổng hợp. Đã xác minh bài báo, còn thiếu địa chỉ tải dữ liệu chính thức. [Bài báo](https://arxiv.org/html/2609.30005v1) |
| FoR · tiếng Anh | Bản **for-norm** được tác giả cân bằng theo lớp và giới tính. | Phương án dự phòng cho M2 khi chờ quyền tiếng Việt. Các bản for-2sec và for-rerec có quan hệ với bản chuẩn, cần giữ cùng nguồn trong một split. [York University](https://bil.eecs.yorku.ca/datasets/) |
| ASVspoof 2019 LA · tiếng Anh | Train có 2.580 thật và 22.800 giả, lệch khoảng 1:8,84. | Dùng cho đối chứng theo ENG03. Có thể cân batch train theo lớp và mã tấn công, giữ giao thức eval. [Nguồn dữ liệu](https://www.asvspoof.org/index2019.html) · [Giao thức bảng 5](https://www.asvspoof.org/asvspoof2019/asvspoof2019_evaluation_plan.pdf#page=13) |

### RADAR 2026 · tải và chọn đúng lát cắt tiếng Việt

1. **Nguồn chính thức.** Gói eval đa ngôn ngữ chứa FLAC, dung lượng khoảng 8,75 GB nén. Lấy thêm hai tệp nhãn và ngôn ngữ. Gói dev của RADAR chỉ có tiếng Anh. [Zenodo](https://zenodo.org/records/22110815) · [Tải eval](https://zenodo.org/records/22110815/files/RADAR2026-eval.tar.gz?download=1) · [Nhãn](https://zenodo.org/records/22110815/files/label_RADAR2026-eval.txt) · [Ngôn ngữ](https://zenodo.org/records/22110815/files/lang_RADAR2026-eval.txt)
2. **Dùng ngay trên Kaggle.** Bản cộng đồng `llnhins/radar2026-all` v1 có 102.725 tên FLAC eval khớp tập ID Zenodo, trong đó đủ 13.438 ID tiếng Việt. Hai tệp metadata ngôn ngữ và nhãn khớp từng byte với Zenodo. Phép kiểm duyệt danh mục ZIP và hai tệp metadata. Tính toàn vẹn của từng FLAC cần được xác minh khi giải mã. Bản Kaggle có tên gần giống `huynguyn67/radar2026` chứa ảnh tín hiệu vô tuyến, thuộc bài toán khác. [Bản audio trên Kaggle](https://www.kaggle.com/datasets/llnhins/radar2026-all)
3. **Lọc VI.** Ghép `lang_RADAR2026-eval.txt` và `label_RADAR2026-eval.txt` theo mã câu, lấy `VI`, rồi tìm `<id>.flac` trong `RADAR2026-eval/flac/`. Đếm một lần mỗi câu theo nhãn toàn câu, kể cả câu có nhiều đoạn. Kết quả kiểm đếm là **7.000 thật, 6.438 giả**, tổng khoảng **17,04 giờ**. Giữ tập này cho lần đánh giá nhánh tiếng sau khi cố định model và ngưỡng.

## Đối chứng nhánh hình

| Bộ | Phân bố và cách dùng | Truy cập |
|---|---|---|
| WildDeepfake | 3.805 chuỗi mặt thật và 3.509 chuỗi giả theo bảng so sánh, xấp xỉ 52/48. Kho ảnh theo chuỗi phù hợp kiểm tra M1 sau khi bổ sung bộ đọc ảnh. | Xin quyền qua email học thuật theo [kho tác giả](https://github.com/xingjunm/wild-deepfake). [Bảng thống kê](https://arxiv.org/pdf/2204.06228#page=2) |
| FaceForensics++ | Bộ chuẩn gồm 1.000 video gốc và 4.000 bản sửa bằng bốn phương pháp. Trong train chọn một bản sửa cho mỗi bản gốc đủ cặp, phân bổ đều các phương pháp và cùng mức nén. | [Biểu mẫu và hướng dẫn](https://github.com/ondyari/FaceForensics) · [Bảng thống kê](https://arxiv.org/pdf/2204.06228#page=2) |

## Đưa dữ liệu vào pipeline

1. **Chốt đầu vào.** Video hai nhãn dùng [inventory](../training/inventory.example.csv) với `y_v` cho hình, `y_a` cho giọng. Ghi nguồn, người gốc, người bị thay mặt và người cho giọng. Đọc nhãn từ metadata. Giữ audio rời và chuỗi ảnh trong luồng đánh giá một kênh. [Pipeline hiện tại](../training/pipeline.py) cần video và cả hai nhãn, nên cần bổ sung bộ đọc dữ liệu cho các nguồn đơn kênh. Để trống kênh chưa biết bên ngoài manifest hai nhãn.
2. **Chia trước khi cân.** Tôn trọng test chính thức. Nếu nguồn đã có train/val/test, dành nhóm độc lập trong train cho calibration. Nếu tự chia, dùng tỷ lệ mục tiêu 60/15/10/15 theo người và nguồn cho train/validation/calibration/test. Đếm lại theo clip sau khi lọc tệp hỏng, mất tiếng hoặc thiếu mặt.
3. **Chọn cách cân theo đích học.** Đề xuất hai cách lấy mẫu từ cùng phần train. Số bên dưới là mục tiêu thử nghiệm, tùy số nhóm và mẫu hợp lệ.

| Mục tiêu | V0A0 gốc | V1A0 chỉ sửa hình | V0A1 chỉ sửa giọng | V1A1 sửa cả hai | Kết quả |
|---|---:|---:|---:|---:|---|
| Học từng nhánh M1/M2 | 1.000 | 1.000 | 1.000 | 1.000 | Với từng nhãn hình hoặc tiếng, có 2.000 thật và 2.000 giả |
| Học Fusion M3/M4 theo y_v OR y_a | 1.500 | 500 | 500 | 500 | 1.500 gốc và 1.500 có ít nhất một kênh bị sửa |

4. **Đánh giá.** Để nguyên phân bố tập hiệu chuẩn và test. Báo macro-F1, recall từng nhóm, số clip bị loại, EER nhánh giọng và Brier của Fusion. Khi so sánh các mô hình, dùng chung tập test và cùng định nghĩa nhãn.
5. **Đối chứng tiếng Việt.** Chưa xác minh được bộ video tiếng Việt có đủ bốn nhãn và quyền nghiên cứu rõ. Dùng RADAR cho giọng, bổ sung video Việt có đồng thuận để kiểm cả hình lẫn giọng. Tập 40 họ tình huống × 4 biến thể trong ENG03 phục vụ kiểm tra hướng dẫn hành động, tách khỏi tập học P1.

## Thứ tự train trên Kaggle

### 1. Gắn mã và dữ liệu

Nhập notebook ENG03, bật một GPU cho các bước Deep Learning và trích xuất. Dùng **Add Input** để gắn LAV-DF Balanced v1 cho vòng thử. Gói mã mà notebook tự tìm có `training/` và `example/probe.mp4` cạnh nhau. Trong repo, clip mẫu nằm ở `tests/fixtures/example/probe.mp4`. Khi dùng trực tiếp repo trên Kaggle, đặt `TRAIN` và `CLIP` trong ô cấu hình theo đường dẫn thật. Kiểm tra FFmpeg, FFprobe và các thư viện đã import trong ô này. Notebook mặc định chạy demo với cả hai cờ train/fit tắt. [Notebook Kaggle](../training/ENG03_Kaggle_v4.4.ipynb)

### 2. Chuẩn bị manifest và khóa split

Đọc nhãn từ `metadata.json`, ánh xạ `modify_video → y_v` và `modify_audio → y_a`. Gom biến thể theo `original`, dùng `file` cho clip gốc và bổ sung mã người khi có ánh xạ. Với bản Kaggle, đổi `dev` thành `validation` và dành nhóm từ train cho `calibration`. Khi chuyển sang bản đầy đủ, dùng split của tác giả và tạo manifest mới. Giữ test chính thức để chấm sau khi đã khóa cấu hình. Các lệnh train và fit hiện tự tính số liệu test, nên khi đang chỉnh pipeline hãy dùng tập test phát triển tạm từ các nhóm phát triển độc lập với test chính thức. [Ví dụ manifest](../training/manifest.example.csv) · [Quy tắc đọc manifest](../training/pipeline.py)

Header bắt buộc là `clip_id,path,group_id,split,y_v,y_a`. Trên Kaggle, nếu gắn trực tiếp bản Balanced chỉ có metadata nguồn, hãy tạo thư mục dữ liệu thực nghiệm trong `/kaggle/working`, chép các clip được chọn vào đó và đặt `manifest.csv` cạnh thư mục clip. Có thể dùng một Kaggle Input đã chuẩn bị sẵn cả manifest lẫn clip nếu điều kiện dữ liệu cho phép. Cột `path` trỏ tương đối từ thư mục chứa CSV tới clip bên trong thư mục đó. Mỗi tập cần có đủ lớp 0 và 1 theo đích đang train sau khi lọc kênh.

### 3. Chạy pretrained M1C và M2B để tạo cache

Trong ô cấu hình của notebook, điền `MANIFEST` bằng đường dẫn manifest đã kiểm, đặt `USE_PRETRAINED=True`, `RUN_TRAINING=True`, `RUN_FUSION=True` và `NAMES=['M0', 'M1A', 'M2A']`. Thêm `'M1B'` vào cuối danh sách nếu cần so sánh transfer learning. Giữ cùng `FPS` khi trích xuất và thử suy luận bằng report của run đó.

Chạy ô tải tài sản pretrained và ô trích xuất. Kiểm `CACHE/index.json` để đếm các chế độ có mặt, có tiếng và thiếu kênh. Kiểm `CACHE/scores.csv` theo split và bốn nhóm nhãn, vì bảng điểm chỉ ghi clip còn đủ cả hai kênh. Chạy vài chục clip để ước lượng dung lượng cache trước khi dùng cả bản Balanced. [Chi tiết extract](../training/README.md)

### 4. Train M0 → M1A → M2A → M1B tùy chọn

Chạy ô **Mô hình đơn kênh**. Thứ tự trong `NAMES` là thứ tự notebook chạy. Lưu `train_report.json` cho từng model và `best.pt` cho các model Deep Learning. M0 lưu tham số trong báo cáo. Nếu chạy từng model bằng hàm `call` đã tạo trong ô cấu hình, có thể dùng các lệnh sau trong một ô Python thay cho vòng lặp của notebook. Dùng thư mục đầu ra mới khi chạy lại.

```python
call("train.py", "--model", "M0", "--cache", CACHE, "--out", BASE / "M0", "--device", "cpu")
call("train.py", "--model", "M1A", "--cache", CACHE, "--out", BASE / "M1A",
     "--epochs", 25, "--batch", 2, "--accumulate", 4, "--patience", 5)
call("train.py", "--model", "M2A", "--cache", CACHE, "--out", BASE / "M2A",
     "--epochs", 25, "--batch", 2, "--accumulate", 4, "--patience", 5)
# Tùy chọn. Thêm trọng số ImageNet cho EfficientNet-B0 khi chạy.
# call("train.py", "--model", "M1B", "--cache", CACHE, "--out", BASE / "M1B",
#      "--epochs", 10, "--tune", 5, "--batch", 2, "--accumulate", 4, "--patience", 5)
```

### 5. Fit M3 và M4 rồi đánh giá trên LAV-DF

Chạy ô **Fusion học trên điểm Xception và AASIST-L** sau khi đã có `scores.csv`. Một lần gọi `fit` tạo cả M3 lẫn M4. Chọn cấu hình theo validation, hiệu chuẩn trên calibration rồi giữ nguyên khi chấm test. Nếu làm thủ công trong notebook ở bước này, chạy cặp lệnh dưới đây thay cho ô Fusion.

```python
call("pipeline.py", "fit", "--cache", CACHE, "--out", BASE / "fusion")
call("evaluate.py", "--cache", CACHE, "--report", BASE / "fusion" / "fusion_report.json",
     "--out", BASE / "paired_test.json")
```

### 6. Train nhánh tiếng Việt với SEA-Spoof ở một run riêng

Sau khi có quyền, nạp audio tiếng Việt và nhãn từ SEA-Spoof. Giữ test của nguồn ngoài tập học, chia validation/calibration theo người hoặc nguồn, cân hai lớp trong train rồi dùng cùng tiền xử lý 16 kHz và Log-Mel của M2A. Có thể thử fine-tune từ checkpoint M2A của LAV-DF như một cấu hình riêng. Notebook và CLI hiện cần bộ đọc audio rời cho SEA-Spoof, và `train.py` chưa có cờ nạp checkpoint để fine-tune M2A. Vì vậy phần này cần triển khai trước khi chạy. Baseline LAV-DF ở bước 1–5 chạy độc lập. [SEA-Spoof · schema và split](https://huggingface.co/datasets/Jack-ppkdczgx/SEA-Spoof) · [Vị trí phát triển nhánh âm thanh](../dl/audio/README.md)

### 7. Đánh giá ngoài bộ train

Chốt checkpoint, tiền xử lý và ngưỡng trước khi chạy MOZAIC và RADAR 2026 · VI. Dùng MOZAIC để chấm bốn nhóm hình/tiếng sau khi kiểm trùng người và nguồn. Dùng RADAR sau khi có đường suy luận audio rời để so M2A gốc với M2A bổ sung tiếng Việt trên cùng tập câu. Lưu manifest/hash, seed, cấu hình FPS, báo cáo train và kết quả test cùng mã phiên bản. [Runbook pipeline](../specs/research-runbook.md)
