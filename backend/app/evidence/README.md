# Chuẩn hóa căn cứ

Mốc [frontend/002-evidence-ui](../../../specs/frontend/002-evidence-ui/spec.md) · [005 tại máy](../../../specs/backend/005-media-evidence/spec.md) đã nối 004, 001, 002 và frontend.

- **Đầu vào:** Kết quả XAI và sự kiện có nguồn hình, âm hoặc lời.
- **Xử lý:** Ánh xạ vào Evidence, kiểm khoảng nửa mở và tham chiếu clip. Ghi nguồn, polarity, quality và cờ minh họa.
- [media.py](media.py) xuất manifest cho chủ hồ sơ. [timeline.py](timeline.py) phân giải đoạn theo request_id, SHA-256, nguồn, thời lượng, khoảng và phiên bản cho cả xác minh và phản hồi. Assessment v4.4 giữ nguyên định dạng.
- **Nghiệm thu:** MANUAL thiếu mốc giữ null; đoạn vượt thời lượng bị chặn.

## Phạm vi hiện hành

Worker ghi đoạn minh họa vào evidence_items trong giao dịch hoàn tất job. Sáu tệp trong [fixtures.json](../analysis/fixtures.json) dùng cùng bảng SHA-256 với 001. Phần mốc có phiên bản riêng để giữ nguyên hash gói mô hình. Mỗi clip v2 có tối đa một đoạn. Mã đoạn thuộc hồ sơ, không dùng chung khi digest trùng. Nếu mốc cũ hoặc không xác định duy nhất, chỉ hiển thị tóm tắt và lý do thiếu. Sự kiện OTP đã ghi ở v1 vẫn dùng được cho chính sách.

## Mở rộng sau 010

Đường đo thật sẽ cần bộ đọc riêng theo bản mô hình và PTS. Hàm `clip_segments` kiểm tra dữ liệu ENG03 trong bộ thử trước khi lưu. Chỉ tạo bản đồ nếu có vùng cắt do bộ trích cung cấp, lớp đích, khung đỉnh, giới hạn, bản mô hình và tài sản đã kiểm digest dẫn xuất. Với cửa sổ che âm, giữ quality và delta cho từng khoảng 200 ms. Không bổ sung mốc mẫu vào kết quả đo. Khi có nhiều đoạn, dùng ID người xem chọn cho phản hồi và giữ liên kết cùng hồ sơ. Cần quyết định lưu media trước khi bổ sung truyền byte, xác thực từng Range và hủy luồng.
