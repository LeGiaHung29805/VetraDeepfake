# Phiếu duyệt · Các bước mở rộng sau Vee V2 mẫu

**Dự thảo chờ chủ dự án duyệt theo từng phần.** Tiếp tục dùng một Agent Vee. V2 mẫu dùng lời dẫn cục bộ và dữ liệu kiểm đã có. ML/DL, ASR/OCR và xác thực kết quả trên video thật theo các mốc riêng hiện hành.

## 1. Phát hành Knowledge Base có quyền · Agent 005

**Đề nghị.** Sau khi xác minh quyền, chọn một nhóm nhỏ thẻ để duyệt độc lập trước. Giữ nguyên phần cần và phần chặn theo cùng hành động. Mỗi phiên mới ghim đúng release và phiên bản. Thu hồi áp dụng cho mọi lần đọc và lời dẫn phụ thuộc.

| Trường cần chốt | Ý nghĩa |
|---|---|
| card_id, card_version, release_id, content_digest | Mã bất biến của nội dung và bản phát hành |
| source_id, source_version, mục dẫn, phạm vi, thời hạn, người duyệt | Bằng chứng căn cứ và giới hạn sử dụng |
| quyền hiển thị, quyền nghiên cứu, quyền gửi nhà cung cấp | Ba lựa chọn cấp riêng. Mặc định chưa cấp. |
| hành động, dữ kiện bắt buộc, dữ kiện chặn, nhóm ngôn ngữ | Phải giữ đầy đủ cấu trúc KB đã duyệt khi nhập |

Hợp đồng nhập tay hiện giới hạn 11 câu, 50 nguồn mỗi bản và một nguồn cùng một hành động chính mỗi thẻ. Đề nghị làm phiên bản nhập mới phù hợp thẻ đa nguồn và đa hành động. Ca nghiệm thu gồm chặn thẻ chưa ký, nguồn hết hạn, quyền khác tổ chức, rút nguồn trên phiên cũ và quay lui release. Giữ P1 và hành động khi chỉ đổi KB. Mục đích duyệt gồm phạm vi thẻ đầu tiên và người chịu trách nhiệm ký quyền. [Đặc tả R8](005-agent-knowledge-base/release-r8.md)

## 2. Thử EXPLAIN · Agent 001 và 006

**Đề nghị.** Duyệt riêng hợp đồng nhà cung cấp, dữ liệu được gửi, lưu trữ, chi phí và vận hành. Bước đầu thử bộ kiểm bằng nhà cung cấp giả lập. Mở gọi thật sau quyết định riêng về nhà cung cấp và quyền dữ liệu.

- Chỉ xét V3 khi VERIFY + MISS, đã chốt lần đầu, đủ căn cứ đã xác nhận, yêu cầu diễn giải rõ ràng và còn quyền. Tối đa một lần đặt chỗ mỗi hồ sơ, không thử lại sau timeout.
- Đầu vào dự kiến gồm hành động, các mã mệnh đề đã loại nhận diện và tham chiếu cục bộ có quyền. Giới hạn theo hợp đồng 001. Ca sai nghĩa, mất quyền, mốc đến muộn hoặc khác phiên bản trở về lời dẫn V2.
- Để duyệt tiếp cần xác nhận nhà cung cấp hoặc chọn giữ V2, điều kiện lưu dữ liệu, chi phí cho lượt thử, người phê duyệt và nhóm kiểm tra lời đáp. [Cổng EXPLAIN](001-agent-orchestration/contracts/orchestration.md)

## 3. Đánh giá độc lập · Agent 002, 004, 006 và 007

**Đề nghị.** Dùng quy trình đánh giá độc lập đã duyệt với người giữ tập, hai người chấm và người phân xử cụ thể do chủ dự án xác nhận. Có thể chấm chính sách và lời dẫn từ dữ kiện có cấu trúc trước khi mô hình hoàn thiện. Kết luận toàn tuyến trên video cần dữ kiện thật có quyền.

- Chuẩn bị rubric, tiêu chí chọn và loại, quyền rút, khu vực lưu riêng, split theo cụm và mã hash. Dùng pilot để tính lại cỡ mẫu và bất đồng.
- So QB-B với bộ hiện hành trên cùng dữ kiện có nhãn câu hữu ích. Thống nhất ánh xạ nghĩa câu trước khi đếm câu hỏi thừa hoặc cơ hội bị bỏ lỡ. Giữ tập dùng để hiệu chỉnh riêng với tập kín.
- Dùng đúng mẫu số, khoảng tin cậy và ngưỡng M007 đã duyệt. Trước khi thu mẫu cần chốt nhóm người đánh giá, cách tuyển và người phụ trách quyền dữ liệu. [Kế hoạch chấm và giữ tập](007-agent-evaluation/independent.md)

Kho đề xuất thiếu tri thức (Knowledge Gap) vẫn ở Future Work. Phiếu duyệt này chỉ mở ba quyết định trên.
