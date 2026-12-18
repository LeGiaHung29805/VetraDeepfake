# Tái sử dụng cache LAV-DF trên Kaggle

Đã xác minh ngày 18/12/2026. Ba output phiên bản 1 đều COMPLETE. [Phiên kiểm tra độc lập](https://www.kaggle.com/code/legiahung2908/vetra-verify-cache-2fps) đọc đủ 312 khối. Nạp hình khoảng 9 phút hoặc tiếng khoảng 3 phút 39 giây trong lần kiểm tra. Không cần chạy lại bước tạo cache cho cùng cấu hình.

Chỉ dùng trong tài khoản nghiên cứu riêng tư. Không công khai output hoặc đưa mặt, âm thanh, token hay trọng số vào Git. Đọc [split](../../reports/data-split.md) và kiểm [job V1/V2](https://www.kaggle.com/code/legiahung2908/vetra-lavdf-v1-v2) trước. Không gửi lại job cũ.

## Chọn đúng dữ liệu

- **Fusion M3/M4** dùng index.json và scores.csv trong cùng thư mục output V1/V2 khi job đã hoàn tất. Đối chiếu digest, pipeline_id, manifest rồi chạy pipeline.py fit và evaluate.py trên thư mục đó. Không cần video hoặc GPU.
- **M0, M1A, M2A** dùng đồng thời [phần 0](https://www.kaggle.com/code/legiahung2908/vetra-cache-2fps-0), [phần 1](https://www.kaggle.com/code/legiahung2908/vetra-cache-2fps-1), [phần 2](https://www.kaggle.com/code/legiahung2908/vetra-cache-2fps-2). Đây là output của ba script CPU riêng tư, không phải dataset công cộng. Mỗi phần phải COMPLETE và có vetra-2fps-N.json. Dữ liệu RGB 256 × 256 và cửa sổ float32 16 kHz, không gồm embedding. Không dùng cho FPS khác, test công bố, nguồn khác hoặc SEA-Spoof.

## Chạy lần sau

M1B có [job ImageNet riêng](https://www.kaggle.com/code/legiahung2908/vetra-cached-m1b-imagenet01). Kiểm tra phiên bản 1 và nhật ký trước. Đã đóng gói bằng `python training/package_cached_train.py M1B imagenet01`. Chỉ riêng M1B bật Internet để torchvision tải EfficientNet-B0. Cấu hình 10 epoch đầu phân loại và 5 epoch tinh chỉnh khối cuối. Báo cáo visual_alerts dùng nhãn sửa hình y_v, tách riêng khỏi fusion_alerts. Không tạo lại job cùng tên khi đã có kết quả.

Từ gốc repo với Kaggle CLI đã xác thực, kiểm tra trạng thái trước. Chỉ dùng tên run mới. Ví dụ đóng gói M1A cân lớp như V2, chưa gửi train.

```powershell
foreach ($part in 0,1,2) { kaggle kernels status "legiahung2908/vetra-cache-2fps-$part" }
python training/package_cached_train.py M1A trial01 --balance
```

Kiểm kernel-metadata.json trong artifacts/vetra-cached-m1a-trial01. Giữ is_private=true, kernel_sources đủ ba phần. Khi cần train, chạy `kaggle kernels push -p artifacts/vetra-cached-m1a-trial01`. Dùng M2A cho tiếng, M0 cho metadata, bỏ --balance cho V1. Model mặc định dùng batch 8, accumulate 1, patience 5 và tối đa 25 epoch. Không tự khởi động train khi chỉ kiểm tra cache.

[Reader](../../training/cache_reader.py) kiểm schema, SHA-256 manifest, FPS, phiên bản media.py và SHA-256 dữ liệu sau giải nén. Nó dừng nếu không khớp. Đọc kênh cần học từ ổ tạm qua memmap. Nếu thiếu một phần, kiểm log của phần đó trước. Chỉ khi cần khôi phục mới chạy `python training/package_cache.py` và push riêng thư mục artifacts/vetra-cache-2fps-N gặp lỗi. Khi thay giao thức, dùng tên mới và giữ bản đối chứng.

Sau mỗi lần chạy, ghi version Kaggle, ba phiên bản input, thời gian nạp, thời gian mỗi epoch, AP validation, peak_mib, chênh lệch so với run trước và kết luận vào [nhật ký](../rut_kinh_nghiem/README.md). Không lấy kết quả test để chọn cấu hình.
