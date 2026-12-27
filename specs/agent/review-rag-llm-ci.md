# Vee V2 · Ba quyết định bổ sung cho Orchestrator

**Đã duyệt ngày 27/12/2026** · Phạm vi OR-T1–OR-T4 đã duyệt. Ba quyết định dưới đây bổ sung tiêu chí cho [D01–D07](review-vee-v2.md), đã được duyệt cho thử nghiệm local. Mã đối chứng là `develop@34353cb`, bản thiết kế gốc là `87b51eb`. [Bản triển khai m20](../../reports/vee-auto-miss.md) đã có kiểm thử localhost và CI. Quyền nhánh giữ nguyên.

**Đã chốt về kiến trúc** · [Giám sát nằm trong Orchestrator 001](001-agent-orchestration/implementation-review.md). Không tách Supervisor riêng. Quyết định này áp dụng chung cho ba dòng dưới. Chủ dự án đã duyệt D01–D10. Nghiệm thu theo bằng chứng từng tầng.

## Phiếu review

| Quyết định | Phương án đã chọn | Nếu để sau | Trạng thái |
|---|---|---|---|
| D08 · [RAG và quản trị nguồn](005-agent-knowledge-base/retrieval-contract.md) | 005 chứng minh đã xét đủ thẻ. 001 chặn NO_CARD thiếu bằng chứng, giới hạn HINT quay về 004 một lần trên cùng trạng thái. [Xem cách kiểm](005-agent-knowledge-base/retrieval-contract.md#kiểm-kết-quả-tại-001). | Giữ V2 và pilot hiện tại. Chưa cấp lượt tự động từ MISS chung. | Đã duyệt |
| D09 · [LLM và kiểm nghĩa](006-agent-response-templates/generation-contract.md) | 006 kiểm từng vế theo gói đã ghim. 001 kiểm lại quyền, căn cứ và hạn trước khi chấp nhận. Một vế sai thì loại cả lời sinh. [Xem ca sát hạn](006-agent-response-templates/generation-contract.md#phân-quyền-khi-nhận-kết-quả). | Chưa trả FLEX_V1. Không đổi cách đọc pilot m17. | Đã duyệt |
| D10 · [DevOps CI](../operations/001-operations-acceptance/vee-ci.md) | Trên đúng commit, đối soát giao dịch với bộ giả lập và trace. Tách lỗi xử lý khỏi thiếu quan sát. Đo P95 trên máy riêng. [Xem ca kiểm chéo](../operations/001-operations-acceptance/vee-ci.md#kiểm-giám-sát-ngay-trong-001). | Giữ Project checks hiện tại. Chưa thể dùng kết quả xanh để nghiệm thu hành vi Vee. | Đã duyệt |

D08 làm rõ D02/D04, D09 làm rõ D01–D03 và D06, D10 làm rõ D04–D07. Phạm vi phiên Vee vẫn cấm gửi TEST_R8 hoặc hồ sơ cho nhà cung cấp, mở điểm Shadow cho người xem hay đổi bảo vệ nhánh. [Thử nghiệm Gemini](007-agent-evaluation/spec.md#vee-và-gemini) dùng bộ giáo dục riêng. Deploy, ML/DL, ASR/OCR và thu thập tự động ngoài phạm vi.

## Xem trước một hồ sơ D2

**Đầu vào mẫu** · Người trong video tự xưng là nhân viên hỗ trợ. Người xem trả lời Có cho Q15 về yêu cầu chia sẻ màn hình. Hai căn cứ độc lập, cùng việc. Không có bằng chứng đã chia sẻ. Mặc định còn quyền, phiên mở trước chốt, đủ điều kiện khác, không còn câu liên quan và còn nguyên lượt.

| Chỉ thay một điều kiện | Hành động do 003 quyết định | Thẻ và giải thích | Bằng chứng cần thấy |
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
| OR-T2 · Quyết định trước truy hồi | RAG-T2 | LLM-T2 | CI-T2 | 003 quyết định, PAUSE không chờ kho hoặc 008. Câu hỏi và phép thử trên bản sao có số đếm riêng |
| OR-T3 · Đặt, giao và thu hồi | RAG-T3 | LLM-T3 | CI-T3 | Cùng căn cứ, một lượt. Kiểm quyền và hiệu lực ở lúc giao, nhận, ghi và trả. [Phân xử khi có nhiều lỗi](001-agent-orchestration/contracts/orchestrator-local.md#thứ-tự-khi-nhiều-điều-kiện-cùng-sai) |
| OR-T4 · Nghiệm thu | RAG-T4 | LLM-T4 | CI-T4 | Đối chiếu OR-A01–28 theo tầng. Giữ riêng số đặt, quyền giao, lần gọi thực tế, chấp nhận, lần đầu trả và hiển thị có đo |

**Cách xử lý khi có khác biệt** · Quyền và giới hạn theo hiến chương, điều phối theo [OR-01–12](001-agent-orchestration/orchestrator.md), bằng chứng theo [OR-A01–28](001-agent-orchestration/contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất). Ba tài liệu chỉ chi tiết hóa cách kiểm. Nếu cần thay ngưỡng, nghĩa mã, quyền hay trường công khai, ghi sai khác và chờ chốt riêng. Không coi thay đổi đầu ra là lý do tự sửa đáp án.

## Bài học VinUni đã áp dụng

Các bài liên quan dưới đây được chọn từ bản tổng hợp 26 PDF, 626 trang. Số trang tính từ 1 theo tệp PDF. Pha 1 dùng bộ AI_THUC_CHIEN, pha 2 dùng Track2_Infra. Các tài liệu học chỉ làm căn cứ thiết kế. Không nhập nội dung slide vào kho Vee.

| Bài và trang | Áp dụng cho Vetra |
|---|---|
| Pha 1 B8 tr. 7, 19–21, slide 20, 55–57, 60–63 | Dùng một nơi điều phối khi các bước cùng phụ thuộc trạng thái phiên. Giới hạn dữ kiện giao cho từng phần và giữ quyền thay đổi phiên ở 001 |
| Pha 1 B6 tr. 15–16, 28 và B7 tr. 7–11 | Xác định nguồn, phiên bản và điểm làm mất căn cứ từ kho đến lời giải thích. So cách tìm trên cùng bộ câu hỏi |
| Pha 2 B5 tr. 34–36, 41–42 và B6 tr. 2–6 | Theo vết dữ liệu dẫn xuất và thu hồi. Đánh giá cách tìm trước khi đầu tư chỉ mục |
| Pha 1 B3 tr. 12–15, B9 tr. 12–14 và B11 tr. 8–12 | Tách dữ kiện với chỉ dẫn, kiểm từng ý, phân loại lỗi nguồn khác lỗi diễn đạt |
| Pha 2 B4 tr. 4 và B11 tr. 2–8, 12–13 | Ghim bản dữ liệu, prompt, bộ kiểm và cấu hình. Nối quyết định với đúng bằng chứng của từng lượt |
| Pha 1 B12 tr. 12–14, B14 tr. 37–45 và pha 2 B10 tr. 5–7, B12 tr. 5–6, 11 | Tiêu chí kiểm có mã, lỗi bắt buộc chặn, ngưỡng có mẫu số, phân biệt trace lấy mẫu với số đếm ngân sách |

**Giới hạn nghiệm thu** · [OR-A23](001-agent-orchestration/review-24.md) đã chạy. Trong 21 phiên HTTPS có 8 lượt giao giả lập, 7 lời nhận và 1 lời bị loại đúng ở F4. E2/E4 kiểm luật. C4 có một lượt ở tầng hợp đồng, không có lượt trong DB. Không cộng lượt hợp đồng vào số giao HTTPS. [M11](../../reports/vee-pause-stability.md) thuộc mã cũ. Lượt đo m20 chưa hoàn thành nên OR-T4 còn mở.

**D10** · [CI trên b98a447](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52018821330) có 49 ca G2, 598 ca G3 và 9 ca G4 đạt. Hiệu năng ghi NOT_RUN. Các kết quả này kiểm phần mềm. Bằng chứng gọi thật, chỉ số theo lượt và giới hạn của nhãn nằm trong [báo cáo Gemini](../../reports/vee-gemini.md).

### Kết quả CI của bản tổng hợp

Ba lần chạy trên `660ea36` dùng cùng danh sách kiểm. Bản này chỉ thay Markdown và CSV so với `b98a447`. G2 kiểm nền backend, G3 kiểm quyết định Vee và G4 kiểm trình duyệt. Mỗi lượt có một kết luận riêng.

| Lượt GitHub Actions | G2 | G3 | G4 | Kết quả cần giữ |
|---|---:|---:|---:|---|
| [Lần 1](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52047448800/attempts/1) | 49/49 | 598/598 | 8/9 | Lỗi `test_vee_v2_website[authorized]` |
| [Lần 2](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52047448800/attempts/2) | 49/49 | 598/598 | 8/9 | Lỗi `test_vee_v2_website[simulated]` |
| [Lần 3](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52047448800/attempts/3) | 49/49 | 598/598 | 8/9 | Lỗi `test_vee_v2_website[authorized]` |

Trên cả ba lượt, OR-A23 đạt 21 ca HTTP, 2 ca luật và 1 ca hợp đồng. Hiệu năng ghi NOT_RUN. Trên localhost, hai biến thể trình duyệt đều qua ba lần chạy riêng và một lần chạy chung bằng Chromium Headless Shell. Chưa xác định nguyên nhân ba lần trượt trên runner. [Bài kiểm chung](../../frontend/tests/vee-v2.mjs) trả mã lỗi tiến trình, còn [báo cáo CI](../../scripts/ci_vee.py) chỉ ghi nhóm lỗi `ASSERTION_OR_TEARDOWN`.

**Điều còn thiếu để kết luận G4 ổn định** · Cần có mã bước và loại lỗi đã lọc để xác định thao tác đầu tiên trượt. Ba báo cáo hiện có chỉ cho phép khoanh vùng đến biến thể kiểm thử. Không đưa nội dung phiên, khóa, đầu vào thô hoặc ảnh người dùng lên CI. Giữ trạng thái G4 là FAIL cho cả ba lượt đã lưu. Không gộp các lượt để kết luận 656/656.

## G4 trên nhánh hướng dẫn V1

[Lượt đầu tại `78cde88`](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52072766837) đạt G1, 49/49 G2 và 598/598 G3. G4 đạt 7/9. `vee_v2_website[simulated]` trượt sau 39,445 giây, `knowledge_workflow_website` sau 45,019 giây. Cả hai trả lỗi tiến trình Node. Không suy ra thao tác gây lỗi từ thời lượng. Giữ nguyên kết quả FAIL và hiệu năng NOT_RUN.

Sau lần đo, [bài Vee](../../frontend/tests/vee-v2.mjs) kiểm đúng GET đã giữ, phản hồi của POST gửi lại và chỉ lấy mẫu COMPLETED khi đã có kết quả kỹ thuật. Kiểm PAUSE vẫn diễn ra trước đó. [Bài kho](../../frontend/tests/knowledge-workflow.mjs) chờ trạng thái bản nháp, cả hai bản hiện hành theo thứ tự và thẻ ẩn sau thu hồi. Giữ danh sách ca, đáp án và hạn chờ.

[Bộ chấm](../../scripts/ci_vee.py) ghi hash các tệp kiểm trình duyệt. Nếu nhận được vị trí lỗi thuộc đúng tệp, trường `reason` chỉ giữ nhóm, loại lỗi và tối đa hai số dòng theo SHA. Không có vị trí hợp lệ thì giữ lý do chung. Lỗi dọn môi trường được phân biệt khi chưa có lỗi trong ca. [Kiểm bảo mật](../../scripts/ci_test.py) bao gồm chuỗi cấm và khung lỗi ngoài danh mục. Cần rà độc lập thay đổi bài kiểm. Một lần đạt sau sửa chưa chứng minh G4 ổn định.
