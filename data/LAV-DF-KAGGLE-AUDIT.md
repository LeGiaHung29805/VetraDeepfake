# Kiểm định LAV-DF Balanced Subset trên Kaggle

Kiểm tra bản v1 ngày 17/12/2026. Kho ZIP có **18.212 MP4** và hai tệp JSON. Dung lượng ZIP là **3.230.478.949 byte**. Đã đối chiếu tên tệp trong thư mục trung tâm của ZIP với toàn bộ bản ghi `metadata.json` và kiểm CRC-32 của tệp metadata. Mỗi video khớp đúng một bản ghi. [Bản Kaggle](https://www.kaggle.com/datasets/sohailasaberi/lav-df-balanced-subset)

## Phân bố nhãn

Dùng `modify_video` làm `y_v` và `modify_audio` làm `y_a`. Một clip được xem là có can thiệp khi ít nhất một trong hai nhãn bằng 1.

| Split | V0A0 · cả hai gốc | V1A0 · chỉ sửa hình | V0A1 · chỉ sửa tiếng | V1A1 · sửa cả hai | Tổng |
|---|---:|---:|---:|---:|---:|
| train | 5.313 | 1.747 | 1.800 | 1.766 | 10.626 |
| dev | 2.067 | 653 | 681 | 733 | 4.134 |
| test | 1.726 | 546 | 583 | 597 | 3.452 |
| **Tổng** | **9.106** | **2.946** | **3.064** | **3.096** | **18.212** |

- **Toàn clip và Fusion.** 9.106 clip gốc và 9.106 clip can thiệp, đúng 50/50 trong từng split trước khi lọc chất lượng.
- **Bốn nhóm.** Tỷ lệ 50,0% / 16,2% / 16,8% / 17,0%. Ba nhóm can thiệp gần đều nhau.
- **Nhánh hình.** 12.170 clip gốc và 6.042 clip sửa hình, tương ứng 66,8% / 33,2%.
- **Nhánh tiếng.** 12.052 clip gốc và 6.160 clip sửa tiếng, tương ứng 66,2% / 33,8%.

## Chia tập và độ tin cậy của nhãn

- Dùng `original` cho clip sửa và `file` cho clip gốc để tạo 15.085 nhóm nguồn theo đường dẫn trong metadata. Không thấy nhóm nguồn trùng giữa train/dev/test, kể cả khi so tên tệp gốc. Không thấy hai video có cùng cặp CRC-32 và kích thước trong chỉ mục ZIP. Các phép kiểm này dựa trên định danh tệp được cung cấp.
- Bản v1 thiếu mã người và mã video VoxCeleb2 gốc. Bài báo LAV-DF mô tả split theo danh tính cho bộ đầy đủ. Metadata của bản Kaggle cho phép kiểm trùng đường dẫn gốc, còn xác nhận độc lập theo danh tính cần ánh xạ nguồn bổ sung. [Bài báo §3.3](https://arxiv.org/pdf/2305.01979#page=5)
- Chỉ 13 nhóm nguồn chứa đủ bốn nhãn, trong đó train có 8 nhóm. Phù hợp cho so sánh điểm của nhiều mô hình trên **cùng tập clip**. Thí nghiệm cần đủ bốn phiên bản của **mỗi video gốc** có ít cặp hơn nhiều.
- Metadata ghi cả hai kênh cho 18.212 clip, thời lượng từ 3,072 đến 19,968 giây. Tất cả có số khoảng `fake_periods` khớp `n_fakes` và các khoảng đều nằm trong thời lượng clip. SHA-256 của `metadata.json` là `35e2f19f4ca0db51e9dd2770d2d88ce3563eb8654c65eb19c9762620b3b6ec76`.
- Đã tải mẫu 48 video bằng seed 44, gồm 4 clip cho mỗi tổ hợp split và nhãn. Cả 48 khớp CRC-32 và giải mã trọn hai kênh bằng FFmpeg. Mẫu đều là H.264 224 × 224 ở 25 fps và AAC 16 kHz. Độ phủ bộ phát hiện mặt, độ phủ cửa sổ tiếng và kết quả huấn luyện cần được đo ở vòng thực nghiệm.

## Áp dụng cho VetraDeepfake

| Mô hình | Đánh giá và cách dùng |
|---|---|
| M0 · metadata | Dùng được để đo thiên lệch. Trong train, thời lượng trung vị clip gốc là 6,21 giây, còn ba nhóm sửa nằm trong khoảng 7,55–7,94 giây. M0 có thể khai thác thời lượng hoặc bitrate, nên đọc điểm M0 như tín hiệu kiểm tra dataset. |
| M1A/M1B · hình | Có nhãn `y_v`. Cân lớp trên train theo `y_v`. Với lưới mốc danh nghĩa của code, 798/6.042 clip sửa hình (13,2%) không có mốc lấy mẫu 2 fps nào rơi vào đoạn bị sửa. Lưới 5 fps chạm đoạn trong cả 6.042 clip theo metadata, còn độ phủ thực tế phụ thuộc giải mã và phát hiện khuôn mặt. |
| M2A · tiếng | Có nhãn `y_a`. Cân lớp trên train theo `y_a`. Mã huấn luyện hiện lấy một cửa sổ ngẫu nhiên và gán nhãn toàn clip, nên với clip giả ngắn cửa sổ có thể chứa toàn tiếng thật. Dùng `fake_periods` để chọn hoặc gán nhãn cửa sổ khi cần dạy mô hình phát hiện đoạn sửa. |
| M3/M4 · Fusion | Có đủ bốn nhóm và tỷ lệ toàn clip 50/50. Chạy hai bộ trích M1C/M2B trên cùng clip và đếm lại sau lọc. `scores.csv` chỉ giữ clip có đủ hai tín hiệu, nên phân bố sau trích xuất có thể thay đổi. |
| XAI và giọng Việt | Dùng `fake_periods` để chấm căn cứ theo thời gian. Dữ liệu tiếng Anh dành cho thí nghiệm chính. Đánh giá giọng Việt trên bộ riêng. |

Giữ test công bố. Đổi `dev` thành `validation` và tách `calibration` từ train theo nhóm nguồn, ưu tiên dùng mã người khi có ánh xạ. Manifest cần hai nhãn và bốn tập `train`, `validation`, `calibration`, `test`. Giữ phân bố gốc của validation/calibration/test. Nếu cần cân bốn ô để học M1/M2, train gốc có tối đa 1.747 clip mỗi ô, tổng 6.988 trước khi tách calibration và lọc chất lượng. Với M0/M3/M4, giữ cân bằng theo nhãn toàn clip và báo sai số từng ô. [Định dạng manifest](../training/pipeline.py) · [Mã huấn luyện](../training/train.py)

**Kết luận.** Có thể chọn bản 3,23 GB làm tập huấn luyện chính cho vòng thực nghiệm đầu tiên của M0, M1A/M1B, M2A và M3/M4. Trước khi dùng kết quả làm số liệu khóa luận, cần hoàn tất kiểm tra danh tính hoặc ghi rõ giới hạn, báo độ phủ sau trích xuất và xác nhận điều kiện sử dụng. Kaggle hiển thị CC BY-ND 4.0 ở trường giấy phép trong khi phần mô tả ghi CC BY-NC 4.0. Đối chiếu điều khoản của nhóm phát hành LAV-DF trước khi chia sẻ lại dữ liệu. [Điều khoản LAV-DF](https://github.com/ControlNet/LAV-DF/blob/master/TERMS_AND_CONDITIONS.md)
