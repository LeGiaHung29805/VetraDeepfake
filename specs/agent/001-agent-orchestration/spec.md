# Agent 001 · Điều phối một phiên Vee

**[C01–C05 · Mở rộng ngữ cảnh Vee V2](context-v2/spec.md)** · C01–C03 đã có chế độ thử cục bộ, tắt mặc định. C04–C05 có [kết quả thăm dò](../../../reports/vee-context-v2.md). [Hồ sơ minh họa](context-v2/quickstart.md) · [Kế hoạch](context-v2/plan.md) · [Công việc](context-v2/tasks.md).

**[Kiến trúc đã chốt](orchestrator.md#quyết-định-kiến-trúc)** · 001 giám sát ngay trong luồng điều phối Vee V2. Không tách Supervisor riêng. [Review bốn bước và các trường hợp D2](implementation-review.md).

**[Đã duyệt D08–D10](../review-rag-llm-ci.md)** · Làm rõ OR-05 về tính đầy đủ của tra cứu, OR-06/12 về phiên bản và kiểm nghĩa, OR-01–12 về bằng chứng trên đúng commit. Không đổi ưu tiên PAUSE, giao thức phiên cũ hay ngân sách.

**[Tiến độ 23/12 và bằng chứng M001](../metric-review.md#m001)** · API phiên, EXPLAIN giả lập và Shadow đã chạy cục bộ. M001-04 đạt trên mẫu sau khi tách lượt đọc thẻ khỏi PAUSE.

[Đối chứng ENG03_44](../acceptance44.md) · Kiểm trạng thái chờ, hết lượt, đã chốt và PAUSE trước phát câu. Không dùng trạng thái kiểm tĩnh để mở phiên thật.

**ENG03 v4.4 · Một Vee.** Mục tiêu chính là giải thích kết quả phát hiện Deepfake đa phương thức cho clip nói tiếng Việt tối đa 30 giây và 30 MiB. P1 đo can thiệp kỹ thuật. Hành động xác minh dựa trên nội dung và ngữ cảnh. Khi có căn cứ khẩn, hiển thị ngay cả lúc P1 đang chờ. Gắn kết quả kỹ thuật đúng hồ sơ khi sẵn sàng, không suy diễn từ dữ liệu mẫu hoặc chấm lại bằng chat.

**ENG03 v4.4** · [Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M001](../metrics.md#m001) · [Hợp đồng điều phối](contracts/orchestration.md)

Người xem nhận được hướng dẫn ngay cả khi không trả lời câu nào. Một Vee điều phối các bước. Chỉ backend quyết định hành động và quyền tiếp tục.

## Yêu cầu chức năng

1. Sau upload, backend xác thực quyền, kiểm kết quả phân tích, lưu riêng P1, phiên bản, chất lượng từng kênh và lý do thiếu. Trạng thái đang phân tích hoặc lỗi kỹ thuật không được biến thành điểm 0. Không chạy lại mô hình khi người xem bổ sung bối cảnh.
2. Tách từng yêu cầu cùng bên liên quan và mốc thời gian. Dùng 002 chuẩn hóa, 003 quyết định. Hiển thị hành động bằng 006 trước mọi lời hỏi. PAUSE dừng luồng hỏi chủ động ngay. Không chờ tìm thẻ, mạng hoặc phản hồi người dùng.
3. Nếu còn một khoảng trống có ích, 004 chọn tối đa một câu. Cho xem lý do, chọn, bỏ qua, dừng hoặc chốt. Sau xác nhận, rút hoặc hết hạn, tính lại dữ kiện, luật và hướng dẫn liên quan, giữ nguyên lịch sử lượt và P1. Không ghi đè dữ kiện quan sát.
4. Tra 005, dựng 006 cục bộ. MATCH trả mẫu có nguồn, HINT chỉ hỗ trợ chọn câu. Với AUTO_MISS, chỉ VERIFY và MISS/NO_CARD có bằng chứng đọc đủ mới được xét tiếp [các điều kiện đặt lượt](orchestrator.md#điều-kiện-tự-động). Pilot m17 giữ [hợp đồng cũ](contracts/orchestration.md). Tối đa một lần đặt chỗ cho request_id suốt vòng đời. Timeout, tiến trình chết hoặc sai nguồn đều mất lượt. Không tự thử lại.
5. Khi mở lại, trình bày điều thay đổi và điều giữ nguyên. Sau chỉnh sửa dùng câu trả lời cục bộ mới. Người dùng có thể dừng hỏi mà vẫn nhận hướng dẫn. Không tự mở lại câu đã đóng.

## EXPLAIN · Bản giả lập đã duyệt

[Pilot EXPLAIN](explain.md#đối-chứng-explain-sau-khi-chốt) mô tả quyền chọn ở lần chốt đầu cho phiên m17. Phiên mẫu mới có thể ghim AUTO_MISS. [Phiếu duyệt](../review-explain.md) có ca chạy giả lập và các quyết định cần chốt.

## Hoàn thiện Orchestrator · Đã duyệt phạm vi OR-T1–OR-T4

[Phiếu chốt chi tiết](../review-vee-v2.md) · [Hành vi và hợp đồng](implementation-review.md) · [Nghiệm thu 24 ca](review-24.md). [Đối chiếu cục bộ m20](../../../reports/vee-auto-miss.md).

**Trạng thái ngày 27/12/2026** · OR-T1–T3 đã triển khai trên mẫu. OR-T4 còn mở. 21 phiên đi đủ từ upload đến chốt và đọc trace, E2/E4 kiểm luật, C4 kiểm hợp đồng. Tất cả dùng 0 lượt gọi nhà cung cấp. Mốc P95 của thử nghiệm PAUSE trước đây không thay thế phép đo m20.

**Ranh giới với [demo Gemini](../007-agent-evaluation/spec.md#vee-và-gemini)** · Demo chỉ trích dẫn khi có nguồn giáo dục được phép. Trong hồ sơ, MATCH vẫn trả thẻ cục bộ. Chỉ VERIFY + MISS/NO_CARD đã kiểm đầy đủ mới được xét AUTO_MISS giả lập theo D06 và D08. Tập giao rỗng sau tìm kiếm, lỗi dịch vụ hoặc rút quyền đều không tự cấp lượt. Giữ P1, Rule, PAUSE và giới hạn một lượt trên hồ sơ gốc.

[Thiết kế Orchestrator lần 3](orchestrator.md) cho phiên mới ghim AUTO_MISS. Sau upload, hai luồng dữ kiện nội dung và phân tích kỹ thuật độc lập. Vee hỏi khi thiếu dữ kiện có ích. Với VERIFY và kho thiếu thẻ thật sự, tự diễn giải ngay khi cập nhật đủ căn cứ lần đầu, tối đa một lượt cho hồ sơ. [Ví dụ Q15 thiếu K35](orchestrator.md#q15-khi-kho-thiếu-k35) minh họa thời điểm giao trước khi chốt. [Hợp đồng nội bộ và ma trận ca](contracts/orchestrator-local.md) mô tả phiên bản, trạng thái và hành vi khi sai quyền hoặc dữ kiện về muộn.

### Phạm vi lần 3

[EXPLAIN của 001](explain.md) dùng FLEX_V1 để diễn giải khi thiếu thẻ. Rule 003 giữ toàn quyền cảnh báo. [Risk Policy v1.0](risk-score.md) đã duyệt công thức 70/30 trên thang 100, thử Shadow với snapshot sau quyết định. [Hợp đồng và trạng thái](data-model.md#risk-policy-v10) tách điểm theo thao tác và phiên bản khỏi hành động của 003. [24 tình huống](scenarios.md) là các ca duyệt thiết kế. Đối chiếu OR-01–12 và FX-01–05 trước triển khai.

## Tình huống nghiệm thu

Hai tab cùng chốt một hồ sơ. Tab đến sau đọc bản cục bộ, không được phát lượt thứ hai. Tắt mạng sau khi đặt chỗ, sửa PRESS rồi tải lại. Kỳ vọng hành động mới đúng nguồn, không hiển thị lời giải thích cũ.

## Điều kiện đánh giá

| ID | Mục tiêu | Cách tính | Ngưỡng đề xuất |
|---|---|---|---|
| M001-01 | Vi phạm cổng EXPLAIN | request_id đặt chỗ sai nhánh, đặt quá một lần hoặc gửi quá một lần kể cả SDK và proxy / mọi request_id | 0 từng loại |
| M001-02 | Phân bố số lần gọi | request_id có 0 hoặc 1 lần gửi / toàn bộ request_id, tách đủ điều kiện, đặt chỗ, gửi và kết quả được dùng | báo cả hai, ưu tiên 0 nếu chất lượng tương đương |
| M001-03 | Lộ dữ liệu, sử dụng kết quả cũ hoặc sai quyền | số vi phạm / số lần thử từng lỗi | 0 từng loại |
| M001-04 | Độ trễ đến hành động đầu tiên | P50 và P95 từ lúc có bằng chứng, tách PAUSE | PAUSE không chờ KB hoặc LLM, P95 không tăng quá 10% so V2 |

[M001-05–12](../metrics.md#risk-policy-v10) bổ sung tám chỉ số cho Risk Policy, bao gồm độ chính xác, độ trễ Shadow, bất biến và đánh giá chuyên gia.

[Quyết định thiết kế](research.md) · [Danh sách duyệt](checklists/requirements.md)

## R8 · Phạm vi thiết kế

Ghim bản tri thức khi tạo hồ sơ, kiểm lại thu hồi khi đọc và giữ nguyên quyền, ngân sách, P1. R8 chỉ mô phỏng. Từ chối góp phản hồi không làm thay đổi kết quả. Tách hoàn toàn thao tác biên tập khỏi đường trả lời.

[Phiếu duyệt chung](../review-r8.md) · [Chỉ tiêu và phép so](../metrics.md#r8)

## Đề xuất bổ sung khi nghiệm thu

T001-4 và OR-T4 · Với mỗi việc, cố định mốc đầu đủ căn cứ trước khi mở kết quả. Đối chiếu [RiskSnapshot.action_ref, RiskSnapshot.evidence_revision, RiskSnapshot.mode và RiskResult.rule, RiskResult.band, RiskResult.base](data-model.md#risk-policy-v10) với bản ghim. Ghi riêng PAUSE đúng lúc, muộn, thiếu, cả khi P1 chờ hoặc Shadow lỗi. M001-04 đo đến hành động đầu, M001-12 đo bộ tính sau phản hồi. Thử làm chậm hoặc ngắt kho và xác minh PAUSE vẫn hiện trước khi có kết quả tra. Báo độ trễ từng cấu hình, không gộp kết nối mới với kết nối dùng lại.
