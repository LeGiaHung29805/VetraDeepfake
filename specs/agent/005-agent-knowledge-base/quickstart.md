# 005 · Ca duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M005](../metrics.md#m005) · [Đọc 40 thẻ](catalog.md)

Tra RECOVER + FIRST ở TEST_R3, R4 và R5. Chỉ R4 cho K05. Thu hồi K05 sau khi đã hiển thị phải xóa câu diễn giải liên quan kể cả lịch sử. Rút phản hồi không làm mất quan sát độc lập. Tài liệu chứa lệnh thay đổi điểm phải vào khu cách ly.

**Phản ví dụ cần chạy thêm** · Nguồn mới, trùng, đổi, từ chối, gián đoạn, thu hồi, nội dung có chỉ thị và phản hồi rút đồng ý.

[Tra tình huống](../examples.md) · Chạy `python specs/agent/validate_review.py` từ gốc dự án để kiểm tra mẫu. Ghi kết quả quan sát riêng sau khi có triển khai.

PAY và REFUND_FEE giữ nguyên R06. Mở ba hồ sơ mô phỏng theo [kb_replay](../007-agent-evaluation/samples/kb_replay.json). Kiểm MISS → MATCH → REVOKED, số chỗ đặt 1 → 0 → 0 với V3 đủ điều kiện.

## Local · Chia sẻ màn hình

1. Mở preview localhost, đăng nhập và gửi mẫu **Nhờ chuyển tiền**. Chọn **Chia sẻ màn hình** rồi chọn **Bắt đầu cùng Vee**.
2. Trả lời Q15 **Có**. Kiểm K35 và ba link đối chiếu. Trong **Tự bổ sung ngữ cảnh**, mở **Cập nhật tiến độ chia sẻ màn hình**, trả lời **Đã thực hiện xong**. Kiểm K39 và bộ link cập nhật. Chốt rồi tải lại.
3. Thu hồi trên schema thử hoặc tổ chức thử riêng. Tải lại phiên đã chốt và kiểm phần **Tri thức mô phỏng** biến mất. Quyết định và P1 mẫu còn nguyên. [Ca kiểm API và Chromium](sample-integration.md#nghiệm-thu).

## R8 · Kiểm thủ công

Mở [điều kiện thẻ](release-r8.md). Thử chia sẻ màn hình trước và sau khi thực hiện. Phải phân biệt K35 với K39 và không hiển thị K07. Mở [hàng chờ](gaps.md), kiểm rút một đóng góp làm chủ đề dịch từ 5 còn 4 và ẩn khỏi danh sách biên tập.

[Tái kiểm từ thư mục gốc](../validation.md). · [Nghiệm thu nhóm có quyền K35/K39](authorized-release.md).
