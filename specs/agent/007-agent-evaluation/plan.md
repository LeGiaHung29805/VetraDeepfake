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

## Thứ tự đề xuất sau T007-4

| Bước | Đầu ra cần kiểm trước khi đi tiếp |
|---|---|
| 1. Kiểm lỗi bắt buộc trên mẫu | [OR-A01](local-regression.md#pause-kb) đã qua kiểm cục bộ [T001-5/6](../001-agent-orchestration/tasks.md#or-a01). Đã [đối chiếu N1–N3 của 002](../../../reports/vee-ml0-dev.md) trên bộ phát triển. Còn 36 ca quyền ở hợp đồng của 005. Giữ các lỗi mở trong biên bản. |
| 2. Chuẩn bị song song, trước khi mở tập kín | T007-1 và T007-R8-1/2 khóa quyền, nhóm, cỡ mẫu từng lớp và nhóm, mốc đủ căn cứ, đáp án, bản ghim, phép so và ngưỡng. Hai người chấm mù, người thứ ba phân xử. Dùng [giao thức độc lập](independent.md). Thiếu quyền hay giao nhóm thì dừng phần liên quan. |
| 3. Đo V2 | T007-2 và T007-R8-3 tách mã chuẩn khỏi đầu vào ML0. Chạy đối chứng tắt kho, R7, R8 trên cùng hồ sơ đã sao tách theo quyền. Đo riêng hội thoại tự nhiên, thao tác trợ năng và hiểu đúng. |
| 4. Quyết định | T007-3 báo từng thành phần theo nhóm, số đăng ký, đã đo, thiếu và lý do, CI theo cụm, lỗi chặn và phương án quay lui. Chỉ so V2/V3 khi được duyệt riêng. Giữ V2 cục bộ nếu còn thiếu bằng chứng. |

Với mỗi cơ hội PAUSE, giữ mã việc và mốc bằng chứng đầu tiên, hành động ngay mốc đó và hành động cuối. Chỉ chấm phần thông tin có tại từng mốc. Nếu câu phát sai phạm vi, không dùng đáp án của câu chuẩn. Báo số thiếu đầu ra theo nhãn, tính thiếu trên ca dương vào FN của M001-06. Không dùng macro F1 chỉ trên phần trả được để kết luận đạt cho toàn bộ tập.

Đầu ra của bước này là đặc tả nghiệm thu. Không thay quyền dữ liệu, ngưỡng đã duyệt, mẫu JSON, UI hay API hiện tại. Đề xuất tạo bộ nhãn R8 riêng cần schema và kiểm thử tương ứng khi triển khai.
