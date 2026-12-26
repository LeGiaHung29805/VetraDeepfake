# Vee V2 · Ba quyết định trước khi triển khai Orchestrator

**Bản để review ngày 26/12/2026** · Phạm vi OR-T1–OR-T4 đã duyệt. Ba đề xuất dưới đây bổ sung tiêu chí cho [D01–D07](review-vee-v2.md), chưa được chốt và chưa chạy. Mã đối chứng là `develop@34353cb`, bản thiết kế gốc là `87b51eb`. Chỉ sửa tài liệu. Không đổi API, DB, GitHub Actions, quyền nhánh hay cách chạy Vee.

## Phiếu review

| Quyết định | Phương án đề nghị | Nếu để sau | Trạng thái |
|---|---|---|---|
| D08 · [RAG và quản trị nguồn](005-agent-knowledge-base/retrieval-contract.md) | 005 phải chứng minh đã xét đủ thẻ đúng phạm vi trước khi kết luận thiếu thẻ. Dùng bộ chọn hiện có và đối chứng duyệt toàn bộ. | Giữ V2 và pilot hiện tại. Chưa cấp lượt tự động từ MISS chung. | Chờ |
| D09 · [LLM và kiểm nghĩa](006-agent-response-templates/generation-contract.md) | Ghim chỉ dẫn và bộ kiểm theo phiên. Tách bằng chứng của từng vế khỏi nội dung trả về. Từ chối cả lời sinh nếu một vế sai. | Chưa trả FLEX_V1. Không đổi cách đọc pilot m17. | Chờ |
| D10 · [DevOps CI](../operations/001-operations-acceptance/vee-ci.md) | Phân biệt bộ kiểm đã có với bộ kiểm tương lai. Một báo cáo trên đúng commit phải nêu rõ ca chạy, bị chặn, thiếu và thất bại. Đo P95 trên máy riêng. | Giữ Project checks hiện tại. Chưa thể dùng kết quả xanh để nghiệm thu hành vi Vee. | Chờ |

Có thể duyệt từng dòng, yêu cầu sửa hoặc để sau. D08 làm rõ D02/D04, D09 làm rõ D01–D03 và D06, D10 làm rõ D04–D07. Duyệt một dòng không tự duyệt các dòng phụ thuộc. Chưa có quyền dùng nguồn thật, gọi nhà cung cấp, mở điểm Shadow cho người xem hoặc thay đổi quy tắc bảo vệ nhánh. Deploy, ML/DL, ASR/OCR và thu thập tự động ngoài phạm vi.

## Xem trước một hồ sơ D2

**Đầu vào mẫu** · Người trong video tự xưng là nhân viên hỗ trợ. Người xem trả lời Có cho Q15 về yêu cầu chia sẻ màn hình. Hai căn cứ độc lập, cùng việc. Không có bằng chứng đã chia sẻ. Mặc định còn quyền, phiên mở trước chốt, đủ điều kiện khác, không còn câu liên quan và còn nguyên lượt.

| Chỉ thay một điều kiện | Quyết định của 001/003 | Thẻ và giải thích | Bằng chứng cần thấy |
|---|---|---|---|
| Có thẻ K35 hợp lệ | R08 VERIFY | MATCH, dùng thẻ, 0 lượt | Thẻ và căn cứ đúng bản |
| Bản ghim hợp lệ thiếu thẻ từ đầu | R08 VERIFY | MISS/NO_CARD, V2 ngay, một lần giao giả lập nếu không có lỗi | Đã xét đủ, một lần đặt, kiểm đúng hai nguồn |
| K35 có trong bản hợp lệ nhưng bị bỏ sót khi tìm | R08 VERIFY | Dùng kết quả đầy đủ nếu xác minh được K35. Nếu chưa xác minh thì giữ V2, 0 lượt | Lỗi tìm hụt được phát hiện, không ghi thành thiếu thẻ |
| Nguồn K35 bị rút, không có thẻ độc lập thay thế | R08 VERIFY | REVOKED, ẩn phần phụ thuộc, 0 lượt mới | Dấu thu hồi được kiểm cả trên tab cũ |
| Kho bị tắt hoặc đọc dở dang | R08 VERIFY | UNAVAILABLE hoặc ERROR, giữ V2 và 0 lượt | Không đếm là thiếu thẻ |
| Chỉ còn xác nhận của người xem | Xét lại trên căn cứ còn lại | Không đếm Q15 thành hai căn cứ, 0 lượt | Lý do thiếu căn cứ hoặc câu cần hỏi |
| Có thúc ép cùng việc | R04 PAUSE | Cảnh báo ngay, không chờ kho | Phản hồi đầu có 0 lần tra mới và 0 lần đặt mới |
| Đã giao rồi mới có thúc ép | R04 PAUSE | Hủy hiệu lực lời cũ. Không giao thêm | Lượt cũ vẫn tính, callback muộn không ghi đè |
| Mất quyền xem hồ sơ | Từ chối truy cập | Không trả cả V2 và phần sinh | Không lộ trạng thái qua đọc, ghi hoặc phát lại |

