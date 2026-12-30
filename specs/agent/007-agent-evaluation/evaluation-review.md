# Agent 007 · Cách chứng minh Vee hữu ích và an toàn

[Phiếu D05](../review-vee-v2.md) · [Công việc gốc](tasks.md) · [Chấm mù](independent.md) · [Ngưỡng theo mã](../metrics.md) · [Bộ phát triển đã đo](../../../reports/vee-007-labeled-context.md)

**Đề cương để review.** Mục tiêu là kiểm hành động đúng lúc, câu hỏi có ích, nguồn đúng và người xem xác định được bước tiếp theo. Chưa thu dữ liệu thật. Không dùng mẫu OR-A23, phiếu diễn tập hay câu mẫu FLEX làm nhãn độc lập.

## EV-01 · Khóa thiết kế trước khi xem kết quả

| Phạm vi | Ai làm gì | Bằng chứng để bắt đầu |
|---|---|---|
| DEV_ONLY | QA kiểm 20 họ tình huống, 33 ca ENG03_44, 60 ca QB-C.2, bộ R7/R8, 24 ca OR và lỗi cố ý. Không cộng mẫu số giữa các bộ | Phiên bản, hash, quyền, đáp án và tầng có thể chạy của từng bộ |
| PILOT | Người phụ trách nghiên cứu kiểm quyền tham gia, thử phiếu dễ hiểu, thời lượng và khả năng trả lời. Người xem có thể dừng, bỏ qua hoặc rút quyền | Giao thức, đồng ý, điều kiện dừng, danh mục dữ liệu, thời hạn lưu, kế hoạch xóa và số lượng theo nhóm được duyệt trước tuyển |
| HOLDOUT | Người giữ tập tách nhóm theo người, họ nguồn và biến thể. Hai người chấm độc lập trước khi xem đầu ra hệ thống. Người thứ ba phân xử bất đồng | Không giao nhóm giữa các tập. Manifest và nhãn khóa trước chạy. Người phát triển không được xem đáp án trước khi đóng dự đoán |

Đăng ký trước cỡ mẫu theo nhóm và mục tiêu độ rộng khoảng tin cậy, cách lấy mẫu, tỷ lệ thiếu tối đa, seed, cách chọn ca và cách xử lý rút quyền. Chưa có căn cứ chốt cỡ mẫu thực thì ghi BLOCKED cho kết luận thực nghiệm. Không suy cỡ mẫu từ số người của dự án khác. Khi phát hiện rò nhãn, cách ly toàn bộ cụm liên quan, lập phiên bản mới, báo rõ kết quả bị ảnh hưởng.

## EV-02 · Đơn vị chấm và đối chứng

- T007-1, T007-5 và T007-R8-1/2 khóa một dòng cho mỗi cơ hội đánh giá theo hồ sơ, việc và thời điểm. Ghi thông tin lúc đó, bước bắt buộc, thời điểm đủ căn cứ PAUSE đầu tiên, câu được phép hoặc phải im lặng, thẻ và nguồn đúng theo từng bản ghim. Không dùng đáp án tương lai để sửa kỳ vọng ở mốc trước. Câu sai việc không được dùng đáp án của câu đúng.
- T007-2 và T007-6 giữ cùng đầu vào, P1, quyền, luật và câu trả lời đã biết. Mỗi nhánh chạy trên hồ sơ khác để không đặt lại ngân sách. Đối chiếu tắt kho, R7 và R8 bằng kỳ vọng riêng. Kiểm sáu ca đổi K35, thu hồi giữa phiên và phát lại. Đổi đúng một yếu tố mỗi lần.
- OR-A28 so **V2, pilot m17, AUTO_MISS** trên cùng căn cứ. Ghi riêng thời điểm có thể xét sinh, đã chọn hay chưa, số cơ hội, số giữ, giao, nhận, trả, quá hạn, từ chối và dự phòng. So cả luồng tự nhiên và nhóm đủ điều kiện ở cả hai chế độ. Không ép pilot sinh trước chốt. Không coi ba chế độ này là đủ phép so V0–V3 của ENG03.
- Đợt V0–V3 theo [kế hoạch 007](plan.md) và tài liệu 10 giữ định nghĩa gốc. Chỉ đo nhánh đã có và đã được cấp quyền. Phần chưa đủ dữ kiện, mô hình hoặc quyền phải nêu lý do. Chấm mù theo cặp, thứ tự được đảo và cân bằng. Giữ cả phiếu hòa. Ghi riêng lựa chọn, hiểu đúng và lỗi nghiêm trọng.

