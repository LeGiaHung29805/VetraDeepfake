# LAV-DF Balanced v1 · phát triển V1 và V2

Nguồn [Kaggle](https://www.kaggle.com/datasets/sohailasaberi/lav-df-balanced-subset), dùng riêng cho nghiên cứu học thuật, không phân phối lại. Xem [giới hạn giấy phép](../data/LAV-DF-KAGGLE-AUDIT.md). Mọi source_id trong inventory của run này thuộc cùng nguồn. Chưa có ánh xạ danh tính, chưa thể nghiệm thu tách người.

[Script chia](../training/lavdf_dev.py) gom theo original hoặc file của bản gốc. Sắp xếp rồi xáo trộn 8.808 nhóm train với seed 44, dành 1.101 nhóm cho calibration và 1.101 nhóm cho test tạm. Giữ dev làm validation. Loại hoàn toàn 3.452 clip test công bố. Nhóm theo đường dẫn gốc chỉ xác nhận được trong phạm vi metadata.

| Tập | V0A0 | V1A0 | V0A1 | V1A1 | Tổng |
|---|---:|---:|---:|---:|---:|
| Train | 4002 | 1298 | 1359 | 1324 | 7983 |
| Validation | 2067 | 653 | 681 | 733 | 4134 |
| Calibration | 650 | 223 | 214 | 220 | 1307 |
| Test tạm | 661 | 226 | 227 | 222 | 1336 |

Manifest 14.760 dòng trước lọc. SHA-256 `9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581`. CSV cục bộ chỉ có metadata. Kaggle phiên bản 1 đã xác nhận cùng hash và 14.760 SHA-256 clip khác nhau. Đọc index.json sau extract để đếm số clip thực dùng. Chưa xác nhận quyền phân phối lại.
