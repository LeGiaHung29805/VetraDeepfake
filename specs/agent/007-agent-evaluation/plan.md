# 007 · Kế hoạch kiểm chứng

**[Kết quả V1 và cách tái lập](../../../reports/vee-v1.md#tái-lập-không-gọi-lại-nhà-cung-cấp)** · 644 câu tự soạn không trùng sau chuẩn hóa. 450 câu có vector, 94 câu đối chiếu phạm vi và 100 câu ngắn qua HTTP. Các ca sinh lấy từ các tập đó. Không cộng thêm 29 ca vào số câu. Giữ mốc đo `63649d6` và `ec59bb5`, tách các phép kiểm phần sửa sau đo. Quyết định tiếp theo dựa trên [đánh giá độc lập](independent.md), chưa dùng cho kết luận thí điểm.

## Đối chứng Gemini

[Đề xuất sau ba lượt](spec.md#vee-và-gemini) · Ưu tiên trả lời hai câu hỏi. Khi cùng nguồn, người đọc có lợi gì từ bước sinh? Khi cùng dữ kiện, cách tìm nào tăng số ca có đủ nguồn đúng? Thử riêng từng thay đổi để giải thích được chênh lệch.

| Phép thử | Cố định và thay đổi | Đầu ra để quyết định |
|---|---|---|
| Chẩn đoán trên DEV_ONLY | Giữ [hai câu K07](../006-agent-response-templates/spec.md#đối-chứng-k07-đề-xuất), sau đó dùng cả 16 VERIFY. So hướng dẫn cục bộ, trích nguyên văn và chọn mã câu. | Mỗi lần thử ghi câu, kết quả, nguyên nhân, độ trễ, số token có số đo và chi phí. Xác định câu nào lỗi lặp và lỗi nào chỉ liên quan dịch vụ. |
| Truy hồi có nhãn | Tách người soạn nhãn khỏi bộ chọn. Dùng tập nhiều nguồn, không đáp án và nguồn gần đúng theo [kế hoạch 005](../005-agent-knowledge-base/plan.md#so-sánh-bộ-tìm-nguồn). | So từng cặp cùng đầu vào. Báo số câu được thêm, mất đi, đủ toàn bộ nguồn và từ chối đúng. Không chọn cấu hình bằng tập kín. |
| Chất lượng với người xem | Khi có quyền và đủ mẫu, ẩn tên hai bản, đảo thứ tự, cùng hành động và nguồn. Người xem tự nêu bước kế tiếp trước khi xem đáp án. | Tách điểm đúng nguồn của người chấm khỏi mức hiểu của người xem. Báo theo nhóm và toàn tập, giữ cả hòa, lỗi, thiếu và từ chối. |

**Cách chạy đề xuất** · Trên DEV_ONLY, dùng ít nhất ba khung giờ cho mỗi biến thể trực tiếp, luân phiên thứ tự hai phương án trên từng mã câu. Cùng mô hình, máy, khoảng cách gửi và bộ tài liệu. Mỗi tổ hợp mã câu, phương án và lần lặp chỉ chạy một lần trong bộ giáo dục, tách khỏi ngân sách hồ sơ. Khóa trước số lượt tối đa và trần chi phí, dừng khi chạm trần hoặc lỗi quyền. Giữ mọi lượt lỗi, không bù bằng lần thành công. Cỡ mẫu xác nhận phải tính riêng theo [giao thức độc lập](independent.md). Ba lần lặp không tạo ba người hay ba câu hỏi độc lập.

**Mẫu số** · Tách ca đăng ký, ca có quyền, ca gửi embedding, ca gửi LLM, câu qua kiểm, câu đúng theo người chấm và câu được hiển thị đúng hạn. Tỷ lệ trả đúng kịp thời bằng số ca đúng theo người chấm và hiển thị trước hạn chia cho tất cả ca đủ điều kiện đã đăng ký. Với demo, báo riêng chỉ báo thay thế là qua kiểm nguồn và đầu cuối máy chủ dưới 3 giây. Với hồ sơ, đối chiếu mốc thật của 001. P50 dùng trung vị, P95 dùng quan sát thứ ⌈0,95 × n⌉. Báo từng lượt, gồm cả lỗi và timeout. Không cộng P95 các bước.

**Tái lập** · Theo [dữ liệu 007](data-model.md), ghép theo mã câu, phiên bản dữ liệu và lần lặp. Khóa hash dữ liệu, quyền, nhãn, prompt, bộ kiểm, mô hình, chỉ mục, chế độ lô hoặc trực tiếp, chi phí đơn vị và seed đảo thứ tự. Đếm chỉ mục dùng chung một lần, cộng mọi truy vấn có số đo kể cả khi LLM lỗi. Nếu dịch vụ không trả số token, ghi chi phí chưa biết. Báo riêng chi phí mỗi ca đăng ký và mỗi câu được nhận, kèm độ phủ số đo. Không đưa dữ liệu riêng vào bảng công khai.

**Quyết định** · Chặn nếu sai quyền, đổi P1 hoặc Rule, trì hoãn PAUSE, mất fallback hay vượt ngân sách. So chất lượng bằng khoảng tin cậy 95% ghép cặp theo cụm nguồn. Áp dụng các tiêu chí [M005](../005-agent-knowledge-base/spec.md#điều-kiện-đánh-giá), [M006](../006-agent-response-templates/spec.md#điều-kiện-đánh-giá) và [M007](spec.md#điều-kiện-đánh-giá) đúng tập và đúng phạm vi. Thiếu bằng chứng thì giữ V2. Chưa chọn ngưỡng mới hoặc cấp quyền phát hành.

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
