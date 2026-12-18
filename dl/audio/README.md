# M2 phân tích giọng

Mốc [training/002-media-branches](../../specs/training/002-media-branches/spec.md) và [training/003-single-channel-training](../../specs/training/003-single-channel-training/spec.md) · phạm vi cần triển khai.

- **Đầu vào:** Cửa sổ âm 16 kHz, y_a và split.
- **Xử lý:** Huấn luyện M2A trên Log-Mel. Dùng AASIST-L đóng băng trích logit spoof trừ bona fide cho Fusion.
- **Bàn giao:** Checkpoint M2A, z_a và q_a theo clip.
- **Nghiệm thu:** Hai logit 3 và 1 theo thứ tự spoof/bona fide cho z_a bằng 2; mất tiếng được đánh dấu.
