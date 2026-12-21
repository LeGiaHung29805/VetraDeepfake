# 007 · Ca duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M007](../metrics.md#m007) · [60 ca](../examples.md)

Kiểm một cặp V2 và V3 cùng đầu vào. Chỉ thay cờ bật EXPLAIN với cùng quyền và dữ kiện. Hành động và P1 phải bất biến. Chạy thêm hai tab, thẻ bị rút, câu trả lời đến sau xóa, Q08 chọn sai và lỗi dịch vụ. Ghi cả ca không đủ điều kiện vào mẫu số phù hợp.

**Phản ví dụ cần chạy thêm** · Cặp khác quyền, ca không có mẫu số, trùng nhóm và chênh lệch kết quả giữa hai người chấm.

[Tra tình huống](../examples.md) · Chạy `python specs/agent/validate_review.py` từ gốc dự án để kiểm tra mẫu. Ghi kết quả quan sát riêng sau khi có triển khai.

## R8 · Kiểm thủ công

Mở [nhóm MEETING](benign.md), so yêu cầu thông thường với thúc ép. Đối chiếu [A14 và A03](independent.md) qua đầu vào rồi mới mở phiếu mô phỏng. Chuyển một biến thể sang tập khác trên bản thử phải bị từ chối.

[Tái kiểm từ thư mục gốc](../validation.md).
