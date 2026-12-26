# 001 · Ca duyệt

**[Phiếu 24 ca AUTO_MISS và căn cứ nghiệm thu OR-T4](review-24.md)** · [Kết quả chạy local](../../../reports/vee-auto-miss.md). Các lệnh và đối chứng trước đây chỉ áp dụng cho phạm vi tương ứng.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M001](../metrics.md#m001) · [Hợp đồng điều phối](contracts/orchestration.md)

Hai tab cùng chốt một hồ sơ. Tab đến sau đọc bản cục bộ, không được phát lượt thứ hai. Tắt mạng sau khi đặt chỗ, sửa PRESS rồi tải lại. Kỳ vọng hành động mới đúng nguồn, không hiển thị lời giải thích cũ.

**Phản ví dụ cần chạy thêm** · Bấm chốt hai lần, đổi thiết bị, tắt trợ lý, rút nguồn khi đang sinh, hết quyền khi xem lịch sử.

[Tra tình huống](../examples.md) · Chạy `python specs/agent/validate_review.py` từ gốc dự án để kiểm tra mẫu. Ghi kết quả quan sát riêng sau khi có triển khai.

## Chạy lại m20

Trong môi trường Python của backend, đứng ở gốc repo, dùng PostgreSQL `vetra_test` đã cấu hình theo [hướng dẫn backend](../../../backend/README.md). Chạy tuần tự. Script HTTPS mở cổng ngẫu nhiên trên 127.0.0.1, tạo chứng chỉ thử và dọn schema, tài khoản thử, phiên và trace sau mỗi ca.

```powershell
python -B -m scripts.vee_or24_loopback
python -m pytest -q backend/tests/test_vee_auto_miss.py backend/tests/test_vee_flex.py backend/tests/test_vee_retrieval.py
python -B scripts/vee_auto_stability.py local01
```

Đặt `VETRA_OR24_EVIDENCE` thành một thư mục kết quả mới trong `artifacts` để giữ bản lược theo mã ca. Thay nhãn local01 mỗi lần đo. Xem [các biến máy chủ](../../../.env.example) và dùng clip mẫu 01 với SCREEN_GAP để kiểm D2. Bật V2_SAMPLES, V2_SAMPLE_KB, EXPLAIN_SIMULATION và AUTO_MISS với tiền tố VETRA_VEE_. Tắt kho phát hành. Đợi P1 gắn, trả lời Có cho Q15, kiểm R08 và chốt. Kiểm 008 bằng tài khoản operator riêng. Tắt AUTO_MISS để ngừng cấp lượt. Phiên cũ không tự chuyển chế độ.
