# 007 · Kế hoạch kiểm chứng

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M007](../metrics.md#m007) · [60 ca](../examples.md)

1. Khóa kịch bản, nhãn độc lập, phiên bản và tiêu chí chặn. Chốt đầu vào cases, labels, scorecard và quyền truy cập với người phụ trách.
2. Chạy đối chứng ghép cặp, phân nhóm và chấm mù. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Xuất báo cáo lỗi, chi phí, CI và quyết định tiếp tục hoặc quay về cục bộ. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

## Trước khi mở thử nghiệm

Cặp khác quyền, ca không có mẫu số, trùng nhóm và chênh lệch kết quả giữa hai người chấm. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M007](../metrics.md#m007), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** So V0–V3 theo tài liệu 10. Chạy kb_replay và đo trên cùng nhóm, công bố số hồ sơ 0 lượt, 1 lượt và số vi phạm. Tách các phép thử EE1 sau phần nền.

## R8 · Thứ tự và phụ thuộc

Rà mã luật với QA trước khi kiểm văn bản. Người giữ tập khóa nhóm và nhãn sau pilot, chạy cặp trên snapshot đã duyệt, sau đó mới mở kết quả. Hủy phép so khi lộ nhãn, thay quyền hoặc khác P1. Duy trì phiên bản cục bộ trong lúc phân tích sai lệch.
