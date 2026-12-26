# 001 · Kế hoạch kiểm chứng

**Đã duyệt D01–D10 cho localhost** · Đối chiếu [bằng chứng m20](../../../reports/vee-auto-miss.md) và [tầng chạy từng ca](review-24.md). Không gộp kiểm hợp đồng, thử nghiệm giao diện, đo độ trễ và đánh giá độc lập.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M001](../metrics.md#m001) · [Hợp đồng điều phối](contracts/orchestration.md)

1. Ghim phiên bản và quyền. Đánh dấu P1 còn chờ hoặc đã gắn, cho phép cảnh báo sớm. Chốt đầu vào session, budget và quyền truy cập với người phụ trách.
2. Tạo giao dịch idempotent, mô phỏng hai tab, lỗi trước và sau gửi. Lưu đầu vào tổng hợp, kết quả thực tế, kỳ vọng và nguyên nhân sai khác.
3. Đối chiếu API và duyệt riêng khả năng sinh trước khi nối nhà cung cấp. Đánh giá trên bản cố định, báo riêng lỗi mới và nhóm chưa đủ bằng chứng.

Sau khi chủ dự án duyệt [điều phối EXPLAIN](explain.md), triển khai cổng và lượt giả lập local trước. Kiểm đường chốt, dự phòng và thu hồi qua ca EX-01–EX-14, sau đó ghép kiểm đầu ra của 006. Dùng giao thức và cơ chế kiểm quyền của phiên Vee, với phần EXPLAIN có hợp đồng riêng.

[Đợt hoàn thiện Orchestrator](orchestrator.md#lộ-trình-sau-khi-duyệt) có bốn nhóm việc đã duyệt phạm vi. Sau khi [chốt chi tiết](../review-vee-v2.md), kiểm thứ tự P1 và nội dung, dùng 24 tình huống theo nhóm. Đối chiếu nhãn hành động và hiệu lực cảnh báo với 003. Đối chiếu [Risk Policy v1.0](risk-score.md#cách-thẩm-định-trước-khi-dùng) bằng RP01–36. Khi triển khai, dùng cùng snapshot cho B0–B3, tách đường Shadow khỏi luồng người dùng và kiểm H01–12, thu hồi, tắt, replay và phiên cũ tại OR-A26. Kiểm không có đường ghi điểm vào phiên và không đổi quyết định của 003. Thẩm định chuyên gia thuộc mốc sau. So sánh V2, pilot mã câu và AUTO_MISS ghim FLEX_V1. Rà khả năng lưu bản chữ đã kiểm và vô hiệu theo phiên trước khi thay đổi tầng lưu trữ. Báo riêng lượt tra, đặt, giao, hiển thị và thời gian từng luồng. [Bằng chứng EXPLAIN trên local](../../../reports/vee-explain-acceptance.md) giữ làm đối chứng.

## Trước khi mở thử nghiệm

Bấm chốt hai lần, đổi thiết bị, tắt trợ lý, rút nguồn khi đang sinh, hết quyền khi xem lịch sử. Nếu xuất hiện vi phạm quyền, đổi điểm kỹ thuật hoặc không qua [M001](../metrics.md#m001), chặn bản mới và phục hồi bộ tương thích đã duyệt. Luôn áp dụng sổ thu hồi mới nhất. Chưa có bộ được duyệt thì chỉ chạy ngoại tuyến.

**Đối chiếu ENG03 v4.4.** Kiểm đủ 30 cấu hình. Chỉ VERIFY + MISS sau xác nhận đủ điều kiện mới có thể đặt chỗ. Thử timeout, hai tab và lỗi sau khi đặt. Không cấp lại lượt khi sửa hoặc chốt lại.

## Ghép D08–D10 sau khi duyệt

[Phiếu review](../review-rag-llm-ci.md) · Thực hiện theo hàng OR-T1 → OR-T4. Khóa bộ kiểm trước khi viết phần sinh. Áp dụng [quyết định giám sát trong 001](implementation-review.md#một-nơi-điều-phối) xuyên suốt bốn bước.

1. OR-T1 khóa bản chuẩn V2 và m17, dữ kiện, kho và gói diễn đạt. Xác định đường ghi phiên duy nhất, biến thể mất quyền và biên nhận lặp. Chốt cách đối chiếu bằng chứng đã lược.
2. OR-T2 chứng minh quyết định Rule, câu hỏi, PAUSE và tính đầy đủ của tra cứu. Thử HINT không dẫn đến câu mới và mất nguồn quan sát khi PAUSE. Kiểm khả năng biểu diễn từng ý mà chưa giao.
3. OR-T3 nối bản tra hợp lệ với một lượt của hồ sơ gốc. Thử hai tab, rút nguồn, hết hạn trong lúc kiểm nghĩa, mất tiến trình và đối soát trace với giao dịch trước khi nghiệm thu.
4. OR-T4 chỉ đóng khi có đủ bằng chứng của ma trận gốc. Thiếu chuẩn độc lập, môi trường hoặc số đo phải ghi phần còn mở. Đối chiếu giao dịch, lần gọi giả lập và trace từng bước kể cả khi thiếu dữ liệu. Không lấy kết quả của mã cũ thay kết quả bản mới.
