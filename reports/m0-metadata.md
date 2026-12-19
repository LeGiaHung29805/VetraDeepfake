# M0 · Metadata dự đoán được một phần nhãn chỉnh sửa

[Đặc tả](../specs/training/models/M0/spec.md) · [Kế hoạch tái lập](../specs/training/models/M0/plan.md) · [Kaggle V1/V2](https://www.kaggle.com/code/legiahung2908/vetra-lavdf-v1-v2)

M0 hoàn tất lúc 14:38 UTC ngày 17/12/2026 trong V1. V2 dùng lại kết quả này. Ngày 18/12 đã kiểm lại tham số và điểm trên test tạm, không huấn luyện lại. M0 dùng Logistic Regression với nhãn có sửa hình **hoặc** tiếng.

## Dữ liệu và kết quả

LAV-DF Balanced v1, seed 44, `synthetic=false`. Tập test công bố gồm 3.452 clip vẫn được giữ riêng. Xem [bốn ô nhãn và cách chia](data-split.md).

| Tập | Nhóm nguồn | Không chỉnh sửa | Có chỉnh sửa | Tổng |
|---|---:|---:|---:|---:|
| Train | 6.606 | 4.002 | 3.981 | 7.983 |
| Validation | 3.418 | 2.067 | 2.067 | 4.134 |
| Calibration | 1.101 | 650 | 657 | 1.307 |
| Test tạm | 1.101 | 661 | 675 | 1.336 |

| Chỉ số trên test tạm | Kết quả |
|---|---:|
| AP | 66,14% |
| ROC-AUC | 66,59% |
| Macro-F1 tại 0,5 | 62,50% |
| Brier | 0,2293 |
| EER xấp xỉ | 37,20% |

Tại 0,5, M0 phát hiện 415/675 clip bị chỉnh sửa, bỏ sót 260, báo nhầm 241/661 và nhận đúng 420 clip không chỉnh sửa. Tỷ lệ dương là 50,52%. AP cao hơn mức này 15,62 điểm phần trăm.

## Diễn giải

Tất cả 14.760 video có kích thước 224 × 224. Trong bốn biến đầu vào chỉ thời lượng và bitrate ước tính thay đổi. Hệ số sau chuẩn hóa lần lượt xấp xỉ +0,500 và −0,403. Kết quả cho thấy có tín hiệu dự đoán trong thuộc tính tệp. Chưa thể kết luận nguyên nhân hay khẳng định CNN cũng dựa vào tín hiệu này. Cần so riêng từng biến trên validation.

## Bằng chứng kiểm lại

- Đối chiếu `artifacts/vetra-result-1/manifest.csv` với ba chỉ mục trong `artifacts/cache-verified/{0,1,2}/`. Khớp mã clip, nhóm, split, hai nhãn, đủ 14.760 hash clip khác nhau. Không có nhóm nguồn chung giữa các tập. Chưa xác minh độc lập danh tính.
- Đọc `artifacts/vetra-result-1/V1/M0/train_report.json`, kiểm trung bình `log1p` trên train và tái tính điểm với nhiệt độ 0,9332543008 (làm tròn). Năm chỉ số khớp báo cáo với sai số tuyệt đối dưới 10⁻¹⁰. [predict.py](../training/predict.py) trả OK khi nạp JSON bằng CPU trên `tests/fixtures/example/probe.mp4`.
- SHA-256 báo cáo M0 là `a5774cb83a50465832682a1d0a40d920c624be53c4ddf0a228b5afac3ae4f28b`. SHA-256 manifest là `9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581`. Mã pipeline gốc là `e34002a7b6c04b569c19ffd3976ca5f839b9dbbbb792a54e36512e871864f523`. Cache chia phần có thêm tiền tố `scratch-`.