Đây là biến thể kiểm, không cộng thêm vào [24 ca gốc](001-agent-orchestration/review-24.md). Câu minh họa được phép khi thiếu thẻ thật là “Trong video, người nói tự nhận là bên hỗ trợ. Bạn cho biết họ đề nghị bạn chia sẻ màn hình.” Đổi thành “đã xem màn hình” thì phải loại, kể cả khi hai mã nguồn vẫn hợp lệ.

## Ghép ba mốc vào OR-T1–OR-T4

| Thứ tự thực hiện sau chốt | 005 · RAG | 006 · LLM | Operations · CI | Kết quả chuyển bước |
|---|---|---|---|---|
| OR-T1 · Hợp đồng và tương thích | RAG-T1 | LLM-T1 | CI-T1 | Đọc được phiên cũ, bản ghim mới có đủ định danh và quyền. Khóa bộ ca và đường chuẩn trước khi đổi mã |
| OR-T2 · Quyết định trước truy hồi | RAG-T2 | LLM-T2 | CI-T2 | Giữ Rule, P1, câu hỏi và PAUSE. Xác minh căn cứ có thể biểu diễn, chưa giao nếu thiếu điều kiện |
| OR-T3 · Đặt, giao và thu hồi | RAG-T3 | LLM-T3 | CI-T3 | Cùng snapshot, một lượt, kiểm lại quyền và kết quả. Đối chiếu tác vụ nền với trace |
| OR-T4 · Nghiệm thu | RAG-T4 | LLM-T4 | CI-T4 | Báo cáo từng tầng cho OR-A01–28, tách dữ kiện dựng, số đo thật và phần chưa chạy |

**Cách xử lý khi có khác biệt** · Quyền và giới hạn theo hiến chương, điều phối theo [OR-01–12](001-agent-orchestration/orchestrator.md), bằng chứng theo [OR-A01–28](001-agent-orchestration/contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất). Ba tài liệu chỉ chi tiết hóa cách kiểm. Nếu cần thay ngưỡng, nghĩa mã, quyền hay trường công khai, ghi sai khác và chờ chốt riêng. Không coi thay đổi đầu ra là lý do tự sửa đáp án.

## Bài học VinUni đã áp dụng

Các bài liên quan dưới đây được chọn từ bản tổng hợp 26 PDF, 626 trang. Số trang tính từ 1 theo tệp PDF. Pha 1 dùng bộ AI_THUC_CHIEN, pha 2 dùng Track2_Infra. Các tài liệu học chỉ làm căn cứ thiết kế. Không nhập nội dung slide vào kho Vee.

| Bài và trang | Áp dụng cho Vetra |
|---|---|
| Pha 1 B6 tr. 15–16, 28 và B7 tr. 7–11 | Xác định nguồn, phiên bản và điểm làm mất căn cứ từ kho đến lời giải thích. So cách tìm trên cùng bộ câu hỏi |
| Pha 2 B5 tr. 34–36, 41–42 và B6 tr. 2–6 | Theo vết dữ liệu dẫn xuất và thu hồi. Đánh giá cách tìm trước khi đầu tư chỉ mục |
| Pha 1 B3 tr. 12–15, B9 tr. 12–14 và B11 tr. 8–12 | Tách dữ kiện với chỉ dẫn, kiểm từng ý, phân loại lỗi nguồn khác lỗi diễn đạt |
| Pha 2 B4 tr. 4 và B11 tr. 2–8, 12–13 | Ghim bản dữ liệu, prompt, bộ kiểm và cấu hình. Nối quyết định với đúng bằng chứng của từng lượt |
| Pha 1 B12 tr. 12–14, B14 tr. 37–45 và pha 2 B10 tr. 5–7, B12 tr. 5–6, 11 | Tiêu chí kiểm có mã, lỗi bắt buộc chặn, ngưỡng có mẫu số, phân biệt trace lấy mẫu với số đếm ngân sách |

**Giới hạn nghiệm thu** · Mốc này dừng ở review. Kết quả trước đây của [M11](../../reports/vee-pause-stability.md) thuộc PAUSE, Shadow và quan sát trên mã cũ. 15 ca không giao, 9 lượt giả lập, 8 lời đúng và 1 bị loại của OR-A23 vẫn là kỳ vọng.
