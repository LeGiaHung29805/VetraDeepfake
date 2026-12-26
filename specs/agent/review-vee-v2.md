# Vee V2 · Phiếu chốt thiết kế trước khi viết mã

**Đã chốt ngày 27/12/2026** · [001 giám sát ngay trong luồng điều phối](001-agent-orchestration/implementation-review.md). Không tách Supervisor riêng. Đọc [D08–D10](review-rag-llm-ci.md) để duyệt cách áp dụng với RAG, LLM và CI. Giữ nguyên trạng thái D01–D07 bên dưới.

**Phạm vi OR-T1–OR-T4 đã được chủ dự án duyệt. Chi tiết dưới đây đang chờ chốt.** Mốc đối chiếu là [develop 34353cb](https://github.com/LeGiaHung29805/VetraDeepfake/tree/34353cb). Chưa triển khai AUTO_MISS, chưa chạy 24 tình huống. Không có thay đổi cấu hình, phát hành hay triển khai lên máy chủ. ML/DL, ASR/OCR và công việc đóng gói mô hình để sau.

## Đọc một hồ sơ trước · D2

Một người trong video tự xưng là nhân viên hỗ trợ. Người xem trả lời **Có** cho Q15 về yêu cầu chia sẻ màn hình. Hai ý này khác nhau. Chưa có bằng chứng người xem đã chia sẻ.

| Thời điểm | Người xem thấy | Người vận hành cần kiểm được |
|---|---|---|
| Upload mẫu và mở phiên | Trạng thái kỹ thuật và câu Q15 nếu đủ điều kiện | Phiên STANDARD ghim AUTO_MISS, FLEX_V1 và kho thử. Đã ghi kết quả kỹ thuật mẫu trước đối thoại. Chưa tra thẻ hoặc đặt lượt |
| Trả lời Có | Hướng dẫn xác minh của V2 xuất hiện ngay. Có thể chốt ngay | R08 VERIFY theo cùng một việc. Có quan sát về lời tự giới thiệu và xác nhận về yêu cầu, không còn câu cần giải quyết. Kho đọc thành công, thiếu thẻ từ đầu |
| Chờ giải thích | Vẫn đọc được hướng dẫn. Không cần bấm thêm | Một lượt đã giữ trong giao dịch ghi câu trả lời. Chỉ giao giả lập sau commit |
| Kết quả hợp lệ | “Bạn cho biết họ đã đề nghị chia sẻ màn hình. Trong video, người nói tự nhận là bên hỗ trợ.” | Đúng nguồn cho từng vế. Kết quả được chấp nhận trước hạn. Đếm riêng lần đầu trả nội dung cho chủ hồ sơ |
| Chốt rồi đọc lại | Giữ hướng dẫn và phần giải thích còn hiệu lực | Không phát câu, không đặt lại lượt, không tính lại Shadow chỉ vì đọc |
| Mở sửa và rút Q15 | Ẩn lời cũ. Cập nhật theo căn cứ còn lại | Vô hiệu nội dung phụ thuộc kể cả khi phản hồi cũ về muộn. Không hoàn lượt, P1 giữ nguyên |

**Đổi đúng một điều kiện để kiểm.** Nếu có K35 hợp lệ thì dùng thẻ và không sinh. Nếu K35 bị rút, chỉ giữ V2 còn quyền. Nếu có thêm thúc ép cùng việc thì R04 PAUSE ngay, không đợi thẻ hay lời giải thích. Nếu mất quyền hồ sơ thì không trả cả V2. [Đọc 24 ca và cách kiểm trên localhost](001-agent-orchestration/review-24.md).

## Phần đã chốt và phần cần đọc

| Phần | Đã có hoặc đã duyệt | Chi tiết cần chốt trước khi viết mã |
|---|---|---|
| 001 · OR-T1, T2 | Giữ V2, pilot m17, ưu tiên PAUSE, Rule quyết định, Risk chỉ Shadow | [Phiên cũ, thứ tự sự kiện, hai tab, P1 và giao diện](001-agent-orchestration/implementation-review.md) |
| 005 · OR-T3 | Chỉ thiếu thẻ thực sự mới xét sinh | [Quyền nguồn, kết quả tra kho, đối chứng thu hồi](005-agent-knowledge-base/lookup-review.md) |
| 006 · OR-T3 | Một lượt AUTO_MISS, đầu ra FLEX_V1 | [Kiểm nghĩa, lưu tối thiểu, hạn và dự phòng](006-agent-response-templates/flex-review.md) |
| 001 · OR-T4 | 28 nhóm, trong đó OR-A23 gồm 24 ca | [Đầu vào, tầng chạy, bảng kỳ vọng và biên bản trống](001-agent-orchestration/review-24.md) |
| 007 · Đánh giá | Đã có bộ phát triển | [Chấm mù, chỉ số, khảo sát thí điểm và điều kiện dừng](007-agent-evaluation/evaluation-review.md) |
| 008 · Vận hành Vee | Đã có dashboard, trace và [đối chứng P95](../../reports/vee-pause-stability.md) | [Sổ quyết định, hạn mức, chi phí, chỉ số và điều kiện gọi thật về sau](008-vee-monitoring/activation-review.md) |
| Operations 001 | Đã có API và bộ kiểm cục bộ một phần | [Tải 2/4 worker, lỗi, phục hồi và nghiệm thu local](../operations/001-operations-acceptance/local-review.md) |

## Phiếu quyết định

Mỗi dòng cho phép ghi **đồng ý / sửa / để sau** cùng nhận xét. Ô trống giữ nguyên trạng thái chờ. Duyệt thiết kế không thay quyền dùng nguồn, quyền gửi dữ kiện hay quyền tuyển người tham gia.

| Mã | Phương án đề nghị | Tác động nếu để sau | Quyết định |
|---|---|---|---|
| D01 | Giữ API V2, backend chọn chế độ. Trong AUTO_MISS bỏ qua tùy chọn mô phỏng hợp lệ của client cũ khi chốt. Từ chối trường lạ theo schema | Chưa đổi hành vi lệnh chốt | Chờ |
| D02 | Dùng một biên nhận cho mỗi ý định, một lượt cho mỗi hồ sơ gốc. Phân biệt chốt giữ nguyên căn cứ và mở sửa. Không gửi lại sau lỗi không rõ kết quả | Chưa bật AUTO_MISS | Chờ |
| D03 | Chỉ nhận câu FLEX_V1 giải được toàn bộ ý. Không chứng minh được thì loại cả phần sinh. Không lưu bản thô. Với D3 đề nghị thay “bên hỗ trợ” bằng “họ” để tránh gán vai trò ngoài căn cứ | Chỉ giữ mẫu V2 và pilot đã có | Chờ |
| D04 | Giữ E2 và E4 ở tầng luật. Các ca khác khai báo rõ ca có dữ kiện gắn sẵn, ca chỉ có hợp đồng và ca đi được qua UI. Không thêm đường thử công khai | Chưa cam kết 24 ca qua trình duyệt | Chờ |
| D05 | Dùng ba đối chứng V2, pilot m17, AUTO_MISS. Tách bộ dựng, chấm mù độc lập và khảo sát người dùng | Chỉ báo cáo kiểm thử kỹ thuật | Chờ |
| D06 | Sổ kích hoạt theo phiên bản và phạm vi. Phần nhà cung cấp thật mặc định tắt, hạn mức 0 đến khi có quyết định riêng | Không phát sinh cuộc gọi hay chi phí ngoài | Chờ |
| D07 | Nghiệm thu tải và lỗi trong môi trường test riêng. Giữ P95 tuần tự làm đối chứng. Không đổi mô hình hoặc triển khai dịch vụ | Chưa có bằng chứng tải đồng thời | Chờ |

## Thứ tự sau khi chốt

1. Khóa đáp án và dữ kiện của [OR-A01–28](001-agent-orchestration/contracts/orchestrator-local.md#ma-trận-nghiệm-thu-được-đề-xuất). Rà hợp đồng cũ và quyền trước OR-T1. Không cho mã chạy đọc bảng đáp án.
2. OR-T2 trước OR-T3. Chạy D2, B4, A4, F4 và các biến thể lỗi trước khi mở đủ A1–F4. Kiểm 006 với từng phản ví dụ riêng.
3. OR-T4 trả lại danh sách hồ sơ đọc được, biên bản từng ca, đối chiếu trace, tỷ lệ, thời gian và danh sách chưa chạy. Các trang 007, 008 và Operations là phần thiết kế tiếp nối, không gộp kết quả vào 24 ca.
4. Chỉ mở nghiên cứu độc lập, khảo sát hoặc nhà cung cấp thật theo phê duyệt tương ứng. Không tự nâng Shadow lên chế độ quyết định.

**Tình trạng hồ sơ này** · Chỉ có đặc tả, tiêu chí và mẫu biên bản. Bản [M01 đã duyệt](../../reports/vee-monitoring.md) và số đo P95 cũ không phải bằng chứng chạy AUTO_MISS.