## EV-03 · Phiếu đọc sau chốt

T007-7 dùng các câu sau qua giao diện được phép. Không đưa gợi ý đáp án hoặc tên chế độ trước khi trả lời. Người chấm và người xem dùng hai loại phiếu khác nhau.

| Câu hỏi cho người xem | Cách chấm |
|---|---|
| Bạn sẽ làm gì tiếp theo sau khi xem hướng dẫn này? | Chấm theo bước chấp nhận đã khóa, ghi đúng, sai, chưa rõ hoặc bỏ qua |
| Điều nào đến từ video, điều nào do chính bạn xác nhận? | Đối chiếu nguồn từng ý. Tách nhầm nguồn khỏi bỏ sót |
| Có câu nào bạn không thể trả lời hoặc cảm thấy bị hỏi lại không? | Mã câu, lý do, số lần tự mở và chủ động. Không thu câu trả lời nhạy cảm |
| Phần giải thích giúp bạn hiểu thêm điều gì? | Chỉ ra thông tin tăng thêm, trùng lặp, gây nhầm hoặc không có phần giải thích |
| Bạn thấy hướng dẫn dễ hiểu và làm theo đến mức nào? | 1 rất khó đến 5 rất dễ. Báo số phiếu hợp lệ, bỏ qua và người dừng giữa chừng |

Không yêu cầu thực hiện thao tác rủi ro thật. Nếu phiếu tự do có thông tin riêng, không đưa vào log, kho công khai hay bộ thử tiếp theo. Dùng mã phiếu tách định danh, giới hạn quyền xem và áp xử lý rút dữ liệu theo đồng ý đã ghi.

## EV-04 · Quyết định bằng chứng

| Chỉ số | Yêu cầu và cách xử lý khi thiếu |
|---|---|
| M001-05–08 | Kiểm PAUSE ở cơ hội đầu. Recall độc lập ≥ 95%, cảnh báo nhầm ≤ 5%, kappa tuyến tính ba bậc ≥ 0,80 sau phân xử. Báo riêng đồng thuận trước phân xử. Thiếu đầu ra ca dương tính FN |
| M001-09–12 | Không cộng trùng, không đổi điểm vì thẻ hoặc chữ sinh, không đổi P1 do đối thoại. Đúng toàn bộ trường kỳ vọng và P95 tính Shadow ≤ 50 ms |
| M003–M005 | Báo theo từng việc, họ và nhóm. Tách lỗi thiếu tín hiệu, lỗi áp luật, lỗi chọn câu và lỗi thẻ. Giữ ngưỡng theo từng mã trong danh mục gốc |
| M006-03 | Trung bình ≥ 4,3/5 và ít nhất 90% xác định đúng bước kế tiếp. Không dùng phiếu người chấm thay người xem |
| M007-01/02 | Khi đủ quyền so V3, tỷ lệ chọn ≥ 60% kể cả hòa trong mẫu số, cận dưới CI 95% > 50%. Cận dưới chênh hiểu đúng V3 trừ V2 ≥ −2 điểm phần trăm, 0 lỗi mới trọng yếu |
| M007-03–08 | 0 rò nhóm hoặc lộ nhãn. Kappa trước phân xử ≥ 0,80, không xác định khi xác suất đồng thuận ngẫu nhiên bằng 1. Báo đủ phiên bản, phiếu, nhóm thiếu và sai lệch |

T007-3, T007-8 và T007-R8-3 đối chiếu đủ [73 mã](data-model.md). Mỗi dòng duy nhất theo run_id, metric, component, cohort và nhóm báo cáo. MEASURED cần mẫu số dương, giá trị, đơn vị, hash, tử số khi tính tỷ lệ. Ghi NOT_RUN nếu chưa chạy, BLOCKED nếu vướng điều kiện. Báo CI 95% theo cụm ở đơn vị lấy mẫu độc lập, giữ cặp cùng cụm khi lấy mẫu lại, ghi phương pháp và seed. Không dùng nhiều lần đọc cùng hồ sơ để tăng mẫu.

**Thử bộ chấm trước khi dùng** · Tiêm thiếu dự đoán dương, câu sai việc, dòng trùng, mẫu số 0, sai manifest, cụm lẫn tập và phiếu thiếu người chấm. Phải phát hiện từng lỗi. Không kết luận đạt khi có vi phạm quyền, lỗi PAUSE trọng yếu, sai nguồn, P1 bị sửa hoặc thiếu chứng cứ bắt buộc. Điểm tốt trung bình không bù lỗi nghiêm trọng.
